// The pi/omp extension: registers agents/ as a role pack, and with QSTACK_PYTHON_GUARD set refuses the inline
// Python the Claude Code hook refuses, through the same script.
import { existsSync } from "node:fs";
import { join } from "node:path";

const ROLE_EVENT = "pi-herdr-subagents:roles:discover:v1";
const failures = [];
let checks = 0;
const expect = (ok, label) => {
	checks += 1;
	if (!ok) failures.push(label);
};

async function load(env) {
	for (const key of ["QSTACK_PYTHON_GUARD", "QSTACK_PYTHON_HINT"]) delete process.env[key];
	Object.assign(process.env, env);
	const { default: qstack } = await import(`../../extensions/qstack/index.ts?${checks}`);
	const events = {};
	const hooks = {};
	qstack({
		events: { on: (name, handler) => ((events[name] = handler), () => delete events[name]) },
		on: (name, handler) => (hooks[name] = handler),
	});
	return { events, hooks };
}

const bash = (command) => ({ toolName: "bash", input: { command } });

const off = await load({});
expect(off.hooks.tool_call === undefined, "no tool_call handler without QSTACK_PYTHON_GUARD");
const registered = [];
off.events[ROLE_EVENT]({ apiVersion: 1, register: (path) => registered.push(path) });
off.events[ROLE_EVENT]({ apiVersion: 2, register: (path) => registered.push(path) });
expect(registered.length === 1 && existsSync(join(registered[0], "qstack-worker.md")), "registers agents/ for v1 only");
off.hooks.session_shutdown();
expect(off.events[ROLE_EVENT] === undefined, "unsubscribes on session_shutdown");

const strict = await load({ QSTACK_PYTHON_GUARD: "" });
const refused = await strict.hooks.tool_call(bash("python3 -c 'print(1)'"));
expect(refused?.block === true && refused.reason.includes("inline Python"), "refuses python3 -c with an empty guard");
expect((await strict.hooks.tool_call(bash("python3 tool.py"))) === undefined, "allows a script file");
expect((await strict.hooks.tool_call({ toolName: "read", input: {} })) === undefined, "ignores other tools");

const guarded = await load({ QSTACK_PYTHON_GUARD: "compute/guard.sh", QSTACK_PYTHON_HINT: "bash compute/guard.sh FILE" });
expect((await guarded.hooks.tool_call(bash("bash compute/guard.sh python3 -c 1"))) === undefined, "allows the guard");
const hinted = await guarded.hooks.tool_call(bash("echo x | python3 -"));
expect(hinted?.block === true && hinted.reason.includes("bash compute/guard.sh FILE"), "refusal carries the hint");

if (failures.length) {
	console.log(`FAIL qstack_extension: ${failures.join("; ")}`);
	process.exit(1);
}
console.log(`PASS qstack_extension: ${checks} checks`);
