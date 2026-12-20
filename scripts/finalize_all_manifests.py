"""Merge all 8 eligibility cohorts (ranks 1-2421), apply documented overrides, and build expanded manifests."""
from __future__ import annotations
import csv, json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "manifest"
AUDIT = ROOT / "agent_outputs" / "audit"

cands = json.loads((MAN / "candidates.json").read_text(encoding="utf-8"))
by_rank = {c["candidate_rank"]: c for c in cands}
by_name = {c["full_name"]: c for c in cands}

decisions = []
for ci in range(1, 9):
    p = AUDIT / f"eligibility_decisions_cohort_{ci:03d}.json"
    rows = json.loads(p.read_text(encoding="utf-8"))
    decisions.extend(rows)
decisions.sort(key=lambda d: d["rank"])
assert len(decisions) == 2421, len(decisions)
assert [d["rank"] for d in decisions] == list(range(1, 2422))
for d in decisions:
    assert d["full_name"] == by_rank[d["rank"]]["full_name"], (d["rank"], d["full_name"])
    assert d["decision"] in ("include", "exclude"), d["rank"]
    if d["decision"] == "include":
        assert d["exclusion_reason"] is None and d["category"] and d["project_type"], d["rank"]
    else:
        assert d["category"] is None and d["project_type"] is None and d["exclusion_reason"], d["rank"]

# Overrides from the top-1,600 audit (see eligibility_overrides.json).
OVERRIDES_TOP = {
    "FortAwesome/Font-Awesome": {"decision": "include", "category": "framework_library", "project_type": "library_sdk", "exclusion_reason": None, "confidence": "high",
        "evidence": "Font Awesome v7 icon library and toolkit: npm/Composer packages, JavaScript/TypeScript tooling (js-packages), CSS/SCSS and SVG assets (override: substantive JS/CSS library, not merely assets)."},
    "virattt/ai-hedge-fund": {"decision": "include", "category": "ai_ml", "project_type": "application", "exclusion_reason": None, "confidence": "medium",
        "evidence": "Installable AI hedge-fund simulation app (pipx/pip package aihf, interactive app, 130 Python modules, pyproject/poetry); educational disclaimer does not negate functional software (override)."},
    "sickn33/agentic-awesome-skills": {"decision": "exclude", "category": None, "project_type": None, "exclusion_reason": "awesome_or_curated_list", "confidence": "medium",
        "evidence": "Primary artifact is an awesome-style curated catalog of 3,800+ agent skills (27k Markdown files, self-described 'Awesome Skills'); AAS Core tooling is secondary to the curated skill directory (override)."},
    "NARKOZ/hacker-scripts": {"decision": "exclude", "category": None, "project_type": None, "exclusion_reason": "other_non_technical", "confidence": "high",
        "evidence": "Novelty collection of joke automation scripts based on a blog story, not a coherent technical software project (override)."},
    "elementalsouls/Claude-BugHunter": {"decision": "include", "category": "security_crypto", "project_type": "dev_tool_plugin", "exclusion_reason": None, "confidence": "medium",
        "evidence": "Installable security-testing skill bundle shipping a substantive Python package (193 .py files, engine/mcp/eval/tests, pyproject) and MCP tooling for red-team workflows (override)."},
    "openwrt/openwrt": {"decision": "include", "category": "os_kernel", "project_type": "os_kernel", "exclusion_reason": None, "confidence": "high",
        "evidence": "Official OpenWrt source tree (11,810 files: target/, package/, toolchain/, scripts/) mirrored to GitHub from git.openwrt.org; represents the independent OpenWrt project, not a redundant fork (override)."},
}
# Additional coordinator overrides for expanded cohorts are appended here after manual review.
OVERRIDES_EXTRA_PATH = ROOT / "datasets" / "eligibility_overrides_expanded.json"
OVERRIDES_EXTRA = json.loads(OVERRIDES_EXTRA_PATH.read_text(encoding="utf-8")) if OVERRIDES_EXTRA_PATH.exists() else {}
OVERRIDES = {**OVERRIDES_TOP, **OVERRIDES_EXTRA}

by_name_dec = {d["full_name"]: d for d in decisions}
override_log = []
for full, ov in OVERRIDES.items():
    assert full in by_name_dec, f"override for unknown repo {full}"
    old = by_name_dec[full]
    merged = dict(old)
    merged.update(ov)
    by_name_dec[full] = merged
    override_log.append({"full_name": full,
                         "candidate_rank": merged["rank"],
                         "changed": any(old.get(k) != v for k, v in ov.items()),
                         "previous": {k: old.get(k) for k in ("decision", "category", "project_type", "exclusion_reason", "confidence", "evidence")},
                         "final": ov})
decisions = [by_name_dec[by_rank[r]["full_name"]] for r in range(1, 2422)]

# Include candidate_rank alias for clarity
for d in decisions:
    d["candidate_rank"] = d["rank"]

(MAN / "eligibility_decisions_all.json").write_text(json.dumps(decisions, ensure_ascii=False, indent=2), encoding="utf-8")
(ROOT / "datasets" / "eligibility_overrides_all.json").write_text(json.dumps(override_log, ensure_ascii=False, indent=2), encoding="utf-8")

# Candidate metadata with final collected README metadata
final_meta = {r["candidate_rank"]: r for r in json.loads((MAN / "candidates_final_all.json").read_text(encoding="utf-8"))}
assert len(final_meta) == 2421

# All candidate analysis manifest
all_rows = []
for d in decisions:
    rk = d["rank"]
    c = dict(final_meta[rk])
    c.update({
        "eligibility_decision": d["decision"],
        "category": d["category"],
        "project_type": d["project_type"],
        "exclusion_reason": d["exclusion_reason"],
        "eligibility_confidence": d["confidence"],
        "eligibility_evidence": d["evidence"],
    })
    all_rows.append(c)
(MAN / "all_candidates_analyzed.json").write_text(json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8")

# Qualifying set ranked by discovery-time star count; tie-break candidate_rank.
qual = []
for d in decisions:
    if d["decision"] != "include":
        continue
    rk = d["rank"]
    c = dict(final_meta[rk])
    c.update({
        "eligible_candidate_rank": rk,
        "category": d["category"],
        "project_type": d["project_type"],
        "eligibility_confidence": d["confidence"],
        "eligibility_evidence": d["evidence"],
        "eligibility_decision_source": "coordinator_override" if c["full_name"] in OVERRIDES else "subagent_audit",
    })
    qual.append(c)
qual.sort(key=lambda x: (-x["stars"], x["eligible_candidate_rank"]))
for i, c in enumerate(qual, start=1):
    c["global_rank"] = i
(Q_ := len(qual))
(MAN / "qualifying_repositories_all.json").write_text(json.dumps(qual, ensure_ascii=False, indent=2), encoding="utf-8")
# Add global_rank to all-candidate rows for qualifying repos
qrank_by_cand = {r["eligible_candidate_rank"]: r["global_rank"] for r in qual}
for row in all_rows:
    row["global_rank"] = qrank_by_cand.get(row["candidate_rank"])
(MAN / "all_candidates_analyzed.json").write_text(json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8")

# Top 1000 must match the verified top-1000 manifest
top_old = json.loads((MAN / "repositories_final.json").read_text(encoding="utf-8"))
old_names = [r["full_name"] for r in top_old]
new_names = [r["full_name"] for r in qual[:1000]]
if old_names != new_names:
    print("WARNING: top-1000 membership/order changed vs existing repositories_final.json")
    print("only in old:", [n for n in old_names if n not in set(new_names)][:20])
    print("only in new:", [n for n in new_names if n not in set(old_names)][:20])
else:
    print("Top-1000 membership/order matches existing manifest.")

# Candidate pool summary
pool_summary = {
    "candidate_pool_size": len(decisions),
    "qualifying_repositories": len(qual),
    "excluded_repositories": sum(1 for d in decisions if d["decision"] == "exclude"),
    "candidates_with_readme": sum(1 for r in all_rows if r.get("collection_status") == "ok"),
    "candidates_missing_readme": sum(1 for r in all_rows if r.get("collection_status") == "missing_readme"),
    "exclusion_reasons": dict(Counter(d["exclusion_reason"] for d in decisions if d["decision"] == "exclude")),
    "qualifying_categories": dict(Counter(d["category"] for d in decisions if d["decision"] == "include")),
    "qualifying_project_types": dict(Counter(d["project_type"] for d in decisions if d["decision"] == "include")),
    "rank_1000_candidate_rank": qual[999]["eligible_candidate_rank"],
    "rank_1000_full_name": qual[999]["full_name"],
    "rank_1000_stars": qual[999]["stars"],
    "rank_1001_full_name": qual[1000]["full_name"],
    "rank_1001_stars": qual[1000]["stars"],
    "rank_last_full_name": qual[-1]["full_name"],
    "rank_last_stars": qual[-1]["stars"],
    "rank_last_candidate_rank": qual[-1]["eligible_candidate_rank"],
    "overrides_applied": len([x for x in override_log if x["changed"]]),
    "low_confidence_includes": sum(1 for d in decisions if d["decision"] == "include" and d["confidence"] == "low"),
    "low_confidence_excludes": sum(1 for d in decisions if d["decision"] == "exclude" and d["confidence"] == "low"),
}
(MAN / "eligibility_summary_all.json").write_text(json.dumps(pool_summary, ensure_ascii=False, indent=2), encoding="utf-8")

# CSVs
elig_fields = ["candidate_rank", "full_name", "decision", "category", "project_type", "exclusion_reason", "confidence", "evidence"]
with (MAN / "eligibility_decisions_all.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=elig_fields, extrasaction="ignore")
    w.writeheader()
    for d in decisions:
        row = {"candidate_rank": d["rank"], "full_name": d["full_name"], "decision": d["decision"], "category": d["category"], "project_type": d["project_type"], "exclusion_reason": d["exclusion_reason"], "confidence": d["confidence"], "evidence": d["evidence"]}
        w.writerow(row)
q_fields = ["global_rank", "eligible_candidate_rank", "full_name", "owner", "repo_url", "stars", "forks", "description", "language", "category", "project_type", "created_at", "updated_at", "pushed_at", "default_branch", "is_archived", "license", "readme_filename", "readme_char_count", "readme_word_count", "collection_status", "latest_commit_sha"]
with (MAN / "qualifying_repositories_all.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=q_fields, extrasaction="ignore")
    w.writeheader()
    for r in qual:
        row = dict(r)
        row["description"] = (row.get("description") or "").replace("\n", " ")[:500]
        w.writerow(row)

print(json.dumps(pool_summary, indent=2))
print("Top 10 qualifying:", [(r["global_rank"], r["full_name"], r["stars"]) for r in qual[:10]])
print("Qual ranks 995-1005:", [(r["global_rank"], r["full_name"], r["stars"]) for r in qual[994:1005]])
print("Last 5 qualifying:", [(r["global_rank"], r["full_name"], r["stars"]) for r in qual[-5:]])
