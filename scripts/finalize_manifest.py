"""Merge four eligibility audits, apply documented coordinator overrides, and build the top-1,000 manifest."""
from __future__ import annotations
import csv, json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "manifest"
AUDIT = ROOT / "agent_outputs" / "audit"

cands = json.loads((MAN / "candidates.json").read_text(encoding="utf-8"))
by_name = {c["full_name"]: c for c in cands}
decisions = []
for i in range(1, 5):
    decisions.extend(json.loads((AUDIT / f"eligibility_decisions_cohort_{i:03d}.json").read_text(encoding="utf-8")))
decisions.sort(key=lambda d: d["rank"])
assert len(decisions) == 1600 and [d["rank"] for d in decisions] == list(range(1, 1601))

# Coordinator overrides after manual evidence review (see evidence strings).
OVERRIDES = {
    "FortAwesome/Font-Awesome": {
        "decision": "include", "category": "framework_library", "project_type": "library_sdk",
        "exclusion_reason": None, "confidence": "high",
        "evidence": "Font Awesome v7 icon library and toolkit: npm/Composer packages, JavaScript/TypeScript tooling (js-packages), CSS/SCSS and SVG assets (override: substantive JS/CSS library, not merely assets).",
    },
    "virattt/ai-hedge-fund": {
        "decision": "include", "category": "ai_ml", "project_type": "application",
        "exclusion_reason": None, "confidence": "medium",
        "evidence": "Installable AI hedge-fund simulation app (pipx/pip package aihf, interactive app, 130 Python modules, pyproject/poetry); educational disclaimer does not negate functional software (override).",
    },
    "sickn33/agentic-awesome-skills": {
        "decision": "exclude", "category": None, "project_type": None,
        "exclusion_reason": "awesome_or_curated_list", "confidence": "medium",
        "evidence": "Primary artifact is an awesome-style curated catalog of 3,800+ agent skills (27k Markdown files, self-described 'Awesome Skills'); AAS Core tooling is secondary to the curated skill directory (override).",
    },
    "NARKOZ/hacker-scripts": {
        "decision": "exclude", "category": None, "project_type": None,
        "exclusion_reason": "other_non_technical", "confidence": "high",
        "evidence": "Novelty collection of joke automation scripts based on a blog story, not a coherent technical software project (override).",
    },
    "elementalsouls/Claude-BugHunter": {
        "decision": "include", "category": "security_crypto", "project_type": "dev_tool_plugin",
        "exclusion_reason": None, "confidence": "medium",
        "evidence": "Installable security-testing skill bundle shipping a substantive Python package (193 .py files, engine/mcp/eval/tests, pyproject) and MCP tooling for red-team workflows (override).",
    },
    "openwrt/openwrt": {
        "decision": "include", "category": "os_kernel", "project_type": "os_kernel",
        "exclusion_reason": None, "confidence": "high",
        "evidence": "Official OpenWrt source tree (11,810 files: target/, package/, toolchain/, scripts/) mirrored to GitHub from git.openwrt.org; represents the independent OpenWrt project, not a redundant fork (override).",
    },
}

by_rank = {d["rank"]: d for d in decisions}
audit_log = []
for full, ov in OVERRIDES.items():
    c = by_name[full]
    rank = c["candidate_rank"]
    old = by_rank[rank]
    assert old["full_name"] == full
    changed = any(old.get(k) != v for k, v in ov.items())
    audit_log.append({"rank": rank, "full_name": full, "changed": changed,
                      "previous": {k: old.get(k) for k in ("decision", "category", "project_type", "exclusion_reason", "confidence", "evidence")},
                      "final": ov})
    merged = dict(old)
    merged.update(ov)
    by_rank[rank] = merged

decisions = [by_rank[r] for r in sorted(by_rank)]
assert len(decisions) == 1600
for d in decisions:
    d["full_name"] = cands[d["rank"] - 1]["full_name"]

# Consolidate full audit table
(MAN / "eligibility_decisions_1600.json").write_text(json.dumps(decisions, ensure_ascii=False, indent=2), encoding="utf-8")
(ROOT / "datasets" / "eligibility_overrides.json").write_text(json.dumps(audit_log, ensure_ascii=False, indent=2), encoding="utf-8")

included = [d for d in decisions if d["decision"] == "include"]
included.sort(key=lambda d: d["rank"])
assert len(included) >= 1000, len(included)
final_1000 = included[:1000]

# Build final repository manifest
repos = []
for i, d in enumerate(final_1000, start=1):
    c = dict(by_name[d["full_name"]])
    c.update({
        "global_rank": i,
        "eligible_candidate_rank": d["rank"],
        "category": d["category"],
        "project_type": d["project_type"],
        "eligibility_confidence": d["confidence"],
        "eligibility_evidence": d["evidence"],
        "eligibility_decision_source": "coordinator_override" if d["full_name"] in OVERRIDES else "subagent_audit",
    })
    repos.append(c)

# Checks
assert len(repos) == 1000
assert len({r["full_name"] for r in repos}) == 1000
assert [r["stars"] for r in repos] == sorted([r["stars"] for r in repos], reverse=True)
assert [r["global_rank"] for r in repos] == list(range(1, 1001))

(MAN / "repositories_final.json").write_text(json.dumps(repos, ensure_ascii=False, indent=2), encoding="utf-8")

# Eligibility pool summary (top 1600)
pool_summary = {
    "candidates_audited": 1600,
    "candidate_includes": sum(d["decision"] == "include" for d in decisions),
    "candidate_excludes": sum(d["decision"] == "exclude" for d in decisions),
    "exclusion_reasons": dict(Counter(d["exclusion_reason"] for d in decisions if d["decision"] == "exclude")),
    "include_categories": dict(Counter(d["category"] for d in decisions if d["decision"] == "include")),
    "final_rank_1000_candidate_rank": final_1000[-1]["rank"],
    "final_rank_1000_full_name": final_1000[-1]["full_name"],
    "final_rank_1000_stars": by_name[final_1000[-1]["full_name"]]["stars"],
    "next_excluded_eligible_rank": included[1000]["rank"] if len(included) > 1000 else None,
    "next_excluded_eligible_full_name": included[1000]["full_name"] if len(included) > 1000 else None,
    "next_excluded_eligible_stars": by_name[included[1000]["full_name"]]["stars"] if len(included) > 1000 else None,
    "overrides_applied": len([x for x in audit_log if x["changed"]]),
}
(MAN / "eligibility_summary.json").write_text(json.dumps(pool_summary, ensure_ascii=False, indent=2), encoding="utf-8")

fields = ["global_rank", "eligible_candidate_rank", "full_name", "owner", "repo_url", "stars", "forks",
          "description", "language", "category", "project_type", "created_at", "updated_at", "pushed_at",
          "default_branch", "is_archived", "license", "readme_filename", "readme_char_count", "readme_word_count"]
with (MAN / "repositories.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for r in repos:
        row = dict(r)
        row["description"] = (row.get("description") or "").replace("\n", " ")[:500]
        w.writerow(row)

print(json.dumps(pool_summary, indent=2))
print("Top 12:")
for r in repos[:12]:
    print(r["global_rank"], r["full_name"], r["stars"], r["category"])
print("Last 12:")
for r in repos[-12:]:
    print(r["global_rank"], r["full_name"], r["stars"], r["category"], "source_rank", r["eligible_candidate_rank"])
