// The policy: the only component that decides. It reads routing-policy.yaml and
// turns (engine advice, session features, router state) into a choice of tier and
// effort, naming the rule that fired. Order: initial/step/engine proposal -> latency
// -> cost ceiling -> floors -> no-switch rules. Floors are applied AFTER the engine
// and after the ceiling, so no engine answer and no text in the task can go below one.

import { readFileSync } from "node:fs";
import { parse } from "yaml";
import {
	EFFORTS, TIERS, effortRank, maxEffort, maxTier, tierRank,
	type Choice, type Effort, type EngineAdvice, type RouteLevel, type RouteReason,
	type RouterState, type SessionFeatures, type SwitchEstimate, type Tier,
} from "./types.ts";

export interface Floor { name: string; paths: string[]; min_tier: Tier; min_effort: Effort }
export interface Policy {
	version: string;
	effective_date: string;
	tiers: Record<Tier, { model: string; default_effort: Effort }>;
	allowed_efforts: Effort[];
	pinned_model: string;
	pinned_effort: Effort;
	start_tier_when_unsure: Tier;
	cost_ceiling_per_task_usd: number;
	cost_ceiling_soft_share: number;
	latency_target_per_call_seconds: number;
	floors: Floor[];
	step_up: { failed_commands_in_a_row: number; failing_test_runs_in_a_row: number; same_file_edits: number; calls_without_progress: number; raise_effort_before_model: boolean };
	step_down: { calls_after_tests_pass: number; quiet_calls_with_progress: number; lower_effort_before_model: boolean };
	no_switch: { min_calls_between_model_switches: number; max_model_switches_per_task: number; payback_within_calls: number; engine_min_confidence: number; ask_engine_every_calls: number };
	subtasks: { default_tier: Tier; max_tier: Tier; default_effort: Effort };
	direct_requests_tier: Tier;
	provider_errors: { move_up_when: string[]; avoid_tier_for_rest_of_task_when: string[] };
}

function fail(msg: string): never {
	throw new Error(`routing-policy.yaml: ${msg}`);
}
const isTier = (t: unknown): t is Tier => typeof t === "string" && (TIERS as readonly string[]).includes(t);
const isEffort = (e: unknown): e is Effort => typeof e === "string" && (EFFORTS as readonly string[]).includes(e);
const isNum = (n: unknown): n is number => typeof n === "number" && Number.isFinite(n) && n >= 0;

/** Validate a parsed policy. Throws with a plain-words message on the first problem. */
export function validatePolicy(raw: unknown): Policy {
	const p = raw as Policy;
	if (!p || typeof p !== "object") fail("not a YAML mapping");
	if (typeof p.version !== "string") fail("version must be a quoted string");
	for (const t of TIERS) {
		if (!p.tiers?.[t]?.model) fail(`tiers.${t}.model is missing`);
		if (!isEffort(p.tiers[t].default_effort)) fail(`tiers.${t}.default_effort must be low, medium or high`);
	}
	if (!Array.isArray(p.allowed_efforts) || !p.allowed_efforts.length || !p.allowed_efforts.every(isEffort)) fail("allowed_efforts must list low/medium/high");
	if (typeof p.pinned_model !== "string") fail("pinned_model is missing");
	if (!isEffort(p.pinned_effort)) fail("pinned_effort must be low, medium or high");
	if (!isTier(p.start_tier_when_unsure)) fail("start_tier_when_unsure must be cheap, mid or strong");
	for (const k of ["cost_ceiling_per_task_usd", "cost_ceiling_soft_share", "latency_target_per_call_seconds"] as const) if (!isNum(p[k])) fail(`${k} must be a number`);
	if (!Array.isArray(p.floors)) fail("floors must be a list");
	for (const f of p.floors) {
		if (!f.name || !Array.isArray(f.paths) || !f.paths.length) fail("each floor needs a name and paths");
		if (!isTier(f.min_tier) || !isEffort(f.min_effort)) fail(`floor ${f.name}: min_tier/min_effort invalid`);
	}
	for (const k of ["failed_commands_in_a_row", "failing_test_runs_in_a_row", "same_file_edits", "calls_without_progress"] as const) if (!isNum(p.step_up?.[k])) fail(`step_up.${k} must be a number`);
	for (const k of ["calls_after_tests_pass", "quiet_calls_with_progress"] as const) if (!isNum(p.step_down?.[k])) fail(`step_down.${k} must be a number`);
	for (const k of ["min_calls_between_model_switches", "max_model_switches_per_task", "payback_within_calls", "engine_min_confidence", "ask_engine_every_calls"] as const) if (!isNum(p.no_switch?.[k])) fail(`no_switch.${k} must be a number`);
	if (!isTier(p.subtasks?.default_tier) || !isTier(p.subtasks?.max_tier) || !isEffort(p.subtasks?.default_effort)) fail("subtasks section invalid");
	if (!isTier(p.direct_requests_tier)) fail("direct_requests_tier invalid");
	const pe = p.provider_errors;
	const isStrList = (x: unknown) => Array.isArray(x) && x.every((s) => typeof s === "string" && s.length > 0);
	if (!pe || !isStrList(pe.move_up_when) || !isStrList(pe.avoid_tier_for_rest_of_task_when)) fail("provider_errors needs move_up_when and avoid_tier_for_rest_of_task_when (lists of phrases)");
	return p;
}

export function loadPolicy(path: string): Policy {
	return validatePolicy(parse(readFileSync(path, "utf8")));
}

/** Floors whose paths appear in the task text or in any tool-call argument. Highest wins. */
export function matchFloor(p: Policy, haystack: string): Floor | null {
	const h = haystack.toLowerCase();
	let best: Floor | null = null;
	for (const f of p.floors) {
		if (f.paths.some((x) => h.includes(x.toLowerCase()))) {
			if (!best || tierRank(f.min_tier) > tierRank(best.min_tier)) best = f;
		}
	}
	return best;
}

function allowedEfforts(p: Policy): Effort[] {
	return [...p.allowed_efforts].sort((a, b) => effortRank(a) - effortRank(b));
}
export function clampEffort(p: Policy, e: Effort): Effort {
	const allowed = allowedEfforts(p);
	if (allowed.includes(e)) return e;
	return allowed.reduce((best, x) => (Math.abs(effortRank(x) - effortRank(e)) < Math.abs(effortRank(best) - effortRank(e)) ? x : best), allowed[0]!);
}

export function stepUpTrigger(p: Policy, f: SessionFeatures): string | null {
	if (f.failedCommandsInARow >= p.step_up.failed_commands_in_a_row) return `failed_commands_in_a_row=${f.failedCommandsInARow}`;
	if (f.failingTestRunsInARow >= p.step_up.failing_test_runs_in_a_row) return `failing_test_runs_in_a_row=${f.failingTestRunsInARow}`;
	if (f.maxSameFileEdits >= p.step_up.same_file_edits) return `same_file_edits=${f.maxSameFileEdits} (${f.maxSameFileEditsPath})`;
	if (f.callsWithoutProgress >= p.step_up.calls_without_progress) return `calls_without_progress=${f.callsWithoutProgress}`;
	return null;
}

export function stepDownTrigger(p: Policy, f: SessionFeatures): string | null {
	if (f.testsPassAfterFailure && f.callsSinceTestsPassed >= p.step_down.calls_after_tests_pass) return `tests_pass_for_${f.callsSinceTestsPassed}_calls`;
	if (f.quietCallsWithProgress >= p.step_down.quiet_calls_with_progress) return `quiet_calls_with_progress=${f.quietCallsWithProgress}`;
	return null;
}

export function stepUp(p: Policy, c: Choice): Choice | null {
	const allowed = allowedEfforts(p);
	const top = allowed[allowed.length - 1]!;
	if (p.step_up.raise_effort_before_model && effortRank(c.effort) < effortRank(top)) {
		return { tier: c.tier, effort: allowed.find((e) => effortRank(e) > effortRank(c.effort))! };
	}
	const i = tierRank(c.tier);
	if (i < TIERS.length - 1) { const t = TIERS[i + 1]!; return { tier: t, effort: clampEffort(p, p.tiers[t].default_effort) }; }
	return null; // already at the top
}

export function stepDown(p: Policy, c: Choice): Choice | null {
	const def = clampEffort(p, p.tiers[c.tier].default_effort);
	if (p.step_down.lower_effort_before_model && effortRank(c.effort) > effortRank(def)) return { tier: c.tier, effort: def };
	const i = tierRank(c.tier);
	if (i > 0) { const t = TIERS[i - 1]!; return { tier: t, effort: clampEffort(p, p.tiers[t].default_effort) }; }
	return null; // already at the bottom
}

export interface DecideInput {
	reason: RouteReason;
	level: RouteLevel;
	previous: Choice | null;
	advice: EngineAdvice | null;
	features: SessionFeatures;
	state: RouterState;
	/** Estimate the cost of staying on `from` vs switching to `to` for the next call. */
	estimate: (from: Choice | null, to: Choice) => SwitchEstimate;
	/** For a retry: the error text of the failed request (Pi's `failed.message.errorMessage`). */
	providerError?: string | null;
}

const phraseIn = (text: string, phrases: string[]) => {
	const t = text.toLowerCase();
	return phrases.find((ph) => t.includes(ph.toLowerCase())) ?? null;
};

/** The lowest tier at or above `t` that is not unavailable; null if every such tier is unavailable. */
function availableAtOrAbove(t: Tier, unavailable: Set<Tier>): Tier | null {
	for (let r = tierRank(t); r < TIERS.length; r++) if (!unavailable.has(TIERS[r]!)) return TIERS[r]!;
	return null;
}

export interface PolicyDecision {
	choice: Choice;
	proposed: Choice;
	rule: string;
	because: string;
	floor: string | null;
	blockedBy: string | null;
	estimate: SwitchEstimate;
	stateUpdate: Partial<RouterState>;
}

const same = (a: Choice | null, b: Choice | null) => !!a && !!b && a.tier === b.tier && a.effort === b.effort;

export function decide(p: Policy, i: DecideInput): PolicyDecision {
	const f = i.features;
	const minConf = p.no_switch.engine_min_confidence;
	const adviceOk = !!i.advice && !i.advice.error && i.advice.confidence >= minConf;
	const update: Partial<RouterState> = {};

	// Floors are sticky for the task: once sensitive work is seen, it stays sensitive.
	const matched = matchFloor(p, f.floorHaystack);
	let floorTier = i.state.floorTier;
	let floorEffort = i.state.floorEffort;
	let floorName = i.state.floorName;
	if (matched && (!floorTier || tierRank(matched.min_tier) >= tierRank(floorTier))) {
		floorTier = matched.min_tier; floorEffort = matched.min_effort; floorName = matched.name;
		update.floorTier = floorTier; update.floorEffort = floorEffort; update.floorName = floorName;
	}

	let proposed: Choice;
	let rule: string;
	let because: string;
	const unavailable = new Set<Tier>(i.state.unavailableTiers ?? []);
	let providerForced = false;

	// A retry after the provider refused the call (rate limit, daily quota, no credit,
	// overloaded): retrying the same model would hit the same wall, so move one tier up.
	// If the refusal lasts the day (or the account is empty), avoid that tier for the task.
	const refusal = i.reason === "retry" && i.previous && i.providerError ? phraseIn(i.providerError, p.provider_errors.move_up_when) : null;

	if (refusal && i.previous && i.level === "session") {
		const failedTier = i.previous.tier;
		const lasting = phraseIn(i.providerError!, p.provider_errors.avoid_tier_for_rest_of_task_when);
		if (lasting) unavailable.add(failedTier);
		const above = tierRank(failedTier) + 1 < TIERS.length ? availableAtOrAbove(TIERS[tierRank(failedTier) + 1]!, unavailable) : null;
		if (above) {
			proposed = { tier: above, effort: clampEffort(p, p.tiers[above].default_effort) };
			rule = "provider_error:move_up";
			providerForced = true;
		} else {
			proposed = i.previous;
			rule = "provider_error:at_top";
		}
		because = `the ${failedTier} model's provider refused the call ("${refusal}" in: ${i.providerError!.slice(0, 120)})`
			+ (above ? `; the retry moves to ${above}` : "; no higher tier is available, so the retry stays")
			+ (lasting ? `; "${lasting}" means the refusal lasts, so ${failedTier} is avoided for the rest of the task` : "");
		update.anchorCall = f.calls;
	} else if (i.level === "subtask") {
		proposed = adviceOk ? { tier: i.advice!.tier, effort: i.advice!.effort } : { tier: p.subtasks.default_tier, effort: p.subtasks.default_effort };
		if (tierRank(proposed.tier) > tierRank(p.subtasks.max_tier)) proposed = { tier: p.subtasks.max_tier, effort: proposed.effort };
		rule = adviceOk ? "subtask:engine" : "subtask:default";
		because = adviceOk ? `the engine rated the sub-task ${proposed.tier} (confidence ${i.advice!.confidence.toFixed(2)}); a sub-task starts with a cold cache, so changing model costs nothing extra` : "sub-tasks start on the policy's default tier";
	} else if (i.reason === "direct") {
		proposed = { tier: p.direct_requests_tier, effort: p.tiers[p.direct_requests_tier].default_effort };
		rule = "direct";
		because = "a request outside the agent loop (for example a compaction summary) uses the policy's direct-request tier";
	} else if (!i.previous) {
		proposed = adviceOk ? { tier: i.advice!.tier, effort: i.advice!.effort } : { tier: p.start_tier_when_unsure, effort: p.tiers[p.start_tier_when_unsure].default_effort };
		rule = adviceOk ? "initial:engine" : "initial:unsure";
		because = adviceOk
			? `first call of the task; the engine suggested ${proposed.tier}/${proposed.effort} with confidence ${i.advice!.confidence.toFixed(2)} (${i.advice!.rationale})`
			: `first call of the task; the engine was not confident enough (${i.advice ? i.advice.confidence.toFixed(2) : "no advice"} < ${minConf}), so the policy starts on ${p.start_tier_when_unsure}`;
	} else {
		proposed = i.previous;
		rule = i.reason === "retry" ? "retry:stay" : "stay";
		because = i.reason === "retry" ? "a retry stays on the model that failed, so its cache and thinking stay valid" : "no rule asked for a change";
		const up = stepUpTrigger(p, f);
		const down = up ? null : stepDownTrigger(p, f);
		if (up) {
			const next = stepUp(p, i.previous);
			if (next) { proposed = next; rule = `step_up:${up.split("=")[0]}`; because = `trouble signal: ${up}`; }
			else { rule = `step_up:${up.split("=")[0]}:at_top`; because = `trouble signal (${up}) but already on the top tier and effort`; }
			update.anchorCall = f.calls;
		} else if (down) {
			const next = stepDown(p, i.previous);
			if (next) { proposed = next; rule = `step_down:${down.split("=")[0]}`; because = `the hard part looks done: ${down}`; }
			update.anchorCall = f.calls;
		} else if (adviceOk && !same(i.previous, { tier: i.advice!.tier, effort: i.advice!.effort })) {
			proposed = { tier: i.advice!.tier, effort: i.advice!.effort };
			const raise = tierRank(proposed.tier) > tierRank(i.previous.tier) || (proposed.tier === i.previous.tier && effortRank(proposed.effort) > effortRank(i.previous.effort));
			rule = raise ? "engine:raise" : "engine:lower";
			because = `engine checkpoint: ${i.advice!.engine} suggested ${proposed.tier}/${proposed.effort} (confidence ${i.advice!.confidence.toFixed(2)}: ${i.advice!.rationale})`;
		} else {
			const lat = f.recentLatenciesSec;
			const avg = lat.length >= 3 ? lat.reduce((a, b) => a + b, 0) / lat.length : 0;
			if (avg > p.latency_target_per_call_seconds && effortRank(i.previous.effort) > 0) {
				const lower = allowedEfforts(p).filter((e) => effortRank(e) < effortRank(i.previous!.effort)).pop();
				if (lower) { proposed = { tier: i.previous.tier, effort: lower }; rule = "latency_target"; because = `last 3 calls averaged ${avg.toFixed(0)} s, over the ${p.latency_target_per_call_seconds} s target; lowering effort keeps the model and its cache`; }
			}
		}
	}

	// Cost ceiling: past the soft share, no step-ups and drop to the cheapest tier.
	const soft = p.cost_ceiling_per_task_usd * p.cost_ceiling_soft_share;
	let ceilingHit = false;
	if (i.level === "session" && f.spentUsd >= soft && tierRank(proposed.tier) > 0) {
		proposed = { tier: "cheap", effort: clampEffort(p, p.tiers.cheap.default_effort) };
		rule = "cost_ceiling";
		because = `spent $${f.spentUsd.toFixed(2)} of the $${p.cost_ceiling_per_task_usd.toFixed(2)} ceiling (soft limit ${Math.round(p.cost_ceiling_soft_share * 100)}%)`;
		ceilingHit = true;
	}

	// Tiers a provider refused for the rest of the task are skipped (moving up, never down).
	let avoidForced = false;
	if (unavailable.has(proposed.tier)) {
		const up = availableAtOrAbove(proposed.tier, unavailable);
		if (up) {
			because += `; ${proposed.tier} is unavailable for this task (its provider refused earlier), so ${up} is used`;
			proposed = { tier: up, effort: clampEffort(p, p.tiers[up].default_effort) };
			rule = `${rule}+avoid_unavailable`;
			avoidForced = true;
		}
	}
	if (unavailable.size !== (i.state.unavailableTiers ?? []).length) update.unavailableTiers = [...unavailable];

	// Floors: applied after the engine and the ceiling. Nothing goes below them.
	let floorForced = false;
	if (floorTier && floorEffort) {
		const t = maxTier(proposed.tier, floorTier);
		const e = maxEffort(proposed.effort, floorEffort);
		if (t !== proposed.tier || e !== proposed.effort) {
			floorForced = t !== proposed.tier;
			proposed = { tier: t, effort: e };
			rule = ceilingHit ? `ceiling_overridden_by_floor:${floorName}` : `${rule}+floor:${floorName}`;
			because += `; the floor "${floorName}" keeps this work at ${floorTier}/${floorEffort} or above`;
		}
	}
	proposed = { tier: proposed.tier, effort: clampEffort(p, proposed.effort) };

	// No-switch rules apply to model (tier) changes inside a session.
	let choice = proposed;
	let blockedBy: string | null = null;
	const prev = i.previous;
	const est = i.estimate(prev, proposed);
	// Forced moves (a floor, a provider refusal, an unavailable tier, the cost ceiling) are not subject
	// to no-switch rules. Up to plugin 1.0.2 the ceiling's move down could be blocked (FAILURES.md F-11).
	// A move off a model below the floor is forced whichever rule proposed it. Up to plugin 1.0.4 only a
	// move the floor itself made was exempt, so an engine:raise or step_up that had already chosen the
	// floor's tier could be blocked, leaving the call below the floor (FAILURES.md F-15).
	const leavesBelowFloor = !!prev && !!floorTier && tierRank(prev.tier) < tierRank(floorTier);
	if (i.level === "session" && i.reason !== "direct" && prev && proposed.tier !== prev.tier && !floorForced && !leavesBelowFloor && !providerForced && !avoidForced && !ceilingHit) {
		const goingDown = tierRank(proposed.tier) < tierRank(prev.tier);
		const sinceSwitch = f.calls - i.state.callsAtLastModelSwitch;
		if (i.state.modelSwitches >= p.no_switch.max_model_switches_per_task) blockedBy = `no_switch:max_switches(${i.state.modelSwitches})`;
		else if (i.state.modelSwitches > 0 && sinceSwitch < p.no_switch.min_calls_between_model_switches) blockedBy = `no_switch:too_soon(${sinceSwitch}<${p.no_switch.min_calls_between_model_switches})`;
		else if (goingDown && !ceilingHit && est.cacheWarm && (est.paybackCalls === null || est.paybackCalls > p.no_switch.payback_within_calls)) {
			blockedBy = `no_switch:payback(${est.paybackCalls ?? "never"}>${p.no_switch.payback_within_calls})`;
		}
		if (blockedBy) {
			// Keep the model (and its cache). A blocked step-up may still raise effort.
			const effortOnly = goingDown ? prev.effort : (stepUp(p, prev)?.tier === prev.tier ? stepUp(p, prev)!.effort : prev.effort);
			choice = { tier: prev.tier, effort: effortOnly };
			because += `; but ${blockedBy.replace("no_switch:", "the no-switch rule ")} kept ${prev.tier}`;
		}
	}

	// The floor binds the final choice, not only the proposal: a model kept by a no-switch rule still
	// gets the floor's effort (FAILURES.md F-15). Nothing after this line changes the choice.
	if (floorTier && floorEffort) {
		const t = maxTier(choice.tier, floorTier);
		const e = clampEffort(p, maxEffort(choice.effort, floorEffort));
		if (t !== choice.tier || e !== choice.effort) {
			because += `; the floor "${floorName}" holds after the no-switch rules, so ${t}/${e}`;
			choice = { tier: t, effort: e };
		}
	}

	if (prev && choice.tier !== prev.tier) {
		update.modelSwitches = i.state.modelSwitches + 1;
		update.callsAtLastModelSwitch = f.calls;
		update.anchorCall = f.calls;
	}
	if (prev && choice.tier === prev.tier && choice.effort !== prev.effort) update.effortChanges = i.state.effortChanges + 1;
	if (rule.startsWith("step_down")) update.stepDownsDone = i.state.stepDownsDone + 1;
	update.choice = choice;

	return { choice, proposed, rule: blockedBy ? `${rule}|${blockedBy}` : rule, because, floor: floorName, blockedBy, estimate: est, stateUpdate: update };
}
