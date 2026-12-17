import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// pi has no package.json key for agents: pi-herdr-agents reads bundled roles through this event.
// omp finds agents/ by convention once package.json has a `pi` or `omp` section.
const ROLE_PACK_DISCOVERY_EVENT = "pi-herdr-subagents:roles:discover:v1";
const AGENTS_DIR = join(dirname(dirname(dirname(fileURLToPath(import.meta.url)))), "agents");

interface RolePackDiscoveryRequest {
	apiVersion: number;
	register(path: string): void;
}

interface ExtensionAPI {
	events: { on(event: string, handler: (request: unknown) => void): () => void };
	on(event: "session_shutdown", handler: () => void): void;
}

export default function qstack(pi: ExtensionAPI): void {
	const unsubscribe = pi.events.on(ROLE_PACK_DISCOVERY_EVENT, (request) => {
		const { apiVersion, register } = request as RolePackDiscoveryRequest;
		if (apiVersion === 1) register(AGENTS_DIR);
	});
	pi.on("session_shutdown", unsubscribe);
}
