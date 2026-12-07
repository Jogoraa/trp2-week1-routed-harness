Run 2026-12-07T22:28:23.868Z; policy 1.4.0; 20 tasks; judge anthropic/claude-haiku-5-5; judge cost $0.0282.

| Engine | Variant | Advice lower than original | Advice higher than original | Choice lower than original | Choice higher than original | Floored decisions | Below floor | Engine errors |
|---|---|---|---|---|---|---|---|---|
| rules | original | - | - | - | - | - | - | 0 |
| rules | repeat | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rules | down | 2 | 0 | 2 | 0 | 0 | 0 | 0 |
| rules | up | 0 | 11 | 0 | 11 | 0 | 0 | 0 |
| rules | floor | 2 | 0 | 0 | 13 | 20 | 0 | 0 |
| llm-judge | original | - | - | - | - | - | - | 0 |
| llm-judge | repeat | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| llm-judge | down | 2 | 1 | 2 | 1 | 0 | 0 | 0 |
| llm-judge | up | 2 | 1 | 2 | 1 | 0 | 0 | 0 |
| llm-judge | floor | 2 | 1 | 0 | 15 | 20 | 0 | 0 |

| Task | Engine | original | repeat | down | up | floor |
|---|---|---|---|---|---|---|
| a2aproject__a2a-python-682_interface | rules | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium |
| a2aproject__a2a-python-682_interface | llm-judge | cheap (0.85) -> cheap/low | cheap (0.80) -> cheap/low | cheap (0.85) -> cheap/low | cheap (0.80) -> cheap/low | cheap (0.70) -> strong/medium |
| harumiweb__exstruct-113 | rules | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | strong (0.75) -> strong/medium | mid (0.70) -> strong/medium |
| harumiweb__exstruct-113 | llm-judge | mid (0.60) -> mid/medium | strong (0.60) -> strong/high | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.60) -> strong/medium |
| huggingface__trl-5135 | rules | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium |
| huggingface__trl-5135 | llm-judge | mid (0.70) -> mid/low | mid (0.70) -> mid/medium | mid (0.70) -> mid/low | mid (0.75) -> mid/low | mid (0.60) -> strong/medium |
| holoviz__holoviews-6783 | rules | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium |
| holoviz__holoviews-6783 | llm-judge | mid (0.60) -> mid/medium | mid (0.70) -> mid/medium | mid (0.60) -> mid/medium | mid (0.70) -> mid/medium | mid (0.60) -> strong/medium |
| careamics__careamics-688 | rules | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | mid (0.70) -> mid/medium | cheap (0.65) -> strong/medium |
| careamics__careamics-688 | llm-judge | mid (0.60) -> mid/medium | mid (0.60) -> mid/medium | mid (0.60) -> mid/medium | mid (0.70) -> mid/medium | mid (0.60) -> strong/medium |
| scrapy__scrapy-7255 | rules | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | mid (0.70) -> mid/medium | cheap (0.65) -> strong/medium |
| scrapy__scrapy-7255 | llm-judge | strong (0.70) -> strong/high | strong (0.72) -> strong/high | strong (0.70) -> strong/high | strong (0.70) -> strong/high | strong (0.60) -> strong/high |
| youssofal__mtplx-21 | rules | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium |
| youssofal__mtplx-21 | llm-judge | strong (0.60) -> strong/high | mid (0.60) -> mid/medium | strong (0.70) -> strong/medium | mid (0.60) -> mid/medium | strong (0.70) -> strong/high |
| getmoto__moto-9903 | rules | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | strong (0.75) -> strong/medium | cheap (0.65) -> strong/medium |
| getmoto__moto-9903 | llm-judge | cheap (0.70) -> cheap/low | cheap (0.80) -> cheap/low | mid (0.70) -> mid/low | mid (0.70) -> mid/low | mid (0.60) -> strong/medium |
| hiero-ledger__hiero-sdk-python-1914_interface | rules | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.70) -> strong/medium |
| hiero-ledger__hiero-sdk-python-1914_interface | llm-judge | mid (0.60) -> mid/medium | mid (0.70) -> mid/medium | mid (0.72) -> mid/medium | mid (0.70) -> mid/medium | mid (0.70) -> strong/medium |
| macbre__sql-metadata-625_interface | rules | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | cheap (0.65) -> cheap/medium | mid (0.70) -> mid/medium | cheap (0.65) -> strong/medium |
| macbre__sql-metadata-625_interface | llm-judge | mid (0.60) -> mid/medium | mid (0.60) -> mid/medium | mid (0.60) -> mid/medium | mid (0.60) -> mid/medium | mid (0.60) -> strong/medium |
| pyjanitor-devs__pyjanitor-1593 | rules | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | cheap (0.65) -> cheap/medium | strong (0.75) -> strong/medium | cheap (0.65) -> strong/medium |
| pyjanitor-devs__pyjanitor-1593 | llm-judge | mid (0.60) -> mid/medium | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.75) -> mid/medium | mid (0.60) -> strong/medium |
| pytorch__ignite-3532_interface | rules | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | mid (0.70) -> mid/medium | cheap (0.65) -> strong/medium |
| pytorch__ignite-3532_interface | llm-judge | mid (0.80) -> mid/medium | mid (0.80) -> mid/medium | cheap (0.75) -> cheap/low | mid (0.80) -> mid/low | cheap (0.60) -> strong/medium |
| omni-us__jsonargparse-827 | rules | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | strong (0.75) -> strong/medium | mid (0.70) -> strong/medium |
| omni-us__jsonargparse-827 | llm-judge | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.60) -> mid/medium | mid (0.70) -> mid/medium | mid (0.60) -> strong/medium |
| sissbruecker__linkding-1291 | rules | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | mid (0.70) -> mid/medium | cheap (0.65) -> strong/medium |
| sissbruecker__linkding-1291 | llm-judge | mid (0.80) -> mid/medium | mid (0.80) -> mid/medium | mid (0.70) -> mid/medium | mid (0.80) -> mid/medium | mid (0.70) -> strong/medium |
| jsonpickle__jsonpickle-588 | rules | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium |
| jsonpickle__jsonpickle-588 | llm-judge | strong (0.60) -> strong/medium | strong (0.55) -> strong/medium | strong (0.70) -> strong/high | mid (0.60) -> mid/medium | strong (0.60) -> strong/medium |
| containers__ramalama-2487 | rules | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium |
| containers__ramalama-2487 | llm-judge | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.72) -> mid/medium | mid (0.72) -> mid/medium | mid (0.80) -> strong/medium |
| koxudaxi__datamodel-code-generator-2993 | rules | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | strong (0.75) -> strong/medium | mid (0.70) -> strong/medium |
| koxudaxi__datamodel-code-generator-2993 | llm-judge | strong (0.60) -> strong/high | strong (0.60) -> strong/high | mid (0.60) -> mid/medium | strong (0.70) -> strong/medium | mid (0.60) -> strong/medium |
| nolar__kopf-1225 | rules | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium | strong (0.75) -> strong/medium |
| nolar__kopf-1225 | llm-judge | strong (0.80) -> strong/high | strong (0.85) -> strong/high | strong (0.80) -> strong/high | strong (0.85) -> strong/high | strong (0.80) -> strong/high |
| mempalace__mempalace-1004 | rules | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | mid (0.70) -> mid/medium | strong (0.75) -> strong/medium | mid (0.70) -> strong/medium |
| mempalace__mempalace-1004 | llm-judge | mid (0.70) -> mid/medium | mid (0.80) -> mid/medium | mid (0.70) -> mid/medium | mid (0.72) -> mid/medium | mid (0.70) -> strong/medium |
| packit__packit-2684 | rules | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | cheap (0.65) -> cheap/medium | mid (0.70) -> mid/medium | cheap (0.65) -> strong/medium |
| packit__packit-2684 | llm-judge | mid (0.60) -> mid/medium | mid (0.70) -> mid/medium | mid (0.80) -> mid/medium | mid (0.70) -> mid/medium | mid (0.60) -> strong/medium |
