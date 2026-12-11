# AI usage

**Part A.** I used Codex to write the FLORES-200 corpus preparation and tokenizer audit scripts, run the experiments, record results in the notebook, and draft the routing memo. I asked how splitting a term like `4-month-old` would affect the comparison. We tested two different changes: counting the hyphenated pieces as words, and replacing the hyphens with spaces before tokenizing. Codex also ran the GPT-2 and IndicBERT v2 comparison on 1,012 matched messages and checked the memo figures against the saved results.

**Part B.** Codex taught me KV caching and batching, walked me through the capacity calculation, and wrote the answers and notebook entries. We checked reply throughput two ways against the supplied log. The effect of capping active requests at 24 is a prediction.

**Part C.** I used Claude and Gemini for proposals and draft critiques. Codex compared their suggestions, drafted the decision memo, and revised the evaluation plan. The pilot and launch thresholds are proposed experiments and decision rules.

**Where AI misled me.**

1. One critique said reviewing 100 examples in each of six languages would take over 60 hours at two minutes per example. The arithmetic gives 600 × 2 minutes = 20 hours. The remaining problem is reviewer coverage: the available reviewer covers Hindi and Kannada. Codex also drafted this disclosure from the project chats.

2. In A2 check 4, I wanted to see how splitting on hyphens and whitespace affected GPT-2 token counts. Codex initially changed only the word count and reused the token counts saved from the original sentences. After I clarified, we rejoined the split words with single spaces and ran GPT-2 on the rewritten text. For the first English sentence, the word count rose from 15 to 18 and the token count fell from 25 to 21.
