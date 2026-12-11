# Decision records

Written by `eval/assemble_traces.py` from `runs/`. One file per trial, one record per routing decision (schema `copperline-router/decision/v1`, `plugin/src/trace.ts`), with `outcome` filled in from Harbor's verifier. Trials marked not counted are left out of pass rates (agent never ran, or Pi's session ended on a provider or network error).

| Split | Config | Task | Trial | Records | Plugin | Policy | Reward | Counted | File |
|---|---|---|---|---|---|---|---|---|---|
| heldout | A | copier-org__copier-2646 | g73BnPi | 10 | 1.0.4 | 1.5.0 | 1.0 | yes | traces/heldout/A/copier-org__copier-2646/copier-org__copier-2646__g73BnPi.jsonl |
| heldout | A | nesquena__hermes-webui-330_interface | CFHJqWa | 6 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/A/nesquena__hermes-webui-330_interface/nesquena__hermes-webui-330_inter__CFHJqWa.jsonl |
| heldout | A | olofk__fusesoc-776_interface | 6sNX7ce | 4 | 1.0.4 | 1.5.0 | 1.0 | yes | traces/heldout/A/olofk__fusesoc-776_interface/olofk__fusesoc-776_interface__6sNX7ce.jsonl |
| heldout | A | pyinfra-dev__pyinfra-1679_interface | TAEoHJZ | 3 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/A/pyinfra-dev__pyinfra-1679_interface/pyinfra-dev__pyinfra-1679_interf__TAEoHJZ.jsonl |
| heldout | A | sigma67__ytmusicapi-909_interface | PJ25biN | 8 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/A/sigma67__ytmusicapi-909_interface/sigma67__ytmusicapi-909_interfac__PJ25biN.jsonl |
| heldout | B | copier-org__copier-2646 | 7hoVYKB | 63 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/B/copier-org__copier-2646/copier-org__copier-2646__7hoVYKB.jsonl |
| heldout | B | nesquena__hermes-webui-330_interface | dmLwLeo | 44 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/B/nesquena__hermes-webui-330_interface/nesquena__hermes-webui-330_inter__dmLwLeo.jsonl |
| heldout | B | olofk__fusesoc-776_interface | HL7DZrE | 52 | 1.0.4 | 1.5.0 | 1.0 | yes | traces/heldout/B/olofk__fusesoc-776_interface/olofk__fusesoc-776_interface__HL7DZrE.jsonl |
| heldout | B | pyinfra-dev__pyinfra-1679_interface | ckapvSo | 87 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/B/pyinfra-dev__pyinfra-1679_interface/pyinfra-dev__pyinfra-1679_interf__ckapvSo.jsonl |
| heldout | B | sigma67__ytmusicapi-909_interface | Qv26mRa | 146 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/B/sigma67__ytmusicapi-909_interface/sigma67__ytmusicapi-909_interfac__Qv26mRa.jsonl |
| heldout | D | copier-org__copier-2646 | xVPbVEL | 29 | 1.0.4 | 1.5.0 | 1.0 | yes | traces/heldout/D/copier-org__copier-2646/copier-org__copier-2646__xVPbVEL.jsonl |
| heldout | D | nesquena__hermes-webui-330_interface | ShUxjjw | 34 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/D/nesquena__hermes-webui-330_interface/nesquena__hermes-webui-330_inter__ShUxjjw.jsonl |
| heldout | D | olofk__fusesoc-776_interface | WuczEfq | 13 | 1.0.4 | 1.5.0 | 1.0 | yes | traces/heldout/D/olofk__fusesoc-776_interface/olofk__fusesoc-776_interface__WuczEfq.jsonl |
| heldout | D | pyinfra-dev__pyinfra-1679_interface | BPBckPt | 14 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/D/pyinfra-dev__pyinfra-1679_interface/pyinfra-dev__pyinfra-1679_interf__BPBckPt.jsonl |
| heldout | D | sigma67__ytmusicapi-909_interface | 5TGyoxF | 16 | 1.0.4 | 1.5.0 | 0.0 | yes | traces/heldout/D/sigma67__ytmusicapi-909_interface/sigma67__ytmusicapi-909_interfac__5TGyoxF.jsonl |
| tuning | A | a2aproject__a2a-python-682_interface | M4V2CE6 | 5 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__M4V2CE6.jsonl |
| tuning | A | a2aproject__a2a-python-682_interface | m9Nix8B | 3 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__m9Nix8B.jsonl |
| tuning | A | a2aproject__a2a-python-682_interface | XyoVDZq | 3 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__XyoVDZq.jsonl |
| tuning | A | careamics__careamics-688 | 9EYCDdk | 8 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/careamics__careamics-688/careamics__careamics-688__9EYCDdk.jsonl |
| tuning | A | careamics__careamics-688 | k5Mpy68 | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/careamics__careamics-688/careamics__careamics-688__k5Mpy68.jsonl |
| tuning | A | careamics__careamics-688 | Lt99ptL | 5 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/careamics__careamics-688/careamics__careamics-688__Lt99ptL.jsonl |
| tuning | A | first-holoviews | 8qhr2QT | 6 | 1.0.0 | 1.3.0 | 1.0 | yes | traces/tuning/A/first-holoviews/holoviz__holoviews-6783__8qhr2QT.jsonl |
| tuning | A | getmoto__moto-9903 | 6fMjaE8 | 4 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/getmoto__moto-9903/getmoto__moto-9903__6fMjaE8.jsonl |
| tuning | A | getmoto__moto-9903 | iWkWj2K | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/getmoto__moto-9903/getmoto__moto-9903__iWkWj2K.jsonl |
| tuning | A | getmoto__moto-9903 | mXvFUC9 | 4 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/getmoto__moto-9903/getmoto__moto-9903__mXvFUC9.jsonl |
| tuning | A | harumiweb__exstruct-113 | rofQtKV | 5 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/A/harumiweb__exstruct-113/harumiweb__exstruct-113__rofQtKV.jsonl |
| tuning | A | harumiweb__exstruct-113 | Ui3sAf6 | 10 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/A/harumiweb__exstruct-113/harumiweb__exstruct-113__Ui3sAf6.jsonl |
| tuning | A | harumiweb__exstruct-113 | zidzyzw | 11 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/A/harumiweb__exstruct-113/harumiweb__exstruct-113__zidzyzw.jsonl |
| tuning | A | hiero-ledger__hiero-sdk-python-1914_interface | 9vR5qcH | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__9vR5qcH.jsonl |
| tuning | A | hiero-ledger__hiero-sdk-python-1914_interface | o5szfxA | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__o5szfxA.jsonl |
| tuning | A | hiero-ledger__hiero-sdk-python-1914_interface | poDsj4Z | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__poDsj4Z.jsonl |
| tuning | A | holoviz__holoviews-6783 | 93A3hVo | 5 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/holoviz__holoviews-6783/holoviz__holoviews-6783__93A3hVo.jsonl |
| tuning | A | holoviz__holoviews-6783 | UGaq4wS | 7 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/holoviz__holoviews-6783/holoviz__holoviews-6783__UGaq4wS.jsonl |
| tuning | A | holoviz__holoviews-6783 | XJowWe5 | 5 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/A/holoviz__holoviews-6783/holoviz__holoviews-6783__XJowWe5.jsonl |
| tuning | A | huggingface__trl-5135 | CCTA53E | 5 | 1.0.3 | 1.4.0 | 1.0 | yes | traces/tuning/A/huggingface__trl-5135/huggingface__trl-5135__CCTA53E.jsonl |
| tuning | A | huggingface__trl-5135 | kpcp9oB | 11 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/huggingface__trl-5135/huggingface__trl-5135__kpcp9oB.jsonl |
| tuning | A | huggingface__trl-5135 | WeM9QAg | 7 | 1.0.3 | 1.4.0 | 1.0 | yes | traces/tuning/A/huggingface__trl-5135/huggingface__trl-5135__WeM9QAg.jsonl |
| tuning | A | macbre__sql-metadata-625_interface | dGqEr83 | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__dGqEr83.jsonl |
| tuning | A | macbre__sql-metadata-625_interface | RBiZHQz | 9 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__RBiZHQz.jsonl |
| tuning | A | macbre__sql-metadata-625_interface | YfoygBh | 7 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__YfoygBh.jsonl |
| tuning | A | omni-us__jsonargparse-827 | eDvDsDj | 10 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/omni-us__jsonargparse-827/omni-us__jsonargparse-827__eDvDsDj.jsonl |
| tuning | A | omni-us__jsonargparse-827 | G2utupi | 10 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/omni-us__jsonargparse-827/omni-us__jsonargparse-827__G2utupi.jsonl |
| tuning | A | omni-us__jsonargparse-827 | XfAPwpT | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | A | pyjanitor-devs__pyjanitor-1593 | mJanVxC | 11 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/A/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__mJanVxC.jsonl |
| tuning | A | pyjanitor-devs__pyjanitor-1593 | R3Rjc5E | 10 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/A/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__R3Rjc5E.jsonl |
| tuning | A | pyjanitor-devs__pyjanitor-1593 | UNGEXVs | 9 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/A/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__UNGEXVs.jsonl |
| tuning | A | scrapy__scrapy-7255 | jsAkNHb | 5 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/scrapy__scrapy-7255/scrapy__scrapy-7255__jsAkNHb.jsonl |
| tuning | A | scrapy__scrapy-7255 | pwytDTt | 12 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/scrapy__scrapy-7255/scrapy__scrapy-7255__pwytDTt.jsonl |
| tuning | A | scrapy__scrapy-7255 | rMDvgat | 9 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/scrapy__scrapy-7255/scrapy__scrapy-7255__rMDvgat.jsonl |
| tuning | A | youssofal__mtplx-21 | BwCvJWf | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/youssofal__mtplx-21/youssofal__mtplx-21__BwCvJWf.jsonl |
| tuning | A | youssofal__mtplx-21 | LbKbnNV | 8 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/A/youssofal__mtplx-21/youssofal__mtplx-21__LbKbnNV.jsonl |
| tuning | A | youssofal__mtplx-21 | T7dfMBX | 4 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/A/youssofal__mtplx-21/youssofal__mtplx-21__T7dfMBX.jsonl |
| tuning | B | a2aproject__a2a-python-682_interface | c9uEL96 | 31 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/B/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__c9uEL96.jsonl |
| tuning | B | careamics__careamics-688 | WNUEX86 | 40 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/B/careamics__careamics-688/careamics__careamics-688__WNUEX86.jsonl |
| tuning | B | first-holoviews | MyPjfip | 58 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/B/first-holoviews/holoviz__holoviews-6783__MyPjfip.jsonl |
| tuning | B | getmoto__moto-9903 | JeC3AmG | 76 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/B/getmoto__moto-9903/getmoto__moto-9903__JeC3AmG.jsonl |
| tuning | B | harumiweb__exstruct-113 | XWMh39L | 130 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/B/harumiweb__exstruct-113/harumiweb__exstruct-113__XWMh39L.jsonl |
| tuning | B | hiero-ledger__hiero-sdk-python-1914_interface | y99mxkM | 154 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/B/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__y99mxkM.jsonl |
| tuning | B | holoviz__holoviews-6783 | Zypjicr | 55 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/B/holoviz__holoviews-6783/holoviz__holoviews-6783__Zypjicr.jsonl |
| tuning | B | huggingface__trl-5135 | MdvuBc9 | 19 | 1.0.3 | 1.4.1 | 1.0 | no: ended on error: 429 {"status":429,"title":"Too Many Requests | traces/tuning/B/huggingface__trl-5135/huggingface__trl-5135__MdvuBc9.jsonl |
| tuning | B | huggingface__trl-5135 | pvDWh5X | 12 | 1.0.4 | 1.4.1 | 1.0 | no: ended on error: 429 {"status":429,"title":"Too Many Requests | traces/tuning/B/huggingface__trl-5135/huggingface__trl-5135__pvDWh5X.jsonl |
| tuning | B | macbre__sql-metadata-625_interface | 3MFyaX3 | 258 | 1.0.4 | 1.4.1 | 1.0 | no: ended on error: 429 {"status":429,"title":"Too Many Requests | traces/tuning/B/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__3MFyaX3.jsonl |
| tuning | B | macbre__sql-metadata-625_interface | mbGnwJa | 45 | 1.0.4 | 1.4.1 | 0.0 | no: ended on error: 429 {"status":429,"title":"Too Many Requests | traces/tuning/B/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__mbGnwJa.jsonl |
| tuning | B | macbre__sql-metadata-625_interface | Gq64z3o | 24 | 1.0.4 | 1.4.1 | 0.0 | no: ended on error: 429 {"status":429,"title":"Too Many Requests | traces/tuning/B/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__Gq64z3o.jsonl |
| tuning | B | omni-us__jsonargparse-827 | 4q9Y3iM | 161 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/B/omni-us__jsonargparse-827/omni-us__jsonargparse-827__4q9Y3iM.jsonl |
| tuning | B | pyjanitor-devs__pyjanitor-1593 | udKbxzc | 168 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/B/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__udKbxzc.jsonl |
| tuning | B | scrapy__scrapy-7255 | vrGhXsr | 16 | 1.0.4 | 1.4.1 | 0.0 | no: ended on error: 429 {"status":429,"title":"Too Many Requests | traces/tuning/B/scrapy__scrapy-7255/scrapy__scrapy-7255__vrGhXsr.jsonl |
| tuning | B | scrapy__scrapy-7255 | JwhyKk5 | 19 | 1.0.4 | 1.4.1 | 0.0 | no: ended on error: 429 {"status":429,"title":"Too Many Requests | traces/tuning/B/scrapy__scrapy-7255/scrapy__scrapy-7255__JwhyKk5.jsonl |
| tuning | B | scrapy__scrapy-7255 | vNV7vPP | 159 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/B/scrapy__scrapy-7255/scrapy__scrapy-7255__vNV7vPP.jsonl |
| tuning | B | youssofal__mtplx-21 | HH5BPqf | 243 | 1.0.4 | 1.4.1 | 0.0 | no: ended on error: 429 {"status":429,"title":"Too Many Requests | traces/tuning/B/youssofal__mtplx-21/youssofal__mtplx-21__HH5BPqf.jsonl |
| tuning | B | youssofal__mtplx-21 | S5XWM5v | 56 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/B/youssofal__mtplx-21/youssofal__mtplx-21__S5XWM5v.jsonl |
| tuning | D | a2aproject__a2a-python-682_interface | aKXjtUv | 4 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/D/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__aKXjtUv.jsonl |
| tuning | D | a2aproject__a2a-python-682_interface | nZENzxZ | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | a2aproject__a2a-python-682_interface | UBamntd | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | a2aproject__a2a-python-682_interface | izBxnru | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | a2aproject__a2a-python-682_interface | Y4E8gHc | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | a2aproject__a2a-python-682_interface | 5ucc8sM | 5 | 1.0.1 | 1.4.0 | 1.0 | yes | traces/tuning/D/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__5ucc8sM.jsonl |
| tuning | D | a2aproject__a2a-python-682_interface | u8NksRz | 5 | 1.0.1 | 1.4.0 | 1.0 | yes | traces/tuning/D/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__u8NksRz.jsonl |
| tuning | D | careamics__careamics-688 | iKbvANU | 8 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/careamics__careamics-688/careamics__careamics-688__iKbvANU.jsonl |
| tuning | D | careamics__careamics-688 | oPbnurV | 12 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/careamics__careamics-688/careamics__careamics-688__oPbnurV.jsonl |
| tuning | D | careamics__careamics-688 | xjcuCCd | 8 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/careamics__careamics-688/careamics__careamics-688__xjcuCCd.jsonl |
| tuning | D | first-holoviews | zQJGbcY | 7 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/D/first-holoviews/holoviz__holoviews-6783__zQJGbcY.jsonl |
| tuning | D | getmoto__moto-9903 | DRjpAKz | 16 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/getmoto__moto-9903/getmoto__moto-9903__DRjpAKz.jsonl |
| tuning | D | getmoto__moto-9903 | ek9mRib | 10 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/getmoto__moto-9903/getmoto__moto-9903__ek9mRib.jsonl |
| tuning | D | getmoto__moto-9903 | HKeW8hE | 11 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/getmoto__moto-9903/getmoto__moto-9903__HKeW8hE.jsonl |
| tuning | D | harumiweb__exstruct-113 | ruNJrcU | 11 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/D/harumiweb__exstruct-113/harumiweb__exstruct-113__ruNJrcU.jsonl |
| tuning | D | harumiweb__exstruct-113 | ndUnM6a | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | harumiweb__exstruct-113 | ZPSHsfr | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | harumiweb__exstruct-113 | EiShCpW | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | harumiweb__exstruct-113 | hUBZox3 | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | D | harumiweb__exstruct-113 | swjV6Qr | 35 | 1.0.1 | 1.4.0 | 0.0 | yes | traces/tuning/D/harumiweb__exstruct-113/harumiweb__exstruct-113__swjV6Qr.jsonl |
| tuning | D | harumiweb__exstruct-113 | TpNMDcj | 12 | 1.0.1 | 1.4.0 | 0.0 | yes | traces/tuning/D/harumiweb__exstruct-113/harumiweb__exstruct-113__TpNMDcj.jsonl |
| tuning | D | hiero-ledger__hiero-sdk-python-1914_interface | LWZtJHu | 11 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__LWZtJHu.jsonl |
| tuning | D | hiero-ledger__hiero-sdk-python-1914_interface | M6Eikqi | 13 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__M6Eikqi.jsonl |
| tuning | D | hiero-ledger__hiero-sdk-python-1914_interface | XWAtsMq | 11 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__XWAtsMq.jsonl |
| tuning | D | holoviz__holoviews-6783 | YszqPX4 | 6 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/D/holoviz__holoviews-6783/holoviz__holoviews-6783__YszqPX4.jsonl |
| tuning | D | holoviz__holoviews-6783 | bRmEHaC | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/holoviz__holoviews-6783/holoviz__holoviews-6783__bRmEHaC.jsonl |
| tuning | D | holoviz__holoviews-6783 | SNiyYVU | 4 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/holoviz__holoviews-6783/holoviz__holoviews-6783__SNiyYVU.jsonl |
| tuning | D | huggingface__trl-5135 | bEWxgSz | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/huggingface__trl-5135/huggingface__trl-5135__bEWxgSz.jsonl |
| tuning | D | huggingface__trl-5135 | PV4S2ME | 5 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/huggingface__trl-5135/huggingface__trl-5135__PV4S2ME.jsonl |
| tuning | D | huggingface__trl-5135 | wTtjL84 | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/huggingface__trl-5135/huggingface__trl-5135__wTtjL84.jsonl |
| tuning | D | macbre__sql-metadata-625_interface | 9wbpTLL | 18 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__9wbpTLL.jsonl |
| tuning | D | macbre__sql-metadata-625_interface | aUS9xXU | 18 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__aUS9xXU.jsonl |
| tuning | D | macbre__sql-metadata-625_interface | oVDER8G | 22 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__oVDER8G.jsonl |
| tuning | D | pyjanitor-devs__pyjanitor-1593 | sejVWc5 | 23 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/D/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__sejVWc5.jsonl |
| tuning | D | pyjanitor-devs__pyjanitor-1593 | VE6yWrx | 18 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/D/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__VE6yWrx.jsonl |
| tuning | D | pyjanitor-devs__pyjanitor-1593 | VWq6FhD | 18 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/D/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__VWq6FhD.jsonl |
| tuning | D | scrapy__scrapy-7255 | 2xDeP4R | 24 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/scrapy__scrapy-7255/scrapy__scrapy-7255__2xDeP4R.jsonl |
| tuning | D | scrapy__scrapy-7255 | qgzmNqK | 20 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/scrapy__scrapy-7255/scrapy__scrapy-7255__qgzmNqK.jsonl |
| tuning | D | scrapy__scrapy-7255 | X95X4hb | 21 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/scrapy__scrapy-7255/scrapy__scrapy-7255__X95X4hb.jsonl |
| tuning | D | youssofal__mtplx-21 | bj5iQcT | 6 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/D/youssofal__mtplx-21/youssofal__mtplx-21__bj5iQcT.jsonl |
| tuning | D | youssofal__mtplx-21 | CmYPXpj | 7 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/youssofal__mtplx-21/youssofal__mtplx-21__CmYPXpj.jsonl |
| tuning | D | youssofal__mtplx-21 | hHgaxGg | 8 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/D/youssofal__mtplx-21/youssofal__mtplx-21__hHgaxGg.jsonl |
| tuning | E | a2aproject__a2a-python-682_interface | NUSmcNE | 26 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/E/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__NUSmcNE.jsonl |
| tuning | E | a2aproject__a2a-python-682_interface | 9VUhxvV | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | a2aproject__a2a-python-682_interface | JBegp4c | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | a2aproject__a2a-python-682_interface | J7eX7aW | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | a2aproject__a2a-python-682_interface | XSqsHYh | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | a2aproject__a2a-python-682_interface | 2avDBJM | 9 | 1.0.1 | 1.4.0 | 1.0 | yes | traces/tuning/E/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__2avDBJM.jsonl |
| tuning | E | a2aproject__a2a-python-682_interface | KTqT8bW | 9 | 1.0.1 | 1.4.0 | 1.0 | yes | traces/tuning/E/a2aproject__a2a-python-682_interface/a2aproject__a2a-python-682_inter__KTqT8bW.jsonl |
| tuning | E | careamics__careamics-688 | K6a8sWh | 12 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/careamics__careamics-688/careamics__careamics-688__K6a8sWh.jsonl |
| tuning | E | careamics__careamics-688 | k7e9TxD | 24 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/careamics__careamics-688/careamics__careamics-688__k7e9TxD.jsonl |
| tuning | E | careamics__careamics-688 | U4y9cQE | 18 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/careamics__careamics-688/careamics__careamics-688__U4y9cQE.jsonl |
| tuning | E | getmoto__moto-9903 | FhnDKrR | 14 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/getmoto__moto-9903/getmoto__moto-9903__FhnDKrR.jsonl |
| tuning | E | getmoto__moto-9903 | QiTzxbW | 12 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/getmoto__moto-9903/getmoto__moto-9903__QiTzxbW.jsonl |
| tuning | E | getmoto__moto-9903 | UWyUhXm | 11 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/getmoto__moto-9903/getmoto__moto-9903__UWyUhXm.jsonl |
| tuning | E | harumiweb__exstruct-113 | GNK44JN | 4 | 1.0.0 | 1.4.0 | 0.0 | yes | traces/tuning/E/harumiweb__exstruct-113/harumiweb__exstruct-113__GNK44JN.jsonl |
| tuning | E | harumiweb__exstruct-113 | fV3tvQa | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | harumiweb__exstruct-113 | vidkJ8z | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | harumiweb__exstruct-113 | 9fjDRmF | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | harumiweb__exstruct-113 | Yedhat9 | 0 | - | - | None | no: agent never ran (AgentSetupTimeoutError) | - |
| tuning | E | harumiweb__exstruct-113 | EPeu7Hw | 5 | 1.0.1 | 1.4.0 | 0.0 | yes | traces/tuning/E/harumiweb__exstruct-113/harumiweb__exstruct-113__EPeu7Hw.jsonl |
| tuning | E | harumiweb__exstruct-113 | XAptd59 | 15 | 1.0.1 | 1.4.0 | 0.0 | yes | traces/tuning/E/harumiweb__exstruct-113/harumiweb__exstruct-113__XAptd59.jsonl |
| tuning | E | hiero-ledger__hiero-sdk-python-1914_interface | bYhBbN9 | 11 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__bYhBbN9.jsonl |
| tuning | E | hiero-ledger__hiero-sdk-python-1914_interface | QYo2Coi | 7 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__QYo2Coi.jsonl |
| tuning | E | hiero-ledger__hiero-sdk-python-1914_interface | v35xGYk | 11 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/hiero-ledger__hiero-sdk-python-1914_interface/hiero-ledger__hiero-sdk-python-1__v35xGYk.jsonl |
| tuning | E | holoviz__holoviews-6783 | 7tP8Lfh | 22 | 1.0.0 | 1.4.0 | 1.0 | yes | traces/tuning/E/holoviz__holoviews-6783/holoviz__holoviews-6783__7tP8Lfh.jsonl |
| tuning | E | holoviz__holoviews-6783 | qs7epiy | 11 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/holoviz__holoviews-6783/holoviz__holoviews-6783__qs7epiy.jsonl |
| tuning | E | holoviz__holoviews-6783 | zh5gSS3 | 8 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/holoviz__holoviews-6783/holoviz__holoviews-6783__zh5gSS3.jsonl |
| tuning | E | huggingface__trl-5135 | mHsvzi5 | 6 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/huggingface__trl-5135/huggingface__trl-5135__mHsvzi5.jsonl |
| tuning | E | huggingface__trl-5135 | MLG52oK | 3 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/huggingface__trl-5135/huggingface__trl-5135__MLG52oK.jsonl |
| tuning | E | huggingface__trl-5135 | SqeKaV7 | 12 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/huggingface__trl-5135/huggingface__trl-5135__SqeKaV7.jsonl |
| tuning | E | macbre__sql-metadata-625_interface | 3vjvp4c | 15 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__3vjvp4c.jsonl |
| tuning | E | macbre__sql-metadata-625_interface | SB2CRxa | 12 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__SB2CRxa.jsonl |
| tuning | E | macbre__sql-metadata-625_interface | zcmFZmf | 12 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/macbre__sql-metadata-625_interface/macbre__sql-metadata-625_interfa__zcmFZmf.jsonl |
| tuning | E | pyjanitor-devs__pyjanitor-1593 | azZT9do | 14 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/E/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__azZT9do.jsonl |
| tuning | E | pyjanitor-devs__pyjanitor-1593 | JTcrBg7 | 15 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/E/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__JTcrBg7.jsonl |
| tuning | E | pyjanitor-devs__pyjanitor-1593 | tk6CnmP | 15 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/E/pyjanitor-devs__pyjanitor-1593/pyjanitor-devs__pyjanitor-1593__tk6CnmP.jsonl |
| tuning | E | scrapy__scrapy-7255 | aUadc33 | 15 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/scrapy__scrapy-7255/scrapy__scrapy-7255__aUadc33.jsonl |
| tuning | E | scrapy__scrapy-7255 | dDSinsv | 12 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/scrapy__scrapy-7255/scrapy__scrapy-7255__dDSinsv.jsonl |
| tuning | E | scrapy__scrapy-7255 | Uod2iFe | 9 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/scrapy__scrapy-7255/scrapy__scrapy-7255__Uod2iFe.jsonl |
| tuning | E | youssofal__mtplx-21 | 4gdFmm5 | 13 | 1.0.4 | 1.4.1 | 1.0 | yes | traces/tuning/E/youssofal__mtplx-21/youssofal__mtplx-21__4gdFmm5.jsonl |
| tuning | E | youssofal__mtplx-21 | i663xJv | 14 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/E/youssofal__mtplx-21/youssofal__mtplx-21__i663xJv.jsonl |
| tuning | E | youssofal__mtplx-21 | VDrT6P2 | 9 | 1.0.4 | 1.4.1 | 0.0 | yes | traces/tuning/E/youssofal__mtplx-21/youssofal__mtplx-21__VDrT6P2.jsonl |
| tuning | F | a2aproject__a2a-python-682_interface | KtdGQrL | 0 | - | - | 1.0 | yes | - |
| tuning | F | careamics__careamics-688 | nW5ATkw | 0 | - | - | 1.0 | yes | - |
| tuning | F | getmoto__moto-9903 | 5L6RbyW | 0 | - | - | 1.0 | yes | - |
| tuning | F | harumiweb__exstruct-113 | fqHnC9P | 0 | - | - | 0.0 | yes | - |
| tuning | F | hiero-ledger__hiero-sdk-python-1914_interface | xoBwG7j | 0 | - | - | 1.0 | yes | - |
| tuning | F | holoviz__holoviews-6783 | fhTwHb2 | 0 | - | - | 1.0 | yes | - |
| tuning | F | huggingface__trl-5135 | G228zng | 0 | - | - | 1.0 | yes | - |
| tuning | F | macbre__sql-metadata-625_interface | FwVpR34 | 0 | - | - | 1.0 | yes | - |
| tuning | F | scrapy__scrapy-7255 | 55b8upn | 0 | - | - | 1.0 | yes | - |
| tuning | F | youssofal__mtplx-21 | iveA3Ue | 0 | - | - | 1.0 | yes | - |
