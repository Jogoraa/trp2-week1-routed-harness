// Probe: call the llm-judge prompt several times on given tasks and print raw answers that fail to parse.
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { JUDGE_SYSTEM, judgePrompt, parseJudge } from "../plugin/src/engines/llm.ts";
import { computeFeatures, type Msg } from "../plugin/src/features.ts";
const [, , n, ...tasks] = process.argv;
let fails = 0, total = 0;
for (const task of tasks) {
	const dir = join("/tasks", task);
	const text = readFileSync(join(dir, readdirSync(dir)[0]!, "instruction.md"), "utf8");
	const features = computeFeatures([{ role: "user", content: [{ type: "text", text }] as never }] as Msg[], { anchorCall: 0, now: Date.now() });
	for (let i = 0; i < Number(n); i++) {
		const res = await fetch("https://api.anthropic.com/v1/messages", { method: "POST", headers: { "x-api-key": process.env.ANTHROPIC_API_KEY!, "anthropic-version": "2023-06-01", "content-type": "application/json" },
			body: JSON.stringify({ model: "claude-haiku-5-5", max_tokens: 2048, system: JUDGE_SYSTEM, messages: [{ role: "user", content: judgePrompt({ taskText: text, features, current: null, reason: "user", level: "session" }) }] }) });
		const j = await res.json() as { content: { text?: string }[]; stop_reason: string };
		const raw = j.content.map((b) => b.text ?? "").join("\n");
		total++;
		try { parseJudge(raw); } catch (e) { fails++; console.log(`--- ${task} #${i} stop=${j.stop_reason} error=${(e as Error).message}\n${JSON.stringify(raw)}`); }
	}
}
console.log(`failed ${fails}/${total}`);
