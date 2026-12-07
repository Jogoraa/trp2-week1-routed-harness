// The switch-cost model (DESIGN.md section 3).
//
// The next request carries the previous request's prompt (P tokens) plus what was
// added since: the previous answer and the new tool results (N tokens). Pi puts a
// cache breakpoint at the end of each request, so on a warm cache the P tokens are
// read from cache and the N tokens are written to it.
//
//   stay, warm   = P x cacheRead(m)  + N x write(m) + O x output(m)
//   stay, cold   = (P+N) x write(m)                 + O x output(m)
//   switch to n  = K x cacheRead(n) + (P+N-K) x write(n) + O x output(n)
//                  K = the part of this prefix n still has cached from its own last call in this
//                  task (its prompt then, if that call was within n's cache lifetime), else 0.
//                  Switching BACK to a model used minutes ago is cheap; plugin 1.0.0 always took
//                  K = 0 (FAILURES.md F-10).
//   steady(n)    = P x cacheRead(n)  + N x write(n) + O x output(n)   (a later call on n, warm)
//
//   premium       = switch - stay           (what the first call costs extra)
//   saving/call   = steady(m) - steady(n)   (what each later call saves)
//   payback calls = premium / saving         (0 if premium <= 0; null if saving <= 0)
//
// write(x) = cacheWrite if the provider bills a write premium, else input.
// The cache is cold when the time since the last response exceeds the provider's
// cache lifetime, after a compaction, at the start of a task, or for a sub-task.
// Tokenizers differ between providers; we price the same token count on both sides
// and say so (KNOWN_GAPS.md).

import { rateFor, writeRate } from "./prices.ts";
import type { CallCost, Effort, Price, SwitchEstimate } from "./types.ts";

export interface EstimateInput {
	prefixTokens: number;
	newTokens: number;
	expectedOutputTokens: number;
	secondsSinceLastCall: number | null; // null = no previous call on this branch
	compactedSinceLastCall: boolean;
	from: { price: Price; effort: Effort } | null; // null = nothing to stay on (task start)
	to: { price: Price; effort: Effort } | null; // null = only estimate staying
	effortChanging: boolean;
	/** Tokens of this prefix the target model still has cached from its own earlier call (K). */
	toWarmTokens?: number;
}

export function callCost(price: Price, cached: number, written: number, output: number): CallCost {
	const r = rateFor(price, cached + written);
	const usd = (cached * r.cacheRead + written * writeRate(r) + output * r.output) / 1e6;
	return { usd, cachedReadTokens: cached, writtenTokens: written, uncachedTokens: price.cacheWrite > 0 ? 0 : written, outputTokens: output };
}

export function estimateSwitch(i: EstimateInput): SwitchEstimate {
	const P = Math.max(0, Math.round(i.prefixTokens));
	const N = Math.max(0, Math.round(i.newTokens));
	const O = Math.max(0, Math.round(i.expectedOutputTokens));
	const stayPrice = i.from?.price ?? i.to?.price;
	if (!stayPrice) throw new Error("estimateSwitch needs a from or to model");
	const ttl = stayPrice.cacheTtlSec;

	let coldReason: string | null = null;
	if (i.from === null || i.secondsSinceLastCall === null) coldReason = "first call of the task";
	else if (i.compactedSinceLastCall) coldReason = "compaction since last call";
	else if (i.secondsSinceLastCall > ttl) coldReason = `idle ${Math.round(i.secondsSinceLastCall)} s > cache lifetime ${ttl} s`;
	else if (i.effortChanging && !i.from.price.effortChangeKeepsCache) coldReason = "effort change on a model without per-message effort";
	const warm = coldReason === null;

	const stayEffort = i.from?.effort ?? i.to!.effort;
	const stay = warm ? callCost(stayPrice, P, N, O) : callCost(stayPrice, 0, P + N, O);

	let switchTo: SwitchEstimate["switchTo"] = null;
	let premium: number | null = null;
	let saving: number | null = null;
	let payback: number | null = null;
	if (i.to && i.from && i.to.price.model !== i.from.price.model) {
		const K = i.compactedSinceLastCall ? 0 : Math.min(P, Math.max(0, Math.round(i.toWarmTokens ?? 0)));
		const first = callCost(i.to.price, K, P + N - K, O);
		switchTo = { model: i.to.price.model, effort: i.to.effort, cost: first, warmTokens: K };
		premium = first.usd - stay.usd;
		const steadyFrom = callCost(i.from.price, P, N, O).usd;
		const steadyTo = callCost(i.to.price, P, N, O).usd;
		saving = steadyFrom - steadyTo;
		if (premium <= 0) payback = 0;
		else if (saving <= 0) payback = null;
		else payback = Math.ceil(premium / saving);
	}

	return {
		prefixTokens: P,
		newTokens: N,
		expectedOutputTokens: O,
		cacheWarm: warm,
		cacheAgeSec: i.secondsSinceLastCall,
		cacheTtlSec: ttl,
		coldReason,
		stay: { model: stayPrice.model, effort: stayEffort, cost: stay },
		switchTo,
		switchPremiumUsd: premium,
		perCallSavingUsd: saving,
		paybackCalls: payback,
	};
}
