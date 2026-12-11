# Part B · Capacity reconciliation

## B1 · KV-cache capacity

### Bytes per token

The model spec gives 28 layers, 8 KV heads per layer, and 128 numbers per head for each key and each value. FP16 uses 2 bytes per number. The 24 query heads share the 8 KV heads under grouped-query attention.

```text
28 layers × 8 KV heads/layer × 128 numbers/head × 2 (key and value)
× 2 bytes/number = 114,688 bytes/token = 112 KiB/token
```

B1(a) · KV-cache bytes per token
Start with one token in one layer. Think of it as one position in The sky is, such as  is. How much space does the model need to save that position’s keys and values?
1. One KV head stores 128 key numbers and 128 value numbers. That’s 128 + 128 = 256 numbers. The 128 comes from the head dimension.
2. Each number takes 2 bytes in FP16. So one KV head uses 256 × 2 = 512 bytes for that token.
3. Each layer has 8 KV heads. So one layer uses 512 × 8 = 4,096 bytes for that token. The model’s 24 query heads share those 8 KV heads, and the cache stores the keys and values.
4. The model has 28 layers. Each layer saves its own keys and values, so 4,096 × 28 = 114,688 bytes for one token across the whole model.
2 (key and value) × 128 (numbers per vector) × 2 (bytes per number)
× 8 (KV heads per layer) × 28 (layers) = 114,688 bytes per token
That’s 112 KiB per token, since 114,688 ÷ 1,024 = 112




### Concurrent 4,096-token sequences

Treat the spec's GB figures as decimal (1 GB = 10⁹ bytes). The configured GPU memory budget is 24 GB × 0.92 = 22.08 GB. FP16 weights use 4.2 billion × 2 bytes = 8.40 GB. Subtract the weights and the assumed 1.60 GB of runtime overhead to get an estimated **12.08 GB** for KV cache.

```text
Bytes per full sequence = 4,096 × 114,688 = 469,762,048 bytes
Estimated capacity      = floor(12,080,000,000 / 469,762,048)
                        = floor(25.715…) = 25 full sequences
```

### Check against the benchmark

The long-context rows in the starter kit's `bench/bench_log.csv` use 3,584 prompt tokens and 512 generated tokens per request.

| Batch size | Peak KV-cache utilization | Sequences preempted at least once |
|---:|---:|---:|
| 16 | 62% | 0 |
| 24 | 93% | 0 |
| 32 | 97% | 7 |
| 48 | 97% | 23 |

At batch 24, the predicted full-length footprint is 24 × 469,762,048 bytes ≈ 11.27 GB, or 93.3% of the estimated budget. The log records 93% peak utilization with zero preemptions. At batch 32, holding every full-length cache simultaneously would require about 15.03 GB. The log records seven preempted sequences. These observations support the estimate. The sweep first shows preemption at batch 32 and has no measurement at batch 25.

## B2 · Throughput drops under KV-cache pressure

For the 3,584-token prompt and 512-token reply workload, `reported_tok_s` rises from batch 16 to 24, then falls by 13.9% at batch 32 and by 19.2% at batch 48 relative to batch 24. Each request has the same token lengths, so these relative drops also apply to output-only throughput.

| Batch size | `reported_tok_s` | `wall_clock_s` | Peak `kv_cache_util` | `preempted_seqs` |
|---:|---:|---:|---:|---:|
| 16 | 1,311.4 | 49.97 | 62% | 0 |
| 24 | 1,607.4 | 61.16 | 93% | 0 |
| 32 | 1,384.0 | 94.71 | 97% | 7 |
| 48 | 1,298.5 | 151.41 | 97% | 23 |

B1 estimates room for 25 full-length caches. The batch-24 run stayed within that budget. Batches 32 and 48 exceeded it as their sequences grew, and the scheduler preempted requests under cache pressure. Paused requests lose decode time, and resuming them can add work to restore or rebuild their caches. Run time grows faster than the number of requests, so throughput drops.

**Proposed change.** Cap active long-context requests at 24 per GPU and queue the excess. For 32 simultaneous arrivals, admit 24 and queue 8 until slots open. The full-length cache footprint of the active requests would be about 11.27 GB, or 93.3% of the estimated budget. Predict **about zero KV-pressure preemptions**, down from seven preempted sequences in the original batch-32 run, under the same workload and memory configuration. Rerun all 32 requests together and include queue time in the latency and throughput measurements.

## B3 · Reply-token goodput

The misread column is `reported_tok_s`. It counts both prompt and generated tokens per second. At batch 24 with a long prompt, the combined rate is 24 × (3,584 + 512) ÷ 61.16 ≈ 1,607.3 tokens/s, close to the logged 1,607.4 given the displayed precision. Goodput here counts only generated reply tokens per second across the run.

1. **Count output tokens directly.** The 24 requests generated 24 × 512 = 12,288 reply tokens. Divide by the 61.16 s wall time to get **200.9 reply tokens/s**.
2. **Take the output share of the reported rate.** Reply tokens account for 512 ÷ (3,584 + 512) = 1/8 of the combined token count. Multiply 1,607.4 by 1/8 to get **200.9 reply tokens/s** at the displayed precision.

**What the report should have said.** At batch 16, the short-prompt workload delivered about 294.5 reply tokens/s (16 × 256 ÷ 13.91), and the long-prompt workload delivered about 163.9 (16 × 512 ÷ 49.97). The long workload had a higher combined rate while generating fewer reply tokens per second. The runs also used different reply lengths, so this comparison alone cannot establish the effect of prompt length on GPU utilization. For the long-prompt workload, the best tested reply goodput was about **201 reply tokens/s per L4 at batch 24**. The measured batch-48 run delivered about **162.3 reply tokens/s** (48 × 512 ÷ 151.41), with 23 preempted sequences. Use the measured goodput at the relevant load for capacity planning. The projected 3,200 tokens/s came from linearly extrapolating a combined rate beyond the observed peak.

## B4 · Confirm the preemption cause

Measure the number of distinct requests preempted at least once because the scheduler could not allocate a GPU KV-cache block. Count each request once even if it is preempted multiple times. For 32 simultaneous requests with 3,584 prompt tokens and 512 generated tokens each, expect about **7** before the cap, consistent with the seven preempted sequences of any cause in the benchmark log. Expect about **0** with the 24-active-request cap under the same workload. If few of the seven original preemptions are attributed to KV-cache allocation, that weakens the proposed B2 explanation.
