// The end-of-task receipt and the plain-words /route explanation.

import { callCost } from "./switchcost.ts";
import type { DecisionRecord } from "./trace.ts";
import type { Price } from "./types.ts";

export interface Receipt {
	config: string | null;
	task_id: string | null;
	policy_version: string;
	engine: string;
	routing: "on" | "off";
	calls: number;
	/** Calls that ended in a provider or network error (Pi may have retried them). */
	failed_calls: number;
	subtasks: number;
	model_switches: number;
	effort_changes: number;
	model_mix: { model: string; calls: number; prompt_tokens: number; output_tokens: number; cost_usd: number }[];
	cost_usd: number;
	cost_split_usd: { cached_input: number; uncached_input: number; output: number; engine: number };
	cache_hit_rate: number;
	pinned_estimate: { model: string; cost_usd: number; label: string };
	decide_ms_total: number;
	wall_clock_s: number | null;
}

export function buildReceipt(
	records: readonly DecisionRecord[],
	opts: { config: string | null; taskId: string | null; policyVersion: string; engine: string; routing: "on" | "off"; pinnedPrice: Price; prices: (model: string) => Price | null; startedAt: number | null; endedAt: number },
): Receipt {
	const mix = new Map<string, { calls: number; prompt: number; out: number; cost: number }>();
	let cost = 0, cachedUsd = 0, uncachedUsd = 0, outUsd = 0, engineUsd = 0;
	let read = 0, prompt = 0, switches = 0, effortChanges = 0, decideMs = 0, subtasks = 0, calls = 0, failedCalls = 0;
	let pinned = 0;
	let prevPrompt = 0;
	let prevEnd: number | null = null;
	const ttl = opts.pinnedPrice.cacheTtlSec;

	for (const r of records) {
		decideMs += r.decide_ms;
		engineUsd += r.engine.output?.costUsd ?? 0;
		if (r.switched_model) switches += 1;
		if (r.changed_effort) effortChanges += 1;
		if (r.level === "subtask") subtasks += 1;
		const a = r.actual;
		if (!a) continue;
		calls += 1;
		const failed = a.stopReason === "error";
		if (failed) failedCalls += 1;
		const p = a.input + a.cacheRead + a.cacheWrite;
		const key = `${a.provider}/${a.model}`;
		const m = mix.get(key) ?? { calls: 0, prompt: 0, out: 0, cost: 0 };
		m.calls += 1; m.prompt += p; m.out += a.output; m.cost += a.costUsd;
		mix.set(key, m);
		cost += a.costUsd;
		read += a.cacheRead; prompt += p;
		const price = opts.prices(`${a.provider}/${a.model}`);
		if (price) {
			cachedUsd += (a.cacheRead * price.cacheRead) / 1e6;
			uncachedUsd += (a.input * price.input + a.cacheWrite * price.cacheWrite) / 1e6;
			outUsd += (a.output * price.output) / 1e6;
		}
		// ESTIMATE: the same calls repriced on the pinned model with its cache warm between calls.
		const end = Date.parse(r.ts) + (a.durationMs ?? 0);
		const warm = r.level === "session" && prevEnd !== null && (Date.parse(r.ts) - prevEnd) / 1000 <= ttl && r.estimate?.coldReason !== "compaction since last call";
		const cached = warm ? Math.min(prevPrompt, p) : r.level === "subtask" ? a.cacheRead : 0;
		pinned += callCost(opts.pinnedPrice, cached, p - cached, a.output).usd;
		// A failed call (usually no usage) leaves the cache as the last good call left it.
		if (r.level === "session" && !failed) { prevPrompt = p; prevEnd = end; }
	}

	return {
		config: opts.config,
		task_id: opts.taskId,
		policy_version: opts.policyVersion,
		engine: opts.engine,
		routing: opts.routing,
		calls,
		failed_calls: failedCalls,
		subtasks,
		model_switches: switches,
		effort_changes: effortChanges,
		model_mix: [...mix.entries()].map(([model, m]) => ({ model, calls: m.calls, prompt_tokens: m.prompt, output_tokens: m.out, cost_usd: round(m.cost) })),
		cost_usd: round(cost + engineUsd),
		cost_split_usd: { cached_input: round(cachedUsd), uncached_input: round(uncachedUsd), output: round(outUsd), engine: round(engineUsd) },
		cache_hit_rate: prompt ? round(read / prompt, 4) : 0,
		pinned_estimate: {
			model: opts.pinnedPrice.model,
			cost_usd: round(pinned),
			label: "ESTIMATE - the same calls and token counts repriced on the pinned model with its cache warm between calls; a pinned run would have taken a different path.",
		},
		decide_ms_total: Math.round(decideMs),
		wall_clock_s: opts.startedAt ? Math.round((opts.endedAt - opts.startedAt) / 1000) : null,
	};
}

function round(x: number, d = 6): number {
	const f = 10 ** d;
	return Math.round(x * f) / f;
}

export function receiptText(r: Receipt): string {
	const lines = [
		`Copperline router receipt${r.task_id ? ` - ${r.task_id}` : ""}`,
		`  routing ${r.routing} | engine ${r.engine} | policy v${r.policy_version}`,
		`  ${r.calls} model calls${r.failed_calls ? ` (${r.failed_calls} failed)` : ""}, ${r.subtasks} sub-tasks, ${r.model_switches} model switches, ${r.effort_changes} effort changes`,
		`  model mix:`,
		...r.model_mix.map((m) => `    ${m.model.padEnd(34)} ${String(m.calls).padStart(4)} calls  $${m.cost_usd.toFixed(4)}`),
		`  cost: $${r.cost_usd.toFixed(4)}  (cached input $${r.cost_split_usd.cached_input.toFixed(4)}, uncached input $${r.cost_split_usd.uncached_input.toFixed(4)}, output $${r.cost_split_usd.output.toFixed(4)}, decision engine $${r.cost_split_usd.engine.toFixed(4)})`,
		`  cache hit rate: ${(r.cache_hit_rate * 100).toFixed(1)}%`,
		`  pinned to ${r.pinned_estimate.model}: ~$${r.pinned_estimate.cost_usd.toFixed(4)}  [${r.pinned_estimate.label}]`,
		`  router decision time: ${r.decide_ms_total} ms${r.wall_clock_s !== null ? ` | task wall clock ${r.wall_clock_s} s` : ""}`,
		`  turn routing off: /route off`,
	];
	return lines.join("\n");
}

function short(model: string): string {
	return model.replace(/^amazon-bedrock\/global\.anthropic\.claude-/, "").replace(/^anthropic\/claude-/, "").replace(/^openrouter\//, "").replace(/^nvidia\//, "");
}

/** Plain words for one decision, for /route. */
export function explainDecision(r: DecisionRecord): string {
	const chosen = `${short(r.chosen.model)} at ${r.chosen.effort} effort`;
	const what = r.mode === "pinned"
		? `routing was off, so Pi stayed on ${chosen}`
		: !r.previous
			? `started on ${chosen}`
		: r.switched_model
			? `switched from ${r.previous ? short(r.previous.model) : "nothing"} to ${chosen}`
			: r.changed_effort
				? `kept ${short(r.chosen.model)} and changed effort to ${r.chosen.effort}`
				: `stayed on ${chosen}`;
	const est = r.estimate;
	let money = "";
	if (est) {
		const cache = est.cacheWarm ? `the cache was warm (${Math.round(est.cacheAgeSec ?? 0)} s old, lifetime ${est.cacheTtlSec} s)` : `the cache was cold (${est.coldReason})`;
		money = ` ${cache}; staying would cost about $${est.stay.cost.usd.toFixed(4)} for this call`;
		if (est.switchTo) money += `, switching about $${est.switchTo.cost.usd.toFixed(4)}${est.paybackCalls === null ? " and would never pay back" : est.paybackCalls === 0 ? " (pays at once)" : `, paying back in ${est.paybackCalls} calls`}`;
		money += ".";
	}
	const actual = r.actual ? ` Actual: $${r.actual.costUsd.toFixed(4)}, ${r.actual.cacheRead} tokens read from cache, ${r.actual.cacheWrite + r.actual.input} not.` : "";
	return `Call ${r.call_index} (${r.level}${r.reason === "retry" ? ", retry after a failed call" : ""}): ${what}. Why: ${r.policy.because} [rule ${r.policy.rule}].${money}${actual}`;
}
