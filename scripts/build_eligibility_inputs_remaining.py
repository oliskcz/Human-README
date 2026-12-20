"""Build eligibility audit inputs for candidate ranks 1601-2421 (cohorts 5-8)."""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "agent_outputs" / "audit"
OUT.mkdir(parents=True, exist_ok=True)
cands = json.loads((ROOT / "manifest" / "candidates.json").read_text(encoding="utf-8"))
remaining = cands[1600:]
assert len(remaining) == 821

FLAG_RE = re.compile(
    r"awesome|curated|a list of|list of|collection of|resources|directory|links to|papers|books|"
    r"cheatsheet|cheat sheet|roadmap|interview|study plan|curriculum|tutorial|course|learn |learning|"
    r"guide|handbook|playbook|primer|examples|blog|notes|questions|模板|教程|资源|学习|面试|笔记|博客", re.I)

def one_line(s: str, n: int) -> str:
    return re.sub(r"\s+", " ", s or "").strip()[:n]

def compact(x: dict) -> dict:
    text = ""
    p = ROOT / (x.get("readme_local_path") or "")
    if x.get("readme_local_path") and p.exists():
        text = p.read_bytes().decode("utf-8", errors="replace")
    headings = []
    for ln in text.splitlines():
        m = re.match(r"^(#{1,4})\s+(.+?)\s*#*\s*$", ln)
        if m:
            h = re.sub(r"[`*_\[\]<>]", "", m.group(2)).strip()
            if h and len(h) <= 80:
                headings.append(h)
    lead_raw = re.sub(r"(?s)<[^>]+>", " ", text[:1600])
    lead_raw = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", lead_raw)
    lead_raw = re.sub(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)", " ", lead_raw)
    links = len(re.findall(r"\[[^\]]*\]\([^)]+\)", text))
    imgs = len(re.findall(r"!\[[^\]]*\]\([^)]+\)|<img\b", text, re.I))
    fences = len(re.findall(r"^```", text, re.M)) // 2
    name_desc_topics = " ".join([x["full_name"], x.get("description") or "", " ".join(x.get("topics") or [])])
    flags = sorted(set(m.group(0).lower().strip() for m in FLAG_RE.finditer(name_desc_topics)))
    return {
        "rank": x["candidate_rank"],
        "full_name": x["full_name"],
        "stars": x["stars"],
        "language": x.get("language"),
        "created": (x.get("created_at") or "")[:10],
        "desc": one_line(x.get("description") or "", 230),
        "topics": (x.get("topics") or [])[:8],
        "flags": flags,
        "readme_status": x.get("readme_collection_status"),
        "readme": f"{x.get('readme_filename')} ({x.get('readme_char_count')}c, {fences} code blocks, {links} links, {imgs} imgs)",
        "headings": headings[:10],
        "lead": one_line(lead_raw, 330),
    }

cohorts = [(5, 1601, 1805), (6, 1806, 2010), (7, 2011, 2215), (8, 2216, 2421)]
manifest = []
for ci, lo, hi in cohorts:
    rows = [compact(x) for x in cands[lo - 1:hi]]
    assert len(rows) == hi - lo + 1
    jsonl = OUT / f"eligibility_cohort_{ci:03d}_ranks_{lo:04d}_{hi:04d}.jsonl"
    tsv = OUT / f"eligibility_cohort_{ci:03d}_ranks_{lo:04d}_{hi:04d}.tsv"
    with jsonl.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cols = ["rank", "full_name", "stars", "language", "created", "readme_status", "desc", "topics", "flags", "readme", "headings", "lead"]
    with tsv.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            vals = []
            for c in cols:
                v = r.get(c)
                if isinstance(v, list):
                    v = "; ".join(str(z) for z in v)
                vals.append(str(v if v is not None else "").replace("\t", " ").replace("\n", " "))
            f.write("\t".join(vals) + "\n")
    manifest.append({"cohort": ci, "rank_start": lo, "rank_end": hi, "count": len(rows),
                     "jsonl": str(jsonl.relative_to(ROOT)).replace("\\", "/"),
                     "tsv": str(tsv.relative_to(ROOT)).replace("\\", "/")})
    print(f"cohort {ci}: ranks {lo}-{hi} ({len(rows)})")
(OUT / "eligibility_inputs_manifest_remaining.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
