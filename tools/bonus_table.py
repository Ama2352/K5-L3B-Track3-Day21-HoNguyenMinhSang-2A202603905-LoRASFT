"""Summarise results/bonus/*/result.json into results/bonus/summary.json + summary.md."""
import json
from pathlib import Path

B = Path(__file__).resolve().parents[1] / "results" / "bonus"
NAMES = ["ctrl", "r4", "r64", "lr5e-5", "lr5e-4", "qv-r70", "both"]


def sub(r, ids, k=3):
    """pass^k / pass^1 restricted to a task-id subset, from the per-task success counts."""
    pt = {t: r["per_task"][t] for t in ids}
    solved = sum(pt.values())
    tr = [t for t in r["trials"] if t["task_id"] in pt]
    toks = sum(t["prompt_tokens"] + t["completion_tokens"] for t in tr)
    return {"pass_k": round(sum(v == k for v in pt.values()) / len(pt), 4), "pass1": round(solved / (len(pt) * k), 4),
            "tok_per_solved": round(toks / solved) if solved else None}


rows = {}
ctrl = json.loads((B / "ctrl" / "result.json").read_text(encoding="utf-8"))
order = ctrl["dev_order"]
for n in NAMES:
    p = B / n / "result.json"
    if not p.exists():
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    a, m = d["adapted"], d["train_meta"]
    row = {"trainable_params": m["trainable_params"], "train_s": m["wall_s"], "final_loss": m["loss_log"][-1]["loss"],
           "config": {k: m["config"][k] for k in ("r", "alpha", "lr", "target_modules", "contracts")}}
    row["tool60"] = sub(a["tool-zero"], order["tool"])
    row["tool20"] = sub(a["tool-zero"], order["tool"][:20])
    row["sql_few60"] = sub(a["sql-few"], order["sql"])
    row["sql_zero60"] = sub(a["sql-zero"], order["sql"])
    row["orders60"] = {"pass_k": a["orders-zero"]["pass_k"], "pass1": a["orders-zero"]["pass1"]}
    row["tool_format"] = a["tool-zero"]["format"]
    rows[n] = row
base = {}
for key, ids in (("tool-few", order["tool"]), ("tool-zero", order["tool"]), ("sql-few", order["sql"]), ("sql-zero", order["sql"])):
    base[key] = sub(ctrl["base"][key], ids)
base["orders-zero"] = {"pass_k": ctrl["base"]["orders-zero"]["pass_k"], "pass1": ctrl["base"]["orders-zero"]["pass1"]}
out = {"k": 3, "n_dev_tasks_per_contract": 60, "base": base, "adapters": rows}
(B / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
f = lambda x: f"{x['pass_k']:.2f} / {x['pass1']:.2f}"
L = ["| run | params | final loss | tool pass^k/pass^1 (60) | tool (20 đầu) | tok/solved (60) | sql-few (60) | sql-zero (60) | orders-JSON (60) |", "|---|---:|---:|---|---|---:|---|---|---|"]
L.append(f"| base (few) | — | — | {f(base['tool-few'])} | {f(sub(ctrl['base']['tool-few'], order['tool'][:20]))} | {base['tool-few']['tok_per_solved']} | {f(base['sql-few'])} | {f(base['sql-zero'])} | {f(base['orders-zero'])} |")
for n, r in rows.items():
    L.append(f"| {n} | {r['trainable_params']:,} | {r['final_loss']} | {f(r['tool60'])} | {f(r['tool20'])} | {r['tool60']['tok_per_solved']} | {f(r['sql_few60'])} | {f(r['sql_zero60'])} | {f(r['orders60'])} |")
(B / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
