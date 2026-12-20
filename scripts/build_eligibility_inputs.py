"""Build compact, non-overlapping eligibility-audit inputs for four subagents."""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "agent_outputs" / "audit"
OUT.mkdir(parents=True, exist_ok=True)
N_AUDIT = 1600
N_COHORTS = 4
COHORT_SIZE = N_AUDIT // N_COHORTS

cands = json.loads((ROOT / "manifest" / "candidates.json").read_text(encoding="utf-8"))
for x in cands[:N_AUDIT]:
    assert x.get("readme_collection_status") == "ok", x["full_name"]

FLAG_RE = re.compile(
    r"awesome|curated|a list of|list of|collection of|resources|directory|links to|papers|books|"
    r"cheatsheet|cheat sheet|roadmap|interview|study plan|curriculum|tutorial|course|learn |learning|"
    r"guide|handbook|playbook|primer|examples|blog|notes|questions|模板|教程|资源|学习|面试|笔记|博客",
    re.I,
)

def one_line(s: str, n: int) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s[:n]

def compact(x: dict) -> dict:
    text = ""
    p = ROOT / (x.get("readme_local_path") or "")
    if p.exists():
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
    lead = one_line(lead_raw, 330)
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
        "readme": f"{x.get('readme_filename')} ({x.get('readme_char_count')}c, {fences} code blocks, {links} links, {imgs} imgs)",
        "headings": headings[:10],
        "lead": lead,
    }

manifest = []
for i in range(N_COHORTS):
    lo = i * COHORT_SIZE
    hi = lo + COHORT_SIZE
    rows = [compact(x) for x in cands[lo:hi]]
    jsonl = OUT / f"eligibility_cohort_{i+1:03d}_ranks_{lo+1:04d}_{hi:04d}.jsonl"
    tsv = OUT / f"eligibility_cohort_{i+1:03d}_ranks_{lo+1:04d}_{hi:04d}.tsv"
    with jsonl.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cols = ["rank", "full_name", "stars", "language", "created", "desc", "topics", "flags", "readme", "headings", "lead"]
    with tsv.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            vals = []
            for c in cols:
                v = r.get(c)
                if isinstance(v, list):
                    v = "; ".join(str(z) for z in v)
                v = str(v if v is not None else "").replace("\t", " ").replace("\n", " ")
                vals.append(v)
            f.write("\t".join(vals) + "\n")
    manifest.append({
        "cohort": i + 1, "rank_start": lo + 1, "rank_end": hi, "count": len(rows),
        "jsonl": str(jsonl.relative_to(ROOT)).replace("\\", "/"),
        "tsv": str(tsv.relative_to(ROOT)).replace("\\", "/"),
    })
(OUT / "eligibility_inputs_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(json.dumps(manifest, indent=2))
