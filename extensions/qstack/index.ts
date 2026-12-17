import { execFile } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// pi has no package.json key for agents: pi-herdr-agents reads bundled roles through this event.
// omp finds agents/ by convention once package.json has a `pi` or `omp` section.
const ROLE_PACK_DISCOVERY_EVENT = "pi-herdr-subagents:roles:discover:v1";
const PACKAGE_ROOT = dirname(dirname(dirname(fileURLToPath(import.meta.url))));
const AGENTS_DIR = join(PACKAGE_ROOT, "agents");
const INLINE_PYTHON_CHECK = join(PACKAGE_ROOT, "scripts", "refuse_inline_python.py");

interface RolePackDiscoveryRequest {
	apiVersion: number;
	register(path: string): void;
}

interface ToolCallEvent {
	toolName: string;
	input: { command?: unknown };
}

type ToolCallResult = { block: true; reason: string } | undefined;

interface ExtensionAPI {
	events: { on(event: string, handler: (request: unknown) => void): () => void };
	on(event: "session_shutdown", handler: () => void): void;
	on(event: "tool_call", handler: (event: ToolCallEvent) => Promise<ToolCallResult>): void;
}

/** Runs the same check as the Claude Code PreToolUse hook; exit 2 refuses, any other outcome lets the call run. */
function refuseInlinePython(command: string, guards: string[], hint: string | undefined): Promise<ToolCallResult> {
	const args = [INLINE_PYTHON_CHECK, "--command", command, ...guards.flatMap((g) => ["--guard", g])];
	if (hint) args.push("--hint", hint);
	const { promise, resolve } = Promise.withResolvers<ToolCallResult>();
	execFile("python3", ["-B", ...args], { timeout: 10_000 }, (error, _stdout, stderr) => {
		resolve(error?.code === 2 ? { block: true, reason: stderr.trim() } : undefined);
	});
	return promise;
}

export default function qstack(pi: ExtensionAPI): void {
	const unsubscribe = pi.events.on(ROLE_PACK_DISCOVERY_EVENT, (request) => {
		const { apiVersion, register } = request as RolePackDiscoveryRequest;
		if (apiVersion === 1) register(AGENTS_DIR);
	});
	pi.on("session_shutdown", unsubscribe);

	// Opt-in, like the Claude Code hook: QSTACK_PYTHON_GUARD lists guard path suffixes separated by ':',
	// and an empty value refuses all inline Python.
	const guard = process.env.QSTACK_PYTHON_GUARD;
	if (guard === undefined) return;
	const guards = guard.split(":").filter(Boolean);
	const hint = process.env.QSTACK_PYTHON_HINT;
	pi.on("tool_call", async (event) => {
		const { command } = event.input;
		if (event.toolName !== "bash" || typeof command !== "string") return undefined;
		return refuseInlinePython(command, guards, hint);
	});
}
