# BenchStack — HawgAuto Local AI Inference Leaderboards

> **Reproducible local model + engine + accelerator benchmarks on AMD Strix Halo (`gfx1151` GPU + `XDNA2` Zero-GPU NPU) & CUDA workstations.**
> *Auto-generated from [`data/runs/`](data/runs/) · Latest run `2026-12-19` · [Open the interactive dashboard](https://hawgauto.github.io/BenchStack/)*

![BenchStack Full Ledger](docs/assets/full-ledger.svg?v=78838bde)

## Full Ledger — All Verified Local Model + Engine Combos

Matches the **Full Ledger** view on the [interactive dashboard](https://hawgauto.github.io/BenchStack/) — `★` marks the highest displayed score in each column (not a matched-condition winner; Model Mem = model + resident PLE weights only, excluding KV & PLE caches).

| Model + Quant | Engine | Accel | Mode | Model Mem | ToolEval ↑ | HumanEval+ ↑ | Hermes20 ↑ | AA-Omni ↑ | AA-LCR ↑ | TB2.1 S1 ↑ | AgentPerf ↑ |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **DeepSeek-V4.1-Flash-1214 (HTR-W1.1 K3Plus 3.125bpw)**<br><sub>HTR-W1.1 rdna24 (K3 w13 / K3-K4 w2 routed MoE 3.125 bpw, K4/K5 dense/head, lm4 Engram)</sub> | SGLang 1.0 + HTR-W1.1 Native Packed CUDA MoE (TP=4/EP=4)<br><sub>2026-12-19 · complete</sub> | 🔴 GPU | Batched (c=12-24) | 208.1 GiB | **93**<br><sub>129/138 (93.5%) · 5.0m</sub> | **95.73%**<br><sub>157/164 · 7.7m</sub> | **84**<br><sub>1680/2000 · 11.4m</sub> | **4**<br><sub>49.83% acc / 91.36% hall · 84.5m</sub> | ★ **85%**<br><sub>85/100 · 37.3m</sub> | **62.5%**<br><sub>5/8 · 40.0m</sub> | — |
| **DeepSeek-V4.1-Flash-1214 (Maya-XS)**<br><sub>Maya-XS (~1.6b experts, Q6_K Engram, DSpark-2b)</sub> | Project Maya v1.2.18 (maya-ds4)<br><sub>2026-12-15 · complete</sub> | 🔴 GPU | B=1 Solo | 121.6 GiB | **91**<br><sub>126/138 (91.3%) · 8.0m</sub> | ★ **98.17%**<br><sub>161/164 · 34.6m</sub> | **89.75**<br><sub>1795/2000 · 5.6m</sub> | **-14.5** | **36%**<br><sub>36/100 · 139.3m</sub> | ★ **87.5%**<br><sub>7/8 · 92.3m</sub> | **54.22 t/s**<br><sub>E2E 59.55 t/s · TTFT p50 21ms · 168/168 turns · recorded · 4.3m</sub> |
| **DeepSeek-V4.1-Flash-1214 (HTR-W1.1 1.65bpw)**<br><sub>HTR-W1.1 rdna24 (1.645 bpw routed MoE: 14 Fisher-hot layers boosted, K4/K5 dense/head, lm4 Engram)</sub> | SGLang 1.0 + HTR-W1.1 Native Packed CUDA MoE (TP=2/EP=2)<br><sub>2026-12-19 · complete</sub> | 🔴 GPU | Batched (c=12-24) | 114.4 GiB | **91**<br><sub>125/138 (90.6%) · 5.4m</sub> | **95.73%**<br><sub>157/164 · 11.4m</sub> | **89.25**<br><sub>1785/2000 · 5.4m</sub> | **-17.5**<br><sub>37% acc / 86.51% hall · 129.5m</sub> | **84%**<br><sub>84/100 · 44.9m</sub> | **75%**<br><sub>6/8 · 101.9m</sub> | — |
| **DeepSeek-V4.1-Flash-1214 (HTR-W1.1 1.55bpw v1)**<br><sub>HTR-W1.1 rdna24 (~1.55 bpw routed MoE, K4/K5 dense/head, lm4 Engram)</sub> | SGLang 1.0 + HTR-W1.1 Native Packed CUDA MoE<br><sub>2026-12-18 · partial</sub> | 🔴 GPU | Batched (c=16-24) | 108.5 GiB | **91**<br><sub>125/138 (90.6%) · 5.7m</sub> | **95.12%**<br><sub>156/164 · 11.4m</sub> | — | **-16.33**<br><sub>36.17% acc / 82.25% hall · 96.4m</sub> | **82%**<br><sub>82/100 · 32.2m</sub> | **62.5%**<br><sub>5/8 · 94.3m</sub> | — |
| **DeepSeek-V4.1-Flash-1214 (HTR-W1.1 1.55bpw v2)**<br><sub>HTR-W1.1 rdna24 (1.552 bpw routed MoE: 14 hot layers boosted / 11 quiet trimmed, K4/K5 dense/head, lm4 Engram)</sub> | SGLang 1.0 + HTR-W1.1 Native Packed CUDA MoE (TP=2/EP=2)<br><sub>2026-12-19 · complete</sub> | 🔴 GPU | Batched (c=12-24) | 108.5 GiB | **89**<br><sub>123/138 (89.1%) · 5.2m</sub> | **94.51%**<br><sub>155/164 · 11.4m</sub> | **92.5**<br><sub>1850/2000 · 5.2m</sub> | **-15.4**<br><sub>38.29% acc / 86.99% hall · 156.4m</sub> | **83%**<br><sub>83/100 · 51.9m</sub> | **75%**<br><sub>6/8 · 56.2m</sub> | — |
| **ERNIE-5.5-Flash (HTR v3)**<br><sub>HTR v3 + 1M NVFP4 KV + DSpark-5</sub> | vLLM-HTR v0.3.0 / v0.3.1<br><sub>2026-12-01 · complete</sub> | 🔴 GPU | B=1 Solo | 107 GiB | ★ **94**<br><sub>130/138 (94.20%) · 21.3m</sub> | **96.95%**<br><sub>159/164 · 58.4m</sub> | **95.5**<br><sub>1910/2000 · 13.6m</sub> | ★ **16.17**<br><sub>43.67% acc / 48.82% hall · 95.7m</sub> | ★ **85%**<br><sub>85/100 · 181.4m</sub> | **62.5%**<br><sub>5/8 · 105.0m</sub> | **38.75 t/s**<br><sub>E2E 16.58 t/s · TTFT p50 2368ms · 168/168 turns · recorded · 15.0m</sub> |
| **Qwen3.8-Flash-Next (HTR v0.2.5)**<br><sub>HTR 5-Core + MTP-3</sub> | vLLM-HTR v0.2.0 / v0.2.5<br><sub>2026-11-24 · partial</sub> | 🔴 GPU | B=1 Solo | 86.3 GiB | **92**<br><sub>127/138 (92.03%) · 26.1m</sub> | ★ **98.17%**<br><sub>161/164 · 100.1m</sub> | ★ **100**<br><sub>2000/2000 · 14.7m</sub> | — | — | **50%**<br><sub>4/8 · 215.3m</sub> | — |
| **Qwen4-35B-A3B (CiruHaloUltra Q8_0)**<br><sub>Q8_0 weights & PLE + BF16 mHC + MTP-3</sub> | hrx-loom 0.3.0 (fixed pool)<br><sub>2026-12-07 · complete</sub> | 🔴 GPU | B=1 Solo | 58 GiB | **92**<br><sub>125/138 (90.58%) · 10.8m</sub> | **93.9%**<br><sub>154/164 · 39.8m</sub> | **86.75**<br><sub>1735/2000 · 9.7m</sub> | **2.33**<br><sub>19.33% acc / 21.07% hall · 73.3m</sub> | **84%**<br><sub>84/100 · 110.8m</sub> | **50%**<br><sub>4/8 · 225.8m</sub> | **24.07 t/s**<br><sub>E2E 19.21 t/s · TTFT p50 10ms · 168/168 turns · recorded · 15.1m</sub> |
| **Qwen4-35B-A3B (Ciru MASTERCLASS v5.2)**<br><sub>G4/G3-vperm-Tier + Q8_0 PLE + MTP-foundry-g4</sub> | hrx-loom 0.3.0 (elastic pool)<br><sub>2026-12-08 · complete</sub> | 🔴 GPU | B=1 Solo | 39.7 GiB | **91**<br><sub>124/138 (89.86%) · 5.8m</sub> | **89.63%**<br><sub>147/164 · 16.6m</sub> | **91.5**<br><sub>1830/2000 · 7.3m</sub> | **2.83**<br><sub>19.83% acc / 21.21% hall · 93.8m</sub> | **75%**<br><sub>75/100 · 69.7m</sub> | **62.5%**<br><sub>5/8 · 170.7m</sub> | **19.55 t/s**<br><sub>E2E 19.00 t/s · TTFT p50 11ms · 168/168 turns · recorded · 13.0m</sub> |
| **Qwen4-35B-A3B (RadixArk NVFP4 · Atlas)**<br><sub>NVFP4 + BF16 lm_head + FP8 GDN + INT8 mHC + MTP K=2</sub> | Atlas-Inf/atlas (strix-hip)<br><sub>2026-12-07 · partial</sub> | 🔴 GPU | B=1 Solo | 37.5 GiB | **93**<br><sub>128/138 (92.75%) · 20.9m</sub> | **95.12%**<br><sub>156/164 · 31.2m</sub> | **83.5**<br><sub>1670/2000 · 14.1m</sub> | **3.83**<br><sub>19.83% acc / 19.96% hall · 243.7m</sub> | **83%**<br><sub>83/100 · 161.8m</sub> | — | **38.52 t/s**<br><sub>E2E 10.41 t/s · TTFT p50 6147ms · 168/168 turns · recorded · 29.2m</sub> |
| **Qwen4-35B-A3B (Halogen 0.22.3 HT4)**<br><sub>HT4 (4-bit, 512K KV pool)</sub> | halogen-flash-server 0.22.3<br><sub>2026-12-07 · complete</sub> | 🔴 GPU | B=1 Solo | 18 GiB | **93**<br><sub>129/138 (93.48%) · 6.5m</sub> | **92.68%**<br><sub>152/164 · 13.3m</sub> | **86.75**<br><sub>1735/2000 · 8.4m</sub> | **2**<br><sub>22.67% acc / 26.72% hall · 59.1m</sub> | **73%**<br><sub>73/100 · 44.7m</sub> | **62.5%**<br><sub>5/8 · 195.0m</sub> | ★ **79.14 t/s**<br><sub>E2E 56.59 t/s · TTFT p50 332ms · 168/168 turns · recorded · 4.3m</sub> |
| **Qwen4-35B-A3B (HTR-SO4 · 1207 MTP)**<br><sub>SO4-K5.0 backbone + SO4-K3.0 MoE + NVMe PLE + 1207 Calibrated MTP</sub> | HTR-xdna-server (Zero-GPU NPU)<br><sub>2026-12-07 · complete</sub> | 🟢 NPU | B=1 Solo | 14.9 GiB | **90**<br><sub>122/138 (88.41%) · 10.7m</sub> | **92.68%**<br><sub>152/164 · 30.2m</sub> | **90.25**<br><sub>1805/2000 · 10.4m</sub> | **-4.5**<br><sub>18.17% acc / 27.7% hall · 94.8m</sub> | **81%**<br><sub>81/100 · 144.0m</sub> | **62.5%**<br><sub>5/8 · 239.6m</sub> | **35.37 t/s**<br><sub>E2E 24.59 t/s · TTFT p50 838ms · 168/168 turns · recorded · 10.5m</sub> |
| **LFM3-1.7B (HTR-SO4 v2 K5)**<br><sub>SO4-K5.0 (5.00 BPW, v2 calibrated) + DSpark-SO4-K5 + M=8 N-gram</sub> | HTR-xdna-server (Zero-GPU NPU)<br><sub>2026-12-08 · partial</sub> | 🟢 NPU | B=1 Solo | 1.7 GiB | **86**<br><sub>117/138 (84.78%) · 34.5m</sub> | **93.29%**<br><sub>153/164 · 174.1m</sub> | **85.5**<br><sub>1710/2000 · 15.1m</sub> | **1.5**<br><sub>4.83% acc / 3.5% hall · 288.2m</sub> | — | — | **16.33 t/s**<br><sub>E2E 15.00 t/s · TTFT p50 806ms · 168/168 turns · recorded · 23.1m</sub> |

---

<details>
<summary><strong>View Ranked Bar-Chart Score Atlas (per-suite charts)</strong></summary>

![BenchStack benchmark score atlas](docs/assets/score-atlas.svg?v=cdfd9f72)

Each benchmark lists the highest score first, with the model and configuration beside each bar. No blended overall score. Missing results are omitted, not zero; concurrency, judges and scoring denominators differ.

</details>

---

## Hardware Under Test (`hawg`)

- **Platform:** GMKtec EVO-X2 (AMD Strix Halo)
- **CPU:** AMD Ryzen AI Max+ 395 (16C/32T Zen 5, AVX-512)
- **iGPU:** AMD Radeon 8060S (RDNA 3.5, gfx1151, 40 CUs, unified LPDDR5X)
- **NPU:** AMD XDNA2 Ryzen AI NPU (32 AIE2P tiles, 50+ TOPS, zero GPU)
- **Memory:** 128 GB LPDDR5X-8000 unified memory (~123.5 GiB OS-visible, ~256 GB/s)
- **OS / Stack:** Ubuntu 24.04 LTS, ROCm 10 / HIP 7.15, Linux amdxdna

---

## Qwen4-35B-A3B Engine Showdown (NPU vs Halogen vs CiruHaloUltra vs Atlas NVFP4)

Exact same base model (`Qwen/Qwen4-35B-A3B`) evaluated with official Thinking Mode sampling (`temp=1.0, top_p=0.95, top_k=20, reasoning_effort="high"`) across competing local Strix Halo engines:

| Run ID | Engine & Quant | Accel | Model Mem | ToolEval | HumanEval+ | Hermes20 | AA-Omni (600Q) | AA-LCR (100K) | TB2.1 S1 (B=1) | AgentPerf (B=1) | Notes |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `qwen4-35b-gpu-ciruhaloultra-b1-clean` | hrx-loom 0.3.0 (fixed pool) · Q8_0 weights & PLE + BF16 mHC + MTP-3 | GPU | 58 GiB | **92** | **93.90%** | **86.75** | **2.33** | **84.0%** | **50.00%** (4/8) | **24.07 t/s** | 105 GiB fixed GTT pool (100% solo). ToolEval (92), HumanEval+ (90.85%), HermesAgent-20 (86.75), AA-AgentPerf (… |
| `qwen4-35b-gpu-ciru-masterclass-v52-b1-clean` | hrx-loom 0.3.0 (elastic pool) · G4/G3-vperm-Tier + Q8_0 PLE + MTP-foundr | GPU | 39.7 GiB | **91** | **89.63%** | **91.50** | **2.83** | **75.0%** | **62.50%** (5/8) | **19.55 t/s** | Clean-box B=1 Solo run using ciruai README preset (vision-mtp-1m-c8, elastic 110 GB pool, completion_spin_ns=4… |
| `qwen4-35b-gpu-radixark-nvfp4-atlas-b1-clean` | Atlas-Inf/atlas (strix-hip) · NVFP4 + BF16 lm_head + FP8 GDN + INT8 mH | GPU | 37.5 GiB | **93** | **95.12%** | **83.50** | **3.83** | **83.0%** | — | **38.52 t/s** | Clean-box B=1 Solo on Atlas-Inf/atlas (RadixArk/Qwen4-35B-A3B-NVFP4, default ultra-quality recipe: BF16 lm_hea… |
| `qwen4-35b-gpu-halogen-0223-b1-clean` | halogen-flash-server 0.22.3 · HT4 (4-bit, 512K KV pool) | GPU | 18 GiB | **93** | **92.68%** | **86.75** | **2.00** | **73.0%** | **62.50%** (5/8) | **79.14 t/s** | Clean-box B=1 Solo on halogen-flash-server:0.22.3 (21.9 GiB measured GTT, no co-gen, no 600s cap): ToolEval 93… |
| `qwen4-35b-npu-htr-so4-1207mtp-b1-clean` | HTR-xdna-server (Zero-GPU NPU) · SO4-K5.0 backbone + SO4-K3.0 MoE + NVMe  | NPU | 14.9 GiB | **90** | **92.68%** | **90.25** | **-4.50** | **81.0%** | **62.50%** (5/8) | **35.37 t/s** | 100% Zero-GPU XDNA2 NPU Clean B=1 Solo with brand-new 1207 calibrated MTP head (68.98% native MTP accept, 2.88… |

---

## Thinking-OFF vs. Thinking-ON `HumanEval+ 164` Parity (`temp=0.7, top_p=0.8, top_k=20, pp=1.5`)

Matched non-thinking Qwen4 Instruct sampling (`thinking=OFF, temp=0.7, top_p=0.8, top_k=20, presence_penalty=1.5`, Clean `B=1` Solo) tracked separately from the official Thinking-ON ledger above:

![HumanEval+ 164 Thinking-OFF Parity](docs/assets/nothink-humaneval.svg?v=a3f9b4f0)

| Model + Engine | Accel | Model Mem | Thinking-OFF ↑ | Off Time | Out Tok | Thinking-ON | On Time | Δ Score | Speedup |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Qwen4-35B-A3B (Halogen 0.22.3 HT4)**<br><sub>halogen-flash-server 0.22.3</sub> | GPU | 18 GiB | **89.63%** (147/164) | 5.1m | 33,738 | 92.68% (152/164) | 13.3m | -3.05% | **2.6×** |
| **Qwen4-35B-A3B (CiruHaloUltra Q8_0)**<br><sub>hrx-loom 0.3.0 (fixed pool)</sub> | GPU | 58 GiB | **89.63%** (147/164) | 8.8m | 34,242 | 93.90% (154/164) | 39.8m | -4.27% | **4.5×** |
| **Qwen4-35B-A3B (Ciru MASTERCLASS v5.2)**<br><sub>hrx-loom 0.3.0 (elastic pool)</sub> | GPU | 39.7 GiB | **89.02%** (146/164) | 5.9m | 34,352 | 89.63% (147/164) | 16.6m | -0.61% | **2.8×** |
| **Qwen4-35B-A3B (RadixArk NVFP4 · Atlas)**<br><sub>Atlas-Inf/atlas (strix-hip)</sub> | GPU | 37.5 GiB | **87.80%** (144/164) | 11.8m | 29,585 | 95.12% (156/164) | 31.2m | -7.32% | **2.6×** |

---

## Benchmark Suite Definitions

| Benchmark | Metric | Description |
|---|---|---|
| **ToolEval Standard-69** | `native_final_score` (/ 100) | 69-scenario multi-turn tool-calling evaluation (138 max raw points, deterministic harness). |
| **HumanEval+ 164** | `pass_rate_pct` (%) | Repaired 164-task HumanEval+ code-execution benchmark in isolated Docker sandbox (pass@1). |
| **HermesAgent-20** | `mean_score` (/ 100) | 20-scenario end-to-end Hermes coding/memory/tool agent benchmark (local-v3 verifier, 2000 max points). |
| **AA-Omniscience 600** | `omniscience_index` (idx) | Artificial Analysis Omniscience-Public (600Q knowledge & calibration index = 100*(correct-incorrect)/total). |
| **AA-LCR 100** | `accuracy_pct` (%) | Artificial Analysis Long Context Reasoning (100Q across 30 ~100K-token document packs). |
| **TB2.1 Shard 1** | `accuracy_pct` (%) | Terminal-Bench 2.1 Shard 1 (8 containerized real-world systems/engineering tasks, Terminus-2 agent, B=1 solo). |
| **AA-AgentPerf-Local** | `output_tps` (tok/s) | Artificial Analysis AgentPerf-Local (agentperf-default-v1 multi-turn agentic serving throughput & TTFT). |

## Updating the Leaderboards

Add or update a JSON file in `data/runs/` (or run `python3 scripts/ingest_campaign.py ...`), then regenerate `README.md`, `docs/index.html`, and the README SVG atlas:

```bash
python3 scripts/build_leaderboards.py
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```
