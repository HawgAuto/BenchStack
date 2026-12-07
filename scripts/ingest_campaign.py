#!/usr/bin/env python3
"""Ingest benchmark SUMMARY.json / agentperf summary.json from a campaign dir into data/runs/<run_id>.json and rebuild leaderboards."""
import argparse, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--campaign-dir", required=True)
    ap.add_argument("--model-name")
    ap.add_argument("--model-family")
    ap.add_argument("--engine")
    ap.add_argument("--quantization")
    ap.add_argument("--accelerator")
    ap.add_argument("--accelerator-class", choices=["gpu", "npu", "cuda"])
    ap.add_argument("--concurrency-mode", default="B=1 Solo")
    ap.add_argument("--memory-gib", type=float)
    ap.add_argument("--context-len", type=int)
    ap.add_argument("--sampling")
    ap.add_argument("--status", default="in_progress")
    ap.add_argument("--notes")
    ap.add_argument("--date")
    args = ap.parse_args()

    out_p = ROOT / "data" / "runs" / f"{args.run_id}.json"
    rec = json.loads(out_p.read_text()) if out_p.exists() else {"run_id": args.run_id, "scores": {}}
    for k in ("model_name", "model_family", "engine", "quantization", "accelerator", "accelerator_class",
              "concurrency_mode", "memory_gib", "context_len", "sampling", "status", "notes", "date"):
        v = getattr(args, k, None)
        if v is not None:
            rec[k] = v
    rec.setdefault("co_resident", False)
    rec.setdefault("scores", {})
    cdir = Path(args.campaign_dir)

    te = cdir / "tooleval" / "SUMMARY.json"
    if te.exists():
        d = json.loads(te.read_text())
        rec["scores"]["tooleval"] = {
            "score": d.get("native_final_score"),
            "raw": f"{d.get('points')}/{d.get('maximum')} ({d.get('pct')}%)",
            "wall_s": d.get("wall_seconds"),
            "concurrency": d.get("parallel"),
        }

    he = cdir / "humaneval_plus" / "SUMMARY.json"
    if he.exists():
        d = json.loads(he.read_text())
        rec["scores"]["humaneval_plus"] = {
            "score": d.get("pass_rate_pct", d.get("accuracy_pct")),
            "raw": f"{d.get('correct')}/{d.get('questions')}",
            "out_tokens": d.get("output_tokens", d.get("total_completion_tokens")),
            "wall_s": d.get("wall_seconds"),
            "concurrency": d.get("concurrency"),
        }

    h20 = cdir / "hermes20" / "SUMMARY.json"
    if h20.exists():
        d = json.loads(h20.read_text())
        rec["scores"]["hermes20"] = {
            "score": d.get("mean_score"),
            "raw": f"{d.get('points')}/{d.get('maximum')}",
            "wall_s": d.get("wall_seconds"),
            "concurrency": d.get("concurrency"),
        }

    ap_f = cdir / "agentperf" / "summary.json"
    if ap_f.exists():
        d = json.loads(ap_f.read_text())
        tps = d.get("output_tokens_per_second") or d.get("mean_output_tokens_per_second") or (d.get("throughput") or {}).get("output_tokens_per_second")
        e2e = d.get("end_to_end_output_tokens_per_second")
        ttft = (d.get("latency_distributions_ms") or {}).get("time_to_first_token") or {}
        ttft_p50 = ttft.get("p50")
        ttft_p95 = ttft.get("p95")
        wall_ms = d.get("wall_duration_ms")
        wall_s = round(float(wall_ms) / 1000.0, 1) if wall_ms is not None else None
        totals = d.get("totals") or {}
        succ = totals.get("successful_turns")
        turns = totals.get("turns")
        policy = ((d.get("config") or {}).get("output_tokens") or {}).get("policy") or "recorded"
        score_val = round(float(tps), 2) if tps is not None else None
        parts = []
        if e2e is not None:
            parts.append(f"E2E {float(e2e):.2f} t/s")
        if ttft_p50 is not None:
            parts.append(f"TTFT p50 {float(ttft_p50):.0f}ms")
        if succ is not None and turns is not None:
            parts.append(f"{succ}/{turns} turns")
        parts.append(policy)
        rec["scores"]["agentperf"] = {
            "score": score_val,
            "e2e_tps": round(float(e2e), 2) if e2e is not None else None,
            "ttft_p50_ms": round(float(ttft_p50), 1) if ttft_p50 is not None else None,
            "ttft_p95_ms": round(float(ttft_p95), 1) if ttft_p95 is not None else None,
            "wall_s": wall_s,
            "concurrency": 1,
            "policy": policy,
            "raw": " \u00b7 ".join(parts),
            "details": d,
        }

    omni = cdir / "aa_omniscience" / "SUMMARY.json"
    if omni.exists():
        d = json.loads(omni.read_text())
        rec["scores"]["aa_omniscience"] = {
            "score": d.get("omniscience_index"),
            "accuracy_pct": d.get("accuracy_pct"),
            "hallucination_pct": d.get("hallucination_rate_pct"),
            "abstained": d.get("not_attempted"),
            "total": d.get("total"),
            "wall_s": d.get("total_wall_seconds", d.get("infer_wall_seconds")),
            "judge": d.get("judge"),
        }

    lcr = cdir / "aa_lcr" / "SUMMARY.json"
    if lcr.exists():
        d = json.loads(lcr.read_text())
        rec["scores"]["aa_lcr"] = {
            "score": d.get("accuracy_pct"),
            "raw": f"{d.get('correct')}/{d.get('total')}",
            "wall_s": d.get("total_wall_seconds", d.get("infer_wall_seconds")),
            "judge": d.get("judge"),
        }

    out_p.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_leaderboards.py")], check=True)
    print(f"Ingested {args.run_id} cleanly.")


if __name__ == "__main__":
    main()
