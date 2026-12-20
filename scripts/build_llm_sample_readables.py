"""Render cohort quality sample packets as readable per-repo Markdown files."""
from __future__ import annotations
import json, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "agent_outputs"

def wrap_line(line: str, width: int = 180) -> str:
    if len(line) <= width:
        return line
    return "\n".join(textwrap.wrap(line, width=width, replace_whitespace=False, drop_whitespace=False)) or line

for ci in range(1, 5):
    cdir = OUT / f"cohort_{ci:03d}"
    inp = cdir / f"quality_sample_input_{ci:03d}.jsonl"
    sdir = cdir / "quality_samples"
    sdir.mkdir(exist_ok=True)
    rows = [json.loads(l) for l in inp.read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in rows:
        md = [
            f"# Sample {r['global_rank']}: {r['full_name']}",
            "",
            f"- Global rank: {r['global_rank']}",
            f"- Stars: {r['stars']}",
            f"- Category: {r['category']}",
            f"- Project type: {r['project_type']}",
            f"- README file: `{r['readme_filename']}` at `{r['readme_local_path']}`",
            f"- Word count: {r['word_count']}; heading count: {r['heading_count']}",
            f"- Excerpt truncated: {r['excerpt_truncated']} (read the local README file if you need the omitted middle)",
            "- Headings: " + (" | ".join(r["headings"]) if r["headings"] else "(none)"),
            "",
            "## README excerpt",
            "",
        ]
        for line in r["readme_excerpt"].splitlines():
            md.append(wrap_line(line))
        (sdir / f"rank_{r['global_rank']:04d}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(ci, len(rows), "files written to", sdir)
