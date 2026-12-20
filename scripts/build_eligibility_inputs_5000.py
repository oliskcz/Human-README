"""Build compact audit inputs for candidates 2422-5000 (four cohorts)."""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "agent_outputs" / "audit"; OUT.mkdir(parents=True, exist_ok=True)
cands = json.loads((ROOT / "manifest" / "candidates.json").read_text(encoding="utf-8"))
assert len(cands) == 5000
new = cands[2421:]
assert len(new) == 2579

FLAG_RE = re.compile(r"awesome|curated|a list of|list of|collection|resources|directory|roadmap|interview|tutorial|course|book|cheat ?sheet|study|curriculum|guide|handbook|primer|prompt|skill|dataset|wordlist|icons?|fonts?|themes?|dotfiles|config|template|examples?", re.I)
INCLUDE_HINT_RE = re.compile(r"\b(library|framework|sdk|api|cli|command[- ]line|tool|toolkit|compiler|interpreter|runtime|database|server|client|engine|plugin|extension|platform|application|app|agent|model|package|parser|renderer|browser|os|kernel|firmware|driver|bot|static site|generator|bundler|testing|security|scanner|proxy|network|sync|editor|ide)\b", re.I)
STRONG_EXCLUDE_RE = re.compile(r"\b(awesome|curated list|curated collection|collection of resources|roadmap|interview questions|cheat ?sheet|free books|reading list|study guide|learning path|leetcode|questions company|prompt collection|awesome[- ]|curated directory)\b", re.I)

def one_line(s, n):
    return re.sub(r"\s+", " ", s or "").strip()[:n]

def auto_hint(x, text):
    full = x["full_name"].lower(); desc = (x.get("description") or ""); topics = " ".join(x.get("topics") or [])
    combo = " ".join([full, desc, topics])
    if x.get("readme_collection_status") != "ok":
        return "missing_readme_metadata_only"
    if STRONG_EXCLUDE_RE.search(combo):
        return "likely_exclude_list_or_education"
    code_blocks_all = len(re.findall(r"^```", text, re.M)) // 2
    if re.search(r"\bgithub profile\b|\bprofile readme\b|\bprofile template\b", combo, re.I) or (x["full_name"].split("/")[0].lower() == x["full_name"].split("/")[1].lower() and not x.get("language") and code_blocks_all == 0 and len(text) < 4000):
        return "likely_exclude_profile"
    if re.search(r"\b(dotfiles|prompt|skills? collector|dotfile|config files?|keymap|colorscheme|theme palette|wallpapers?|wordlist|dataset|data dump|icon pack|font family|fonts)\b", combo, re.I) and not re.search(r"library|tool|cli|framework|compiler|engine|parser|sdk|package|server", desc, re.I):
        return "likely_exclude_resource_or_config"
    code_blocks = len(re.findall(r"^```", text, re.M)) // 2
    has_code_install = bool(re.search(r"pip install|npm install|yarn add|cargo install|go install|brew install|docker run|git clone|apt install|composer require|gem install", text, re.I))
    if x.get("language") and (INCLUDE_HINT_RE.search(desc) or has_code_install or code_blocks >= 3):
        return "likely_include_software"
    return "uncertain"

def compact(x):
    text = ""
    p = ROOT / (x.get("readme_local_path") or "")
    if x.get("readme_local_path") and p.exists():
        text = p.read_bytes().decode("utf-8", errors="replace")
    headings = []
    for ln in text.splitlines():
        m = re.match(r"^(#{1,3})\s+(.+?)\s*#*\s*$", ln)
        if m:
            h = re.sub(r"[`*_\[\]<>]", "", m.group(2)).strip()
            if h and len(h) <= 60:
                headings.append(h)
    lead_raw = re.sub(r"(?s)<[^>]+>", " ", text[:1200])
    lead_raw = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", lead_raw)
    lead_raw = re.sub(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)", " ", lead_raw)
    code_blocks = len(re.findall(r"^```", text, re.M)) // 2
    combo = " ".join([x["full_name"], x.get("description") or "", " ".join(x.get("topics") or [])])
    flags = sorted(set(m.group(0).lower().strip() for m in FLAG_RE.finditer(combo)))
    return {
        "rank": x["candidate_rank"], "full_name": x["full_name"], "stars": x["stars"],
        "language": x.get("language"), "created": (x.get("created_at") or "")[:10],
        "readme_status": x.get("readme_collection_status"),
        "desc": one_line(x.get("description") or "", 170),
        "flags": flags[:5],
        "readme_info": f"{x.get('readme_filename') or '-'} chars={x.get('readme_char_count') or 0} code={code_blocks}",
        "headings": headings[:5],
        "lead": one_line(lead_raw, 170),
        "auto_hint": auto_hint(x, text),
    }

cohorts = [(1, 2422, 3066), (2, 3067, 3711), (3, 3712, 4356), (4, 4357, 5000)]
manifest = []
for ci, lo, hi in cohorts:
    rows = [compact(x) for x in new if lo <= x["candidate_rank"] <= hi]
    assert len(rows) == hi - lo + 1, (ci, len(rows), hi - lo + 1)
    jsonl = OUT / f"eligibility_5000_cohort_{ci:03d}_ranks_{lo}_{hi}.jsonl"
    tsv = OUT / f"eligibility_5000_cohort_{ci:03d}_ranks_{lo}_{hi}.tsv"
    with jsonl.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cols = ["rank", "auto_hint", "full_name", "stars", "language", "desc", "flags", "readme_info", "headings", "lead"]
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
    from collections import Counter
    print(ci, lo, hi, len(rows), Counter(r["auto_hint"] for r in rows))
    manifest.append({"cohort": ci, "rank_start": lo, "rank_end": hi, "count": len(rows),
                     "jsonl": str(jsonl.relative_to(ROOT)).replace("\\", "/"), "tsv": str(tsv.relative_to(ROOT)).replace("\\", "/")})
(OUT / "eligibility_inputs_manifest_5000.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
