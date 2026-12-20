import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AN = ROOT / "analysis"
sa = json.loads((AN / "structural_analysis.json").read_text(encoding="utf-8"))
qa = json.loads((AN / "quality_scores.json").read_text(encoding="utf-8"))
ca = json.loads((AN / "category_analysis.json").read_text(encoding="utf-8"))
sc = json.loads((AN / "scope_comparison.json").read_text(encoding="utf-8"))

el = sa["elements"]
keys = ["has_badges", "has_toc", "has_screenshots", "has_gif", "has_video", "has_tables", "has_collapsible",
        "has_logo_or_banner", "has_architecture_diagram", "has_external_docs", "has_license_info", "has_contributing_info",
        "has_security_info", "has_citation_info", "has_changelog_info", "has_code_of_conduct", "has_install_section",
        "has_install_command", "has_package_manager_install", "has_docker_install", "has_source_build", "has_prerequisites_info",
        "has_quickstart_section", "has_usage_section", "has_minimal_example", "has_features_section", "has_about_section",
        "has_docs_section", "has_configuration_section", "has_api_section", "has_cli_section", "has_development_section",
        "has_testing_section", "has_roadmap_section", "has_faq_section", "has_community_section", "has_demo",
        "has_header_badge_wall", "has_emoji", "has_html", "has_centered_header", "has_cli_code", "has_api_code"]
print("ELEMENTS")
for k in keys:
    print(f"  {k:30s} {el[k]['count']:4d} {el[k]['percent']:5.1f}%")
print("CONDITIONAL", json.dumps(sa["conditional"]))
print("INSTALL", [(x["method"], x["docs"], x["percent"]) for x in sa["installation"]["install_method_frequency"]])
print("INSTALL COND", sa["installation"]["install_section_to_command"], sa["installation"]["install_before_usage"])
print("ONBOARD", json.dumps(sa["onboarding"]))
print("CODE", {k: sa["code"][k] for k in ["docs_with_any_code", "docs_with_ge_3_code_blocks", "docs_with_code_without_language", "code_block_count"]})
print("TOP LANGS", [(x["language"], x["docs"]) for x in sa["code"]["top_fenced_languages"][:12]])
print("VISUALS", {k: sa["visuals"][k] for k in ["content_image_count", "badge_count", "badge_count_header", "tables_count", "collapsible_count", "image_alt_ratio", "content_image_buckets", "has_tables", "has_toc", "has_collapsible"]})
print("LINKS", {k: sa["links"][k] for k in ["external_link_count", "docs_link_count", "distinct_external_domains", "has_external_docs_link_or_section"]})
print("FIRST", sa["sections"]["first_top_section"][:10])
print("LAST", sa["sections"]["last_top_section"][:10])
print("ORDER")
for k, v in sa["sections"]["ordering_evidence"].items():
    print(f"  {k:16s} n={v['n']:4d} med_idx={v['median_index']} rel={v['median_relative_position']} first3={v['percent_in_first_3']} last3={v['percent_last_3']}")
print("\nQUALITY")
print("overall", qa["overall_weighted_score"])
for d, v in qa["dimension_stats"].items():
    print(f"  {d:20s} mean={v['mean']} med={v['median']} stdev={v['stdev']} min={v['min']} max={v['max']}")
print("corr", qa["correlations"])
print("calibration pooled", qa["calibration"]["pooled"])
print("top25", [(x["global_rank"], x["full_name"], x["overall_score"]) for x in qa["top_25_by_score"][:15]])
print("bottom20", [(x["global_rank"], x["full_name"], x["overall_score"], x["words"]) for x in qa["bottom_25_by_score"][:20]])
print("stubs", qa["stub_readmes"]["count"], [x["full_name"] for x in qa["stub_readmes"]["repos"]])
print("\nCATEGORIES")
for c in ca["by_category"]:
    print(f"  {c['category']:24s} n={c['n']:3d} q={c['quality_mean']:.2f} words={c['words_mean']:.0f}/{c['words_median']:.0f} badges={c['features_pct']['badges']} toc={c['features_pct']['toc']} shots={c['features_pct']['screenshots']} install_cmd={c['features_pct']['install_command']} quick={c['features_pct']['quickstart_or_usage']} min_ex={c['features_pct']['minimal_example']} docs={c['features_pct']['docs_link_or_section']}")
print("PROJECT TYPES")
for p in ca["by_project_type"]:
    print(f"  {p['project_type']:22s} n={p['n']:3d} q={p['quality_mean']:.2f} words={p['words_mean']:.0f}")
print("CORR", json.dumps(ca["correlations"]))
print("ASSOC")
for k, v in ca["element_quality_associations"].items():
    print(f"  {k:28s} {v}")
print("LENGTH_BUCKET", ca["length_bucket_quality"])
print("BADGE_BUCKET", ca["badge_bucket_quality"])
print("HIGH_LOW_FEATURES", [(x["feature"], x["high_quality_pct"], x["low_quality_pct"], x["difference_pp"]) for x in ca["high_vs_low_quality"]["feature_prevalence_differences"][:15]])
print("HIGH_LOW_SECTIONS", [(x["section"], x["high_quality_pct"], x["low_quality_pct"], x["difference_pp"]) for x in ca["high_vs_low_quality"]["section_prevalence_differences"][:15]])
print("SECTION_Q", [(x["section"], x["with_mean"], x["without_mean"], x["difference"]) for x in ca["section_quality_associations"][:15]])
print("GAPS", json.dumps(ca["common_gaps"]))
print("PRIMARY_LANGS", ca["primary_language_distribution"][:15])
print("SCOPE_COMP", json.dumps({k: sc["scopes"][k] for k in sc["scopes"]}, indent=1)[:2000])
