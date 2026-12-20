"""Parse ALL 2,421 candidates (2,420 READMEs) into structural features.

Writes datasets/readme_features_all.jsonl without touching the top-1,000 file used by
any in-flight cohort analyses.
"""
from __future__ import annotations
import json, statistics, time
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from parse_markdown import analyze_text  # noqa: E402

DATA = ROOT / "datasets"
recs = [json.loads(l) for l in (DATA / "collected_readmes_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
assert len(recs) in (2421, 5000), len(recs)
TOTAL_RECS = len(recs)

# Use resolved expanded metadata when available (after all eligibility audits); otherwise top-1000 map.
all_meta = {}
if (ROOT / "manifest" / "all_candidates_analyzed.json").exists():
    all_meta = {r["candidate_rank"]: r for r in json.loads((ROOT / "manifest" / "all_candidates_analyzed.json").read_text(encoding="utf-8"))}
top_elig = {r["eligible_candidate_rank"]: r for r in json.loads((ROOT / "manifest" / "repositories_final.json").read_text(encoding="utf-8"))}


def resolved(rk):
    if rk in all_meta:
        m = all_meta[rk]
        return {"global_rank": m.get("global_rank") if m.get("eligibility_decision") == "include" else None,
                "category": m.get("category"), "project_type": m.get("project_type")}
    t = top_elig.get(rk, {})
    return {"global_rank": t.get("global_rank"), "category": t.get("category"), "project_type": t.get("project_type")}


out = []
for i, rec in enumerate(recs, start=1):
    rk = rec["candidate_rank"]
    rm = resolved(rk)
    available = rec.get("collection_status") == "ok"
    readme_text = ""
    if available:
        local_path = rec.get("readme_final_local_path")
        try:
            readme_text = (ROOT / local_path).read_bytes().decode("utf-8", errors="replace") if local_path else rec.get("readme_text", "")
        except Exception as e:
            print(f"[parse-all] WARN cannot read README for rank {rk} {rec.get('full_name')}: {type(e).__name__}: {e}", flush=True)
            readme_text = ""
    if available:
        feats = analyze_text(readme_text, rec.get("readme_final_filename") or "README.md", rm["project_type"], rec.get("full_name"))
    else:
        feats = {
            "readme_format": None, "word_count": 0, "word_count_raw": 0, "cjk_chars": 0, "char_count": 0, "line_count": 0,
            "non_whitespace_chars": 0, "paragraph_count": 0, "heading_count": 0, "max_heading_depth": 0, "h1_count": 0,
            "h2_count": 0, "h3_plus_count": 0, "heading_level_counts": {}, "top_level_heading": 0, "top_section_count": 0,
            "top_section_titles": [], "top_section_categories": [], "section_sequence": "", "skipped_heading_transitions": 0,
            "duplicate_h1_count": 0, "h1_section_style": False, "starts_with_h1": False, "has_h1": False, "has_project_title": False,
            "title_source": "missing", "title_heading_index": None, "title": "", "first_h1_index": None,
            "heading_count_per_1000_words": 0.0, "intro_words": 0, "intro_words_raw": 0, "intro_chars": 0, "intro_preview": "",
            "intro_cjk_chars": 0, "intro_list_items": 0, "list_item_count": 0, "first_h2_line": None, "header_zone_lines": 0,
            "max_section_words": 0, "median_section_words": 0.0, "section_word_cv": 0.0, "sections": [],
            "section_categories_any": [], "section_categories_top": [], "section_category_first_line": {},
            "section_category_top_index": {}, "section_category_top_relpos": {}, "section_has": {},
            "code_block_count": 0, "code_block_languages": [], "code_block_language_count": 0, "code_blocks_without_language": 0,
            "code_lines_total": 0, "code_ratio_of_lines": 0.0, "inline_code_count": 0, "first_code_block_line": None,
            "first_code_block_section": None, "code_blocks_by_section": {}, "install_code_block_count": 0,
            "quick_usage_code_block_count": 0, "example_like_section_count": 0, "has_minimal_example": False, "has_cli_code": False,
            "has_api_code": False, "install_methods": [], "install_method_count": 0, "install_command_count": 0,
            "package_install_methods": [], "has_package_manager_install": False, "has_docker_install": False, "has_git_clone": False,
            "has_source_build": False, "has_install_script": False, "has_install_command": False, "has_prerequisites_info": False,
            "has_install_section": False, "install_section_line": None, "usage_section_line": None, "install_before_usage": False,
            "has_quickstart_section": False, "has_usage_section": False, "has_getting_started": False, "has_features_section": False,
            "has_about_section": False, "has_docs_section": False, "has_architecture_section": False, "has_configuration_section": False,
            "has_api_section": False, "has_cli_section": False, "has_prerequisites_section": False, "has_development_section": False,
            "has_testing_section": False, "has_contributing_section": False, "has_license_section": False, "has_security_section": False,
            "has_roadmap_section": False, "has_changelog_section": False, "has_faq_section": False, "has_troubleshooting_section": False,
            "has_community_section": False, "has_support_section": False, "has_screenshots_section": False, "has_deployment_section": False,
            "has_performance_section": False, "has_models_data_section": False, "has_plugins_section": False, "has_license_info": False,
            "has_contributing_info": False, "has_security_info": False, "has_citation_info": False, "has_changelog_info": False,
            "has_code_of_conduct": False, "has_external_docs": False, "has_demo": False, "has_video": False, "has_star_history": False,
            "has_header_badge_wall": False, "has_clean_header": False, "image_count": 0, "visual_image_count": 0,
            "content_image_count": 0, "icon_image_count": 0, "decorative_image_count": 0, "badge_count": 0, "badge_count_header": 0,
            "badge_density_per_100_words": 0.0, "has_badges": False, "gif_count": 0, "has_gif": False, "screenshot_count": 0,
            "has_screenshots": False, "has_logo_or_banner": False, "logo_image_count": 0, "header_nonbadge_image_count": 0,
            "has_architecture_image": False, "has_architecture_diagram": False, "architecture_image_count": 0, "images_missing_alt": 0,
            "image_alt_ratio": None, "images_in_first_half": 0, "table_count": 0, "has_tables": False, "collapsible_count": 0,
            "has_collapsible": False, "html_summary_count": 0, "has_html": False, "has_centered_header": False, "toc_heading": False,
            "has_toc": False, "toc_strategy": "none", "toc_anchor_count": 0, "link_count": 0, "external_link_count": 0,
            "relative_link_count": 0, "anchor_link_count": 0, "distinct_external_domains": 0, "top_external_domains": [],
            "docs_link_count": 0, "community_link_count": 0, "sponsor_link_count": 0, "registry_link_count": 0, "demo_link_count": 0,
            "download_link_count": 0, "has_download_link": False, "video_link_count": 0, "repo_link_count": 0,
            "contributing_link_count": 0, "license_link_count": 0, "security_link_count": 0, "changelog_link_count": 0,
            "code_of_conduct_link_count": 0, "citation_link_count": 0, "emoji_count": 0, "has_emoji": False, "heading_emoji_count": 0,
            "hype_word_matches": 0, "hype_word_examples": [], "exclamation_count": 0, "todo_placeholder_matches": 0,
            "non_ascii_ratio": 0.0, "cjk_ratio": 0.0, "lead_cjk_ratio": 0.0, "english_stopword_count_lead": 0,
            "language_guess": None, "likely_english": False, "prose_words": 0,
        }
    row = {
        "candidate_rank": rk,
        "global_rank": rm["global_rank"],
        "full_name": rec["full_name"],
        "stars": rec["stars"],
        "readme_available": available,
        "collection_status": rec.get("collection_status"),
        "category": rm["category"],
        "project_type": rm["project_type"],
        "language": rec.get("language"),
        "readme_filename": rec.get("readme_final_filename"),
        "is_archived": rec.get("is_archived"),
        **feats,
    }
    out.append(row)
    if i % 250 == 0:
        print(f"[parse-all] {i}/{TOTAL_RECS}", flush=True)

with (DATA / "readme_features_all.jsonl").open("w", encoding="utf-8", newline="\n") as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
avail = [r for r in out if r["readme_available"]]
print(json.dumps({
    "candidates": len(out), "readmes_parsed": len(avail),
    "avg_words": round(sum(r["word_count"] for r in avail) / len(avail), 1),
    "median_words": statistics.median([r["word_count"] for r in avail]),
    "avg_headings": round(sum(r["heading_count"] for r in avail) / len(avail), 1),
    "formats": dict(Counter(r["readme_format"] for r in avail)),
    "top_sections": Counter(c for r in avail for c in r["section_categories_any"]).most_common(12),
}, ensure_ascii=False, indent=2))
