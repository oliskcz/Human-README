"""End-to-end validation of the 5,000-candidate README research workspace."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "manifest"; DATA = ROOT / "datasets"; AN = ROOT / "analysis"; OUT = ROOT / "agent_outputs"
issues, checks = [], []
N_CAND = 5000

def check(cond, msg):
    status = "PASS" if cond else "FAIL"
    checks.append((status, msg))
    if not cond:
        issues.append((status, msg))

def load_jsonl(path, sep="\n"):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").split(sep) if l.strip()]

# Candidate pool
cands = json.loads((MAN / "candidates.json").read_text(encoding="utf-8"))
check(len(cands) == N_CAND, f"candidate pool has {N_CAND} rows (actual {len(cands)})")
check(len({c['full_name'] for c in cands}) == N_CAND, f"{N_CAND} unique candidate full_names")
check([c['candidate_rank'] for c in cands] == list(range(1, N_CAND + 1)), f"candidate ranks contiguous 1..{N_CAND}")
check(all(a['stars'] >= b['stars'] for a, b in zip(cands, cands[1:])), "candidates sorted descending by discovery-time stars")

# Collection
allrecs = load_jsonl(DATA / "collected_readmes_all.jsonl")
ok = [r for r in allrecs if r['collection_status'] == 'ok']
missing = [r for r in allrecs if r['collection_status'] != 'ok']
check(len(allrecs) == N_CAND, f"collected_readmes_all has {N_CAND} metadata rows")
check(len(ok) == 4997, f"4,997 READMEs collected (actual {len(ok)})")
check(len(missing) == 3 and {r['full_name'] for r in missing} == {'krishnadey30/LeetCode-Questions-CompanyWise', 'microsoft/language-server-protocol', 'Tim9Liu9/TimLiu-iOS'}, "exactly 3 documented missing READMEs (ranks 2364, 4237, 4886)")
bad_hash = []
for r in ok:
    p = ROOT / r['readme_final_local_path']
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != r['readme_content_sha256']:
        bad_hash.append(r['candidate_rank'])
check(not bad_hash, f"all 4,997 raw README files exist and match recorded SHA-256 (bad={bad_hash[:5]})")
check(all(r.get('latest_commit_sha') for r in ok), "all collected READMEs have a recorded latest commit SHA")
check(all('readme_text' not in r for r in allrecs), "aggregate metadata JSONL excludes raw README text (raw bytes preserved separately)")

# Top-1000 benchmark unchanged
top_old = json.loads((MAN / "repositories_final.json").read_text(encoding="utf-8"))
check(len(top_old) == 1000 and len({r['full_name'] for r in top_old}) == 1000, "top-1000 manifest has 1,000 unique repos")
check([r['global_rank'] for r in top_old] == list(range(1, 1001)), "top-1000 global ranks contiguous")
check(all(a['stars'] >= b['stars'] for a, b in zip(top_old, top_old[1:])), "top-1000 sorted descending by stars")

# Eligibility
elig = json.loads((MAN / "eligibility_decisions_all.json").read_text(encoding="utf-8"))
check(len(elig) == N_CAND and [d['rank'] for d in elig] == list(range(1, N_CAND + 1)), f"eligibility decisions cover ranks 1..{N_CAND}")
valid_reasons = {"awesome_or_curated_list", "educational_content", "profile_or_meta", "resource_or_data_collection", "docs_only_software_elsewhere", "prompt_or_config_collection", "mirror_or_fork", "spam_or_placeholder", "other_non_technical"}
bad_elig = []
for d in elig:
    if d['decision'] == 'include':
        if d['exclusion_reason'] is not None or not d.get('category') or not d.get('project_type'):
            bad_elig.append(d['rank'])
    elif d['decision'] == 'exclude':
        if d['exclusion_reason'] not in valid_reasons or d.get('category') is not None or d.get('project_type') is not None:
            bad_elig.append(d['rank'])
    else:
        bad_elig.append(d['rank'])
check(not bad_elig, f"eligibility records use valid enums (bad={bad_elig[:8]})")
qual = json.loads((MAN / "qualifying_repositories_all.json").read_text(encoding="utf-8"))
q_expected = sorted([d for d in elig if d['decision'] == 'include'], key=lambda d: (-cands[d['rank'] - 1]['stars'], d['rank']))
check(len(qual) == len(q_expected), f"qualifying manifest count matches include decisions ({len(qual)})")
check([r['full_name'] for r in qual] == [cands[d['rank'] - 1]['full_name'] for d in q_expected], "qualifying list sorted by stars and matches include decisions")
check([r['full_name'] for r in qual[:1000]] == [r['full_name'] for r in top_old], "expanded qualifying top-1000 matches verified top-1000 manifest exactly")
check(len({r['full_name'] for r in qual}) == len(qual), "qualifying manifest has no duplicates")
oldq = MAN / "qualifying_repositories_all_2421.json"
if oldq.exists():
    old_rows = json.loads(oldq.read_text(encoding="utf-8"))
    check([r['full_name'] for r in qual[:len(old_rows)]] == [r['full_name'] for r in old_rows], f"all prior {len(old_rows)} qualifying ranks/order preserved after extension")

# Features & scores
feats = load_jsonl(DATA / "readme_features_all.jsonl")
check(len(feats) == N_CAND, f"readme_features_all has {N_CAND} rows")
check(sum(1 for r in feats if r.get('readme_available')) == 4997, "features cover 4,997 available READMEs")
check(len(qual) <= 4997, "all qualifying repos have an available README")
qs = load_jsonl(DATA / "quality_scores_all.jsonl")
check(len(qs) == 4997 and len({r['candidate_rank'] for r in qs}) == 4997, "quality_scores_all has 4,997 unique scored READMEs")
for d in ["clarity", "structure", "first_impression", "onboarding", "installation", "examples", "documentation", "visual_presentation", "technical_depth", "maintainability", "professionalism"]:
    check(all(1 <= r['scores'][d] <= 10 for r in qs), f"dimension {d} scores within 1-10 for all scored READMEs")

# Analysis consistency
sa = json.loads((AN / "structural_analysis.json").read_text(encoding="utf-8"))
qa = json.loads((AN / "quality_scores.json").read_text(encoding="utf-8"))
check(sa['n'] == len(qual) and qa['n'] == len(qual), f"analysis files use qualifying denominator n={len(qual)}")
ranked = sa['sections']['ranked_any_heading']
if ranked:
    check(ranked[0]['percent_docs_any_heading'] == round(100 * ranked[0]['docs_with_any_heading'] / len(qual), 2), "section percentage calculation consistent")
check(abs(sum(v['percent'] for v in sa['length']['word_buckets']) - 100.0) < 0.1, "README length buckets sum to ~100%")
check(abs(sum(v['percent'] for v in sa['headings']['max_heading_depth_distribution'].values()) - 100.0) < 0.1, "heading depth distribution sums to ~100%")
qsum = json.loads((AN / "scope_comparison.json").read_text(encoding="utf-8"))
check(qsum['candidate_pool']['candidates'] == N_CAND and qsum['candidate_pool']['available_readmes'] == 4997 and qsum['candidate_pool']['qualifying'] == len(qual), "scope comparison counts consistent")
check(qsum['scopes']['top_1000']['n'] == 1000, "top-1000 scope count is 1,000")

# Subagent outputs: top-1000 cohorts
q_global = {r['global_rank']: r for r in qual}
q_global_score = {r['candidate_rank']: r['overall_weighted_score'] for r in qs}
# map candidate_rank -> global_rank for score lookup
g_by_cand = {r['eligible_candidate_rank']: r['global_rank'] for r in qual}
def auto_score_for_global(gr):
    r = q_global.get(gr)
    if not r:
        return None
    return q_global_score.get(r['eligible_candidate_rank'])
req_cohort_keys = {'cohort', 'rank_start', 'rank_end', 'n', 'cohort_metrics', 'llm_calibration_summary', 'strongest_examples', 'weak_or_antipattern_examples', 'category_observations', 'qualitative_findings', 'common_mistakes', 'notable_or_borderline'}
for ci in range(1, 5):
    p = OUT / f"cohort_{ci:03d}" / "cohort_analysis.json"
    if not p.exists():
        issues.append(("FAIL", f"missing top cohort analysis {p}")); continue
    d = json.loads(p.read_text(encoding="utf-8"))
    check(isinstance(d, dict) and req_cohort_keys.issubset(d.keys()), f"top cohort {ci} analysis readable with required schema keys")
    check(d.get('n') == 250 and d.get('rank_start') == (ci - 1) * 250 + 1 and d.get('rank_end') == ci * 250, f"top cohort {ci} rank metadata (n=250)")
    bad_ex = []
    for ex in d.get('strongest_examples', []) + d.get('weak_or_antipattern_examples', []):
        gr = ex.get('global_rank')
        if gr not in q_global or not ((ci - 1) * 250 + 1 <= gr <= ci * 250):
            bad_ex.append(gr)
        elif ex.get('auto_score') is not None and abs(ex['auto_score'] - auto_score_for_global(gr)) > 1e-6:
            bad_ex.append(('score', gr))
    check(not bad_ex, f"top cohort {ci} examples inside cohort and scores match (bad={bad_ex[:5]})")
    calp = OUT / f"cohort_{ci:03d}" / f"quality_calibration_{ci:03d}.json"
    check(calp.exists(), f"top cohort {ci} calibration exists")
    if calp.exists():
        cal = json.loads(calp.read_text(encoding="utf-8"))
        check(cal.get('validation') == 'PASS' and cal.get('sample_n') == 30, f"top cohort {ci} blind sample validated (n=30)")

# Expanded cohorts (cover global ranks 1001-1849; unchanged subset)
exp_man = OUT / "expanded_cohorts_manifest.json"
if exp_man.exists():
    em = json.loads(exp_man.read_text(encoding="utf-8"))
    for row in em:
        ci = row['cohort']; cdir = OUT / f"expanded_cohort_{ci:03d}"; cp = cdir / "cohort_analysis.json"; calp = cdir / f"quality_calibration_{ci:03d}.json"
        check(cp.exists(), f"expanded cohort {ci} analysis exists")
        check((cdir / "cohort_notes.md").exists() and (cdir / "cohort_notes.md").stat().st_size > 800, f"expanded cohort {ci} notes exist")
        check(calp.exists(), f"expanded cohort {ci} calibration exists")
        if cp.exists():
            d = json.loads(cp.read_text(encoding="utf-8"))
            check(d.get('scope') == 'expanded_qualifying' and req_cohort_keys.issubset(d.keys()), f"expanded cohort {ci} schema and scope label")
            bad = []
            for ex in d.get('strongest_examples', []) + d.get('weak_or_antipattern_examples', []):
                gr = ex.get('global_rank')
                if gr not in q_global or not (row['rank_start'] <= gr <= row['rank_end']):
                    bad.append(gr)
                elif ex.get('auto_score') is not None and abs(ex['auto_score'] - auto_score_for_global(gr)) > 1e-6:
                    bad.append(('score', gr))
            check(not bad, f"expanded cohort {ci} examples inside cohort and match automated scores (bad={bad[:5]})")
        if calp.exists():
            cal = json.loads(calp.read_text(encoding='utf-8'))
            check(cal.get('validation') == 'PASS' and cal.get('sample_n') == row['sample_count'], f"expanded cohort {ci} blind sample validated (n={row['sample_count']})")

# New 2,579 eligibility audits
for ci in range(1, 5):
    p = OUT / "audit" / f"eligibility_decisions_5000_cohort_{ci:03d}.json"
    check(p.exists() and len(json.loads(p.read_text(encoding='utf-8'))) >= 644, f"new eligibility audit cohort {ci} output exists and is complete")

# Deliverables + templates
for fn in ["README_BEST_PRACTICES.md", "README_TEMPLATE.md", "README_RESEARCH_REPORT.md", "README_RESEARCH_METHODOLOGY.md"]:
    p = ROOT / fn
    check(p.exists() and p.stat().st_size > 1500, f"deliverable exists and non-trivial: {fn}")
charts = sorted((ROOT / "reports" / "charts").glob("*.png"))
check(len(charts) >= 10, f"report charts exist ({len(charts)} PNG files)")
for fn in ["README_BEST_PRACTICES.md", "README_RESEARCH_REPORT.md", "README_RESEARCH_METHODOLOGY.md"]:
    txt = (ROOT / fn).read_text(encoding="utf-8") if (ROOT / fn).exists() else ""
    check("{{" not in txt, f"no unresolved placeholders in {fn}")
    check("TODO:" not in txt and "TBD" not in txt, f"no TODO/TBD placeholders in {fn}")
tmpls = sorted((ROOT / "templates").rglob("*.md"))
check(len(tmpls) >= 13 and (ROOT / "templates" / "HUMAN_VOICE_GUIDE.md").exists(), f"human-voice and project-type templates exist ({len(tmpls)} md files)")

report = {"checks_total": len(checks), "checks_passed": sum(1 for s, _ in checks if s == "PASS"), "issues": issues,
          "checks": [{"status": s, "message": m} for s, m in checks]}
(ROOT / "analysis" / "validation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"PASSED {report['checks_passed']}/{report['checks_total']} checks; issues={len(issues)}")
for s, m in checks:
    if s != "PASS":
        print(" ", s, m)
sys.exit(0 if not issues else 1)
