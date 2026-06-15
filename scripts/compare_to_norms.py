#!/usr/bin/env python
"""
Compare measured regional volumes to normative reference values.
Computes z-scores and percentiles; flags |z|>=2 (outside ~95% reference range).

Inputs:
  --volumes  consensus_volumes.json  (region -> {value_mm3, ...} or flat region->mm3)
  --norms    norms.json   (region -> {mean, sd, units, normalization, source})
  --icv      <eTIV or ICV in mm3>   (optional; enables ICV-normalized comparison)
Outputs:
  results/comparison.csv  and a printed markdown table.

z = (observed - mean) / sd ; percentile from standard normal CDF.
Designed to be robust to which segmentation pipeline produced the volumes,
but prints a caveat because absolute volumes are pipeline-dependent.
"""
import sys, os, json, argparse, math

def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

def load_json(p):
    return json.load(open(p)) if p and os.path.exists(p) else {}

def get_obs(volumes, region):
    """Pull a region's mm^3 from various plausible JSON shapes."""
    if region in volumes:
        v = volumes[region]
        return v.get("value_mm3", v.get("mean_mm3")) if isinstance(v, dict) else float(v)
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--volumes", required=True)
    ap.add_argument("--norms", required=True)
    ap.add_argument("--icv", type=float, default=None)
    ap.add_argument("--out", default="results/comparison.csv")
    a = ap.parse_args()

    volumes = load_json(a.volumes)
    norms = load_json(a.norms)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)

    rows = []
    for region, ref in norms.items():
        try:
            mean = float(ref["mean"]); sd = float(ref.get("sd")) if ref.get("sd") else None
        except (KeyError, TypeError, ValueError):
            continue
        obs = get_obs(volumes, region)
        if obs is None:
            continue
        norm_mode = ref.get("normalization", "raw")
        obs_cmp = obs
        mean_cmp = mean
        if norm_mode in ("%ICV", "percent_icv", "icv_fraction") and a.icv:
            obs_cmp = obs / a.icv * (100 if "%" in norm_mode or norm_mode == "percent_icv" else 1)
        z = (obs_cmp - mean_cmp) / sd if sd else None
        pct = round(norm_cdf(z) * 100, 1) if z is not None else None
        flag = ""
        if z is not None:
            if abs(z) >= 2: flag = "** outside 95% ref range"
            elif abs(z) >= 1: flag = "* >1 SD"
        rows.append({
            "region": region, "observed": round(obs_cmp, 1), "ref_mean": mean_cmp,
            "ref_sd": sd, "units": ref.get("units", "mm^3"), "z": round(z, 2) if z is not None else None,
            "percentile": pct, "normalization": norm_mode, "flag": flag,
            "source": ref.get("source", ""),
        })

    with open(a.out, "w") as fh:
        fh.write("region,observed,ref_mean,ref_sd,units,z,percentile,normalization,flag,source\n")
        for r in rows:
            fh.write(f"{r['region']},{r['observed']},{r['ref_mean']},{r['ref_sd']},{r['units']},"
                     f"{r['z']},{r['percentile']},{r['normalization']},{r['flag']},\"{r['source']}\"\n")

    # markdown
    print("\n| Region | Observed | Ref mean ± SD | z | %ile | Flag |")
    print("|---|---|---|---|---|---|")
    for r in rows:
        sd = f"± {r['ref_sd']}" if r['ref_sd'] else ""
        print(f"| {r['region']} | {r['observed']} {r['units']} | {r['ref_mean']} {sd} | "
              f"{r['z']} | {r['percentile']} | {r['flag']} |")
    print(f"\nwrote {a.out} ({len(rows)} regions)")
    print("CAVEAT: absolute volumes are pipeline-dependent; treat z-scores as approximate. "
          "Asymmetry indices and %ICV are more robust across pipelines.")

if __name__ == "__main__":
    main()
