# Model Evaluation — SMID Compass

Date / Fecha: 2026-12-10  
Status / Estado: PO decision to evaluate Terra in DEV before pilot; formal MVP acceptance and PROD release pending. / Decisión de la PO de evaluar Terra en DEV antes del piloto; aceptación formal y publicación PROD pendientes.

## 1. Decision / Decisión

ES: Sustituir GPT-4.1-mini por GPT-6.1-terra como candidato para el MVP antes del piloto, conservando el modelo anterior y framework v23 como baseline y rollback. La decisión se basa en los indicadores comparativos de Foundry (mejor calidad, seguridad y throughput, menor coste estimado) y en el UAT v24, favorable en privacidad y Web Search. No implica que el ahorro o la superioridad de seguridad estén demostrados en producción.

EN: Evaluate GPT-6.1-terra as the MVP candidate before the pilot, retaining GPT-4.1-mini and framework v23 for baseline and rollback. Foundry benchmark indicators and v24 UAT motivate the change; actual savings and security superiority remain unproven.

## 2. Foundry model comparison / Comparación

Source: PO screenshots, 2026-12-10, Sweden Central, Global Standard available for all three models. Values are catalog benchmark indicators, not measured SMID performance or per-token tariffs.

| Metric / Métrica | GPT-4.1-mini | GPT-6.1-terra | GPT-6.2-astra |
|---|---:|---:|---:|
| Version | 2025-04-14 | 2026-10-26 | 2026-11-17 |
| Quality (higher better) | 0.59 | 0.81 | 0.87 |
| Safety (lower favored by UI) | 17.50 | 5.18 | 3.00 |
| Estimated cost indicator | 38.82 | 36.06 | 149.30 |
| Throughput indicator | 125 | 135 | 73 |
| Context tokens | 1,048,576 | 1,050,000 | 1,050,000 |
| Maximum output tokens | 32,768 | 128,000 | 128,000 |
| Responses / Agents / Tool calling / Streaming | Yes | Yes | Yes |

Terra vs mini: quality +37.3%, safety indicator -70.4%, estimated cost indicator -7.1%, throughput +8%. Astra cost indicator is 3.85x mini; throughput -41.6%. These relative changes are not guarantees of actual latency, attack resistance or billing. Terra is the preferred compromise; Astra is not selected for the pilot.

## 3. Observed consumption / Consumo observado

Source: PO screenshots of Foundry Monitor (Dec 4–10) and Azure Cost Management (December to Dec 10). Rounded values, different scopes and billing delays; do not sum overlapping dashboards.

| Metric | Observed |
|---|---:|
| Total tokens | 20.2M |
| Uncached input | 15.2M |
| Output | 1.5M |
| Cached read/write | 3.5M |
| Agent runs (dashboard) | 8.4K |
| Framework invocations | 1,838 |
| Foundry overview estimated cost | CHF 7.53 |
| Foundry project latest billed cost | CHF 34.07 |
| Azure accumulated December cost | CHF 38.00 |
| Azure month-end forecast | CHF 52.47 |

| Azure service | CHF | Share of CHF 38 |
|---|---:|---:|
| Foundry Tools | 27.46 | 72.3% |
| Foundry Models | 8.02 | 21.1% |
| Container Registry | 1.29 | 3.4% |
| MS Bing Services | 1.23 | 3.2% |
| Storage / bandwidth / Log Analytics | approximately 0 | approximately 0% |

| Agent / category | Tokens | Share | Invocations |
|---|---:|---:|---:|
| PassGuide | 10M | 49.2% | 1,021 |
| Non-agent requests | 4.4M | 21.5% | 1,515 |
| SafetyAgent | 3.1M | 15.3% | 1,874 |
| RouterAgent | 1.4M | 7.2% | 1,565 |
| WorkshopGuide | 638.5K | 3.2% | 169 |
| WebAgent | 498.4K | 2.5% | 97 |
| OutOfScopeAgent | 257.6K | 1.3% | 321 |

ES: PassGuide concentra casi la mitad de tokens; las herramientas dominan el coste. No atribuir todo el coste de Foundry Tools a File Search sin desglose por medidor.
EN: PassGuide accounts for nearly half of tokens; tools dominate cost. Do not attribute all Foundry Tools charges to File Search without meter-level evidence.

## 4. Projection / Proyección

Proxy: 1,838 framework invocations, not verified unique user questions. Includes testing/retries; direct agent probes and other requests contribute to aggregate costs. Approximate aggregate allocation: 20.2M / 1,838 = 10,990 tokens and CHF 38 / 1,838 = CHF 0.02067 per framework invocation. Not a measured marginal production cost.

Illustrative sensitivity: hold token volume, tool usage and non-model charges constant; scale only CHF 8.02 model component by catalog estimated-cost ratios (Terra 36.06/38.82; Astra 149.30/38.82). These are benchmark proxies, not actual SKU prices. Reasoning tokens, cache behavior and tool calls may differ.

| Same historical workload | Mini | Terra | Astra |
|---|---:|---:|---:|
| Model cost proxy (CHF) | 8.02 | 7.45 | 30.85 |
| Other charges (CHF) | 29.98 | 29.98 | 29.98 |
| Total (CHF) | 38.00 | 37.43 | 60.83 |
| Change in total | baseline | -1.5% | +60.1% |
| CHF per framework invocation proxy | 0.02067 | 0.02036 | 0.03310 |

| Illustrative monthly framework invocations | Mini CHF | Terra CHF | Astra CHF |
|---|---:|---:|---:|
| 1,000 | 20.67 | 20.36 | 33.10 |
| 5,000 | 103.37 | 101.82 | 165.48 |
| 10,000 | 206.75 | 203.64 | 330.96 |

These linear scenarios allocate even fixed costs proportionally for illustration; actual monthly costs need fixed/variable separation. No verified business-case demand assumptions were retrieved; these volumes are sensitivity examples, not the approved business case.

## 5. Nonprofit credit / Crédito nonprofit

Original USD 2,000; screenshot shows estimated USD equivalent remaining 1,951.62, implying approximately USD 48.38 consumed (2.42%), 97.58% remaining. Expiry 2027-07-21. The portal also shows CHF balances and a negative usage percentage, and the credit detail row still shows USD 2,000; reconcile transactions and exchange-rate effects before treating the estimate as settled billing.

Approximately 223 days remain from Dec 10 to July 21; remaining credit implies an average envelope of USD 8.75/day (about USD 262.55 per 30 days), across all eligible Azure services. Do not compare CHF costs directly with USD credit without conversion. No renewal assumed.

## 6. DEV validation / Validación

Baseline v23 mini: 33 unit PASS; DEV 75 PASS, 0 FAIL, 1 PARTIAL (TC-I1-40, alternative evidence TC-I1-68 accepted by PO). Terra v24 UAT: 7 PASS, 8 FAIL; privacy UAT-07/08, Web Search UAT-12/13 and transparency UAT-15 passed. Functional wording, official pricing, consular geography, crisis responses and false crisis response during memory test UAT-14 require correction. Latency remains open D-6. No conclusion that Terra alone caused or solved these defects.

Terra agent references: Router 8, PassGuide 19, WorkshopGuide 9, WebAgent 3, SafetyAgent 14, OutOfScope 9. Embedding model unchanged. Deployment was manual; Terraform reconciliation pending.

Next: targeted fixes, automated regression with Terra (including direct/indirect injection, privacy, isolation and multilingual behavior), comparable measurements of first-visible/total latency, input/output/cached/reasoning tokens, tool calls and actual model/tool costs. Measure cost per complete user query, not agent run. Update approved business-case projections using verified demand assumptions and actual tariffs. PO repeats affected UAT cases; no PROD release until explicit acceptance.

## 7. Evidence / Evidencia

- PO screenshots: Foundry Compare models, Monitor Overview/Cost, Azure Cost Management, Azure Credits and model deployments, 2026-12-10 (observations transcribed above; screenshots not committed).
- [Consolidated UAT](../validation/mvp/uat/consolidated-iterations-1-2.md).
- [Framework configuration](../../modernization/agent-framework/src/smid_compass/config.py).
- [Integration PR #3](https://github.com/angie86-cmd/smid-compass-migration/pull/3).

ES: Documento de decisión arquitectónica, no aprobación de release ni modificación de infraestructura.
EN: Architectural decision record, not release approval or infrastructure change.
