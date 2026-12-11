# Flam AI R&D internship assignment

This submission audits the starter report’s claims about multilingual tokenization and LLM serving, then proposes an experiment to make Flam’s assistant sound more conversational across six languages.

## Where to start

| If you want to review… | Open |
| --- | --- |
| The evidence behind each claim, including exact commands, outputs, and revisions | [Experiment notebook](NOTEBOOK.md) |
| The tokenizer audit and routing recommendation | [Part A guide](#part-a--tokenizer-audit) · [Routing memo](partA/memo.md) |
| The serving calculations and benchmark interpretation | [Part B answers](partB/answers.md) |
| The recommendation on conversational style | [Part C decision memo](partC/memo.md) |
| How AI contributed and what needed correction | [AI usage disclosure](AI_USAGE.md) |

## Part A · Tokenizer audit

### A1 · Build an aligned evaluation corpus

The final corpus contains **1,012 matched FLORES-200 `devtest` messages** in **English, Hindi, Kannada, and Tamil**. Each row retains its original message ID and all four translations. A separate 10-message `dev` sample was used to check the preparation pipeline and run the tokenizer pilot. Preparation trims edge whitespace and preserves casing, punctuation, and internal whitespace. The corpus covers translated published text from Wikibooks, Wikinews, and Wikivoyage, which limits what it can tell us about casual chat and code-mixed traffic.

[Corpus provenance, caveats, and checksums](partA/data/README.md) · [Preparation script](partA/prepare_corpus.py) · [10-message sample](partA/data/flores200_dev_smoke.csv) · [Full corpus](partA/data/flores200_devtest.csv)

### A2 · Test the starter report’s assumptions

| Run | What was tested | What the evidence showed |
| --- | --- | --- |
| **A-00** | Reproduce the original GPT-2 run on the supplied English and Hindi samples. | The reported **5.89×** Hindi-to-English fertility ratio is reproducible on those samples. [Output](partA/results/A-00.txt) |
| **A-01** | Replace literal-space splitting with whitespace splitting. | Repeated spaces had been counted as empty words. Fixing the count raised the sample ratio from **5.887× to 5.922×**. [Script](partA/a2_01_word_count.py) · [Output](partA/results/A-01.txt) |
| **A-02** | Preserve original casing. | GPT-2 used one fewer token on three English lines. The Hindi sample was unchanged, and the sample ratio rose to **6.059×**. [Script](partA/a2_02_lowercasing.py) · [Output](partA/results/A-02.txt) |
| **A-03** | Isolate Unicode NFC normalization. | NFC changed the combining-accent demonstration. It had zero measured effect on the supplied samples, so the corrected analysis retains it consistently. [Script](partA/a2_03_nfc.py) · [Small demo](partA/a2_03_nfc_demo.py) · [Output](partA/results/A-03.txt) |
| **A-04** | Compare two denominators on the same aligned messages and token counts. | The GPT-2 Hindi-to-English ratio was **6.34× per whitespace word** and **7.42× per matched message**. [Script](partA/a2_04_denominator.py) · [Output](partA/results/A-04.txt) · [Counts](partA/results/A-04-counts.csv) |
| **A-04b** | Split on ASCII hyphens for word counting, then test rewriting and re-encoding the text in a separate run. | The word-count-only test reused the original token counts. Replacing hyphens with spaces and collapsing whitespace changed English message 1 from **25 to 21 GPT-2 tokens**. [Script](partA/a2_04b_hyphen_sensitivity.py) · [Word-count-only output](partA/results/A-04b-word-count-only.txt) · [Re-encoded output](partA/results/A-04b.txt) |

The starter run reproduces the report’s number, but its samples compare different content. English line 1 describes March traffic at Bengaluru airport. Hindi line 1 says the speaker likes morning tea. Matching the line numbers would treat those as translations. A1 uses shared FLORES message IDs so that each language contributes a translation of the same source message. [English sample](partA/starter_kit/corpus_sample/eng_sample.txt) · [Hindi sample](partA/starter_kit/corpus_sample/hin_sample.txt) · [Original report](partA/starter_kit/REPORT_v0.md)

The starter script averages each line’s tokens-per-word ratio. A-04 pools token and word totals across the aligned corpus. To isolate the effect of switching denominators, compare **6.34× with 7.42× within A-04**. Comparing 5.89× directly with 7.42× also changes the dataset and aggregation rule.

### A3–A4 · Recompute fertility and make a routing recommendation

A five-tokenizer pilot on the 10-message development sample compared GPT-2, Sarvam-1, MuRIL, IndicBERT v2, and XLM-RoBERTa. The full comparison used **GPT-2 and IndicBERT v2**, yielding **8,096 encodings** across four languages. It applies NFC consistently, preserves original casing, and omits added special tokens and truncation.

| Language | GPT-2 tokens per matched message | IndicBERT v2 tokens per matched message |
| --- | ---: | ---: |
| English | 26.72 | 26.76 |
| Hindi | 198.31 | 31.29 |
| Kannada | 363.01 | 29.36 |
| Tamil | 415.19 | 28.10 |

**Tokens per matched message** is the headline measure for input budgeting. For each of the four languages, divide its total input tokens by the same 1,012 message IDs. For example, GPT-2 uses 200,688 ÷ 1,012 = **198.31 tokens per Hindi message**. Dividing by word count instead changes the denominator with the translation. The full results also include tokens per whitespace word, bytes per token, mean tokens per code point, and unknown-token coverage.

IndicBERT v2 is a masked-language-model tokenizer used here to measure input length. The routing memo recommends keeping current routing during a pilot of an Indic-aware **generative** model. Its production metric, **GPU-seconds per successful request**, accounts for generated replies, failed requests, and serving performance. [Routing memo](partA/memo.md)

[Pilot summary](partA/results/A-05-pilot-summary.csv) · [Pilot token IDs and pieces](partA/results/A-05-pilot-counts.csv) · [Pinned tokenizer revisions](partA/results/A-05-tokenizer-revisions.json) · [Full summary](partA/results/A-06-devtest-summary.csv) · [Per-message counts](partA/results/A-06-devtest-counts.csv)

## Part B · Serving capacity and goodput

Part B uses the supplied `bench/model_spec.md` and `bench/bench_log.csv` from the original starter ZIP. The benchmark serves FLM-4B-Instruct on one 24 GB NVIDIA L4. With decimal GB, the estimated cache budget is **24 × 0.92 − 8.40 − 1.60 = 12.08 GB** after the FP16 weights and runtime overhead. The written answers include the relevant rows and calculations.

| Task | Result |
| --- | --- |
| **B1 · KV-cache capacity** | **114,688 bytes per token** for FP16 keys and values across 28 layers and 8 KV heads. The estimated **12.08 GB** cache budget fits **25** full 4,096-token sequences. The benchmark showed zero preempted sequences at batch 24, then seven at batch 32. |
| **B2 · Throughput anomaly** | For 3,584 prompt tokens and 512 output tokens, reported throughput fell **13.9%** from batch 24 to 32 as peak cache use reached **97%**. A cap of **24 active long-context requests** is proposed to reduce cache pressure. |
| **B3 · Reply-token goodput** | The harness counts prompt and reply tokens together. Batch 24 produced **200.9 reply tokens/s**, calculated either from reply count and elapsed time or from the reply share of the reported rate. Batch 48 produced **162.3 reply tokens/s**. |
| **B4 · Confirmation metric** | Count distinct requests preempted because KV-cache allocation failed. The predicted cause-specific count is **about 7** for the 32-request run and **about 0** with the cap. The supplied log gives the total preempted sequences. Testing attribution and the cap requires a rerun. |

[Full calculations and benchmark evidence](partB/answers.md)

**Check the throughput figure from the source log.** In PowerShell, run the following from the folder containing the extracted starter kit’s `bench/` directory. The two columns below use different inputs from the batch-24 row and both round to **200.9 reply tokens/s**.

```powershell
$row = Import-Csv ./bench/bench_log.csv | Where-Object { $_.batch_size -eq '24' -and $_.prompt_len -eq '3584' }
$replyCount = [int]$row.num_requests * [int]$row.gen_len
$replyShare = [int]$row.gen_len / ([int]$row.prompt_len + [int]$row.gen_len)
[pscustomobject]@{
    FromElapsedTime = $replyCount / [double]$row.wall_clock_s
    FromReportedRate = [double]$row.reported_tok_s * $replyShare
}
```

Use `wall_clock_s` for the duration of the run. In this row, `e2e_ms_p95` is 69,221.3 ms (69.22 s), which exceeds the reported 61.16 s wall time. The starter spec does not explain the timing difference. The two goodput calculations above can be checked without assuming how the harness timed individual requests.

## Part C · Conversational replies in six languages

The memo compares **supervised fine-tuning**, a **small inference-time rewriter**, and **prompt engineering**. It recommends testing prompts first because a blind paired comparison can use the existing model and the available Hindi and Kannada reviewer. The day-one comparison tests a style instruction. A second round tests whether reviewer-written examples help.

The proposal continues testing a language after week one if it wins **at least 22 of 40** fresh comparisons and a new critical error has not recurred. Launch requires **at least 35 wins out of 50 separate held-out pairs with zero new critical meaning errors**, with ties included in the denominator. Hindi and Kannada qualify independently. The plan calls for automated checks in Tamil, Telugu, Bengali, and Marathi, with rollout contingent on qualified tone review.

[One-page decision memo](partC/memo.md)

## Reproduce Part A

The prepared corpora and recorded outputs are included. To rerun the audit, use **Python 3.11** from the repository root. PowerShell commands below use the pinned [analysis environment](partA/requirements-a3.txt). The smaller [baseline environment](partA/requirements-baseline.txt) is sufficient for A-00 and A2.

```powershell
py -3.11 -m venv .venv
& ./.venv/Scripts/python.exe -m pip install -r partA/requirements-a3.txt
$env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) '.venv/tiktoken-cache'

# A-00 · Original GPT-2 smoke run
& ./.venv/Scripts/python.exe -B partA/starter_kit/fertility.py --corpus eng=partA/starter_kit/corpus_sample/eng_sample.txt --corpus hin=partA/starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2

# A-06 · Full corrected comparison
& ./.venv/Scripts/python.exe -B partA/a3_01_tokenizer_pilot.py --cache-dir .venv/hf-tokenizers --split devtest
```

The first run needs internet access to populate the tokenizer caches. Once both caches are populated, add `--offline` to the A-06 command. To reproduce the five-tokenizer pilot, use `--split dev` and let the first pilot run populate its additional caches. The comparison script writes its summary and per-message CSVs to `partA/results/`. Exact commands for the remaining checks are in the [experiment notebook](NOTEBOOK.md). The [corpus notes](partA/data/README.md) show how to rebuild the prepared CSV from the source archive and document FLORES-200 attribution and its CC BY-SA 4.0 license.

**Reproduction check.** Both prepared corpora were rebuilt from the original archive. Both matched the committed CSVs byte-for-byte. The baseline and A2 reruns reproduced the recorded measurements, including both hyphen tests. Using cached tokenizer files, the [comparison script](partA/a3_01_tokenizer_pilot.py) also reproduced the pilot and full count and summary CSVs byte-for-byte (200 and 8,096 encodings, respectively).
