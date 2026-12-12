"""Two checks of the app. (1) Does it start and answer from a CLEAN install of requirements-app.txt only (what the runbook tells a user to do)?
(2) How often would the stuck-sensor rule refuse on real development data?

    modal run -m modal_jobs.app_check::clean_install
    modal run -m modal_jobs.app_check::stuck_rate
"""
from __future__ import annotations

import json

import modal

from modal_jobs.common import ARTIFACT_MOUNT, DATA_MOUNT, VOLUMES, app, artifact_vol, data_vol, image

clean_image = (modal.Image.debian_slim(python_version="3.11").apt_install("libgomp1")
               .pip_install_from_requirements("requirements-app.txt")
               .add_local_python_source("aquatic_xai", "modal_jobs")
               .add_local_dir("app", "/root/app"))


@app.function(image=clean_image, volumes=VOLUMES, timeout=600)
def run_clean() -> dict:
    import os
    import subprocess
    import time
    import httpx
    artifact_vol.reload()
    env = {**os.environ, "AQUATIC_BUNDLE": f"{ARTIFACT_MOUNT}/models/final_v2", "PYTHONPATH": "/root"}
    p = subprocess.Popen(["python", "-m", "uvicorn", "app.main:app", "--port", "8000"], cwd="/root", env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out = {}
    try:
        base = "http://127.0.0.1:8000"
        for _ in range(60):
            try:
                out["health"] = httpx.get(base + "/api/health", timeout=20).json()
                break
            except httpx.HTTPError:
                time.sleep(0.5)
        ex = httpx.get(base + "/api/example").json()["csv"]
        r = httpx.post(base + "/api/forecast", json={"csv_text": ex}, timeout=30)
        out["forecast_status"] = r.status_code
        out["oxygen_6h_method"] = r.json()["result"]["forecasts"]["DO"][2]["method"] if r.status_code == 200 else r.text[:200]
        out["page_ok"] = "Pond Water Forecast" in httpx.get(base + "/").text
        out["static_ok"] = all(httpx.get(base + f"/{f}").status_code == 200 for f in ("app.js", "style.css"))
    finally:
        p.terminate()
        out["server_log_tail"] = (p.communicate(timeout=30)[0] or "")[-600:]
    return out


@app.function(image=image, volumes=VOLUMES, timeout=900, cpu=2.0)
def stuck_stats() -> dict:
    """Share of development moments (dev_train + dev_val) where the last 8 readings (2 h) are all present and identical."""
    from modal_jobs.loaders import load, versions
    data_vol.reload()
    sv, fv = versions("eluru")
    T, info, _ = load("eluru", sv, fv, alerts=False)
    T = T[T["role"].isin(["dev_train", "dev_val"]) & T["pond"].isin(info["dev_ponds"])]
    out = {}
    for v in ("DO", "pH", "Temp"):
        flags = []
        for _, g in T.groupby("pond"):
            s = g.set_index("grid_idx")[f"{v}_cur"].reindex(range(int(g["grid_idx"].max()) + 1))
            r = s.rolling(8, min_periods=8)
            flags.append(((r.max() - r.min()) == 0)[s.notna()])
        import pandas as pd
        f = pd.concat(flags)
        longer = {}
        for n in (16, 24):
            fl = []
            for _, g in T.groupby("pond"):
                s = g.set_index("grid_idx")[f"{v}_cur"].reindex(range(int(g["grid_idx"].max()) + 1))
                r = s.rolling(n, min_periods=n)
                fl.append(((r.max() - r.min()) == 0)[s.notna()])
            longer[f"identical_{n // 4}h_pct"] = round(float(pd.concat(fl).mean() * 100), 3)
        out[v] = {"identical_2h_pct": round(float(f.mean() * 100), 3), **longer, "moments": int(len(f))}
    return out


@app.local_entrypoint()
def clean_install():
    print("CLEAN:", json.dumps(run_clean.remote(), indent=1))


@app.local_entrypoint()
def stuck_rate():
    print("STUCK:", json.dumps(stuck_stats.remote(), indent=1))
