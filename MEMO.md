# Memo: should Copperline route its coding agent's model calls?

**To:** VP of Engineering, Copperline · **From:** Dawit Jogora · **Date:** 2026-12-11

## Recommendation

**Turn the router on for unattended coding work, such as batch fixes and CI jobs, where a task
may take minutes longer. Keep interactive sessions pinned to Claude Sonnet 5.5 for now.** On the
tasks we measured, routing cut model spend to between a fifth and a half of the pinned cost, and
we saw no task lost to it. It made tasks several times slower. And our sample is too small to rule
out a loss in quality. Before making it the default, measure it again on 50 or more of your own
tasks.

## What routing saves

- **On five held-out tasks it had never seen,** the router passed the same two tasks as Sonnet
  pinned. It spent **$0.053 against $0.284, 19% of the cost**. Per task it saved $0.046 on
  average (95% interval $0.020 to $0.073), and it was cheaper on all five (RESULTS.md).
- **On the 11 tuning tasks it was chosen on,** it cost **46%** of Sonnet pinned per run
  (interval of the saving: $0.006 to $0.047 per run), with the same pass rate as Sonnet
  pinned on every task.
- **The saving is large in proportion but small in dollars at these task sizes.** Sonnet pinned
  cost about $0.06 a task. The router saved 2.6 cents a run in tuning and 4.6 cents a task on the
  held-out list.

## What it costs

- **Failed tasks: none seen, but we cannot rule a loss out.** On all 16 tasks the router's pass
  rate matched Sonnet pinned's. But five held-out tasks cannot show a drop in pass rate of any
  size: even a loss on every task Sonnet passed would not be statistically significant. One of
  the five could not be passed at all that day, because its tests call a live YouTube service.
- **Time.** The median task took **151 s with the router against 27 s pinned** (90th percentile:
  845 s against 36 s). The cheapest tier is NVIDIA's free API. It is slow, it rate-limits without
  warning, and we found no documented limits or service guarantee for it. A paid cheap tier would change this, but we
  have not measured one.
- **Sensitive code stays on the strong model.** Paths like `payments/`, `auth/` and `secrets/`
  are floored to Sonnet, and no task text moved a call below its floor in our injection test (40
  of 40). The floor list matches path names, so it can miss: in one tuning task a token module of
  a ledger library ran on the mid tier (KNOWN_GAPS.md).

## What an engineer will see

At the end of every run, a short receipt shows:

- which models answered and how many calls each;
- the cost, split into cached input, uncached input and output;
- the cache hit rate and the time taken;
- the line `turn routing off: /route off`.

`/route` shows, call by call, which model ran and the rule that chose it, in plain words, for
example "trouble signal: calls_without_progress=10". Every decision is also written to a log file,
with the cost estimate made before the call and the provider's actual bill.

## How to turn it off

- **In a session:** type `/route off`. Pi switches to Sonnet 5.5 at medium effort for the rest of
  the session and keeps recording. `/route on` switches routing back.
- **For a whole run or a team:** set `COPPERLINE_ROUTER=off` in the environment. This is how our
  pinned baseline ran.
