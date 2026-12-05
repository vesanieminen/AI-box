# Strata benchmarks on dual RTX 3090s

[Qwen3.8 Flash Next](#qwen38-flash-next) · [Qwen4 35B-A3B Q4 XL](#qwen4-35b-a3b-q4-xl-parallel-serving)

## Qwen3.8 Flash Next

Measured on **2 × RTX 3090 24 GiB**, a **Ryzen 7 5800X**, and **128 GB RAM** on
December 2–3, 2026. All routes ran through llama-swap with **Strata 0.2.24**,
CUDA 13 Qwen engine **0.1.72**, and both GPUs at **PCIe Gen4 ×8** under load.
See the [hardware record](../ai-hardware.md) and
[model routes and restore guide](../../system/local-ai/strata-0.2.24.md).

[Load and expert memory](#load-and-expert-memory) · [Single-request speed](#single-request-speed) ·
[Parallel 2 speed](#parallel-2-speed) · [32K comparison](#32k-context) ·
[Method](#method)

- **UD-IQ3_XXS** led solo decode with 150.6 tok/s on 1K prompts and
  150.4 tok/s on 8K prompts.
- **UD-Q4_K_XL** was the largest quant to keep its full expert arena in RAM.
  Its single-request route reached 117.0 tok/s at 8K.
- **UD-IQ3_XXS Parallel 2** led the two-request check at 126.0 tok/s combined.
- For the **SSD-backed quants**, median time to first token at 8K was 35.30 s
  for UD-Q5_K_XL, 47.21 s for UD-Q6_K_XL, and 59.10 s for Q8_0.

## Load and expert memory

Load time is the duration of a successful llama-swap readiness request when
switching models.

The memory columns describe expert storage. The RAM arena and VRAM cache can
hold copies of the same experts. Total memory use also includes the embedding
table, KV cache, vision encoder, and other buffers. The SSD column estimates
the remaining expert tier from the prefill plan.

### Single-request profiles

Prompt read and decode are medians from the three December 3 runs with
approximately 1,024 input tokens and 512 output tokens each. Prompt-read
time is Strata's prefill duration. Load and expert-memory figures are from
the December 2 readiness checks.

| Quantization | Load | 1K prompt read (s) | 1K decode (tok/s) | RAM experts (GiB) | VRAM expert cache (GiB) | SSD expert tier (GiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| IQ3_S | 52 s | 0.664 | 143.5 | 46.8 | 33.0 | — |
| Swift 1.5 IQ3_S | 54 s | 0.714 | 137.3 | 46.8 | 33.0 | — |
| UD-IQ3_XXS | 51 s | 0.664 | 150.6 | 46.8 | 31.9 | — |
| UD-Q3_K_XL | 44 s | 0.796 | 141.2 | 52.3 | 31.8 | — |
| UD-IQ4_XS | 64 s | 0.905 | 131.5 | 55.4 | 31.5 | — |
| UD-IQ4_XS v3.1 | 63 s | 0.972 | 130.5 | 56.2 | 31.8 | — |
| UD-Q4_K_XL | 67 s | 1.382 | 103.7 | 71.7 | 31.2 | — |
| UD-Q5_K_XL | 90 s | 19.762 | 22.9 | 57.0 | 31.5 | 9.6 |
| UD-Q6_K_XL | 89 s | 30.060 | 11.7 | 57.2 | 31.5 | 19.6 |
| Q8_0 | 92 s | 38.166 | 9.2 | 56.6 | 31.3 | 38.1 |

### Parallel 2 profiles

All six profiles load the full expert arena in RAM. The two slots use VRAM
that would otherwise be available for the expert cache. Prompt read and
decode are medians from the three December 3 runs with one active request,
approximately 1,024 input tokens, and 512 output tokens each. Load and
expert-memory figures are from the December 2 readiness checks.

| Quantization | Load | 1K prompt read (s) | 1K decode (tok/s) | RAM experts (GiB) | VRAM expert cache (GiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| IQ3_S | 33 s | 1.453 | 134.7 | 46.8 | 25.6 |
| UD-IQ3_XXS | 41 s | 1.515 | 139.7 | 46.8 | 24.5 |
| UD-Q3_K_XL | 42 s | 2.316 | 127.4 | 52.3 | 24.4 |
| UD-IQ4_XS | 49 s | 2.131 | 115.9 | 55.4 | 24.0 |
| UD-IQ4_XS v3.1 | 49 s | 2.128 | 121.1 | 56.2 | 24.4 |
| UD-Q4_K_XL | 53 s | 3.195 | 93.3 | 71.7 | 23.7 |

## Single-request speed

One active request on each single-slot route. Each cell is the median of
three prompts with 512 generated tokens per prompt. Prefill and decode are in
**tokens/s**. TTFT is client time to first token in **seconds**.

| Quantization | 1K prefill | 1K decode | 1K TTFT | 8K prefill | 8K decode | 8K TTFT |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| IQ3_S | 1,542.6 | 143.5 | 0.68 | 2,696.1 | 142.1 | 3.06 |
| Swift 1.5 IQ3_S | 1,435.0 | 137.3 | 0.73 | 2,687.6 | 138.6 | 3.07 |
| UD-IQ3_XXS | 1,542.6 | **150.6** | 0.68 | 2,668.3 | **150.4** | 3.09 |
| UD-Q3_K_XL | 1,286.3 | 141.2 | 0.81 | 2,542.4 | 142.3 | 3.25 |
| UD-IQ4_XS | 1,131.4 | 131.5 | 0.92 | 2,305.0 | 140.4 | 3.58 |
| UD-IQ4_XS v3.1 | 1,052.0 | 130.5 | 0.99 | 1,941.6 | 142.8 | 4.25 |
| UD-Q4_K_XL | 740.8 | 103.7 | 1.40 | 1,663.0 | 117.0 | 4.96 |
| UD-Q5_K_XL | 51.8 | 22.9 | 19.84 | 232.9 | 24.0 | 35.30 |
| UD-Q6_K_XL | 34.1 | 11.7 | 30.18 | 174.1 | 13.3 | 47.21 |
| Q8_0 | 26.8 | 9.2 | 38.36 | 139.0 | 8.9 | 59.10 |

## Parallel 2 speed

### One active request

Both slots were configured and one request was active. These runs used the
same prompts as the single-request profiles. Each cell is the median of three
prompts with 512 generated tokens per prompt. Rates are in **tokens/s** and
TTFT is in **seconds**.

| Quantization | 1K prefill | 1K decode | 1K TTFT | 8K prefill | 8K decode | 8K TTFT |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| IQ3_S | 704.1 | 134.7 | 1.47 | 2,533.7 | 139.6 | 3.26 |
| UD-IQ3_XXS | 676.0 | **139.7** | 1.53 | 2,494.7 | **143.2** | 3.31 |
| UD-Q3_K_XL | 442.2 | 127.4 | 2.33 | 1,430.1 | 133.2 | 5.76 |
| UD-IQ4_XS | 480.4 | 115.9 | 2.15 | 2,017.6 | 126.3 | 4.09 |
| UD-IQ4_XS v3.1 | 481.2 | 121.1 | 2.15 | 2,042.3 | 123.8 | 4.04 |
| UD-Q4_K_XL | 320.5 | 93.3 | 3.23 | 1,507.4 | 93.1 | 5.47 |

### Two overlapping requests

Each route served one pair of 46-token prompts and generated 512 tokens per
request. The second started after the first began streaming. Strata reported
two decoding slots on every route. The combined rate is 1,024 output tokens
divided by elapsed time from the first request start to the last response
finish, including prompt processing.

| Quantization | Combined throughput (tok/s) |
| --- | ---: |
| IQ3_S | 116.0 |
| UD-IQ3_XXS | **126.0** |
| UD-Q3_K_XL | 102.4 |
| UD-IQ4_XS | 94.5 |
| UD-IQ4_XS v3.1 | 92.1 |
| UD-Q4_K_XL | 66.1 |

## 32K context

UD-Q4_K_XL ran three matching 32K prompts per route with one active request and
512 output tokens each. The single-slot route decoded about 24% faster at the
median.

| UD-Q4_K_XL profile | Median prefill (tok/s) | Median decode (tok/s) | Decode range (tok/s) | Median TTFT (s) |
| --- | ---: | ---: | ---: | ---: |
| Single-request | 2,761.7 | 114.8 | 107.4–118.1 | 11.91 |
| Parallel 2 | 2,484.1 | 92.6 | 90.8–93.4 | 13.26 |

## Method

- **December 2 load and concurrency checks.** Load durations came from
  llama-swap request timing. Expert memory came from Strata metrics and
  startup plans.
  Load measurements include the model switch and readiness polling, with the
  OS file cache in its existing state.
- **December 3 solo sweep.** The 63 single-slot and 39 Parallel 2 trials used
  three matched Python code-review prompts per input size, after a warm-up
  per route. The rendered lengths were 1,023–1,024, 8,192, and 32,767–32,768
  tokens. Each measured request generated 512 output tokens at temperature
  zero with thinking disabled and zero prefix reuse. Strata metrics and
  streamed timing fields agreed for each run. The same 39 prompt hashes
  were verified across the comparable single-slot and Parallel 2 runs.
- **Serving settings.** All profiles used a configured 262,144-token context,
  INT8 KV cache, MTP4, GPU vision enabled, and RAM-locked per-layer embeddings.
  The text tests covered up to 32K input tokens. Full 256K occupancy,
  extended load, and comparative answer quality remain unmeasured.

## Qwen4 35B-A3B Q4 XL parallel serving

Measured on December 5, 2026 on the same dual RTX 3090 system. The Unsloth
UD-Q4_K_XL profiles ran through llama-swap on Strata 0.2.26 with CUDA 13 engine
0.1.74, INT8 KV, pipelined concurrency, and MTP with up to two draft tokens.
Both profiles reported all 10,240 expert slots in VRAM. See the [Qwen4 route
and restore guide](../../system/local-ai/strata-0.2.26.md).

| Profile | Configured context per slot | Peak concurrent decoding | Output tokens per request | Combined output (tok/s) |
| --- | ---: | ---: | ---: | ---: |
| Parallel 2 | 524,288 | 2 | 480 | 262.9 |
| Parallel 4 | 524,288 | 4 | 480 | 379.5 |

Each profile ran one burst of simultaneous streaming requests for programming
tips, with one language per request, temperature zero, and thinking disabled.
Combined throughput is total output tokens divided by elapsed time from
releasing the requests together to receiving the last completed response.
That interval includes prompt processing. Strata monitor metrics confirmed
that all configured slots decoded concurrently. Concurrent requests near the
context limit remain untested.
