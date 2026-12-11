| Config | Task | Trial | Reward | Paid ($) | Standalone ($, ESTIMATE) | At Sonnet 5.5 ($, ESTIMATE) | Cache read from other trials (tokens) | Calls (failed) | Switches | Model mix | Flags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | copier-org__copier-2646 | g73BnPi | 1.0 | 0.0594 | 0.0594 | 0.0593 | 0 | 10 (0) | 0 | claude-sonnet-5-5 10 |  |
| A | nesquena__hermes-webui-330_interface | CFHJqWa | 0.0 | 0.0775 | 0.0775 | 0.0775 | 0 | 6 (0) | 0 | claude-sonnet-5-5 6 |  |
| A | olofk__fusesoc-776_interface | 6sNX7ce | 1.0 | 0.0345 | 0.0345 | 0.0345 | 0 | 4 (0) | 0 | claude-sonnet-5-5 4 |  |
| A | pyinfra-dev__pyinfra-1679_interface | TAEoHJZ | 0.0 | 0.0392 | 0.0392 | 0.0391 | 0 | 3 (0) | 0 | claude-sonnet-5-5 3 |  |
| A | sigma67__ytmusicapi-909_interface | PJ25biN | 0.0 | 0.0734 | 0.0734 | 0.0734 | 0 | 8 (0) | 0 | claude-sonnet-5-5 8 |  |
| B | copier-org__copier-2646 | 7hoVYKB | 0.0 | 0.0000 | 0.0000 | 0.9931 | 77,290 | 63 (0) | 0 | nemotron-3-ultra-550b-a55b 63 | exception AgentTimeoutError |
| B | nesquena__hermes-webui-330_interface | dmLwLeo | 0.0 | 0.0000 | 0.0000 | 0.5813 | 1,089 | 44 (0) | 0 | nemotron-3-ultra-550b-a55b 44 |  |
| B | olofk__fusesoc-776_interface | HL7DZrE | 1.0 | 0.0000 | 0.0000 | 0.6281 | 1,057 | 52 (6) | 0 | nemotron-3-ultra-550b-a55b 52 | exception AgentTimeoutError |
| B | pyinfra-dev__pyinfra-1679_interface | ckapvSo | 0.0 | 0.0000 | 0.0000 | 1.0614 | 4,531 | 87 (0) | 0 | nemotron-3-ultra-550b-a55b 87 |  |
| B | sigma67__ytmusicapi-909_interface | Qv26mRa | 0.0 | 0.0000 | 0.0000 | 1.2113 | 2,470 | 146 (59) | 0 | nemotron-3-ultra-550b-a55b 146 |  |
| D | copier-org__copier-2646 | xVPbVEL | 1.0 | 0.0215 | 0.0215 | 0.4682 | 36 | 29 (0) | 1 | nemotron-3-ultra-550b-a55b 20, claude-haiku-5-5 9 |  |
| D | nesquena__hermes-webui-330_interface | ShUxjjw | 0.0 | 0.0000 | 0.0000 | 0.5543 | 2,030 | 34 (0) | 0 | nemotron-3-ultra-550b-a55b 34 |  |
| D | olofk__fusesoc-776_interface | WuczEfq | 1.0 | 0.0052 | 0.0052 | 0.0933 | 0 | 13 (0) | 0 | claude-haiku-5-5 13 |  |
| D | pyinfra-dev__pyinfra-1679_interface | BPBckPt | 0.0 | 0.0117 | 0.0117 | 0.2113 | 0 | 14 (0) | 0 | claude-haiku-5-5 14 |  |
| D | sigma67__ytmusicapi-909_interface | 5TGyoxF | 0.0 | 0.0149 | 0.0149 | 0.3076 | 0 | 16 (1) | 2 | claude-haiku-5-5 14, nemotron-3-ultra-550b-a55b 2 |  |

| Config | Trials | Scored | Passed | Pass rate | Paid, total ($) | Paid per scored trial ($) | Paid per pass ($) | Standalone, total ($, ESTIMATE) | At Sonnet 5.5, total ($, ESTIMATE) | Not counted (ended on error, or agent never ran) | Model switches |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5 | 5 | 2 | 40% | 0.2840 | 0.0568 | 0.1420 | 0.2840 | 0.2839 | 0 | 0 |
| B | 5 | 5 | 1 | 20% | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 4.4751 | 0 | 0 |
| D | 5 | 5 | 2 | 40% | 0.0534 | 0.0107 | 0.0267 | 0.0534 | 1.6347 | 0 | 3 |

| Config | Per pass: cached input ($) | Per pass: uncached input ($) | Per pass: output ($) | Per pass: llm-judge ($) | Cache hit rate | LLM call latency median / p90 (s) | Agent wall-clock per task median / p90 (s) | Plugin decision time per task, mean (ms) | Switches per trial |
|---|---|---|---|---|---|---|---|---|---|
| A | 0.0111 | 0.0784 | 0.0525 | 0.0000 | 78.0% | 2.5 / 5.9 | 27 / 36 | 15 | 0.00 |
| B | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 93.7% | 5.8 / 26.1 | 1608 / 3000 | 245 | 0.00 |
| D | 0.0057 | 0.0130 | 0.0080 | 0.0000 | 86.1% | 3.4 / 13.3 | 151 / 845 | 49 | 0.60 |
