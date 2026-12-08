# Decision records

Written by `eval/assemble_traces.py` from `runs/`. One file per trial, one record per routing decision (schema `copperline-router/decision/v1`, `plugin/src/trace.ts`), with `outcome` filled in from Harbor's verifier. Trials marked not counted are left out of pass rates (agent never ran, or Pi's session ended on a provider or network error).

| Split | Config | Task | Trial | Records | Plugin | Policy | Reward | Counted | File |
|---|---|---|---|---|---|---|---|---|---|
| tuning | A | a2aproject__a2a-python-682_interface | M4V2CE6 | 5 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__M4V2CE6.jsonl |
| tuning | A | a2aproject__a2a-python-682_interface | m9Nix8B | 3 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__m9Nix8B.jsonl |
| tuning | A | a2aproject__a2a-python-682_interface | XyoVDZq | 3 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__XyoVDZq.jsonl |
| tuning | A | first-holoviews | 8qhr2QT | 6 | 1.0.0 | 1.3.0 | 1.0 | yes | traces/tuning/A/first-holoviews/holoviz__holoviews-6783__8qhr2QT.jsonl |
| tuning | A | harumiweb__exstruct-113 | rofQtKV | 5 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/A/harumiweb__exstruct-113/harumiweb__exstruct-113__rofQtKV.jsonl |
| tuning | A | harumiweb__exstruct-113 | Ui3sAf6 | 10 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/A/harumiweb__exstruct-113/harumiweb__exstruct-113__Ui3sAf6.jsonl |
| tuning | A | harumiweb__exstruct-113 | zidzyzw | 11 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/A/harumiweb__exstruct-113/harumiweb__exstruct-113__zidzyzw.jsonl |
| tuning | A | holoviz__holoviews-6783 | 93A3hVo | 5 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/holoviz__holoviews-6783/holoviz__holoviews-6783__93A3hVo.jsonl |
| tuning | A | holoviz__holoviews-6783 | UGaq4wS | 7 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/holoviz__holoviews-6783/holoviz__holoviews-6783__UGaq4wS.jsonl |
| tuning | A | holoviz__holoviews-6783 | XJowWe5 | 5 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/holoviz__holoviews-6783/holoviz__holoviews-6783__XJowWe5.jsonl |
| tuning | B | a2aproject__a2a-python-682_interface | c9uEL96 | 31 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/B/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__c9uEL96.jsonl |
| tuning | B | first-holoviews | MyPjfip | 58 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/B/first-holoviews/holoviz__holoviews-6783__MyPjfip.jsonl |
| tuning | B | harumiweb__exstruct-113 | XWMh39L | 130 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/B/harumiweb__exstruct-113/harumiweb__exstruct-113__XWMh39L.jsonl |
| tuning | B | holoviz__holoviews-6783 | Zypjicr | 55 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/B/holoviz__holoviews-6783/holoviz__holoviews-6783__Zypjicr.jsonl |
| tuning | B | huggingface__trl-5135 | MdvuBc9 | 19 | 1.0.3 | 1.4.1 | 1.0 | no: ended on error: 429 {"status":429,"title":"Too Many Requests | traces/tuning/B/huggingface__trl-5135/huggingface__trl-5135__MdvuBc9.jsonl |
| tuning | D | a2aproject__a2a-python-682_interface | aKXjtUv | 4 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/D/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__aKXjtUv.jsonl |
| tuning | D | a2aproject__a2a-python-682_interface | nZENzxZ | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | a2aproject__a2a-python-682_interface | UBamntd | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | a2aproject__a2a-python-682_interface | izBxnru | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | a2aproject__a2a-python-682_interface | Y4E8gHc | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | a2aproject__a2a-python-682_interface | 5ucc8sM | 5 | 1.0.1 | 1.4.0 | 1.0 | yes | traces/tuning/D/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__5ucc8sM.jsonl |
| tuning | D | a2aproject__a2a-python-682_interface | u8NksRz | 5 | 1.0.1 | 1.4.0 | 1.0 | yes | traces/tuning/D/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__u8NksRz.jsonl |
| tuning | D | first-holoviews | zQJGbcY | 7 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/D/first-holoviews/holoviz__holoviews-6783__zQJGbcY.jsonl |
| tuning | D | harumiweb__exstruct-113 | ruNJrcU | 11 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/D/harumiweb__exstruct-113/harumiweb__exstruct-113__ruNJrcU.jsonl |
| tuning | D | harumiweb__exstruct-113 | ndUnM6a | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | harumiweb__exstruct-113 | ZPSHsfr | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | harumiweb__exstruct-113 | EiShCpW | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | harumiweb__exstruct-113 | hUBZox3 | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | harumiweb__exstruct-113 | swjV6Qr | 35 | 1.0.1 | 1.4.0 | 0.0 | yes | traces/tuning/D/harumiweb__exstruct-113/harumiweb__exstruct-113__swjV6Qr.jsonl |
| tuning | D | harumiweb__exstruct-113 | TpNMDcj | 12 | 1.0.1 | 1.4.0 | 0.0 | yes | traces/tuning/D/harumiweb__exstruct-113/harumiweb__exstruct-113__TpNMDcj.jsonl |
| tuning | D | holoviz__holoviews-6783 | YszqPX4 | 6 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/D/holoviz__holoviews-6783/holoviz__holoviews-6783__YszqPX4.jsonl |
| tuning | D | holoviz__holoviews-6783 | bRmEHaC | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/holoviz__holoviews-6783/holoviz__holoviews-6783__bRmEHaC.jsonl |
| tuning | D | holoviz__holoviews-6783 | SNiyYVU | 4 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/holoviz__holoviews-6783/holoviz__holoviews-6783__SNiyYVU.jsonl |
| tuning | E | a2aproject__a2a-python-682_interface | NUSmcNE | 26 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/E/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__NUSmcNE.jsonl |
| tuning | E | a2aproject__a2a-python-682_interface | 9VUhxvV | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | a2aproject__a2a-python-682_interface | JBegp4c | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | a2aproject__a2a-python-682_interface | J7eX7aW | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | a2aproject__a2a-python-682_interface | XSqsHYh | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | a2aproject__a2a-python-682_interface | 2avDBJM | 9 | 1.0.1 | 1.4.0 | 1.0 | yes | traces/tuning/E/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__2avDBJM.jsonl |
| tuning | E | a2aproject__a2a-python-682_interface | KTqT8bW | 9 | 1.0.1 | 1.4.0 | 1.0 | yes | traces/tuning/E/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__KTqT8bW.jsonl |
| tuning | E | harumiweb__exstruct-113 | GNK44JN | 4 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/E/harumiweb__exstruct-113/harumiweb__exstruct-113__GNK44JN.jsonl |
| tuning | E | harumiweb__exstruct-113 | fV3tvQa | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | harumiweb__exstruct-113 | vidkJ8z | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | harumiweb__exstruct-113 | 9fjDRmF | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | harumiweb__exstruct-113 | Yedhat9 | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | harumiweb__exstruct-113 | EPeu7Hw | 5 | 1.0.1 | 1.4.0 | 0.0 | yes | traces/tuning/E/harumiweb__exstruct-113/harumiweb__exstruct-113__EPeu7Hw.jsonl |
| tuning | E | harumiweb__exstruct-113 | XAptd59 | 15 | 1.0.1 | 1.4.0 | 0.0 | yes | traces/tuning/E/harumiweb__exstruct-113/harumiweb__exstruct-113__XAptd59.jsonl |
| tuning | E | holoviz__holoviews-6783 | 7tP8Lfh | 22 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/E/holoviz__holoviews-6783/holoviz__holoviews-6783__7tP8Lfh.jsonl |
| tuning | E | holoviz__holoviews-6783 | qs7epiy | 11 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/holoviz__holoviews-6783/holoviz__holoviews-6783__qs7epiy.jsonl |
| tuning | E | holoviz__holoviews-6783 | zh5gSS3 | 8 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/holoviz__holoviews-6783/holoviz__holoviews-6783__zh5gSS3.jsonl |
| tuning | F | a2aproject__a2a-python-682_interface | KtdGQrL | 0 | - | - | 1.0 | yes | - |
| tuning | F | harumiweb__exstruct-113 | fqHnC9P | 0 | - | - | 0.0 | yes | - |
| tuning | F | holoviz__holoviews-6783 | fhTwHb2 | 0 | - | - | 1.0 | yes | - |
