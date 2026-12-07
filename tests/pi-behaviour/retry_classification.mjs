// Runs Pi's own retry classification over the provider errors we saw this week.
// Usage: node tests/pi-behaviour/retry_classification.mjs <path to pi-coding-agent>/dist/bundle/chunks/<chunk>.js
// (the chunk that defines NON_RETRYABLE_PROVIDER_LIMIT_ERROR_PATTERN; in 1.8.0: chunk-KBNQNV33.js)
import { readFileSync } from "node:fs";
const s = readFileSync(process.argv[2], "utf8");
const grab = (name) => {
	let i = s.indexOf(name);
	if (name.startsWith("RETRY")) while (s.slice(i - 4, i) === "NON_") i = s.indexOf(name, i + 1);
	i += name.length;
	const ends = [s.indexOf('"])', i), s.indexOf("'])", i)].filter((x) => x > 0);
	return (0, eval)(s.slice(i, Math.min(...ends) + 2));
};
const non = new RegExp(grab("NON_RETRYABLE_PROVIDER_LIMIT_ERROR_PATTERN=buildProviderErrorPattern(").join("|"), "i");
const ret = new RegExp(grab("RETRYABLE_PROVIDER_ERROR_PATTERN=buildProviderErrorPattern(").join("|"), "i");
const seen = [
	`402 {"type":"error","error":{"type":"insufficient_balance_error","message":"insufficient balance (1008)"}}`,
	`429: {"message":"Provider returned error","code":429}`,
	`Connection error.: Client network socket disconnected before secure TLS connection was established (ECONNRESET)`,
];
for (const m of seen) console.log(non.test(m) ? "non-retryable limit" : ret.test(m) ? "retryable" : "neither -> not retried, run ends", "|", m);
