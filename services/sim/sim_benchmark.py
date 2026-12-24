"""N=1,000 Discrete-Event Monte Carlo Benchmark & Rule 02 Sensitivity Sweeps.

Compares:
  - Blind Nearest (static closest clinic -> traps severe cases under Dec 10 2026 108 SOP)
  - RAHAT-SETU v2.1 (capability-gated ETDC + 4h TTL freshness decay + Arogya Mitra ACK)

Sweeps a 3 x 3 grid per Rule 02 (Report Results Honestly):
  - stale_rate in {0%, 20%, 40%}
  - rural speed_multiplier in {1.0 (dry), 0.8 (rain), 0.6 (heavy monsoon / coal-truck jam)}

Usage:
  python -m services.sim.sim_benchmark --crashes 1000 --seed 20261223
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def _load_hospitals() -> list[dict[str, Any]]:
    with open(ROOT / "data" / "seed" / "hospitals.json", encoding="utf-8") as f:
        return json.load(f)


def simulate_grid(
    n_crashes: int = 1000,
    seed: int = 20261223,
    stale_rates: tuple[float, ...] = (0.0, 0.20, 0.40),
    speed_mults: tuple[float, ...] = (1.0, 0.8, 0.6),
) -> dict[str, Any]:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    from services.routing.etdc_router import DEFAULT_PRIVATE_WAIT_MIN, haversine_km

    hospitals = _load_hospitals()
    rng = np.random.default_rng(seed)

    # Pre-sample crash locations (70% rural Sundargarh NH-143, 30% Khordha NH-16 — mirrors MoRTH rural share)
    is_sng = rng.random(n_crashes) < 0.70
    crash_lats = np.where(
        is_sng,
        rng.uniform(21.78, 22.24, n_crashes),
        rng.uniform(20.14, 20.34, n_crashes),
    )
    crash_lons = np.where(
        is_sng,
        rng.uniform(84.45, 84.99, n_crashes),
        rng.uniform(85.60, 85.83, n_crashes),
    )
    # 62% severe capability-gated triggers (unresponsive/heavy bleed/2W-unhelmeted)
    is_severe = rng.random(n_crashes) < 0.62
    # Baseline PMAM acked probability (75% for GJAY private + apex centers, 45% govt)
    sng_h = [h for h in hospitals if h["district_code"] == "SNG"]
    khr_h = [h for h in hospitals if h["district_code"] == "KHR"]

    sweep_results: list[dict[str, Any]] = []
    headline_saved_samples: list[float] = []
    headline_blind_trap = 0
    headline_rs_trap = 0

    for sr in stale_rates:
        for sm in speed_mults:
            saved_list: list[float] = []
            blind_traps = 0
            rs_traps = 0
            blind_etdcs: list[float] = []
            rs_etdcs: list[float] = []

            for i in range(n_crashes):
                pool = sng_h if is_sng[i] else khr_h
                clat, clon = float(crash_lats[i]), float(crash_lons[i])
                severe = bool(is_severe[i])
                speed_kmh = (44.0 if is_sng[i] else 34.0) * sm

                # Simulate stochastic real-world hospital state vs reported state
                real_ct_down = (
                    rng.random(len(pool)) < 0.08
                )  # 8% unexpected scanner outage
                is_stale_report = rng.random(len(pool)) < sr
                # If report is stale, chance reported CT=UP disagrees with actual CT=DOWN rises
                reported_ct = []
                actual_ct = []
                drives = []
                queues = []
                admins = []
                for j, h in enumerate(pool):
                    base_ct = bool(h["has_ct_24x7"]) and bool(h["trauma_team"])
                    act = base_ct and (not bool(real_ct_down[j]))
                    rep = act if not is_stale_report[j] else base_ct
                    actual_ct.append(act)
                    reported_ct.append(rep)

                    km = haversine_km(clat, clon, h["lat"], h["lon"]) * 1.28
                    drives.append(max(4.0, (km / speed_kmh) * 60.0))
                    queues.append(
                        max(4.0, float(h["ct_queue_min"]) + float(rng.normal(0, 4.0)))
                    )
                    ack_prob = 0.78 if h["ownership"] == "GJAY_PVT" else 0.45
                    acked = (rng.random() < ack_prob) and base_ct
                    admins.append(
                        0.0 if acked else float(h.get("unacked_admin_min", 16))
                    )

                # Nearest actual tertiary from any trap site
                def _actual_etdc(idx: int) -> tuple[float, bool]:
                    trapped = severe and (not actual_ct[idx])
                    xfer = 0.0
                    if trapped:
                        # Find nearest actually-ready tertiary
                        tert_d = [
                            max(
                                5.0,
                                (
                                    haversine_km(
                                        pool[idx]["lat"],
                                        pool[idx]["lon"],
                                        pool[k]["lat"],
                                        pool[k]["lon"],
                                    )
                                    * 1.28
                                    / speed_kmh
                                )
                                * 60.0,
                            )
                            for k in range(len(pool))
                            if actual_ct[k]
                        ]
                        nearest_t = min(tert_d) if tert_d else 60.0 / sm
                        xfer = DEFAULT_PRIVATE_WAIT_MIN + nearest_t
                    return drives[idx] + queues[idx] + admins[idx] + xfer, trapped

                # Blind nearest picks minimum drive time
                blind_idx = int(np.argmin(drives))
                b_etdc, b_trap = _actual_etdc(blind_idx)

                # RAHAT-SETU picks minimum *predicted* ETDC using reported CT + 4h stale uncertainty penalty
                pred_scores = []
                for j in range(len(pool)):
                    stale_pen = 16.0 if is_stale_report[j] else 0.0
                    pred_xfer = 0.0
                    if severe and not reported_ct[j]:
                        pred_xfer = DEFAULT_PRIVATE_WAIT_MIN + 55.0 / sm
                    pred_scores.append(
                        drives[j] + queues[j] + admins[j] + stale_pen + pred_xfer
                    )
                rs_idx = int(np.argmin(pred_scores))
                r_etdc, r_trap = _actual_etdc(rs_idx)

                blind_etdcs.append(b_etdc)
                rs_etdcs.append(r_etdc)
                saved_list.append(b_etdc - r_etdc)
                if b_trap:
                    blind_traps += 1
                if r_trap:
                    rs_traps += 1

            arr = np.array(saved_list)
            # Bootstrap 95% CI of median saved minutes (400 resamples)
            boots = [
                float(np.median(rng.choice(arr, size=len(arr), replace=True)))
                for _ in range(400)
            ]
            ci_lo, ci_hi = (
                float(np.percentile(boots, 2.5)),
                float(np.percentile(boots, 97.5)),
            )
            mean_saved = float(np.mean(arr))
            median_saved = float(np.median(arr))
            b_trap_pct = round(100.0 * blind_traps / max(1, int(np.sum(is_severe))), 1)
            r_trap_pct = round(100.0 * rs_traps / max(1, int(np.sum(is_severe))), 1)

            row = {
                "stale_rate_pct": int(sr * 100),
                "speed_multiplier": sm,
                "n_crashes": n_crashes,
                "n_severe": int(np.sum(is_severe)),
                "blind_mean_etdc_min": round(float(np.mean(blind_etdcs)), 1),
                "rahat_mean_etdc_min": round(float(np.mean(rs_etdcs)), 1),
                "mean_saved_min": round(mean_saved, 1),
                "median_saved_min": round(median_saved, 1),
                "median_saved_ci95": [round(ci_lo, 1), round(ci_hi, 1)],
                "pct_cases_improved": round(100.0 * float(np.mean(arr > 1.0)), 1),
                "blind_trap_rate_pct": b_trap_pct,
                "rahat_trap_rate_pct": r_trap_pct,
            }
            sweep_results.append(row)
            if sr == 0.20 and sm == 1.0:
                headline_saved_samples = saved_list
                headline_blind_trap = b_trap_pct
                headline_rs_trap = r_trap_pct

    # Baseline 20% stale / dry summary
    headline = next(
        r
        for r in sweep_results
        if r["stale_rate_pct"] == 20 and r["speed_multiplier"] == 1.0
    )
    output = {
        "schema_version": "sim-v1.0",
        "data_origin": "SIMULATED_MONTE_CARLO",
        "disclaimer": "Modeled time-to-definitive-care (ETDC) proxy on synthetic crashes across real approximate Odisha coordinates. NOT a clinical mortality trial.",
        "seed": seed,
        "n_crashes": n_crashes,
        "headline_20pct_stale_dry": headline,
        "sweeps": sweep_results,
    }

    # Save JSON artifact
    out_json = ROOT / "data" / "sim_results.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    # Save PNG visual summary if matplotlib available
    try:
        _plot_results(
            sweep_results,
            headline_saved_samples,
            headline_blind_trap,
            headline_rs_trap,
            n_crashes,
            seed,
        )
    except Exception as exc:  # pragma: no cover
        print(f"Chart skipped: {exc}")

    return output


def _plot_results(
    sweeps: list[dict[str, Any]],
    saved_samples: list[float],
    b_trap: float,
    r_trap: float,
    n_crashes: int,
    seed: int,
) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    assets_dir = ROOT / "docs" / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]

    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.1), dpi=220, facecolor="#FFFFFF")
    fig.subplots_adjust(left=0.07, right=0.96, top=0.78, bottom=0.18, wspace=0.28)

    # Panel 1: Mean Minutes Saved across Stale Rate x Monsoon Speed
    ax = axes[0]
    for sm, col, lbl in [
        (1.0, "#1E3A8A", "Dry (1.0x speed)"),
        (0.8, "#06B6D4", "Rain (0.8x speed)"),
        (0.6, "#F59E0B", "Monsoon (0.6x speed)"),
    ]:
        pts = [r for r in sweeps if r["speed_multiplier"] == sm]
        ax.plot(
            [p["stale_rate_pct"] for p in pts],
            [p["mean_saved_min"] for p in pts],
            marker="o",
            lw=2.3,
            color=col,
            label=lbl,
        )
    ax.set_xticks([0, 20, 40])
    ax.set_xticklabels(["0%\nFresh", "20%\nRealistic", "40%\nDegraded"])
    ax.set_ylabel("Mean Minutes Saved vs Blind Nearest", fontsize=9, color="#1E293B")
    ax.set_title(
        "Rule 02 Robustness Sweep (Mean ETDC Saved)",
        fontsize=10.5,
        fontweight="bold",
        color="#071030",
        loc="left",
        pad=8,
    )
    ax.grid(axis="y", color="#E2E8F0", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8)

    # Panel 2: Severe Secondary-Transfer Trap Rate (%) at 20% Stale, Dry
    ax2 = axes[1]
    bars = ax2.bar(
        ["Blind Nearest\n(Old Way)", "RAHAT-SETU v2.1\n(20% Stale Data)"],
        [b_trap, r_trap],
        width=0.52,
        color=["#DC2626", "#059669"],
        zorder=3,
    )
    ax2.set_ylim(0, max(100, b_trap + 18))
    ax2.set_ylabel("Severe Cases Trapped (%)", fontsize=9, color="#1E293B")
    ax2.set_title(
        "2nd-Transfer Trap Rate (10 Dec 2026 Rule)",
        fontsize=10.5,
        fontweight="bold",
        color="#071030",
        loc="left",
        pad=8,
    )
    ax2.grid(axis="y", color="#E2E8F0", lw=0.8, zorder=0)
    ax2.spines[["top", "right"]].set_visible(False)
    for b, v in zip(bars, [b_trap, r_trap]):
        ax2.text(
            b.get_x() + b.get_width() / 2,
            v + 2.2,
            f"{v:.1f}%",
            ha="center",
            fontweight="bold",
            fontsize=11,
            color="#071030",
        )

    fig.text(
        0.07,
        0.90,
        f"SIMULATED MONTE CARLO BENCHMARK  •  N = {n_crashes:,} SYNTHETIC CRASHES  •  SEED = {seed}",
        fontsize=11.5,
        fontweight="bold",
        color="#071030",
    )
    fig.text(
        0.07,
        0.035,
        "SIMULATED_MONTE_CARLO (Rule 02 Honest Label): Modeled ETDC proxy on Sundargarh (70%) + Khordha (30%) corridors w/ 8% unexpected CT outages. NOT a clinical trial.",
        fontsize=7.4,
        color="#64748B",
    )
    out_png = assets_dir / "sim_benchmark.png"
    fig.savefig(out_png, dpi=220, facecolor="#FFFFFF")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run RAHAT-SETU v2.1 Monte Carlo benchmark"
    )
    parser.add_argument("--crashes", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20261223)
    args = parser.parse_args()
    res = simulate_grid(n_crashes=args.crashes, seed=args.seed)
    h = res["headline_20pct_stale_dry"]
    print(f"SIM DONE (N={args.crashes}, seed={args.seed})")
    print(
        f"  20% stale / dry -> Blind {h['blind_mean_etdc_min']}m vs RAHAT-SETU {h['rahat_mean_etdc_min']}m | Mean saved: {h['mean_saved_min']}m | Median saved: {h['median_saved_min']}m (95% CI {h['median_saved_ci95']})"
    )
    print(
        f"  Trap rate -> Blind {h['blind_trap_rate_pct']}% vs RAHAT-SETU {h['rahat_trap_rate_pct']}%"
    )
    print(f"  Saved JSON -> {ROOT / 'data' / 'sim_results.json'}")


if __name__ == "__main__":
    main()
