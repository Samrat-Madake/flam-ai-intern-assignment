# Experiment notebook

## 2026-12-11 · A-00 · Starter baseline

**Hypothesis.** The original script with the supplied samples and GPT-2 will reproduce the displayed values in `REPORT_v0.md`.

**Setup.** Python 3.11.9 and `tiktoken` 0.12.0. Exact installed package versions are in `partA/requirements-baseline.txt`. The script, report, and two samples were verified byte-for-byte against the starter archive. The first dependency install and a rerun using the default tokenizer cache encountered DNS errors. An approved download primed the project-local cache below.

**Experiment.** From the submission root in PowerShell, with the virtual environment installed and the tokenizer cache populated:

```powershell
$env:TIKTOKEN_CACHE_DIR = (Join-Path (Get-Location) '.venv/tiktoken-cache')
& ./.venv/Scripts/python.exe -B partA/starter_kit/fertility.py --corpus eng=partA/starter_kit/corpus_sample/eng_sample.txt --corpus hin=partA/starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2
```

**Result.** English returned 1.27 tokens per word and 0.226 tokens per code point. Hindi returned 7.45 and 1.579, respectively. The script printed a Hindi-to-English fertility ratio of 5.89×. All displayed values match the starter report. Raw output is in `partA/results/A-00.txt`.

**Revision.** Keep A-00 as the reference for controlled comparisons. The result reproduces the starter measurements on the supplied samples. The report's routing and serving-cost inferences still need evidence.

## 2026-12-11 · A.1 · Ten-row dev check

**Hypothesis.** The first ten original FLORES-200 dev IDs can be exported with one nonblank translation per language and the same source text after trimming.

**Experiment.** From the submission root:

```powershell
& ./.venv/Scripts/python.exe partA/prepare_corpus.py --archive .venv/flores200.tar.gz --split dev --limit 10 --output partA/data/flores200_dev_smoke.csv
```

**Result.** 10 of 10 IDs retained. A separate CSV read-back verified IDs 1–10 and all 40 cells against their original archive lines. Rows 1, 5, and 10 were spot-checked for shared subject matter. The Tamil text at ID 1 appears to end before all of the English source detail is conveyed.

**Revision.** Proceed with devtest after the structural checks passed. Document translation variation as a limitation and keep the benchmark text as released apart from edge whitespace.

## 2026-12-11 · A.1 · Full devtest corpus

**Hypothesis.** The same preparation will retain the 1,012 original devtest IDs with aligned, nonblank text in all four languages.

**Experiment.**

```powershell
& ./.venv/Scripts/python.exe partA/prepare_corpus.py --archive .venv/flores200.tar.gz --split devtest --output partA/data/flores200_devtest.csv
```

**Result.** 1,012 of 1,012 IDs retained, zero dropped. A separate CSV read-back verified IDs 1–1,012 and all 4,048 text cells against their source lines after trimming. Archive and corpus hashes, domain counts, and preparation details are in [the corpus notes](partA/data/README.md).

**Revision.** Use this devtest CSV as the common input for the corrected tokenizer comparison.

## 2026-12-11 · A-01 · Repeated spaces in word counting

**Hypothesis.** Splitting on a literal space creates an empty field when two spaces appear together. Counting that field as a word lowers the tokens-per-word result for affected lines.

**Experiment.** Run the starter analysis on `i  like tea.` first, then on the original English and Hindi files. The audit runner compares the original source with an in-memory variant that changes only `line.split(" ")` to `line.split()`. Both use the same GPT-2 encoder, input text, preprocessing, and per-line averaging.

```powershell
$env:TIKTOKEN_CACHE_DIR = (Join-Path (Get-Location) '.venv/tiktoken-cache')
& ./.venv/Scripts/python.exe -B partA/a2_01_word_count.py
```

**Result.** The toy line stayed at 5 tokens. Its word count fell from 4 to 3, so its fertility rose from 1.250000 to 1.666667. The same effect appeared on English sample line 7 (10 tokens, 8 → 7 words) and Hindi sample line 10 (45 tokens, 6 → 5 words).

| Measurement | Original | Corrected | Corrected minus original |
|---|---:|---:|---:|
| English mean tokens per word | 1.265206 | 1.283063 | +0.017857 |
| Hindi mean tokens per word | 7.448452 | 7.598452 | +0.150000 |
| Hindi/English fertility ratio | 5.887148 | 5.922121 | +0.034973 |

Mean tokens per code point stayed at 0.225636 for English and 1.579108 for Hindi. The smaller word denominator increased fertility on both affected lines while the unchanged text and token count kept the code-point metric fixed. [Raw output](partA/results/A-01.txt)

**Revision.** Use whitespace splitting for word counts in the corrected analysis. This bug slightly suppressed the reported gap on these samples. Its effect does not account for the large gap.

## 2026-12-11 · A-02 · Lowercasing

**Hypothesis.** Lowercasing could change how GPT-2 tokenizes English words or acronyms. The effect on the English average could alter the Hindi/English ratio. The direction is unknown before the run.

**Experiment.** Compare A-00 with an in-memory variant that removes only `line = line.lower()`. Both runs use the original starter files, GPT-2, and the original word-counting and averaging rules.

```powershell
$env:TIKTOKEN_CACHE_DIR = (Join-Path (Get-Location) '.venv/tiktoken-cache')
& ./.venv/Scripts/python.exe -B partA/a2_02_lowercasing.py
```

**Result.** With original casing, English lines 2, 6, and 10 each used one fewer token (9 → 8, 11 → 10, and 13 → 12). The other seven English lines had the same token counts. All ten Hindi lines were textually identical with or without lowercasing.

| Measurement | Lowercased | Original casing | Change |
|---|---:|---:|---:|
| English mean tokens per word | 1.265206 | 1.229329 | −0.035877 |
| Hindi mean tokens per word | 7.448452 | 7.448452 | 0 |
| English mean tokens per code point | 0.225636 | 0.219562 | −0.006074 |
| Hindi mean tokens per code point | 1.579108 | 1.579108 | 0 |
| Hindi/English fertility ratio | 5.887148 | 6.058958 | +0.171810 |

The English average fell while the Hindi average stayed fixed, so the ratio rose. [Raw output](partA/results/A-02.txt)

**Revision.** Preserve source casing for the corrected comparison of inputs as written. Lowercasing measurably affects this audit, though on these samples it slightly masks the gap. The direction and magnitude may differ on the aligned evaluation corpus.

## 2026-12-11 · A-03 · NFC normalization

**Hypothesis.** NFC can make canonically equivalent spellings use the same Unicode representation. If the starter lines already use that form, removing the NFC step should have no effect on the report.

**Experiment.** Check precomposed `café` and `cafe` followed by a combining accent. Then compare A-00 with an in-memory variant that removes only the NFC normalization statement. Both runs keep the starter samples, GPT-2, lowercasing, and the original counting and averaging rules fixed.

```powershell
$env:TIKTOKEN_CACHE_DIR = (Join-Path (Get-Location) '.venv/tiktoken-cache')
& ./.venv/Scripts/python.exe -B partA/a2_03_nfc.py
```

**Result.** The precomposed example stayed at 4 code points and 3 tokens. NFC converted the combining-accent example from 5 code points and 4 tokens to the same 4 code points and 3 tokens. Turning NFC off changed none of the 20 starter lines or their token counts. English stayed at 1.265206 tokens per word and 0.225636 tokens per code point. Hindi stayed at 7.448452 and 1.579108, respectively. The Hindi/English fertility ratio stayed at 5.887148. [Raw output](partA/results/A-03.txt)

**Revision.** Classify NFC as a defensible normalization choice with zero measured effect on the starter report. Document the normalization policy consistently when comparing tokenizers.

**Follow-up demo.** With the same tokenizer cache, run `./.venv/Scripts/python.exe -B partA/a2_03_nfc_demo.py`. With one space between words in every version, plain `cafe` and precomposed `café` each stayed at 9 tokens. The version with the combining accent went from 32 to 31 code points and 11 to 9 tokens after NFC.

## 2026-12-11 · A-04 · Denominator check on aligned messages

**Hypothesis.** Tokens per word and tokens per matched message can give different Hindi/English ratios when translations differ in word count.

**Experiment.** Use all 1,012 matched English and Hindi messages in the A.1 devtest CSV. Preserve casing, apply NFC consistently, count whitespace-separated words with `split()`, and encode each text once with GPT-2. Keep the resulting token counts fixed. Divide each language's token total by its total words for the pooled per-word measure, then by 1,012 for the per-message measure.

```powershell
$env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) '.venv/tiktoken-cache'
& ./.venv/Scripts/python.exe -B partA/a2_04_denominator.py
```

| Language | Messages | Words | Tokens | Tokens per word | Tokens per matched message |
|---|---:|---:|---:|---:|---:|
| English | 1,012 | 21,901 | 27,044 | 1.234829 | 26.723320 |
| Hindi | 1,012 | 25,643 | 200,688 | 7.826229 | 198.308300 |

**Result.** The Hindi/English ratio rose from 6.337903× per word to 7.420796× per message, a difference of 1.082893 in the ratio. The per-word calculation divides by more words in Hindi than in English. The per-message calculation divides both token totals by the same count of aligned IDs. Both ratios use the same inputs and token counts. The old report's 5.89× came from different samples and a per-line average, so this delta is between the two A-04 calculations. [Summary](partA/results/A-04.txt) · [Per-message counts](partA/results/A-04-counts.csv)

**Revision.** Use tokens per matched message to compare input-token budgets for equivalent content. A whole-request serving-cost estimate also needs evidence on generated tokens and serving performance.

## 2026-12-11 · A-04b · Hyphen-splitting sensitivity check

**Hypothesis.** Counting hyphen-separated parts as words will change tokens per word. Tokens per message should remain fixed.

**Experiment.** Reuse the 2,024 saved GPT-2 counts from A-04 and the same English and Hindi corpus rows. For word counting only, compare `text.split()` with `text.replace("-", " ").split()`. The second rule splits on ASCII hyphens and whitespace. The script's `--word-count-only` option reproduces this run. Run from the submission root:

```powershell
& ./.venv/Scripts/python.exe -B partA/a2_04b_hyphen_sensitivity.py --word-count-only
```

**Result.** English ID 1 went from 15 to 18 words with its original 25 tokens. English word counts changed on 120 of 1,012 messages (21,901 → 22,037 words total), and Hindi counts changed on 150 (25,643 → 25,811). The Hindi/English ratio per word fell from 6.337903× to 6.335751× (−0.002152 in the ratio). The per-message ratio stayed at 7.420796×. Both word totals rose by similar proportions, so their effects on the ratio nearly canceled. [Historical raw output](partA/results/A-04b-word-count-only.txt)

**Revision.** Keep the explicitly defined whitespace-word metric for the main comparison. Treat hyphen splitting as a sensitivity check.

## 2026-12-11 · A-04b rerun · Split, rejoin, and re-encode

**Hypothesis.** Rewriting the input with spaces in place of ASCII hyphens can change GPT-2 token counts as well as the word count.

**Experiment.** Keep the same 1,012 matched IDs and A-04's NFC and casing policies. Apply `text.replace("-", " ").split()`, count the parts, rejoin them with one space, and encode that rewritten sentence with GPT-2. This also collapses repeated whitespace. Compare against the original A-04 counts.

```powershell
$env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) '.venv/tiktoken-cache'
& ./.venv/Scripts/python.exe -B partA/a2_04b_hyphen_sensitivity.py
```

**Result.** For English ID 1, words rose from 15 to 18 and tokens fell from 25 to 21. Across the full corpus, English words rose from 21,901 to 22,037 and tokens fell from 27,044 to 26,869. Hindi words rose from 25,643 to 25,811 and tokens fell from 200,688 to 200,498. The Hindi/English ratio rose from 6.337903× to 6.370979× per word and from 7.420796× to 7.462057× per message. English lost a larger fraction of its original tokens, so the per-message gap widened. [Raw output](partA/results/A-04b.txt)

**Revision.** Interpret this as the combined effect of replacing ASCII hyphens and collapsing whitespace in the tokenizer input.

## A2 handoff to A3

| Check | Evidence | Takeaway |
|---|---|---|
| 1. Word counting | A-01 | Literal-space splitting counted empty fields and slightly understated fertility in both starter samples. |
| 2. Lowercasing | A-02 | Preserving casing changed three English token counts and widened the starter ratio from 5.887148× to 6.058958×. |
| 3. NFC | A-03 | NFC had zero effect on the starter samples and made equivalent spellings consistent in the demo. |
| 4. Denominator | A-04 and A-04b | The main GPT-2 comparison gave 6.337903× per word and 7.420796× per matched message. Rewriting hyphens and whitespace moved the per-message ratio to 7.462057×. |

For A3, preserve casing, apply NFC consistently, and report tokens per whitespace-separated word and per matched message. Use the aligned message count to compare input-token budgets for equivalent content.

## 2026-12-11 · A-05 · Five-tokenizer pilot

**Hypothesis.** The multilingual and Indic-focused candidates may use fewer tokens for the Indic translations than GPT-2. Prefer candidates with no unknown-token messages, then compare absolute tokens per message and the ratios to English. Keep devtest for the final comparison.

**Experiment.** Encode FLORES-200 dev IDs 1–10 in English, Hindi, Kannada, and Tamil with GPT-2, Sarvam-1, MuRIL, IndicBERT v2, and XLM-RoBERTa. All 200 encodings use NFC input with original case and punctuation. Each tokenizer retains its own built-in processing, with added special tokens and truncation disabled. Use Python 3.11.9 and the versions in [requirements-a3.txt](partA/requirements-a3.txt). From the submission root:

```powershell
& ./.venv/Scripts/python.exe -m pip install -r partA/requirements-a3.txt
$env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) '.venv/tiktoken-cache'
& ./.venv/Scripts/python.exe -B partA/a3_01_tokenizer_pilot.py --cache-dir .venv/hf-tokenizers --split dev
```

The first download attempt hit a Windows file-link permission error. Downloading tokenizer assets into revision-specific folders resolved that issue. Sarvam's loader also required protobuf. MuRIL's initial fast loader emitted a Mistral regex warning despite using a BERT WordPiece vocabulary. The slow MuRIL tokenizer gave identical IDs on all 40 inputs, so the recorded command now uses that implementation. Add `--offline` to rerun with a populated cache and the [recorded revisions](partA/results/A-05-tokenizer-revisions.json).

**Result.** Mean tokens per matched message:

| Tokenizer | English | Hindi | Kannada | Tamil |
|---|---:|---:|---:|---:|
| GPT-2 | 27.7 | 212.1 | 376.1 | 403.0 |
| Sarvam-1 | 34.2 | 39.5 | 47.0 | 39.6 |
| MuRIL | 28.2 | 34.6 | 33.6 | 32.0 |
| IndicBERT v2 | 27.9 | 34.1 | 32.2 | 31.1 |
| XLM-RoBERTa | 30.1 | 40.5 | 43.1 | 43.3 |

None of the tokenizers emitted an unknown token on these messages. IndicBERT v2 yielded the lowest candidate average in each language. Its ratios to English were 1.222222× for Hindi, 1.154122× for Kannada, and 1.114695× for Tamil. Sarvam-1's Hindi ratio was closer to 1 (1.154971×), even though it used more tokens for Hindi (39.5 vs. 34.1), because it also used more tokens for English (34.2 vs. 27.9).

**Split check.** On Kannada ID 4, GPT-2 used 188 tokens, including three separate byte pieces for the opening letter. IndicBERT v2 used 19 tokens and kept the opening letter as one piece. It also retained the zero-width non-joiner as a continuation piece on that line. Sarvam used three byte-fallback pieces for that same character. Zero unknown tokens therefore describes this sample's observed fallback behavior and does not establish equivalent text handling across tokenizers.

**Metrics.** The [summary CSV](partA/results/A-05-pilot-summary.csv) includes tokens per matched message, pooled tokens per whitespace word, language-to-English ratios of token sums, pooled UTF-8 bytes per token, the count and percentage of messages with unknown tokens, and the mean of per-message tokens per Unicode code point. The [per-message CSV](partA/results/A-05-pilot-counts.csv) includes the underlying counts, IDs, and pieces.

**Revision.** Select IndicBERT v2 as the proposed second tokenizer for the GPT-2 comparison on devtest. Its small lead over MuRIL on ten messages is exploratory. IndicBERT v2 is a masked-language-model tokenizer used here as an input-token comparator. A production routing decision still needs evidence on a generative model's reply quality and serving performance.

### Rerun either A3 comparison

Run from the repo root in PowerShell with the A-05 environment and tokenizer caches populated:

```powershell
$env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) '.venv/tiktoken-cache'

# A-05: Five tokenizers on 10 matched dev messages
& ./.venv/Scripts/python.exe -B partA/a3_01_tokenizer_pilot.py --cache-dir .venv/hf-tokenizers --offline --split dev

# A-06: GPT-2 and IndicBERT v2 on 1,012 matched devtest messages
& ./.venv/Scripts/python.exe -B partA/a3_01_tokenizer_pilot.py --cache-dir .venv/hf-tokenizers --offline --split devtest
```

## 2026-12-11 · A-06 · Full four-language devtest comparison

**Hypothesis.** The large Indic-language GPT-2 token counts observed in the pilot will also appear on the separate devtest split, and IndicBERT v2 will narrow those gaps.

**Experiment.** Encode all 1,012 matched devtest IDs in English, Hindi, Kannada, and Tamil with GPT-2 and the same pinned IndicBERT v2 revision as in the pilot. Preserve casing, spaces, and punctuation from the prepared corpus, apply NFC to both inputs, and omit added special tokens and truncation. Use the packages and tokenizer setup from A-05. From the submission root with both tokenizer caches populated:

```powershell
$env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) '.venv/tiktoken-cache'
& ./.venv/Scripts/python.exe -B partA/a3_01_tokenizer_pilot.py --cache-dir .venv/hf-tokenizers --offline --split devtest
```

**Result.** The run produced 8,096 encodings. These are the six agreed metrics, rounded for display:

| Tokenizer | Language | Tokens/message | Tokens/word | Ratio to English | UTF-8 bytes/token | Messages with unknown tokens | Mean tokens/code point |
|---|---|---:|---:|---:|---:|---:|---:|
| GPT-2 | English | 26.72 | 1.23 | 1.00× | 4.88 | 0 (0%) | 0.207 |
| GPT-2 | Hindi | 198.31 | 7.83 | 7.42× | 1.68 | 0 (0%) | 1.529 |
| GPT-2 | Kannada | 363.01 | 22.82 | 13.58× | 1.02 | 0 (0%) | 2.660 |
| GPT-2 | Tamil | 415.19 | 25.05 | 15.54× | 1.00 | 0 (0%) | 2.724 |
| IndicBERT v2 | English | 26.76 | 1.24 | 1.00× | 4.88 | 0 (0%) | 0.207 |
| IndicBERT v2 | Hindi | 31.29 | 1.23 | 1.17× | 10.66 | 0 (0%) | 0.243 |
| IndicBERT v2 | Kannada | 29.36 | 1.85 | 1.10× | 12.63 | 0 (0%) | 0.217 |
| IndicBERT v2 | Tamil | 28.10 | 1.70 | 1.05× | 14.83 | 0 (0%) | 0.186 |

IndicBERT v2 used about 84% fewer Hindi tokens, 92% fewer Kannada tokens, and 93% fewer Tamil tokens than GPT-2, while English changed by about +0.13%. This narrows the gap by reducing Indic token counts with English almost constant. With IndicBERT v2, Hindi averages 1.23 tokens per whitespace-separated word and English averages 1.24. Hindi still uses 17% more tokens per matched message. The word-based comparison masks that input-budget difference.

**Revision.** Use tokens per matched message as the headline for input budgeting. The translated benchmark text is a controlled comparison, and the results describe these tokenizer configurations on this split. Zero unknown tokens does not establish that built-in normalization preserves every detail. Whole-request cost, reply quality, and production routing still require evidence from candidate generative models and representative traffic.

[Full metric summary](partA/results/A-06-devtest-summary.csv) · [Per-message counts](partA/results/A-06-devtest-counts.csv)

## 2026-12-11 · B1 · KV-cache capacity and benchmark check

**Hypothesis.** The KV-cache capacity estimated from the model spec should agree with the observed utilization and preemption pattern in the long-context benchmark.

**Experiment.** Calculate capacity by hand using the starter kit's `bench/model_spec.md`. The per-token cache is 28 layers × 8 KV heads × 128 numbers × 2 for key and value × 2 bytes for FP16 = 114,688 bytes. At 4,096 tokens, one full sequence needs 469,762,048 bytes. With decimal GB, the available budget is 24 × 0.92 − 8.40 for FP16 weights − 1.60 for runtime overhead = 12.08 GB. Divide by the per-sequence footprint and round down to 25. Then compare the estimate with the 3,584-prompt-token and 512-output-token rows in `bench/bench_log.csv`.

**Result.** Batch 24 is predicted to use 11.27 GB, or 93.3% of the estimated cache budget. The measured peak was 93%, with zero preemptions. Batch 32 would need 15.03 GB to hold all full-length caches at once. The log recorded 97% peak utilization and seven sequences preempted at least once. Batch 48 also reached 97%, with 23 preempted sequences.

**Revision.** Use 25 as the estimated number of concurrently resident full-length sequences. The sweep supports that estimate with observations at batches 24 and 32. It did not test batch 25. See the [B1 calculations](partB/answers.md#b1--kv-cache-capacity).

## 2026-12-11 · B2 · Throughput drop in the long-context sweep

**Hypothesis.** Throughput falls when growing KV caches put enough pressure on GPU memory to trigger preemption.

**Experiment.** Compare `reported_tok_s`, `wall_clock_s`, `kv_cache_util`, and `preempted_seqs` across the long-context rows in the starter kit's benchmark log. Compare the observed pressure with the B1 capacity estimate.

**Result.** Batch 24 delivered 1,607.4 reported tokens/s at 93% peak cache utilization with zero preempted sequences. Batch 32 dropped to 1,384.0 tokens/s (down 13.9%) at 97% utilization with seven preempted sequences. Batch 48 dropped to 1,298.5 tokens/s (down 19.2% from batch 24) at 97% utilization with 23 preempted sequences. Wall time rose from 61.16 s to 94.71 s and 151.41 s, respectively.

**Revision.** Predict that capping active long-context requests at 24 will reduce KV-pressure preemptions from seven to about zero in a repeat of the 32-request run. The active caches would require about 11.27 GB at full length, or 93.3% of the estimated budget, with eight requests initially queued. Validate with the same arrivals and include queue time when measuring the result. This is a prediction based on the existing log. See the [B2 analysis](partB/answers.md#b2--throughput-drops-under-kv-cache-pressure).

## 2026-12-11 · B3 · Check what the throughput counter counts

**Hypothesis.** The harness counter `reported_tok_s` includes prompt and reply tokens. The reply-only rate should agree when calculated from either raw token counts or the reply share of the reported rate.

**Experiment.** For the batch-24 long-prompt row, first divide 24 × 512 generated tokens by 61.16 s. Then multiply the logged 1,607.4 tokens/s by the reply share, 512 ÷ (3,584 + 512) = 1/8. Use output counts and wall time to compare the batch-16 short and long rows and to check the batch-48 projection.

**Result.** The two batch-24 methods give 200.916 and 200.925 reply tokens/s, respectively. Both round to 200.9. At batch 16, short prompts delivered about 294.5 reply tokens/s and long prompts about 163.9 despite the higher combined rate for the long workload. The measured long-prompt batch-48 run delivered 162.3 reply tokens/s.

**Revision.** Label the harness rate as combined prompt-and-reply throughput and report reply goodput separately. Use about 201 reply tokens/s as the best observed long-prompt rate per L4 in this sweep. The batch-16 comparison changes both prompt and reply lengths. For batch 48, use the measured 162.3 reply tokens/s instead of the linear projection. See the [B3 calculations](partB/answers.md#b3--reply-token-goodput).

## 2026-12-11 · B4 · Test the cause of preemption

**Hypothesis.** KV-cache allocation pressure accounts for most or all of the seven preempted sequences in the long-context batch-32 run.

**Experiment.** Repeat the 32-request run with and without the 24-active-request cap, using 3,584 prompt tokens and 512 generated tokens per request in both runs. Count distinct requests preempted at least once because the scheduler could not allocate a GPU KV-cache block.

**Result.** The existing log records seven distinct preempted sequences in the original run. It gives no breakdown by cause. The predicted KV-related counts are about seven without the active-request cap and about zero with it. The paired rerun is pending.

**Revision.** Use the reason-specific count to test B2. If only a small share of the original preemptions are attributable to KV-cache allocation, revisit the mechanism. See the [B4 answer](partB/answers.md#b4--confirm-the-preemption-cause).

## 2026-12-12 · Part C · Choose a first test for conversational tone

**Hypothesis.** A short style instruction may improve conversational tone while preserving meaning. A blind comparison can test that assumption directly in Hindi and Kannada.

**Experiment.** Compared prompt engineering, synthetic SFT, and a ≤1B rewriter against the GPU window, reviewer coverage, and three-week launch review. Estimated the review load for a paired pilot and a separate held-out evaluation.

**Result.** Three rounds of 40 development pairs at two minutes per pair require four reviewer hours. The 100 held-out pairs require another 3 hours 20 minutes. The prompt trial fits the reviewer budget and needs one generation pass per served reply. SFT adds a training-data review burden and a rewriter adds inference and meaning-preservation checks. Model quality and serving latency still require measurement.

**Revision.** Test prompting first. Apply separate stop and launch thresholds for each reviewed language and defer sign-off for the other four until native review is available. The [decision memo](partC/memo.md) records the proposed day-one test and thresholds.

## 2026-12-12 · Part C · Revise the evaluation budget

**Hypothesis.** A fresh week-one comparison can distinguish a weak style instruction from one worth evaluating for release.

**Experiment.** Recalculated reviewer time for a second pilot round with examples, a 40-pair comparison per language at the end of week 1, and a separate 50-pair final evaluation.

**Result.** The week-one plan uses 7 h 20 min including example writing and scoring guidance, leaving 2 h 40 min within the weekly allowance. Final scoring takes another 3 h 20 min across Hindi and Kannada. These are planning estimates.

**Revision.** Use the larger week-one sample, flag new and shared critical errors separately, and limit automated checks in the other four languages to verifiable features such as required quantities and formatting.

**Review follow-up.** Verified the six-language synthetic-data estimate (600 pairs × 2 minutes = 20 hours). Clarified the round-two comparison and freeze point, defined critical errors for routine and sensitive replies, and added a sample and failure check for automated screening. The per-language cost and quality figures remain planning assumptions until measured.

**Final clarification.** The 80 fresh week-one comparisons are the kill check (40 per language), counted once. Each language needs its own held-out human review to ship the new style. Tamil, Telugu, Bengali, and Marathi keep the current style pending that review. Local automated checks use explicit expected values and formatting, with a seeded quantity change to test detection.
