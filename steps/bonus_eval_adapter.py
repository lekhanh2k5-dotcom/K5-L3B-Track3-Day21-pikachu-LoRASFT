#!/usr/bin/env python3
"""Bonus · evaluate one extra adapter on the same dev tasks as CP3 (adapted runs only; base runs reused).

    python steps/bonus_eval_adapter.py --adapter adapters/n21-qv-r70 --out results/bonus/qv_r70
"""
import argparse
import json

from _common import ROOT, banner

from labkit import data, evaluate
from labkit.generate import HFBackend

ap = argparse.ArgumentParser()
ap.add_argument("--adapter", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--k", type=int, default=3)
ap.add_argument("--temperature", type=float, default=0.7)
ap.add_argument("--batch", type=int, default=4)
a = ap.parse_args()

out = ROOT / a.out
out.mkdir(parents=True, exist_ok=True)
dev = [t for t in data.load_tasks() if t["split"] == "dev"]
be = HFBackend(adapter=str(ROOT / a.adapter))
rows = []
for c, mode in (("tool", "zero"), ("sql", "few")):
    banner(f"adapted · {c} · {mode} · {a.adapter}")
    r = evaluate.run(be, [t for t in dev if t["contract"] == c], c, mode=mode, k=a.k,
                     temperature=a.temperature, batch_size=a.batch, label="live")
    r["name"] = f"adapted-{c}-{mode}"
    r["adapter"] = a.adapter
    (out / f"{r['name']}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    rows.append(r)
md = "# Bonus · " + a.adapter + "\n\n" + evaluate.table(rows) + "\n"
(out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
print(md)
