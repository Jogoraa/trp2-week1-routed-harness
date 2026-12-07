// Price sheet. Prices come from Pi's own model catalog (model.cost, per million
// tokens), which is what Pi uses to fill `usage.cost` on every response, so the
// router's estimates and the provider-reported usage are priced the same way.
// Cache lifetimes come from the catalog's `promptCache.short` when present.
//
// Sources (see interim/SOURCES.md):
//  - Anthropic: "Prompt caching prices A" - 5-minute default lifetime refreshed on
//    every read; 5-minute writes 1.25x base input; Sonnet 5.5 reads 0.05x base;
//    Haiku 5.5 bills its >100k-token rate to the whole request. An effort change
//    keeps the cached prefix only on models that take per-message effort; Pi's
//    catalog marks Anthropic's own Sonnet 5.5 and Haiku 5.5 `supportsMidConvoEffort`, and the
//    estimate follows that flag (effortChangeKeepsCache below).
//  - Amazon Bedrock: Pi's catalog prices the "global." Claude 5.5 inference
//    profiles exactly as Anthropic's API (the "eu."/"us." profiles +10%), and Pi
//    adds Bedrock cache points for Claude 5 models. The catalog does not mark the
//    Bedrock entries `supportsMidConvoEffort`, so the estimates assume an effort
//    change resets the cache there (conservative; to be checked in our runs).
//  - OpenRouter free models (`:free`): $0 per token in Pi's catalog and on
//    OpenRouter; limited to 20 requests a minute and 50 a day on an account that
//    has never bought credit ("Gateway free-tier limits"). Cache lifetime unknown;
//    300 s assumed (it does not change the $0 estimates).
//  - NVIDIA's API (provider `nvidia`, integrate.api.nvidia.com): the Developer
//    Program's free access; $0 per token in Pi's catalog. Used for the cheap tier
//    from policy 1.4.0. Cache lifetime unknown; 300 s assumed ($0 either way).

import type { Price, PriceTier } from "./types.ts";

/** Minimal shape of a Pi catalog model we need. */
export interface CatalogModel {
	provider: string;
	id: string;
	cost?: { input: number; output: number; cacheRead: number; cacheWrite: number; tiers?: PriceTier[] };
	promptCache?: { short?: number; long?: number } | null;
	compat?: { supportsMidConvoEffort?: boolean } | null;
}

/** Fallback prices, used only if the catalog lacks a model (logged as such). */
export const FALLBACK_PRICES: Record<string, Omit<Price, "model">> = {
	"anthropic/claude-sonnet-5-5": {
		input: 2, output: 10, cacheRead: 0.1, cacheWrite: 2.5, cacheTtlSec: 300,
		effortChangeKeepsCache: true, source: "fallback: Anthropic prompt-caching page 2026-12-07",
	},
	"anthropic/claude-haiku-5-5": {
		input: 0.1, output: 0.5, cacheRead: 0.01, cacheWrite: 0.125, cacheTtlSec: 300,
		tiers: [{ inputTokensAbove: 100_000, input: 0.5, output: 2.5, cacheRead: 0.05, cacheWrite: 0.625 }],
		effortChangeKeepsCache: true, source: "fallback: Anthropic prompt-caching page 2026-12-07; Pi catalog marks Haiku 5.5 supportsMidConvoEffort",
	},
	"amazon-bedrock/global.anthropic.claude-sonnet-5-5": {
		input: 2, output: 10, cacheRead: 0.1, cacheWrite: 2.5, cacheTtlSec: 300,
		effortChangeKeepsCache: false, source: "fallback: Pi catalog (Bedrock global profile) 2026-12-07",
	},
	"amazon-bedrock/global.anthropic.claude-haiku-5-5": {
		input: 0.1, output: 0.5, cacheRead: 0.01, cacheWrite: 0.125, cacheTtlSec: 300,
		tiers: [{ inputTokensAbove: 100_000, input: 0.5, output: 2.5, cacheRead: 0.05, cacheWrite: 0.625 }],
		effortChangeKeepsCache: false, source: "fallback: Pi catalog (Bedrock global profile) 2026-12-07",
	},
	"nvidia/nvidia/nemotron-3-ultra-550b-a55b": {
		input: 0, output: 0, cacheRead: 0, cacheWrite: 0, cacheTtlSec: 300,
		effortChangeKeepsCache: false, source: "fallback: NVIDIA API (Developer Program), $0 per token",
	},
	"openrouter/nvidia/nemotron-3-ultra-550b-a55b:free": {
		input: 0, output: 0, cacheRead: 0, cacheWrite: 0, cacheTtlSec: 300,
		effortChangeKeepsCache: false, source: "fallback: OpenRouter free model, $0 per token",
	},
	"anthropic/claude-opus-5-5": {
		input: 4, output: 20, cacheRead: 0.2, cacheWrite: 5, cacheTtlSec: 300,
		effortChangeKeepsCache: true, source: "fallback: Anthropic prompt-caching page 2026-12-07",
	},
};

export function priceFromCatalog(m: CatalogModel | undefined, key: string): Price {
	if (m?.cost) {
		const ttl = m.promptCache?.short ?? 300;
		return {
			model: key,
			input: m.cost.input,
			output: m.cost.output,
			cacheRead: m.cost.cacheRead,
			cacheWrite: m.cost.cacheWrite,
			tiers: m.cost.tiers,
			cacheTtlSec: ttl,
			effortChangeKeepsCache: m.compat?.supportsMidConvoEffort === true,
			source: m.promptCache?.short ? "pi-catalog" : "pi-catalog (cache lifetime assumed 300 s)",
		};
	}
	const fb = FALLBACK_PRICES[key];
	if (!fb) throw new Error(`No price for ${key}: add it to Pi's catalog or FALLBACK_PRICES`);
	return { model: key, ...fb };
}

/** The price row that applies to a request carrying `promptTokens` input tokens. */
export function rateFor(p: Price, promptTokens: number): { input: number; output: number; cacheRead: number; cacheWrite: number } {
	let rate = { input: p.input, output: p.output, cacheRead: p.cacheRead, cacheWrite: p.cacheWrite };
	for (const t of p.tiers ?? []) {
		if (promptTokens > t.inputTokensAbove) rate = { input: t.input, output: t.output, cacheRead: t.cacheRead, cacheWrite: t.cacheWrite };
	}
	return rate;
}

/** Price of tokens that are not read from cache: written at the write premium if the provider bills one. */
export function writeRate(r: { input: number; cacheWrite: number }): number {
	return r.cacheWrite > 0 ? r.cacheWrite : r.input;
}

/** USD for a usage record, priced with our sheet (used to check Pi's usage.cost). */
export function priceUsage(p: Price, u: { input: number; output: number; cacheRead: number; cacheWrite: number }): number {
	const prompt = u.input + u.cacheRead + u.cacheWrite;
	const r = rateFor(p, prompt);
	return (u.input * r.input + u.output * r.output + u.cacheRead * r.cacheRead + u.cacheWrite * r.cacheWrite) / 1e6;
}
