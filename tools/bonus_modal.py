"""Bonus experiments for Lab 21, run on Modal H100 (nothing here touches CP1-CP4 results).

    modal run tools/bonus_modal.py                 # all experiments, in parallel, one H100 each
    modal run tools/bonus_modal.py --only sweep    # sweep | qv | both | export

Every experiment: train with steps/2_train.py (same code path as the main run), then score the adapter
on ALL 60 dev tasks of each contract (k=3, same sampling as step 3), plus an untrained JSON-extraction
benchmark (examples/free/make_orders.py) used as the regression check when both LogiX contracts are trained.
Results land in results/bonus/<name>/.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
REMOTE = Path("/lab21")
image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "ca-certificates", "tar", "libgomp1")
    .uv_pip_install(requirements=[str(ROOT / "requirements.txt")])
)
for d in ("data", "labkit", "logix", "steps", "examples"):
    image = image.add_local_dir(ROOT / d, f"/lab21/{d}", ignore=["**/__pycache__/**", "**/*.pyc", "**/orders.jsonl"])
image = image.add_local_dir(ROOT / "out" / "ref-adapter" / "adapter", "/lab21/adapters/n21-lora")
image = image.add_local_file(ROOT / "results" / "adapted-tool-zero.json", "/lab21/results/adapted-tool-zero.json")
app = modal.App("lab21-bonus")

# name -> args passed to steps/2_train.py. Every sweep run changes exactly ONE thing from ctrl (r16 α32 lr2e-4 all-linear).
EXPERIMENTS = {
    "ctrl":       {"group": "sweep", "args": [], "base": True},
    "r4":         {"group": "sweep", "args": ["--r", "4", "--alpha", "8"]},
    "r64":        {"group": "sweep", "args": ["--r", "64", "--alpha", "128"]},
    "lr5e-5":     {"group": "sweep", "args": ["--lr", "5e-5"]},
    "lr5e-4":     {"group": "sweep", "args": ["--lr", "5e-4"]},
    "qv-r70":     {"group": "qv", "args": ["--target", "q_proj,v_proj", "--r", "70", "--alpha", "140"]},
    "both":       {"group": "both", "args": ["--contracts", "tool", "sql"]},
}


@app.function(image=image, gpu="H100", cpu=8, memory=32768, timeout=45 * 60)
def experiment(name: str):
    import torch
    assert torch.cuda.is_available() and "H100" in torch.cuda.get_device_name(), "need the H100"
    spec = EXPERIMENTS[name]
    env = os.environ | {"PYTHONUNBUFFERED": "1", "OMP_NUM_THREADS": "8"}
    out = f"adapters/bonus-{name}"
    subprocess.run([sys.executable, "-u", "steps/2_train.py", "--out", out, *spec["args"]], cwd=REMOTE, env=env, check=True)
    meta = json.loads((REMOTE / out / "train_meta.json").read_text())
    assert meta["device"]["device"] == "cuda" and meta["config"]["max_rows"] is None

    sys.path.insert(0, str(REMOTE))
    os.chdir(REMOTE)
    sys.path.insert(0, str(REMOTE / "examples" / "free"))
    import gc
    import make_orders
    make_orders.main(n=60, seed=777)                       # fresh synthetic set, never used for any training
    from labkit import custom, data, evaluate
    from labkit.generate import HFBackend
    dev = [t for t in data.load_tasks() if t["split"] == "dev"]
    tool, sql = ([t for t in dev if t["contract"] == c] for c in ("tool", "sql"))
    assert len(tool) == len(sql) == 60
    bench = custom.Bench("examples/free/orders.jsonl", default_scorer="json")

    def score(be, label):
        res = {}
        res["tool-zero"] = evaluate.run(be, tool, "tool", mode="zero", k=3, label="live")
        res["sql-few"] = evaluate.run(be, sql, "sql", mode="few", k=3, label="live")
        res["sql-zero"] = evaluate.run(be, sql, "sql", mode="zero", k=3, label="live")
        res["orders-zero"] = custom.evaluate(be, bench, bench.items, mode="zero", k=3, label="live")
        return res

    results = {"train_meta": meta, "adapted": score(HFBackend(adapter=str(REMOTE / out)), name)}
    if spec.get("base"):
        base = HFBackend()
        r = {"tool-few": evaluate.run(base, tool, "tool", mode="few", k=3, label="live"),
             "tool-zero": evaluate.run(base, tool, "tool", mode="zero", k=3, label="live"),
             "sql-few": evaluate.run(base, sql, "sql", mode="few", k=3, label="live"),
             "sql-zero": evaluate.run(base, sql, "sql", mode="zero", k=3, label="live"),
             "orders-zero": custom.evaluate(base, bench, bench.items, mode="zero", k=3, label="live")}
        results["base"] = r
        del base
        gc.collect()
    results["dev_order"] = {"tool": [t["task_id"] for t in tool], "sql": [t["task_id"] for t in sql]}
    return name, results


@app.function(image=image, gpu="H100", cpu=8, memory=32768, timeout=50 * 60)
def export_no_kwargs():
    """steps/4_export.py --no-template-kwargs on the submitted adapter; same 20 tasks, k=3 as results/export.json."""
    env = os.environ | {"PYTHONUNBUFFERED": "1", "OMP_NUM_THREADS": "8", "N21_GPU_LAYERS": "99"}
    subprocess.run([sys.executable, "-u", "steps/4_export.py", "--adapter", "adapters/n21-lora", "--limit", "20",
                    "--k", "3", "--no-template-kwargs"], cwd=REMOTE, env=env, check=True)
    return {p.name: p.read_text() for p in (REMOTE / "results").glob("*.json")}


@app.local_entrypoint()
def main(only: str = ""):
    dest = ROOT / "results" / "bonus"
    names = [n for n, s in EXPERIMENTS.items() if not only or s["group"] == only or only == n]
    # ctrl is always needed as the reference for every comparison
    if names and "ctrl" not in names:
        names.insert(0, "ctrl")
    calls = [experiment.spawn(n) for n in names]
    exp_call = export_no_kwargs.spawn() if only in ("", "export") else None
    for c in calls:
        name, res = c.get()
        d = dest / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("saved", name, flush=True)
    if exp_call:
        files = exp_call.get()
        d = dest / "export-no-template-kwargs"
        d.mkdir(parents=True, exist_ok=True)
        for fn, txt in files.items():
            (d / fn).write_text(txt, encoding="utf-8")
        print("saved export-no-template-kwargs", flush=True)
