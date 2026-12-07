Replay of policy 1.5.0-rc1 (policy/candidates/routing-policy-1.5.0-rc1.yaml) over tuning runs of D, E.

| Config | Task | Trial | Reward | Recorded under | Decisions | Changed | First change (call) | Rule text differs | Switches rec → replay | Refusals rec / avoided | Calls onto / off cheap | Advice missing | Paid | Modelled rec → replay |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D | a2aproject__a2a-python-682_interface | aKXjtUv | 1 | plugin 1.0.0, policy 1.4.0 | 4 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0236 | $0.0235 → $0.0235 |
| D | a2aproject__a2a-python-682_interface | 5ucc8sM | 1 | plugin 1.0.1, policy 1.4.0 | 5 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0177 | $0.0263 → $0.0263 |
| D | a2aproject__a2a-python-682_interface | u8NksRz | 1 | plugin 1.0.1, policy 1.4.0 | 5 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0278 | $0.0278 → $0.0278 |
| D | first-holoviews | zQJGbcY | 1 | plugin 1.0.0, policy 1.4.0 | 7 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0548 | $0.0547 → $0.0547 |
| D | harumiweb__exstruct-113 | ruNJrcU | 0 | plugin 1.0.0, policy 1.4.0 | 11 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0099 | $0.0099 → $0.0099 |
| D | harumiweb__exstruct-113 | TpNMDcj | 0 | plugin 1.0.1, policy 1.4.0 | 12 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0082 | $0.0091 → $0.0091 |
| D | harumiweb__exstruct-113 | swjV6Qr | 0 | plugin 1.0.1, policy 1.4.0 | 34 | 5 | 29 | 1 | 4 → 2 | 2 / 1 | 0 / 5 | 0 | $0.0219 | $0.0219 → $0.0264 |
| D | holoviz__holoviews-6783 | YszqPX4 | 1 | plugin 1.0.0, policy 1.4.0 | 6 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0547 | $0.0547 → $0.0547 |
| E | a2aproject__a2a-python-682_interface | NUSmcNE | 1 | plugin 1.0.0, policy 1.4.0 | 26 | 0 | - | 0 | 1 → 1 | 0 / 0 | 0 / 0 | 0 | $0.0069 | $0.0069 → $0.0069 |
| E | a2aproject__a2a-python-682_interface | 2avDBJM | 1 | plugin 1.0.1, policy 1.4.0 | 9 | 0 | - | 0 | 1 → 1 | 1 / 0 | 0 / 0 | 0 | $0.0023 | $0.0024 → $0.0024 |
| E | a2aproject__a2a-python-682_interface | KTqT8bW | 1 | plugin 1.0.1, policy 1.4.0 | 9 | 0 | - | 0 | 1 → 1 | 1 / 0 | 0 / 0 | 0 | $0.0016 | $0.0019 → $0.0019 |
| E | harumiweb__exstruct-113 | GNK44JN | 0 | plugin 1.0.0, policy 1.4.0 | 4 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0431 | $0.0431 → $0.0431 |
| E | harumiweb__exstruct-113 | EPeu7Hw | 0 | plugin 1.0.1, policy 1.4.0 | 5 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0479 | $0.0517 → $0.0517 |
| E | harumiweb__exstruct-113 | XAptd59 | 0 | plugin 1.0.1, policy 1.4.0 | 15 | 0 | - | 0 | 0 → 0 | 0 / 0 | 0 / 0 | 0 | $0.0121 | $0.0129 → $0.0129 |
| E | holoviz__holoviews-6783 | 7tP8Lfh | 1 | plugin 1.0.0, policy 1.4.0 | 22 | 0 | - | 0 | 2 → 2 | 0 / 0 | 0 / 0 | 0 | $0.0084 | $0.0084 → $0.0084 |

| Config | Trials replayed | Skipped | Decisions | Changed | Trials with a change | Switches rec → replay | Refusals rec / avoided (s saved) | Calls onto / off cheap | Advice missing | Paid | Modelled rec → replay | Feature fields that differ (points checked) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D | 8 | 0 | 84 | 5 | 1 | 4 → 2 | 2 / 1 (2.3) | 0 / 5 | 0 | $0.2185 | $0.2279 → $0.2324 | none (80) |
| E | 7 | 0 | 90 | 0 | 0 | 5 → 5 | 2 / 0 (0.0) | 0 / 0 | 0 | $0.1223 | $0.1275 → $0.1275 | none (90) |

Decisions that differ (tier/effort, or the rule text):

- D harumiweb__exstruct-113 swjV6Qr:
  - call 29 (continuation): recorded cheap/medium [step_down:tests_pass_for_2_calls] → replay mid/medium [step_down:tests_pass_for_2_calls+avoid_unavailable]
  - call 30 (continuation): recorded cheap/medium [stay] → replay mid/medium [stay]
  - call 31 (continuation): recorded cheap/medium [stay] → replay mid/medium [stay]
  - call 32 (continuation): recorded cheap/medium [stay] → replay mid/medium [stay]
  - call 33 (continuation): recorded cheap/medium [stay] → replay mid/medium [stay] — the recorded cheap call was refused (429 {"status":429,"title":"Too Many Requ); the replay sends it to mid and uses the recorded retry's usage
  - call 33 (retry): recorded mid/medium [provider_error:move_up] → replay (no retry) [-] — retry not needed in the replay
