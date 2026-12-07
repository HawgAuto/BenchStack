# BenchStack — HawgAuto Local AI Inference Leaderboards

> **Reproducible local model + engine + accelerator benchmarks on AMD Strix Halo (`gfx1151` GPU + `XDNA2` Zero-GPU NPU) & CUDA workstations.**
> *Auto-generated from [`data/runs/`](data/runs/) · Latest run `2026-12-07` · [Open the interactive dashboard](https://hawgauto.github.io/BenchStack/)*

![BenchStack benchmark score atlas](docs/assets/score-atlas.svg)

Each benchmark lists the highest score first, with the model and configuration beside each bar. No blended overall score. Missing results are omitted, not zero; concurrency, judges and scoring denominators differ.

## Hardware Under Test (`hawg`)

- **Platform:** GMKtec EVO-X2 (AMD Strix Halo)
- **CPU:** AMD Ryzen AI Max+ 395 (16C/32T Zen 5, AVX-512)
- **iGPU:** AMD Radeon 8060S (RDNA 3.5, gfx1151, 40 CUs, unified LPDDR5X)
- **NPU:** AMD XDNA2 Ryzen AI NPU (32 AIE2P tiles, 50+ TOPS, zero GPU)
- **Memory:** 128 GB LPDDR5X-8000 unified memory (~123.5 GiB OS-visible, ~256 GB/s)
- **OS / Stack:** Ubuntu 24.04 LTS, ROCm 10 / HIP 7.15, Linux amdxdna

---

## Master Leaderboard — All Verified Local Model + Engine Combos

| Model + Quant | Engine | Accel | Mode | RAM | ToolEval ↑ | HumanEval+ ↑ | Hermes20 ↑ | AA-Omni ↑ | AA-LCR ↑ | TB2.1 S1 ↑ | AgentPerf ↑ |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **ERNIE-5.5-Flash (HTR v3)** | vLLM-HTR v0.3.0 / v0.3.1 | 🔴 GPU | B=1 Solo | 96 GiB | **94** (21.3m) | **96.95%** (58.4m) | **95.50** (13.6m) | **18.50** | **84.0%** | **62.50%** (5/8) | — |
| **LFM3-1.7B (HTR-SO4 v2 K5)** | HTR-xdna-server (Zero-GPU NPU) | 🟢 NPU | B=1 Solo | 2.2 GiB | — | — | — | — | — | — | — |
| **Qwen3.8-Flash-Next (HTR v0.2.5)** | vLLM-HTR v0.2.0 / v0.2.5 | 🔴 GPU | B=1 Solo | 86.3 GiB | **92** (26.1m) | **98.17%** (100.1m) | **100.0** (14.7m) | — | — | **50.00%** (4/8) | — |
| **Qwen4-35B-A3B (CiruHaloUltra Q8_0)** | hrx-loom 0.3.0 (fixed pool) | 🔴 GPU | B=1 Solo | 105 GiB | **92** (10.8m) | **90.85%** (39.8m) | **86.75** (9.7m) | — | — | — | **24.07 t/s** |
| **Qwen4-35B-A3B (CiruHaloUltra Q8_0)** | hrx-loom 0.3.0 (fixed pool) | 🔴 GPU | Batched (B=8/B=4 solo) + B=1 TB2.1 | 105 GiB | **87** (5.8m) | **89.63%** (52.6m) | **79.50** (19.7m) | **-31.17** | **73.0%** | **50.00%** (4/8) | — |
| **Qwen4-35B-A3B (HTR-SO4)** | HTR-xdna-server (Zero-GPU NPU) | 🟢 NPU | Batched (B=8/B=4) + B=1 TB2.1 | 30.3 GiB | **87** (4.5m) | **92.07%** (15.5m) | **88.75** (9.7m) | **-37.50** | **69.0%** | **62.50%** (5/8) | — |
| **Qwen4-35B-A3B (Halogen HT4)** | halogen-flash-server 0.22.2 | 🔴 GPU | Batched (B=8/B=4 co-gen) + B=1 TB2.1 | 42 GiB | **90** (3.3m) | **93.29%** (8.5m) | **91.75** (4.4m) | **-39.50** | **65.0%** | **57.14%** (4/7 scored (4/8)) | — |

---

## Qwen4-35B-A3B Engine Showdown (NPU vs Halogen vs CiruHaloUltra)

Exact same base model (`Qwen/Qwen4-35B-A3B`) evaluated with official Thinking Mode sampling (`temp=1.0, top_p=0.95, top_k=20, reasoning_effort="high"`) across competing local Strix Halo engines:

| Run ID | Engine & Quant | Accel | RAM | ToolEval | HumanEval+ | Hermes20 | AA-Omni (600Q) | AA-LCR (100K) | TB2.1 S1 (B=1) | Notes |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `qwen4-35b-gpu-ciruhaloultra-b1-clean` | hrx-loom 0.3.0 (fixed pool) · Q8_0 weights & PLE + BF16 mHC + MTP-3 | GPU | 105 GiB | **92** | **90.85%** | **86.75** | — | — | — | Clean-box B=1 Solo rerun with 600s timeout cap removed (HumanEval+ 3600s, Hermes20 unlimited) + AA-AgentPerf-L… |
| `qwen4-35b-gpu-ciruhaloultra-batched` | hrx-loom 0.3.0 (fixed pool) · Q8_0 weights & PLE + BF16 mHC + MTP-3 | GPU | 105 GiB | **87** | **89.63%** | **79.50** | **-31.17** | **73.0%** | **50.00%** (4/8) | 105 GiB fixed GTT pool (solo). Strongest Qwen4 long-context (AA-LCR 73.0%) and calibration (AA-Omni -31.17). T… |
| `qwen4-35b-gpu-halogen-ht4-batched` | halogen-flash-server 0.22.2 · HT4 (4-bit) | GPU | 42 GiB | **90** | **93.29%** | **91.75** | **-39.50** | **65.0%** | **57.14%** (4/7 scored (4/8)) | Benchmarks 1-5 ran co-resident alongside NPU SO4 (~177 tok/s E2E on AA-Omni B=8 while co-generating!). TB2.1 r… |
| `qwen4-35b-npu-htr-so4-w74-batched` | HTR-xdna-server (Zero-GPU NPU) · SO4-K5.0 backbone + SO4-K3.0 MoE + NVM | NPU | 30.3 GiB | **87** | **92.07%** | **88.75** | **-37.50** | **69.0%** | **62.50%** (5/8) | 100% Zero-GPU XDNA2 NPU serving! Beat GPU Halogen HT4 on AA-LCR (+4.0%), AA-Omniscience (+2.0 idx), and solo T… |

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
