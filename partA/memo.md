# A4 · Routing recommendation for Hindi, Kannada, and Tamil

**Recommendation.** Keep the current routing while piloting an Indic-aware generative model on representative Hindi, Kannada, and Tamil requests. Replace the starter report’s blanket 6× Hindi cost assumption with a measured comparison against the current route. Expand the pilot only where replies meet the existing quality bar and serving uses less GPU time per successful request.

**Corrected headline.** On 1,012 matched FLORES-200 messages, IndicBERT v2 used 84% fewer input tokens for Hindi, 92% fewer for Kannada, and 93% fewer for Tamil than GPT-2. English was nearly unchanged.

| Language | GPT-2 tokens per message | IndicBERT v2 tokens per message |
|---|---:|---:|
| English | 26.72 | 26.76 |
| Hindi | 198.31 | 31.29 |
| Kannada | 363.01 | 29.36 |
| Tamil | 415.19 | 28.10 |

Tokens per matched message compares the input budget for the same set of messages across languages. [Full benchmark results](results/A-06-devtest-summary.csv)

**Biggest caveat.** This audit measures input tokens on translated published text. Real requests can include slang and code-mixing. IndicBERT v2 is the tokenizer comparator used in this audit, and end-to-end serving cost depends on the pilot model, its generated replies, and how it runs.

**Production metric.** Track **GPU-seconds per successful request** by language on comparable tasks. Divide the total GPU time consumed by each route by the number of successful requests it completes, including GPU time spent on failed requests in the numerator. If the pilot’s value matches or exceeds the current route’s, the expected serving benefit hasn’t materialized.
