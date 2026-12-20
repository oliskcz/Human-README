"""Expanded analysis across all candidate READMEs, all qualifying repositories, and top-1,000.

Reads features_all.jsonl, quality_scores_all.jsonl, qualifying_repositories_all.json.
Writes:
  analysis/structural_analysis.json               (qualifying scope; primary key)
  analysis/structural_analysis_all_candidates.json
  analysis/structural_analysis_top1000.json
  analysis/section_frequencies.csv
  analysis/quality_scores.json
  analysis/category_analysis.json
  analysis/scope_comparison.json
"""
from __future__ import annotations

import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datasets"
AN = ROOT / "analysis"
AN.mkdir(exist_ok=True)

feats_all = [json.loads(l) for l in (DATA / "readme_features_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
qual_meta_list = json.loads((ROOT / "manifest" / "qualifying_repositories_all.json").read_text(encoding="utf-8"))
qual_meta = {r["eligible_candidate_rank"]: r for r in qual_meta_list}
quality_all = [json.loads(l) for l in (DATA / "quality_scores_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
q_by_cand = {r["candidate_rank"]: r for r in quality_all}
all_meta = {r["candidate_rank"]: r for r in json.loads((ROOT / "manifest" / "all_candidates_analyzed.json").read_text(encoding="utf-8"))}

# Enrich feature rows with resolved metadata.
feats_enriched = []
for f in feats_all:
    if not f.get("readme_available"):
        continue
    rk = f["candidate_rank"]
    f = dict(f)
    m = all_meta.get(rk, {})
    q = qual_meta.get(rk)
    f["eligibility_decision"] = m.get("eligibility_decision")
    f["is_qualifying"] = q is not None
    f["global_rank"] = q["global_rank"] if q else None
    f["category"] = q["category"] if q else None
    f["project_type"] = q["project_type"] if q else None
    f["stars"] = m.get("stars", f.get("stars"))
    f["primary_language"] = m.get("language", f.get("language"))
    f["languages"] = m.get("languages", {})
    f["is_archived"] = m.get("is_archived")
    feats_enriched.append(f)
assert len(feats_enriched) == sum(1 for f in feats_all if f.get("readme_available"))

qual_feats = sorted([f for f in feats_enriched if f["is_qualifying"]], key=lambda x: x["global_rank"])
top_feats = [f for f in qual_feats if f["global_rank"] <= 1000]
rest_feats = [f for f in qual_feats if f["global_rank"] > 1000]
excl_feats = [f for f in feats_enriched if not f["is_qualifying"]]
assert len(qual_feats) == len(qual_meta_list)
print(f"scopes: all={len(feats_enriched)} qualifying={len(qual_feats)} top1000={len(top_feats)} rest_qualifying={len(rest_feats)} excluded={len(excl_feats)}")


def pct(x: float, n: int) -> float:
    return round(100.0 * x / n, 2) if n else 0.0


def quant(vals, q):
    if not vals:
        return None
    vals = sorted(vals)
    if len(vals) == 1:
        return vals[0]
    pos = (len(vals) - 1) * q
    lo, hi = int(pos), min(int(pos) + 1, len(vals) - 1)
    return vals[lo] * (1 - (pos - lo)) + vals[hi] * (pos - lo)


def num_summary(vals, digits=1):
    vals = [v for v in vals if isinstance(v, (int, float)) and v is not None]
    if not vals:
        return {}
    return {
        "count": len(vals), "mean": round(statistics.mean(vals), digits), "median": round(statistics.median(vals), digits),
        "stdev": round(statistics.pstdev(vals), digits) if len(vals) > 1 else 0.0,
        "min": round(min(vals), digits), "max": round(max(vals), digits),
        "p10": round(quant(vals, 0.10), digits), "p25": round(quant(vals, 0.25), digits),
        "p75": round(quant(vals, 0.75), digits), "p90": round(quant(vals, 0.90), digits),
        "p95": round(quant(vals, 0.95), digits), "p99": round(quant(vals, 0.99), digits),
    }


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return round(num / (dx * dy), 3) if dx and dy else None


def rank_values(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    out = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            out[order[k]] = avg
        i = j + 1
    return out


def spearman(xs, ys):
    if len(xs) < 3:
        return None
    return pearson(rank_values(xs), rank_values(ys))


ELEMENT_KEYS = [
    "has_h1", "has_project_title", "starts_with_h1", "has_toc", "toc_heading", "has_collapsible", "has_tables",
    "has_html", "has_centered_header", "has_badges", "has_logo_or_banner", "has_screenshots", "has_gif", "has_video",
    "has_architecture_section", "has_architecture_image", "has_architecture_diagram", "has_license_info",
    "has_contributing_info", "has_security_info", "has_citation_info", "has_changelog_info", "has_code_of_conduct",
    "has_external_docs", "has_demo", "has_star_history", "has_install_section", "has_install_command",
    "has_package_manager_install", "has_docker_install", "has_git_clone", "has_source_build", "has_install_script",
    "has_prerequisites_info", "has_quickstart_section", "has_usage_section", "has_getting_started",
    "has_minimal_example", "has_features_section", "has_about_section", "has_docs_section", "has_configuration_section",
    "has_api_section", "has_cli_section", "has_prerequisites_section", "has_development_section", "has_testing_section",
    "has_contributing_section", "has_license_section", "has_security_section", "has_roadmap_section",
    "has_changelog_section", "has_faq_section", "has_troubleshooting_section", "has_community_section",
    "has_support_section", "has_screenshots_section", "has_deployment_section", "has_performance_section",
    "has_models_data_section", "has_plugins_section", "has_emoji", "has_header_badge_wall", "likely_english",
    "has_cli_code", "has_api_code",
]


def structural_stats(rows):
    N = len(rows)
    word_counts = [r["word_count"] for r in rows]
    char_counts = [r["char_count"] for r in rows]
    buckets = [
        ("<100 words", sum(1 for w in word_counts if w < 100)),
        ("100-399 words", sum(1 for w in word_counts if 100 <= w < 400)),
        ("400-999 words", sum(1 for w in word_counts if 400 <= w < 1000)),
        ("1,000-2,499 words", sum(1 for w in word_counts if 1000 <= w < 2500)),
        ("2,500-4,999 words", sum(1 for w in word_counts if 2500 <= w < 5000)),
        (">=5,000 words", sum(1 for w in word_counts if w >= 5000)),
    ]
    intro_buckets = [
        ("0 words", sum(1 for r in rows if r["intro_words"] == 0)),
        ("1-20 words", sum(1 for r in rows if 1 <= r["intro_words"] <= 20)),
        ("21-60 words", sum(1 for r in rows if 21 <= r["intro_words"] <= 60)),
        ("61-120 words", sum(1 for r in rows if 61 <= r["intro_words"] <= 120)),
        ("121-250 words", sum(1 for r in rows if 121 <= r["intro_words"] <= 250)),
        (">250 words", sum(1 for r in rows if r["intro_words"] > 250)),
    ]
    all_cats = sorted({c for r in rows for c in r["section_categories_any"]} | {c for r in rows for c in r["section_categories_top"]})
    section_stats = {}
    for cat in all_cats:
        any_docs = [r for r in rows if cat in r["section_categories_any"]]
        top_docs = [r for r in rows if cat in r["section_categories_top"]]
        heading_hits = sum(1 for r in rows for s in r["sections"] if cat in (s.get("categories") or [s["primary_category"]]) or s["primary_category"] == cat)
        top_positions = [r["section_category_top_index"][cat] for r in top_docs if cat in r.get("section_category_top_index", {})]
        top_rel = [r["section_category_top_relpos"][cat] for r in top_docs if cat in r.get("section_category_top_relpos", {})]
        last3 = sum(1 for r in top_docs if cat in r["top_section_categories"] and r["top_section_categories"].index(cat) >= max(0, len(r["top_section_categories"]) - 3))
        section_stats[cat] = {
            "category": cat,
            "docs_with_any_heading": len(any_docs), "percent_docs_any_heading": pct(len(any_docs), N),
            "docs_with_top_level_section": len(top_docs), "percent_docs_top_level_section": pct(len(top_docs), N),
            "heading_mentions_total": heading_hits,
            "median_top_level_index": round(statistics.median(top_positions), 2) if top_positions else None,
            "median_top_level_relative_position": round(statistics.median(top_rel), 3) if top_rel else None,
            "first_three_share_of_docs_with_section": pct(sum(1 for r in top_docs if cat in r.get("section_category_top_index", {}) and r["section_category_top_index"][cat] < 3), len(top_docs)),
            "last_three_share_of_docs_with_section": pct(last3, len(top_docs)),
        }
    ranked_any = sorted(section_stats.values(), key=lambda v: (-v["docs_with_any_heading"], v["category"]))
    ranked_top = sorted(section_stats.values(), key=lambda v: (-v["docs_with_top_level_section"], v["category"]))

    first_section = Counter(r["top_section_categories"][0] for r in rows if r["top_section_categories"])
    second_section = Counter(r["top_section_categories"][1] for r in rows if len(r["top_section_categories"]) > 1)
    last_section = Counter(r["top_section_categories"][-1] for r in rows if r["top_section_categories"])
    transitions = Counter()
    for r in rows:
        seq = r["top_section_categories"]
        for a, b in zip(seq, seq[1:]):
            transitions[(a, b)] += 1
    seq_first5 = Counter(tuple(r["top_section_categories"][:5]) for r in rows if len(r["top_section_categories"]) >= 3)
    order_evidence = {}
    for cat in ["about", "features", "installation", "quickstart", "usage", "examples", "configuration", "api", "cli", "architecture", "documentation", "contributing", "development", "testing", "deployment", "performance", "security", "license", "acknowledgements", "sponsors"]:
        entries = [(r["top_section_categories"].index(cat), r["section_category_top_relpos"].get(cat, 0), len(r["top_section_categories"])) for r in rows if cat in r["top_section_categories"]]
        if entries:
            order_evidence[cat] = {
                "n": len(entries), "median_index": round(statistics.median([e[0] for e in entries]), 2),
                "median_relative_position": round(statistics.median([e[1] for e in entries]), 3),
                "mean_relative_position": round(statistics.mean([e[1] for e in entries]), 3),
                "percent_in_first_3": round(100 * sum(1 for e in entries if e[0] < 3) / len(entries), 2),
                "percent_in_first_5": round(100 * sum(1 for e in entries if e[0] < 5) / len(entries), 2),
                "percent_last_3": round(100 * sum(1 for e in entries if e[0] >= max(0, e[2] - 3)) / len(entries), 2),
            }
    install_freq = Counter()
    package_install_freq = Counter()
    for r in rows:
        for m in r["install_methods"]:
            install_freq[m] += 1
            if m not in ("git_clone", "source_build"):
                package_install_freq[m] += 1
    lang_counter = Counter()
    for r in rows:
        for l in r["code_block_languages"]:
            lang_counter[l] += 1
    depth_dist = Counter(r["max_heading_depth"] for r in rows)
    top_sections_dist = Counter(r["top_section_count"] for r in rows)
    prevalence = {}
    for k in ELEMENT_KEYS:
        c = sum(1 for r in rows if r.get(k))
        prevalence[k] = {"count": c, "percent": pct(c, N)}
    install_heading_docs = [r for r in rows if "installation" in r["section_categories_any"]]
    cond_install_cmd = {
        "with_install_heading": len(install_heading_docs),
        "with_install_command": sum(1 for r in install_heading_docs if r["has_install_command"]),
        "percent_with_any_install_command": pct(sum(1 for r in install_heading_docs if r["has_install_command"]), len(install_heading_docs)),
        "with_install_heading_and_section_code": sum(1 for r in rows if r["has_install_section"] and r["install_code_block_count"] > 0),
    }
    quick_docs = [r for r in rows if r["has_quickstart_section"] or r["has_usage_section"]]
    quick_code = sum(1 for r in quick_docs if r["quick_usage_code_block_count"] > 0)
    long_docs = [r for r in rows if r["word_count"] >= 1000]
    long_toc = sum(1 for r in long_docs if r["has_toc"])
    badge_buckets = {"0": sum(1 for r in rows if r["badge_count"] == 0), "1-5": sum(1 for r in rows if 1 <= r["badge_count"] <= 5), "6-15": sum(1 for r in rows if 6 <= r["badge_count"] <= 15), ">15": sum(1 for r in rows if r["badge_count"] > 15)}
    top_domains = Counter()
    for r in rows:
        for d in r.get("top_external_domains", [])[:5]:
            top_domains[d] += 1
    return {
        "n": N,
        "length": {
            "words": num_summary(word_counts), "chars": num_summary(char_counts), "lines": num_summary([r["line_count"] for r in rows]),
            "reading_time_minutes_at_200wpm": num_summary([round(w / 200, 1) for w in word_counts]),
            "word_buckets": [{"bucket": b, "count": c, "percent": pct(c, N)} for b, c in buckets],
            "intro_words": num_summary([r["intro_words"] for r in rows]),
            "intro_buckets": [{"bucket": b, "count": c, "percent": pct(c, N)} for b, c in intro_buckets],
            "intro_20_to_120_words": {"count": sum(1 for r in rows if 20 <= r["intro_words"] <= 120), "percent": pct(sum(1 for r in rows if 20 <= r["intro_words"] <= 120), N)},
            "max_section_words": num_summary([r["max_section_words"] for r in rows]),
            "median_section_words": num_summary([r["median_section_words"] for r in rows]),
            "section_word_cv": num_summary([r["section_word_cv"] for r in rows], 3),
        },
        "formats": {"counts": dict(Counter(r["readme_format"] for r in rows)), "filename_counts": dict(Counter(r["readme_filename"] for r in rows).most_common())},
        "headings": {
            "heading_count": num_summary([r["heading_count"] for r in rows]), "top_section_count": num_summary([r["top_section_count"] for r in rows]),
            "max_heading_depth_distribution": {str(k): {"count": v, "percent": pct(v, N)} for k, v in sorted(depth_dist.items())},
            "top_section_count_distribution": {str(k): {"count": v, "percent": pct(v, N)} for k, v in sorted(top_sections_dist.items())},
            "h1_count_distribution": {str(k): v for k, v in sorted(Counter(r["h1_count"] for r in rows).items())},
            "has_h1": prevalence["has_h1"], "has_project_title": prevalence["has_project_title"], "starts_with_h1": prevalence["starts_with_h1"],
            "docs_with_duplicate_h1": {"count": sum(1 for r in rows if r["duplicate_h1_count"] > 0), "percent": pct(sum(1 for r in rows if r["duplicate_h1_count"] > 0), N)},
            "docs_with_skipped_heading_levels": {"count": sum(1 for r in rows if r["skipped_heading_transitions"] > 0), "percent": pct(sum(1 for r in rows if r["skipped_heading_transitions"] > 0), N)},
            "docs_with_h2_ge_3": {"count": sum(1 for r in rows if r["h2_count"] >= 3), "percent": pct(sum(1 for r in rows if r["h2_count"] >= 3), N)},
            "title_source_counts": dict(Counter(r.get("title_source") for r in rows)),
        },
        "sections": {
            "ranked_any_heading": ranked_any, "ranked_top_level": ranked_top, "ordering_evidence": order_evidence,
            "first_top_section": [{"category": k, "count": v, "percent": pct(v, N)} for k, v in first_section.most_common()],
            "second_top_section": [{"category": k, "count": v, "percent": pct(v, N)} for k, v in second_section.most_common()],
            "last_top_section": [{"category": k, "count": v, "percent": pct(v, N)} for k, v in last_section.most_common()],
            "top_adjacent_transitions": [{"from": a, "to": b, "count": c} for (a, b), c in transitions.most_common(30)],
            "top_first_five_sequences": [{"sequence": list(seq), "count": c} for seq, c in seq_first5.most_common(20)],
        },
        "elements": prevalence,
        "code": {
            "code_block_count": num_summary([r["code_block_count"] for r in rows]),
            "docs_with_any_code": {"count": sum(1 for r in rows if r["code_block_count"] > 0), "percent": pct(sum(1 for r in rows if r["code_block_count"] > 0), N)},
            "docs_with_ge_3_code_blocks": {"count": sum(1 for r in rows if r["code_block_count"] >= 3), "percent": pct(sum(1 for r in rows if r["code_block_count"] >= 3), N)},
            "docs_with_code_without_language": {"count": sum(1 for r in rows if r["code_blocks_without_language"] > 0), "percent": pct(sum(1 for r in rows if r["code_blocks_without_language"] > 0), N)},
            "top_fenced_languages": [{"language": k, "docs": v, "percent": pct(v, N)} for k, v in lang_counter.most_common(25)],
            "code_lines_total": num_summary([r["code_lines_total"] for r in rows]), "code_ratio_of_lines": num_summary([r["code_ratio_of_lines"] for r in rows], 3),
        },
        "visuals": {
            "visual_image_count": num_summary([r["visual_image_count"] for r in rows]),
            "content_image_count": num_summary([r["content_image_count"] for r in rows]),
            "badge_count": num_summary([r["badge_count"] for r in rows]),
            "badge_count_header": num_summary([r["badge_count_header"] for r in rows]),
            "tables_count": num_summary([r["table_count"] for r in rows]),
            "collapsible_count": num_summary([r["collapsible_count"] for r in rows]),
            "image_alt_ratio": num_summary([r["image_alt_ratio"] for r in rows if r["image_alt_ratio"] is not None], 3),
            "content_image_buckets": {"0": sum(1 for r in rows if r["content_image_count"] == 0), "1-2": sum(1 for r in rows if 1 <= r["content_image_count"] <= 2), "3-5": sum(1 for r in rows if 3 <= r["content_image_count"] <= 5), "6+": sum(1 for r in rows if r["content_image_count"] >= 6)},
            "has_tables": prevalence["has_tables"], "has_toc": prevalence["has_toc"], "has_collapsible": prevalence["has_collapsible"],
            "has_screenshots": prevalence["has_screenshots"], "has_gif": prevalence["has_gif"], "has_logo_or_banner": prevalence["has_logo_or_banner"],
            "has_architecture_diagram": prevalence["has_architecture_diagram"],
        },
        "links": {
            "external_link_count": num_summary([r["external_link_count"] for r in rows]), "link_count": num_summary([r["link_count"] for r in rows]),
            "distinct_external_domains": num_summary([r["distinct_external_domains"] for r in rows]), "docs_link_count": num_summary([r["docs_link_count"] for r in rows]),
            "has_external_docs_link_or_section": prevalence["has_external_docs"],
            "domains_in_per_readme_top5": [{"domain": k, "docs": v, "percent": pct(v, N)} for k, v in top_domains.most_common(20)],
        },
        "installation": {
            "install_method_frequency": [{"method": k, "docs": v, "percent": pct(v, N)} for k, v in install_freq.most_common()],
            "package_manager_method_frequency": [{"method": k, "docs": v, "percent": pct(v, N)} for k, v in package_install_freq.most_common()],
            "install_section_to_command": cond_install_cmd,
            "has_install_section": prevalence["has_install_section"], "has_package_manager_install": prevalence["has_package_manager_install"],
            "has_source_build": prevalence["has_source_build"], "has_docker_install": prevalence["has_docker_install"],
            "has_install_command": prevalence["has_install_command"], "has_prerequisites_info": prevalence["has_prerequisites_info"],
            "install_before_usage": {"eligible": sum(1 for r in rows if r["install_section_line"] is not None and r["usage_section_line"] is not None), "count": sum(1 for r in rows if r["install_before_usage"]), "percent": pct(sum(1 for r in rows if r["install_before_usage"]), max(1, sum(1 for r in rows if r["install_section_line"] is not None and r["usage_section_line"] is not None)))},
        },
        "onboarding": {
            "has_quickstart_section": prevalence["has_quickstart_section"], "has_usage_section": prevalence["has_usage_section"],
            "has_getting_started": prevalence["has_getting_started"], "has_minimal_example": prevalence["has_minimal_example"],
            "quickstart_to_code": {"with_quickstart_or_usage": len(quick_docs), "with_quickstart_usage_code": quick_code, "percent": pct(quick_code, len(quick_docs))},
            "intro_20_to_120_words": {"count": sum(1 for r in rows if 20 <= r["intro_words"] <= 120), "percent": pct(sum(1 for r in rows if 20 <= r["intro_words"] <= 120), N)},
        },
        "conditional": {
            "install_heading_to_command": cond_install_cmd,
            "long_readme_to_toc": {"long_ge_1000_words": len(long_docs), "with_toc": long_toc, "percent": pct(long_toc, len(long_docs))},
            "badge_buckets": badge_buckets,
            "no_visual_content_images": {"count": sum(1 for r in rows if r["content_image_count"] == 0), "percent": pct(sum(1 for r in rows if r["content_image_count"] == 0), N)},
        },
        "languages": {
            "readme_language_guess_counts": dict(Counter(r["language_guess"] for r in rows)),
            "likely_english_percent": pct(sum(1 for r in rows if r["likely_english"]), N),
            "non_ascii_ratio_mean": round(statistics.mean([r["non_ascii_ratio"] for r in rows]), 4),
            "cjk_ratio_mean": round(statistics.mean([r["cjk_ratio"] for r in rows]), 4),
        },
        "emoji_and_tone": {
            "docs_with_emoji": prevalence["has_emoji"], "emoji_count": num_summary([r["emoji_count"] for r in rows]),
            "hype_word_docs": {"count": sum(1 for r in rows if r["hype_word_matches"] > 0), "percent": pct(sum(1 for r in rows if r["hype_word_matches"] > 0), N)},
            "todo_placeholder_docs": {"count": sum(1 for r in rows if r["todo_placeholder_matches"] > 0), "percent": pct(sum(1 for r in rows if r["todo_placeholder_matches"] > 0), N)},
            "centered_header_docs": prevalence["has_centered_header"],
        },
    }


def quality_summary(rows, qrows):
    ov = [qrows[r["candidate_rank"]]["overall_weighted_score"] for r in rows]
    dims = ["clarity", "structure", "first_impression", "onboarding", "installation", "examples", "documentation", "visual_presentation", "technical_depth", "maintainability", "professionalism"]
    weights = {"clarity": 0.14, "structure": 0.11, "first_impression": 0.09, "onboarding": 0.13, "installation": 0.10, "examples": 0.10, "documentation": 0.09, "visual_presentation": 0.06, "technical_depth": 0.07, "maintainability": 0.06, "professionalism": 0.05}
    dim_stats = {}
    dim_buckets = {}
    for d in dims:
        vals = [qrows[r["candidate_rank"]]["scores"][d] for r in rows]
        dim_stats[d] = {"mean": round(statistics.mean(vals), 2), "median": round(statistics.median(vals), 2),
                        "stdev": round(statistics.pstdev(vals), 2), "min": min(vals), "max": max(vals),
                        "p25": round(quant(vals, 0.25), 2), "p75": round(quant(vals, 0.75), 2), "weight": weights[d]}
        dim_buckets[d] = dict(Counter("1-2" if v < 3 else "3-4" if v < 5 else "5-6" if v < 7 else "7-8" if v < 9 else "9-10" for v in vals))
    overall_buckets = Counter("1-2" if v < 3 else "3-4" if v < 5 else "5-6" if v < 7 else "7-8" if v < 9 else "9-10" for v in ov)
    def items(d):
        return [(qrows[r["candidate_rank"]]["scores"][d], qrows[r["candidate_rank"]]["overall_weighted_score"]) for r in rows]
    dim_corr = {}
    for d in dims:
        xs = [qrows[r["candidate_rank"]]["scores"][d] for r in rows]
        dim_corr[d] = {"with_stars": pearson(xs, [r["stars"] for r in rows]), "with_words": pearson(xs, [r["word_count"] for r in rows])}
    return {
        "n": len(rows),
        "overall_weighted_score": {
            "mean": round(statistics.mean(ov), 2), "median": round(statistics.median(ov), 2), "stdev": round(statistics.pstdev(ov), 2),
            "min": min(ov), "max": max(ov), "p10": round(quant(ov, 0.10), 2), "p25": round(quant(ov, 0.25), 2),
            "p75": round(quant(ov, 0.75), 2), "p90": round(quant(ov, 0.90), 2),
            "buckets": {k: {"count": overall_buckets.get(k, 0), "percent": pct(overall_buckets.get(k, 0), len(rows))} for k in ["1-2", "3-4", "5-6", "7-8", "9-10"]},
        },
        "dimension_stats": dim_stats,
        "dimension_score_buckets": dim_buckets,
        "dimension_correlations": dim_corr,
        "correlations": {
            "stars_vs_overall": pearson([r["stars"] for r in rows], ov), "stars_vs_overall_spearman": spearman([r["stars"] for r in rows], ov),
            "words_vs_overall": pearson([r["word_count"] for r in rows], ov), "words_vs_overall_spearman": spearman([r["word_count"] for r in rows], ov),
            "headings_vs_overall": pearson([r["heading_count"] for r in rows], ov),
            "words_vs_stars": pearson([r["word_count"] for r in rows], [r["stars"] for r in rows]),
        },
        "stub_readmes": {"count": sum(1 for r in rows if qrows[r["candidate_rank"]]["is_stub_readme"]),
                         "percent": pct(sum(1 for r in rows if qrows[r["candidate_rank"]]["is_stub_readme"]), len(rows)),
                         "repos": [{"global_rank": r["global_rank"], "full_name": r["full_name"], "candidate_rank": r["candidate_rank"], "word_count": r["word_count"]} for r in rows if qrows[r["candidate_rank"]]["is_stub_readme"]][:60]},
    }


def compact_scores(rows, qrows):
    keys = ("global_rank", "candidate_rank", "full_name", "category", "project_type", "overall_weighted_score", "dimension_mean", "scores", "strongest_dimension", "weakest_dimension", "evidence", "context_notes")
    return [{k: qrows[r["candidate_rank"]].get(k) for k in keys} for r in rows]


def correlations_for(rows, qrows):
    def qv(r):
        return qrows[r["candidate_rank"]]["overall_weighted_score"]
    fields = {"stars": [r["stars"] for r in rows], "word_count": [r["word_count"] for r in rows], "heading_count": [r["heading_count"] for r in rows],
              "top_section_count": [r["top_section_count"] for r in rows], "code_block_count": [r["code_block_count"] for r in rows],
              "badge_count": [r["badge_count"] for r in rows], "content_image_count": [r["content_image_count"] for r in rows],
              "table_count": [r["table_count"] for r in rows], "external_link_count": [r["external_link_count"] for r in rows],
              "docs_link_count": [r["docs_link_count"] for r in rows], "intro_words": [r["intro_words"] for r in rows]}
    q = [qv(r) for r in rows]
    return {k: {"pearson": pearson(v, q), "spearman": spearman(v, q)} for k, v in fields.items()}


def category_analysis(rows, qrows):
    q = lambda r: qrows[r["candidate_rank"]]
    cats = sorted({r["category"] for r in rows if r["category"]})
    by_cat = []
    for c in cats:
        sub = [r for r in rows if r["category"] == c]
        if not sub:
            continue
        qs = [q(r)["overall_weighted_score"] for r in sub]
        by_cat.append({
            "category": c, "n": len(sub), "percent": pct(len(sub), len(rows)),
            "stars_mean": round(statistics.mean(r["stars"] for r in sub), 0), "stars_median": round(statistics.median(r["stars"] for r in sub), 0),
            "words_mean": round(statistics.mean(r["word_count"] for r in sub), 1), "words_median": round(statistics.median(r["word_count"] for r in sub), 1),
            "quality_mean": round(statistics.mean(qs), 2), "quality_median": round(statistics.median(qs), 2),
            "dimension_means": {d: round(statistics.mean(q(r)["scores"][d] for r in sub), 2) for d in q(sub[0])["scores"]},
            "features_pct": {
                "badges": pct(sum(r["has_badges"] for r in sub), len(sub)), "toc": pct(sum(r["has_toc"] for r in sub), len(sub)),
                "screenshots": pct(sum(r["has_screenshots"] for r in sub), len(sub)), "gif": pct(sum(r["has_gif"] for r in sub), len(sub)),
                "tables": pct(sum(r["has_tables"] for r in sub), len(sub)), "collapsible": pct(sum(r["has_collapsible"] for r in sub), len(sub)),
                "install_section": pct(sum(r["has_install_section"] for r in sub), len(sub)), "install_command": pct(sum(r["has_install_command"] for r in sub), len(sub)),
                "package_manager_install": pct(sum(r["has_package_manager_install"] for r in sub), len(sub)),
                "quickstart_or_usage": pct(sum(r["has_quickstart_section"] or r["has_usage_section"] for r in sub), len(sub)),
                "minimal_example": pct(sum(r["has_minimal_example"] for r in sub), len(sub)),
                "docs_link_or_section": pct(sum(r["has_external_docs"] for r in sub), len(sub)),
                "license_info": pct(sum(r["has_license_info"] for r in sub), len(sub)),
                "contributing_info": pct(sum(r["has_contributing_info"] for r in sub), len(sub)),
                "architecture_section": pct(sum(r["has_architecture_section"] for r in sub), len(sub)),
                "security_info": pct(sum(r["has_security_info"] for r in sub), len(sub)),
            },
            "top_examples": [{"global_rank": r["global_rank"], "full_name": r["full_name"], "score": q(r)["overall_weighted_score"], "words": r["word_count"]} for r in sorted(sub, key=lambda x: -q(x)["overall_weighted_score"])[:5]],
        })
    by_cat.sort(key=lambda x: -x["n"])
    ptypes = sorted({r["project_type"] for r in rows if r["project_type"]})
    by_ptype = []
    for p in ptypes:
        sub = [r for r in rows if r["project_type"] == p]
        qs = [q(r)["overall_weighted_score"] for r in sub]
        by_ptype.append({"project_type": p, "n": len(sub), "percent": pct(len(sub), len(rows)),
                         "words_mean": round(statistics.mean(r["word_count"] for r in sub), 1),
                         "quality_mean": round(statistics.mean(qs), 2),
                         "dimension_means": {d: round(statistics.mean(q(r)["scores"][d] for r in sub), 2) for d in q(sub[0])["scores"]},
                         "top_examples": [{"global_rank": r["global_rank"], "full_name": r["full_name"], "score": q(r)["overall_weighted_score"]} for r in sorted(sub, key=lambda x: -q(x)["overall_weighted_score"])[:3]]})
    by_ptype.sort(key=lambda x: -x["n"])

    # Feature-presence quality associations
    assoc = {}
    for key in ["has_install_section", "has_install_command", "has_package_manager_install", "has_quickstart_section", "has_usage_section",
                "has_minimal_example", "has_toc", "has_screenshots", "has_gif", "has_tables", "has_collapsible", "has_external_docs",
                "has_license_info", "has_contributing_info", "has_architecture_section", "has_security_info", "has_demo", "has_badges"]:
        yes = [r for r in rows if r.get(key)]
        no = [r for r in rows if not r.get(key)]
        if len(yes) >= 20 and len(no) >= 20:
            my = statistics.mean(q(r)["overall_weighted_score"] for r in yes)
            mn = statistics.mean(q(r)["overall_weighted_score"] for r in no)
            assoc[key] = {"with_n": len(yes), "without_n": len(no), "with_mean": round(my, 2), "without_mean": round(mn, 2), "difference": round(my - mn, 2)}
    # Length buckets vs quality
    len_rows = []
    for label, fn in [("<100", lambda r: r["word_count"] < 100), ("100-399", lambda r: 100 <= r["word_count"] < 400), ("400-999", lambda r: 400 <= r["word_count"] < 1000),
                      ("1,000-2,499", lambda r: 1000 <= r["word_count"] < 2500), ("2,500-4,999", lambda r: 2500 <= r["word_count"] < 5000), ("5,000+", lambda r: r["word_count"] >= 5000)]:
        sub = [r for r in rows if fn(r)]
        if sub:
            len_rows.append({"bucket": label, "n": len(sub), "quality_mean": round(statistics.mean(q(r)["overall_weighted_score"] for r in sub), 2),
                             "quality_median": round(statistics.median(q(r)["overall_weighted_score"] for r in sub), 2)})
    badge_rows = []
    for label, fn in [("0", lambda r: r["badge_count"] == 0), ("1-5", lambda r: 1 <= r["badge_count"] <= 5), ("6-15", lambda r: 6 <= r["badge_count"] <= 15), ("16+", lambda r: r["badge_count"] >= 16)]:
        sub = [r for r in rows if fn(r)]
        if sub:
            badge_rows.append({"bucket": label, "n": len(sub), "quality_mean": round(statistics.mean(q(r)["overall_weighted_score"] for r in sub), 2)})
    # High vs low quality feature and section prevalence
    scored = sorted(rows, key=lambda r: q(r)["overall_weighted_score"])
    k = max(1, len(scored) // 5)
    low, high = scored[:k], scored[-k:]
    feat_diff = []
    for key in ELEMENT_KEYS:
        hp = pct(sum(1 for r in high if r.get(key)), len(high))
        lp = pct(sum(1 for r in low if r.get(key)), len(low))
        feat_diff.append({"feature": key, "high_quality_pct": hp, "low_quality_pct": lp, "difference_pp": round(hp - lp, 1)})
    feat_diff.sort(key=lambda x: -x["difference_pp"])
    section_diff = []
    for c in cats:
        pass
    all_sec_cats = sorted({c for r in rows for c in r["section_categories_any"]})
    for cat in all_sec_cats:
        hp = pct(sum(1 for r in high if cat in r["section_categories_any"]), len(high))
        lp = pct(sum(1 for r in low if cat in r["section_categories_any"]), len(low))
        section_diff.append({"section": cat, "high_quality_pct": hp, "low_quality_pct": lp, "difference_pp": round(hp - lp, 1)})
    section_diff.sort(key=lambda x: -x["difference_pp"])
    # Section presence vs mean quality
    sec_quality = []
    for cat in all_sec_cats:
        yes = [r for r in rows if cat in r["section_categories_any"]]
        no = [r for r in rows if cat not in r["section_categories_any"]]
        if len(yes) >= 25 and len(no) >= 25:
            my = statistics.mean(q(r)["overall_weighted_score"] for r in yes)
            mn = statistics.mean(q(r)["overall_weighted_score"] for r in no)
            sec_quality.append({"section": cat, "with_n": len(yes), "with_mean": round(my, 2), "without_mean": round(mn, 2), "difference": round(my - mn, 2)})
    sec_quality.sort(key=lambda x: -x["difference"])
    # Primary language distribution
    lang_counts = Counter((r.get("primary_language") or "Unknown") for r in rows)
    lang_rows = [{"language": k, "count": v, "percent": pct(v, len(rows))} for k, v in lang_counts.most_common(30)]
    # Additional languages aggregated
    add_lang_bytes = defaultdict(int); add_lang_repos = Counter()
    for r in rows:
        for l, b in (r.get("languages") or {}).items():
            add_lang_bytes[l] += b; add_lang_repos[l] += 1
    add_langs = [{"language": k, "bytes": v, "repo_count": add_lang_repos[k], "repo_percent": pct(add_lang_repos[k], len(rows))}
                 for k, v in sorted(add_lang_bytes.items(), key=lambda kv: -kv[1])[:25]]
    # Anti-patterns / missing elements
    anti = {
        "stub_or_pointer_readme": {"count": sum(1 for r in rows if q(r)["is_stub_readme"]), "percent": pct(sum(1 for r in rows if q(r)["is_stub_readme"]), len(rows))},
        "no_code_blocks": {"count": sum(1 for r in rows if r["code_block_count"] == 0), "percent": pct(sum(1 for r in rows if r["code_block_count"] == 0), len(rows))},
        "no_install_command": {"count": sum(1 for r in rows if not r["has_install_command"]), "percent": pct(sum(1 for r in rows if not r["has_install_command"]), len(rows))},
        "no_install_section": {"count": sum(1 for r in rows if not r["has_install_section"]), "percent": pct(sum(1 for r in rows if not r["has_install_section"]), len(rows))},
        "no_quickstart_or_usage": {"count": sum(1 for r in rows if not (r["has_quickstart_section"] or r["has_usage_section"])), "percent": pct(sum(1 for r in rows if not (r["has_quickstart_section"] or r["has_usage_section"])), len(rows))},
        "no_license_info": {"count": sum(1 for r in rows if not r["has_license_info"]), "percent": pct(sum(1 for r in rows if not r["has_license_info"]), len(rows))},
        "no_external_docs_or_section": {"count": sum(1 for r in rows if not r["has_external_docs"]), "percent": pct(sum(1 for r in rows if not r["has_external_docs"]), len(rows))},
        "header_badge_wall_ge8": {"count": sum(1 for r in rows if r["has_header_badge_wall"]), "percent": pct(sum(1 for r in rows if r["has_header_badge_wall"]), len(rows))},
        "no_content_images": {"count": sum(1 for r in rows if r["content_image_count"] == 0), "percent": pct(sum(1 for r in rows if r["content_image_count"] == 0), len(rows))},
        "no_toc_among_1000plus_word_docs": {"count": sum(1 for r in rows if r["word_count"] >= 1000 and not r["has_toc"]), "percent": pct(sum(1 for r in rows if r["word_count"] >= 1000 and not r["has_toc"]), max(1, sum(1 for r in rows if r["word_count"] >= 1000)))},
    }
    return {
        "n": len(rows),
        "by_category": by_cat,
        "by_project_type": by_ptype,
        "correlations": correlations_for(rows, qrows),
        "element_quality_associations": assoc,
        "length_bucket_quality": len_rows,
        "badge_bucket_quality": badge_rows,
        "high_vs_low_quality": {
            "definition": f"high = top {k} READMEs by automated overall score; low = bottom {k}",
            "n_each": k,
            "feature_prevalence_differences": feat_diff,
            "section_prevalence_differences": section_diff,
        },
        "section_quality_associations": sec_quality,
        "primary_language_distribution": lang_rows,
        "additional_languages": add_langs,
        "common_gaps": anti,
    }


# ---------------- Structural outputs ----------------
all_struct = structural_stats(feats_enriched)
qual_struct = structural_stats(qual_feats)
top_struct = structural_stats(top_feats)
rest_struct = structural_stats(rest_feats)
excl_struct = structural_stats(excl_feats)

(AN / "structural_analysis_all_candidates.json").write_text(json.dumps(all_struct, ensure_ascii=False, indent=2), encoding="utf-8")
(AN / "structural_analysis_top1000.json").write_text(json.dumps(top_struct, ensure_ascii=False, indent=2), encoding="utf-8")
(AN / "structural_analysis_excluded.json").write_text(json.dumps(excl_struct, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------------- Quality outputs ----------------
q_all = quality_summary(feats_enriched, q_by_cand)
q_qual = quality_summary(qual_feats, q_by_cand)
q_top = quality_summary(top_feats, q_by_cand)
q_rest = quality_summary(rest_feats, q_by_cand)
q_excl = quality_summary(excl_feats, q_by_cand)

# calibration aggregate from cohort calibration files (top-1000 samples + expanded if available)
cal_files = sorted((ROOT / "agent_outputs").glob("cohort_*/quality_calibration_*.json")) + sorted((ROOT / "agent_outputs").glob("expanded_cohort_*/quality_calibration_*.json")) + sorted((ROOT / "agent_outputs").glob("newqual_cohort_*/quality_calibration_*.json"))
cal_summary = {"files": [], "pooled": None}
pooled_items = []
for p in cal_files:
    try:
        c = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        continue
    cal_summary["files"].append({"file": str(p.relative_to(ROOT)).replace("\\", "/"), "cohort": c.get("cohort"), "sample_n": c.get("sample_n"),
                                 "llm_mean": c["overall"]["llm_weighted_mean"], "auto_mean": c["overall"]["auto_mean"],
                                 "mae": c["overall"]["mae"], "pearson_r": c["overall"]["pearson_r"], "spearman_rho": c["overall"]["spearman_rho"]})
    pooled_items.extend(c.get("items", []))
if pooled_items:
    llm = [x["llm_weighted_overall"] for x in pooled_items]
    auto = [x["auto_overall"] for x in pooled_items]
    cal_summary["pooled"] = {"n": len(pooled_items), "llm_mean": round(statistics.mean(llm), 2), "auto_mean": round(statistics.mean(auto), 2),
                             "bias_llm_minus_auto": round(statistics.mean(a - b for a, b in zip(llm, auto)), 2),
                             "mae": round(statistics.mean(abs(a - b) for a, b in zip(llm, auto)), 2),
                             "pearson_r": pearson(llm, auto), "spearman_rho": spearman(llm, auto)}

rubric = json.loads((AN / "quality_rubric.json").read_text(encoding="utf-8")) if (AN / "quality_rubric.json").exists() else {}
top20 = sorted(qual_feats, key=lambda r: (-q_by_cand[r["candidate_rank"]]["overall_weighted_score"], r["global_rank"]))[:25]
bottom20 = sorted(qual_feats, key=lambda r: (q_by_cand[r["candidate_rank"]]["overall_weighted_score"], r["global_rank"]))[:25]
qual_scores_obj = {
    "scope": "all qualifying repositories in the expanded candidate pool",
    "n": len(qual_feats),
    "rubric": rubric,
    "overall_weighted_score": q_qual["overall_weighted_score"],
    "dimension_stats": q_qual["dimension_stats"],
    "dimension_score_buckets": q_qual["dimension_score_buckets"],
    "stub_readmes": q_qual["stub_readmes"],
    "correlations": q_qual["correlations"],
    "top_25_by_score": [{"global_rank": r["global_rank"], "full_name": r["full_name"], "overall_score": q_by_cand[r["candidate_rank"]]["overall_weighted_score"], "words": r["word_count"], "category": r["category"]} for r in top20],
    "bottom_25_by_score": [{"global_rank": r["global_rank"], "full_name": r["full_name"], "overall_score": q_by_cand[r["candidate_rank"]]["overall_weighted_score"], "words": r["word_count"], "category": r["category"]} for r in bottom20],
    "calibration": cal_summary,
    "scope_summaries": {"all_available_readmes": q_all, "all_qualifying": q_qual, "top_1000": q_top, "qualifying_rank_1001_plus": q_rest, "excluded_nonqualifying": q_excl},
    "scores": compact_scores(qual_feats, q_by_cand),
    "note": "See datasets/quality_scores_all.jsonl for component-level audit evidence for every scored README.",
}
(AN / "quality_scores.json").write_text(json.dumps(qual_scores_obj, ensure_ascii=False, indent=2), encoding="utf-8")
(AN / "quality_scores_top1000.json").write_text(json.dumps({"scope": "top 1,000 qualifying", "n": len(top_feats), **q_top, "calibration": cal_summary, "scores": compact_scores(top_feats, q_by_cand)}, ensure_ascii=False, indent=2), encoding="utf-8")
(AN / "quality_scores_all_candidates.json").write_text(json.dumps({"scope": f"all {len(feats_enriched)} candidate READMEs", "n": len(feats_enriched), **q_all, "calibration": cal_summary}, ensure_ascii=False, indent=2), encoding="utf-8")

# Primary structural_analysis.json = qualifying scope + comparison summary
qual_struct["scope"] = "all qualifying repositories in expanded candidate pool"
qual_struct["quality_summary"] = {k: q_qual[k] for k in ("overall_weighted_score", "dimension_stats", "correlations", "stub_readmes")}
qual_struct["comparison_top1000_vs_rest"] = {
    "top_1000_n": len(top_feats), "rest_qualifying_n": len(rest_feats),
    "words_mean": {"top_1000": top_struct["length"]["words"]["mean"], "rest_qualifying": rest_struct["length"]["words"]["mean"]},
    "heading_count_mean": {"top_1000": top_struct["headings"]["heading_count"]["mean"], "rest_qualifying": rest_struct["headings"]["heading_count"]["mean"]},
    "quality_mean": {"top_1000": q_top["overall_weighted_score"]["mean"], "rest_qualifying": q_rest["overall_weighted_score"]["mean"]},
    "elements_pct": {k: {"top_1000": top_struct["elements"][k]["percent"], "rest_qualifying": rest_struct["elements"][k]["percent"]} for k in ["has_badges", "has_toc", "has_screenshots", "has_gif", "has_tables", "has_collapsible", "has_external_docs", "has_license_info", "has_contributing_info", "has_install_command", "has_package_manager_install", "has_quickstart_section", "has_minimal_example", "has_architecture_diagram", "has_security_info"]},
}
qual_struct["comparison_qualifying_vs_excluded"] = {
    "qualifying_n": len(qual_feats), "excluded_n": len(excl_feats),
    "words_mean": {"qualifying": qual_struct["length"]["words"]["mean"], "excluded": excl_struct["length"]["words"]["mean"]},
    "words_median": {"qualifying": qual_struct["length"]["words"]["median"], "excluded": excl_struct["length"]["words"]["median"]},
    "quality_mean": {"qualifying": q_qual["overall_weighted_score"]["mean"], "excluded": q_excl["overall_weighted_score"]["mean"]},
}
(AN / "structural_analysis.json").write_text(json.dumps(qual_struct, ensure_ascii=False, indent=2), encoding="utf-8")

# Section frequencies CSV (qualifying)
with (AN / "section_frequencies.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["category", "docs_any_heading", "percent_any", "docs_top_level_section", "percent_top_level", "heading_mentions_total", "median_top_level_index", "median_top_level_relative_position"])
    for v in qual_struct["sections"]["ranked_any_heading"]:
        w.writerow([v["category"], v["docs_with_any_heading"], v["percent_docs_any_heading"], v["docs_with_top_level_section"], v["percent_docs_top_level_section"], v["heading_mentions_total"], v["median_top_level_index"], v["median_top_level_relative_position"]])

# ---------------- Category analysis ----------------
cat_qual = category_analysis(qual_feats, q_by_cand)
cat_qual["scope"] = "all qualifying repositories in expanded candidate pool"
(AN / "category_analysis.json").write_text(json.dumps(cat_qual, ensure_ascii=False, indent=2), encoding="utf-8")
cat_top = category_analysis(top_feats, q_by_cand)
cat_top["scope"] = "top 1,000 qualifying repositories"
(AN / "category_analysis_top1000.json").write_text(json.dumps(cat_top, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------------- Scope comparison ----------------
scope_comp = {
    "candidate_pool": {"candidates": len(feats_all), "available_readmes": len(feats_enriched), "missing_readmes": len(feats_all) - len(feats_enriched),
                       "qualifying": len(qual_feats), "excluded_nonqualifying": len(excl_feats)},
    "scopes": {
        "all_available": {"n": len(feats_enriched), **q_all["overall_weighted_score"], "words": all_struct["length"]["words"]},
        "qualifying": {"n": len(qual_feats), **q_qual["overall_weighted_score"], "words": qual_struct["length"]["words"]},
        "top_1000": {"n": len(top_feats), **q_top["overall_weighted_score"], "words": top_struct["length"]["words"]},
        "qualifying_1001_plus": {"n": len(rest_feats), **q_rest["overall_weighted_score"], "words": rest_struct["length"]["words"]},
        "excluded": {"n": len(excl_feats), **q_excl["overall_weighted_score"], "words": excl_struct["length"]["words"]},
    },
    "stars": "Discovery-time stargazer_count from GitHub Search API snapshot (2026-12-19 UTC).",
}
(AN / "scope_comparison.json").write_text(json.dumps(scope_comp, ensure_ascii=False, indent=2), encoding="utf-8")

print(json.dumps({
    "scopes": scope_comp["candidate_pool"],
    "qual_quality": q_qual["overall_weighted_score"],
    "top1000_quality": q_top["overall_weighted_score"],
    "rest_quality": q_rest["overall_weighted_score"],
    "excluded_quality": q_excl["overall_weighted_score"],
    "top_sections": [(x["category"], x["percent_docs_any_heading"]) for x in qual_struct["sections"]["ranked_any_heading"][:15]],
    "top_categories": [(x["category"], x["n"], x["quality_mean"]) for x in cat_qual["by_category"][:12]],
    "calibration": cal_summary.get("pooled"),
}, ensure_ascii=False, indent=2))
