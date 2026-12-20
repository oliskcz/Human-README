import json
from pathlib import Path
root = Path(__file__).resolve().parent.parent
r = json.loads((root / "analysis" / "validation_report.json").read_text(encoding="utf-8"))
lines = ["# Validation Summary", "", f"**Checks passed:** {r['checks_passed']} / {r['checks_total']}", f"**Issues:** {len(r['issues'])}", "", "| Status | Check |", "|---|---|"]
for c in r["checks"]:
    lines.append(f"| {c['status']} | {c['message'].replace('|', '/')} |")
(root / "analysis" / "validation_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote analysis/validation_summary.md", r["checks_passed"], "/", r["checks_total"])
