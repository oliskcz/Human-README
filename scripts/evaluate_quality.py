"""Evidence-based 11-dimension README quality evaluation for all 1,000 repositories.

The scores are a transparent deterministic rubric (1-10) computed from parsed
structural/content signals. They are later calibrated against independent LLM
subagent ratings on a stratified sample. Every score carries component-level evidence.
"""
from __future__ import annotations

import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datasets"
AN = ROOT / "analysis"
AN.mkdir(exist_ok=True)


def clip(x, lo=0.0, hi=1.0) -> float:
    return max(lo, min(hi, float(x)))


def ramp(x, lo, hi) -> float:
    if hi <= lo:
        return 1.0 if x >= hi else 0.0
    return clip((x - lo) / (hi - lo))


def badge_score(total: int) -> float:
    if total <= 0:
        return 0.65
    if total <= 6:
        return 1.0
    if total <= 12:
        return 0.55
    if total <= 20:
        return 0.30
    return 0.12


def badge_header_score(header: int) -> float:
    if header <= 0:
        return 0.72
    if header <= 6:
        return 1.0
    if header <= 12:
        return 0.50
    if header <= 20:
        return 0.25
    return 0.10


DIM_WEIGHTS = {
    "clarity": 0.14,
    "structure": 0.11,
    "first_impression": 0.09,
    "onboarding": 0.13,
    "installation": 0.10,
    "examples": 0.10,
    "documentation": 0.09,
    "visual_presentation": 0.06,
    "technical_depth": 0.07,
    "maintainability": 0.06,
    "professionalism": 0.05,
}
assert abs(sum(DIM_WEIGHTS.values()) - 1.0) < 1e-9

# Convex calibration exponents applied to weighted component coverage.
# Rationale: meeting ~2/3 of the evidence maps near 5-6; 9-10 requires near-complete evidence.
# Exponents were fixed using component coverage distributions (not star counts) so that
# top-1,000 READMEs are not artificially clustered near 8-10.
CALIBRATION = {
    "clarity": 2.16,
    "structure": 1.94,
    "first_impression": 2.24,
    "onboarding": 1.57,
    "installation": 1.69,
    "examples": 1.53,
    "documentation": 1.43,
    "visual_presentation": 1.68,
    "technical_depth": 1.26,
    "maintainability": 2.56,
    "professionalism": 3.30,
}

RUBRIC = {
    "scale": "1-10, where 1 = absent/harmful, 5 = adequate/functional, 10 = exemplary",
    "score_scale_meaning": {
        "1": "No meaningful evidence for the dimension; absent, misleading, or actively harmful.",
        "5": "Adequate: the dimension is present and usable, with clear gaps or limited depth.",
        "10": "Exemplary: complete, accurate, concise, discoverable, and well integrated with the rest of the README.",
    },
    "dimensions": {
        "clarity": {
            "what": "How quickly a reader understands what the project is, who it is for, and why it matters.",
            "anchors": {
                "1": "No title or usable introduction; a visitor cannot tell what the repository does.",
                "5": "A title and short description explain the project, but context, audience, or value is thin.",
                "10": "A clear title and concise lead immediately explain the problem, audience, value, and scope, with scannable structure.",
            },
            "weights": {"title": 0.10, "intro_quality": 0.20, "description_metadata": 0.08, "purpose_explained": 0.12, "scannable_sections": 0.12, "visual_anchor": 0.08, "discovery_pointer": 0.08, "substance": 0.12, "clean_opening": 0.10},
        },
        "structure": {
            "what": "Logical organization, heading hierarchy, section coverage, balance, and navigation.",
            "anchors": {
                "1": "Unstructured wall of text, broken heading hierarchy, or pointer stub with no usable sections.",
                "5": "Recognizable sections and hierarchy, but missing key parts, uneven length, or hard to navigate.",
                "10": "Clean hierarchy, logical section order, complete coverage, balanced section sizes, and TOC when length demands it.",
            },
            "weights": {"heading_hierarchy": 0.16, "section_structure": 0.12, "depth_control": 0.10, "core_section_logic": 0.20, "toc_appropriateness": 0.14, "section_balance": 0.10, "formatting_variety": 0.08, "navigation_links": 0.10},
        },
        "first_impression": {
            "what": "Quality of the opening presentation within the first screen: identity, tagline, visuals, badge restraint.",
            "anchors": {
                "1": "No recognizable title/identity; opening is a badge wall, raw markup, or unexplained pointer.",
                "5": "Clear title and opening paragraph, with a conventional presentation and limited visual identity.",
                "10": "Immediate, professional identity with concise lead, purposeful logo/banner, restrained badges, and a visible demo or value statement.",
            },
            "weights": {"title": 0.16, "tagline_lead": 0.20, "visual_identity": 0.10, "badge_presentation": 0.12, "header_cleanliness": 0.10, "visual_demo": 0.10, "opening_substance": 0.12, "value_signal": 0.10},
        },
        "onboarding": {
            "what": "How quickly a new user reaches a first successful interaction.",
            "anchors": {
                "1": "No path from landing to use; no install/run/example guidance.",
                "5": "Install or usage section exists with some commands, but the first success is incomplete or requires inference.",
                "10": "Clear prerequisites, install, minimal working example, and an obvious next step, with context-appropriate shortcuts for the project type.",
            },
            "weights": {"quickstart_section": 0.18, "quickstart_code": 0.20, "minimal_example": 0.15, "prerequisites": 0.08, "install_usage_path": 0.10, "next_step": 0.10, "early_code": 0.09, "context_path": 0.10},
        },
        "installation": {
            "what": "Accuracy, completeness, and accessibility of setup instructions for the project type.",
            "anchors": {
                "1": "No installation/setup guidance where it is needed, or only a pointer with no usable method.",
                "5": "An installation section and at least one command or method, with gaps in prerequisites, platforms, or source builds.",
                "10": "Complete, current setup paths: package manager command(s), prerequisites, platform/source/container options as relevant, and clean code formatting.",
            },
            "weights": {"installation_section": 0.16, "install_code": 0.18, "install_method": 0.16, "prerequisites": 0.10, "multiple_options": 0.10, "instruction_clarity": 0.10, "substance": 0.10, "context_fit": 0.10},
        },
        "examples": {
            "what": "Practical usefulness of code, CLI, API, and usage examples.",
            "anchors": {
                "1": "No examples or runnable snippets.",
                "5": "At least one example or usage block, but it is shallow, incomplete, or not obviously runnable.",
                "10": "Concise, runnable, well-tagged examples that demonstrate the core use case and connect to fuller documentation.",
            },
            "weights": {"example_section": 0.20, "code_volume": 0.20, "quick_usage_code": 0.20, "minimal_example": 0.15, "language_tagging": 0.10, "cli_api_example": 0.10, "demo_docs": 0.05},
        },
        "documentation": {
            "what": "Discoverability and navigability of further documentation, references, and guides.",
            "anchors": {
                "1": "No documentation path, references, or explanation beyond a stub.",
                "5": "A docs link or documentation section exists, but depth or navigation is limited.",
                "10": "Clear, well-labeled docs and API references, multiple task-oriented guides, TOC where needed, and an obvious route to deeper material.",
            },
            "weights": {"docs_presence": 0.25, "docs_volume": 0.15, "api_reference": 0.15, "technical_guides": 0.15, "usage_examples": 0.10, "toc_navigation": 0.10, "inline_depth": 0.10},
        },
        "visual_presentation": {
            "what": "Effective, restrained use of images, screenshots, GIFs, diagrams, tables, and formatting.",
            "anchors": {
                "1": "No visual aids where they are needed, or visuals are broken/cluttered with no useful formatting.",
                "5": "Some useful visuals or tables, but limited coverage, poor balance, or weak accessibility.",
                "10": "Purposeful visuals (screenshot/GIF/diagram), meaningful alt text, clean tables, and restrained badges that support rather than dominate.",
            },
            "weights": {"visual_assets": 0.25, "logo_banner": 0.10, "screenshots_gif": 0.20, "diagrams": 0.10, "tables": 0.10, "badge_balance": 0.10, "media_accessibility": 0.10, "formatting_quality": 0.05},
        },
        "technical_depth": {
            "what": "Appropriate technical detail: architecture, configuration, API/CLI reference, platform and performance information.",
            "anchors": {
                "1": "No technical substance beyond a tagline/pointer, even for a complex project.",
                "5": "Useful technical coverage of some areas, with depth or delegation gaps.",
                "10": "Substantive but focused technical coverage (architecture/configuration/API/CLI/performance as relevant) plus clear delegation to deeper docs.",
            },
            "weights": {"architecture": 0.14, "configuration": 0.10, "api_cli": 0.12, "technical_breadth": 0.16, "performance": 0.06, "docs_delegation": 0.12, "development_build": 0.08, "depth_substance": 0.10, "diagrams_tables": 0.04, "domain_context": 0.08},
        },
        "maintainability": {
            "what": "Whether the README is easy to keep accurate, navigable, and maintainable over time.",
            "anchors": {
                "1": "Unmaintainable monolith, stale structure, missing license/contribution pointers, or a contentless stub.",
                "5": "Reasonably structured and link-rich, but some wall-of-text pressure, missing navigation, or maintenance gaps.",
                "10": "Modular, navigable, externalizes long content appropriately, documents development/tests/contribution, and avoids placeholders and duplication.",
            },
            "weights": {"toc_for_length": 0.14, "modular_sections": 0.14, "no_wall_of_text": 0.12, "externalizes_content": 0.10, "development_contrib": 0.12, "license_clear": 0.08, "no_placeholders": 0.06, "format_consistency": 0.08, "evolution_signals": 0.08, "link_navigation": 0.08},
        },
        "professionalism": {
            "what": "Writing quality, consistency, restraint, credibility, and freedom from hype or clutter.",
            "anchors": {
                "1": "Broken formatting, placeholder text, heavy hype/emoji/badge spam, or no credible project information.",
                "5": "Clean and readable overall, with occasional hype, badge clutter, formatting inconsistency, or thin credibility signals.",
                "10": "Precise, restrained professional prose; consistent Markdown; tasteful visuals/emoji; clear license, contribution, and trust signals.",
            },
            "weights": {"title_structure": 0.12, "prose_substance": 0.10, "hype_control": 0.12, "badge_taste": 0.10, "emoji_control": 0.10, "formatting_consistency": 0.14, "trust_signals": 0.12, "no_placeholders": 0.10, "language_coherence": 0.10},
        },
    },
    "overall": {
        "method": "Weighted mean of the 11 dimension scores using DIM_WEIGHTS. Each dimension score is 1 + 9 * (weighted_component_coverage ** calibration_exponent), rounded to 1 decimal; convex calibration prevents generous presence checks from clustering scores near 8-10.",
        "dimension_weights": DIM_WEIGHTS,
        "calibration_exponents": CALIBRATION,
    },
    "distinction": "Scores are measured rubric outputs derived from deterministic README signals; they are not star-count proxies and are calibrated against independent LLM ratings.",
}


def toc_appropriateness(r):
    w = r["word_count"]
    toc = bool(r["has_toc"])
    if w < 700:
        return 0.85 + (0.15 if toc else 0.0)
    if w < 1500:
        return 0.92 if toc else 0.45
    if w < 3000:
        return 1.0 if toc else 0.22
    return 1.0 if toc else 0.08


def is_stub(r) -> bool:
    return r["word_count"] < 40 and r["heading_count"] <= 1


def score_one(r, meta) -> dict:
    pt = r.get("project_type") or ""
    cat = r.get("category") or ""
    wc = r["word_count"]
    stub = is_stub(r)
    badge_total = badge_score(r["badge_count"])
    badge_header = badge_header_score(r["badge_count_header"])
    fmt = r["readme_format"]
    fmt_score = {"markdown": 1.0, "rst_converted": 0.92, "asciidoc_converted": 0.9, "plain_text": 0.55}.get(fmt, 0.8)
    tag_ratio = 1.0 - (r["code_blocks_without_language"] / max(1, r["code_block_count"])) if r["code_block_count"] > 0 else None
    desc = (meta.get("description") or "").strip()
    has_desc = bool(desc and len(desc) >= 8)
    intro = r["intro_words"]
    words = max(1, wc)
    sections = r["section_categories_any"]
    top = r["top_section_categories"]

    if intro == 0:
        intro_quality = 0.0
    elif intro < 5:
        intro_quality = 0.25
    elif intro <= 160:
        intro_quality = 1.0
    elif intro <= 250:
        intro_quality = 0.65
    else:
        intro_quality = 0.35

    pause = 0.5 if (r.get("has_download_link") and pt in ("application", "game")) else 0.0
    source_first = pt in ("os_kernel", "embedded_hardware", "language_compiler")
    has_title_project = bool(r.get("has_project_title", r["has_h1"]))
    dl = r["docs_link_count"]
    # A concise docs-first README is a legitimate strategy for frameworks/libraries/apps when it clearly
    # routes users to maintained external documentation. Give partial credit, not full credit.
    docs_first = bool(
        (dl >= 1 or r["has_docs_section"])
        and not r["has_minimal_example"]
        and wc < 1800
        and (dl >= 2 or (r["has_docs_section"] and dl >= 1) or (pt in ("framework", "library_sdk", "application", "game") and r["has_external_docs"]))
    )

    dims = {}

    # ---------------- Clarity ----------------
    title_c = 1.0 if (has_title_project and len(r["title"].strip()) >= 2) else (0.5 if r["title"].strip() else 0.1)
    purpose_c = 0.5 * (1.0 if (r["has_about_section"] or r["has_features_section"] or r["has_getting_started"] or r.get("intro_list_items", 0) >= 3) else 0.0) + 0.5 * (1.0 if (intro >= 12 and has_desc) else (0.35 if intro >= 12 else 0.0))
    if docs_first and intro >= 8:
        purpose_c = max(purpose_c, 0.75)
    scannable_c = 0.6 * ramp(r["top_section_count"], 2, 6) + 0.4 * ramp(r["heading_count"], 3, 8)
    if r.get("intro_list_items", 0) >= 4:
        scannable_c = max(scannable_c, 0.75)
    visual_anchor_c = 1.0 if (r["has_screenshots"] or r["has_gif"] or r["has_architecture_diagram"]) else (0.6 if (r["has_logo_or_banner"] or r["has_tables"]) else 0.25)
    discovery_c = 1.0 if (r["has_external_docs"] or r["has_demo"] or r["has_minimal_example"]) else (0.5 if r["has_docs_section"] else 0.15)
    clean_base = 1.0 if (not r["has_header_badge_wall"] and (r["first_h2_line"] is None or r["first_h2_line"] <= max(20, min(90, int(r["line_count"] * 0.4)))) and intro <= 220) else (0.6 if not r["has_header_badge_wall"] else 0.2)
    clean_c = clean_base * ramp(wc, 40, 180)
    c_clarity = [
        ("title", 0.10, title_c),
        ("intro_quality", 0.20, intro_quality),
        ("description_metadata", 0.08, 1.0 if has_desc else (0.5 if desc else 0.0)),
        ("purpose_explained", 0.12, purpose_c),
        ("scannable_sections", 0.12, scannable_c),
        ("visual_anchor", 0.08, visual_anchor_c),
        ("discovery_pointer", 0.08, discovery_c),
        ("substance", 0.12, ramp(wc, 80, 300)),
        ("clean_opening", 0.10, clean_c),
    ]
    dims["clarity"] = c_clarity

    # ---------------- Structure ----------------
    hierarchy_c = 0.30 * (1.0 if has_title_project else 0.0) + 0.20 * (1.0 if r["has_h1"] else 0.0) + 0.15 * (1.0 if r["starts_with_h1"] else 0.0) + 0.20 * (1.0 if r["skipped_heading_transitions"] == 0 else 0.0) + 0.15 * (1.0 if r["duplicate_h1_count"] == 0 else 0.0)
    section_struct_c = 0.6 * ramp(r["top_section_count"], 2, 7) + 0.4 * ramp(r["h2_count"], 2, 8)
    depth_c = 1.0 if 1 <= r["max_heading_depth"] <= 4 else (0.6 if r["max_heading_depth"] == 5 else (0.3 if r["max_heading_depth"] == 6 else 0.0))
    core_groups = [
        r["has_about_section"] or r["has_features_section"],
        r["has_install_section"] or r["has_quickstart_section"] or r["has_usage_section"],
        r["has_external_docs"] or ("examples" in sections) or r["has_minimal_example"],
        r["has_license_info"] or r["has_contributing_info"],
    ]
    core_c = sum(1 for g in core_groups if g) / 4.0
    toc_c = toc_appropriateness(r)
    if wc < 80 or r["top_section_count"] <= 1:
        balance_c = 0.0
    elif r["max_section_words"] <= 1500 and r["section_word_cv"] <= 1.2:
        balance_c = 1.0
    elif r["max_section_words"] <= 3200 or r["section_word_cv"] <= 1.8:
        balance_c = 0.6
    else:
        balance_c = 0.3
    format_var_c = (1.0 if (r["code_block_count"] >= 2 or (r["code_block_count"] >= 1 and r["has_tables"])) else (0.62 if (r["code_block_count"] >= 1 or r["has_tables"]) else 0.15)) if wc >= 80 else 0.0
    nav_c = min(1.0, r["link_count"] / 6.0) * 0.6 + (0.4 if (r["has_toc"] or r["anchor_link_count"] >= 3) else 0.0)
    c_structure = [
        ("heading_hierarchy", 0.16, hierarchy_c),
        ("section_structure", 0.12, section_struct_c),
        ("depth_control", 0.10, depth_c),
        ("core_section_logic", 0.20, core_c),
        ("toc_appropriateness", 0.14, toc_c),
        ("section_balance", 0.10, balance_c),
        ("formatting_variety", 0.08, format_var_c),
        ("navigation_links", 0.10, nav_c),
    ]
    dims["structure"] = c_structure

    # ---------------- First impression ----------------
    tagline_c = 1.0 if 5 <= intro <= 160 else (0.25 if 1 <= intro < 5 else (0.65 if 161 <= intro <= 250 else (0.35 if intro > 250 else 0.0)))
    visual_id_c = 1.0 if (r["has_logo_or_banner"] or r["header_nonbadge_image_count"] >= 1) else 0.35
    badge_c = 0.72 * badge_total + 0.28 * badge_header
    header_clean_c = 1.0 if (not r["has_header_badge_wall"] and r["header_zone_lines"] <= 55) else (0.72 if not r["has_header_badge_wall"] else 0.2)
    visual_demo_c = 1.0 if (r["has_screenshots"] or r["has_gif"] or r["has_architecture_image"]) else (0.8 if (r["has_video"] or r["demo_link_count"] >= 1) else (0.5 if (r["has_tables"] or r["has_logo_or_banner"]) else 0.25))
    value_c = 1.0 if (r["has_features_section"] or r["has_about_section"] or (intro >= 20 and has_desc)) else (0.6 if intro >= 15 else 0.2)
    c_first = [
        ("title", 0.16, 1.0 if (has_title_project and len(r["title"].strip()) >= 2) else (0.5 if has_title_project else 0.15)),
        ("tagline_lead", 0.20, tagline_c),
        ("visual_identity", 0.10, visual_id_c),
        ("badge_presentation", 0.12, badge_c),
        ("header_cleanliness", 0.10, header_clean_c),
        ("visual_demo", 0.10, visual_demo_c),
        ("opening_substance", 0.12, ramp(wc, 120, 350)),
        ("value_signal", 0.10, value_c),
    ]
    dims["first_impression"] = c_first

    # ---------------- Onboarding ----------------
    quick_c = 1.0 if (r["has_quickstart_section"] or r["has_getting_started"]) else (0.75 if r["has_usage_section"] else 0.0)
    if quick_c == 0.0 and source_first and (r["has_development_section"] or r["has_source_build"] or r["has_docs_section"]):
        quick_c = 0.6
    if quick_c == 0.0 and pt in ("application", "game") and (r["has_download_link"] or r["has_demo"]):
        quick_c = 0.5
    quick_code_c = 1.0 if r["quick_usage_code_block_count"] >= 1 else (0.7 if r["install_code_block_count"] >= 1 else (0.45 if r["code_block_count"] >= 1 else (0.2 if r["has_install_command"] else 0.0)))
    minimal_c = 1.0 if r["has_minimal_example"] else (0.45 if r["code_block_count"] >= 1 else 0.0)
    prereq_onboard_c = 1.0 if r["has_prerequisites_info"] else (0.5 if (r["has_install_section"] or r["install_code_block_count"] >= 1) else 0.25)
    path_c = 1.0 if (r["install_before_usage"] or (r["has_install_command"] and (r["has_usage_section"] or r["has_quickstart_section"]))) else (0.6 if (r["has_install_section"] or r["has_usage_section"] or r["has_quickstart_section"]) else 0.2)
    next_c = 1.0 if (r["has_external_docs"] or r["demo_link_count"] >= 1 or r["has_minimal_example"]) else (0.7 if r["has_docs_section"] else 0.25)
    fcl = r["first_code_block_line"]
    early_c = 0.0 if (fcl is None or stub) else (1.0 if fcl <= 120 else (0.7 if fcl <= 300 else 0.4))
    shortcut_c = 1.0 if (r["has_minimal_example"] and (r["has_install_command"] or r["has_download_link"])) else (0.75 if (r["has_minimal_example"] or (r["has_install_command"] and (r["has_usage_section"] or r["has_quickstart_section"]))) else (0.5 if (r["has_install_command"] or r["has_usage_section"] or r["has_quickstart_section"]) else (0.25 if r["has_external_docs"] else 0.0)))
    if docs_first:
        quick_c = max(quick_c, 0.55 if (r["has_docs_section"] or dl >= 2) else 0.45)
        quick_code_c = max(quick_code_c, 0.45 if dl >= 2 else 0.35)
        minimal_c = max(minimal_c, 0.40)
        prereq_onboard_c = max(prereq_onboard_c, 0.35)
        path_c = max(path_c, 0.55 if dl >= 2 else 0.45)
        shortcut_c = max(shortcut_c, 0.65 if dl >= 2 else 0.50)
    c_onboard = [
        ("quickstart_section", 0.18, quick_c),
        ("quickstart_code", 0.20, quick_code_c),
        ("minimal_example", 0.15, minimal_c),
        ("prerequisites", 0.08, prereq_onboard_c),
        ("install_usage_path", 0.10, path_c),
        ("next_step", 0.10, next_c),
        ("early_code", 0.09, early_c),
        ("context_path", 0.10, shortcut_c),
    ]
    dims["onboarding"] = c_onboard

    # ---------------- Installation ----------------
    if r["has_install_section"]:
        inst_sec_c = 1.0
    elif r["has_prerequisites_section"] or (r["has_development_section"] and source_first):
        inst_sec_c = 0.6
    elif r["has_install_command"]:
        inst_sec_c = 0.2
    else:
        inst_sec_c = 0.0
    inst_code_c = 1.0 if r["install_code_block_count"] >= 1 else (0.7 if r["has_install_command"] else (0.35 if (r["has_source_build"] or r["has_download_link"]) else 0.0))
    if r["has_package_manager_install"]:
        method_c = 1.0
    elif r["has_install_script"]:
        method_c = 0.8
    elif r["has_docker_install"]:
        method_c = 0.9 if pt in ("backend_service_api", "infrastructure_devops") else 0.75
    elif r["has_source_build"] or r["has_git_clone"]:
        method_c = 0.75
    elif r["has_download_link"]:
        method_c = 0.75
    else:
        method_c = 0.2
    if source_first and (r["has_source_build"] or r["has_development_section"]):
        method_c = max(method_c, 0.95)
    if pt in ("application", "game") and r["has_download_link"]:
        method_c = max(method_c, 0.9)
    inst_prereq_c = 1.0 if r["has_prerequisites_info"] else (0.45 if (r["has_install_section"] or r["has_install_command"]) else 0.2)
    method_count = len([m for m in r["install_methods"] if m not in ("git_clone", "source_build")])
    options_c = clip(method_count / 2.0) if r["install_methods"] else 0.0
    if r["has_package_manager_install"] and (r["has_source_build"] or r["has_docker_install"] or r["has_git_clone"]):
        options_c = max(options_c, 0.9)
    inst_clarity_c = 1.0 if (r["install_code_block_count"] >= 1 and (r["has_install_section"] or r["has_quickstart_section"])) else (0.7 if r["has_install_command"] else (0.3 if r["has_install_section"] else 0.0))
    if source_first and (r["has_source_build"] or r["has_development_section"]):
        context_c = 1.0
    elif pt in ("application", "game") and r["has_download_link"]:
        context_c = 1.0
    elif pt in ("backend_service_api", "infrastructure_devops") and r["has_docker_install"]:
        context_c = 1.0
    elif pt in ("library_sdk", "framework", "cli_tool", "dev_tool_plugin", "ai_ml", "api_sdk_platform") and r["has_package_manager_install"]:
        context_c = 1.0
    elif r["has_install_command"] or r["has_install_section"] or r["has_download_link"]:
        context_c = 0.5
    else:
        context_c = 0.0
    if docs_first:
        inst_sec_c = max(inst_sec_c, 0.65)
        inst_code_c = max(inst_code_c, 0.55)
        method_c = max(method_c, 0.50)
        inst_prereq_c = max(inst_prereq_c, 0.45)
        options_c = max(options_c, 0.15)
        inst_clarity_c = max(inst_clarity_c, 0.50)
        context_c = max(context_c, 0.75)
    c_install = [
        ("installation_section", 0.16, inst_sec_c),
        ("install_code", 0.18, inst_code_c),
        ("install_method", 0.16, method_c),
        ("prerequisites", 0.10, inst_prereq_c),
        ("multiple_options", 0.10, options_c),
        ("instruction_clarity", 0.10, inst_clarity_c),
        ("substance", 0.10, ramp(wc, 100, 300)),
        ("context_fit", 0.10, context_c),
    ]
    dims["installation"] = c_install

    # ---------------- Examples ----------------
    ex_sec_c = 1.0 if ("examples" in sections or r["has_quickstart_section"] or r["has_usage_section"]) else (0.45 if r["install_code_block_count"] >= 1 else 0.0)
    ex_vol_c = ramp(r["code_block_count"], 0, 3)
    ex_quick_c = 1.0 if r["quick_usage_code_block_count"] >= 1 else (0.5 if r["install_code_block_count"] >= 1 else (0.3 if r["code_block_count"] >= 1 else 0.0))
    ex_min_c = 1.0 if r["has_minimal_example"] else (0.5 if r["code_block_count"] >= 1 else 0.0)
    ex_tag_c = tag_ratio if tag_ratio is not None else 0.0
    ex_cli_c = 1.0 if (r["has_cli_code"] or r["has_api_code"]) else (0.4 if r["code_block_count"] >= 1 else 0.0)
    ex_demo_c = 1.0 if (r["demo_link_count"] >= 1 or "examples" in sections or r["has_screenshots"]) else (0.5 if r["has_external_docs"] else 0.0)
    if docs_first:
        ex_sec_c = max(ex_sec_c, 0.60)
        ex_quick_c = max(ex_quick_c, 0.50 if dl >= 2 else 0.35)
        ex_min_c = max(ex_min_c, 0.45 if dl >= 2 else 0.30)
        ex_demo_c = max(ex_demo_c, 1.0 if dl >= 2 else 0.7)
    c_examples = [
        ("example_section", 0.20, ex_sec_c),
        ("code_volume", 0.20, ex_vol_c),
        ("quick_usage_code", 0.20, ex_quick_c),
        ("minimal_example", 0.15, ex_min_c),
        ("language_tagging", 0.10, ex_tag_c),
        ("cli_api_example", 0.10, ex_cli_c),
        ("demo_docs", 0.05, ex_demo_c),
    ]
    dims["examples"] = c_examples

    # ---------------- Documentation ----------------
    docs_pres_c = 1.0 if r["docs_link_count"] >= 1 else (0.8 if r["has_docs_section"] else 0.0)
    docs_vol_c = 1.0 if dl >= 3 else (0.8 if dl == 2 else (0.6 if dl == 1 else (0.35 if r["has_docs_section"] else 0.0)))
    api_ref_c = 1.0 if (r["has_api_section"] or r["has_cli_section"]) else (0.8 if dl >= 2 else (0.5 if (r["has_api_code"] or r["has_cli_code"]) else (0.2 if r["has_docs_section"] else 0.0)))
    tech_guide_count = sum(1 for k in ("architecture", "configuration", "performance", "deployment", "examples", "testing") if k in sections or (k == "deployment" and r["has_deployment_section"]))
    tech_guides_c = clip(tech_guide_count / 3.0)
    usage_docs_c = 1.0 if ("examples" in sections or r["has_usage_section"] or r["has_minimal_example"]) else (0.6 if r["has_quickstart_section"] else (0.3 if r["install_code_block_count"] >= 1 else 0.0))
    if r["has_toc"] and (wc >= 700 or r["top_section_count"] >= 6):
        toc_doc_c = 1.0
    elif r["has_toc"]:
        toc_doc_c = 0.72
    elif wc < 500:
        toc_doc_c = 0.5
    else:
        toc_doc_c = 0.22
    inline_doc_c = ramp(wc, 150, 800)
    c_docs = [
        ("docs_presence", 0.25, docs_pres_c),
        ("docs_volume", 0.15, docs_vol_c),
        ("api_reference", 0.15, api_ref_c),
        ("technical_guides", 0.15, tech_guides_c),
        ("usage_examples", 0.10, usage_docs_c),
        ("toc_navigation", 0.10, toc_doc_c),
        ("inline_depth", 0.10, inline_doc_c),
    ]
    dims["documentation"] = c_docs

    # ---------------- Visual presentation ----------------
    vimg = int(r.get("content_image_count", r["visual_image_count"]))
    vis_assets_c = 0.0 if vimg == 0 else (1.0 if vimg <= 2 else (0.9 if vimg <= 6 else (0.75 if vimg <= 12 else 0.55)))
    logo_c = 1.0 if r["has_logo_or_banner"] else 0.3
    if r["has_gif"]:
        shots_c = 1.0
    elif r["has_screenshots"]:
        shots_c = 0.85
    elif r["has_architecture_image"]:
        shots_c = 0.75
    elif r["has_video"]:
        shots_c = 0.7
    elif r["demo_link_count"] >= 1:
        shots_c = 0.5
    else:
        shots_c = 0.15
    diagrams_c = 1.0 if r["has_architecture_image"] else (0.45 if r["has_architecture_section"] else 0.15)
    tables_c = 1.0 if r["has_tables"] else 0.4
    alt = r["image_alt_ratio"]
    alt_c = 0.7 if vimg == 0 else (alt if alt is not None else 0.0)
    fmt_vis_c = 0.5 * (tag_ratio if tag_ratio is not None else 0.7) + 0.5 * (1.0 if not r["has_header_badge_wall"] else 0.4)
    c_visual = [
        ("visual_assets", 0.25, vis_assets_c),
        ("logo_banner", 0.10, logo_c),
        ("screenshots_gif", 0.20, shots_c),
        ("diagrams", 0.10, diagrams_c),
        ("tables", 0.10, tables_c),
        ("badge_balance", 0.10, badge_total),
        ("media_accessibility", 0.10, alt_c),
        ("formatting_quality", 0.05, fmt_vis_c),
    ]
    dims["visual_presentation"] = c_visual

    # ---------------- Technical depth ----------------
    arch_c = 1.0 if r["has_architecture_section"] else (0.8 if r["has_architecture_image"] else 0.0)
    cfg_c = 1.0 if r["has_configuration_section"] else (0.5 if (r["has_install_command"] and r["install_code_block_count"] >= 1) else 0.0)
    api_cli_c = 1.0 if (r["has_api_section"] or r["has_cli_section"]) else (0.8 if (r["has_api_code"] or r["has_cli_code"]) else 0.0)
    tech_breadth_n = sum(1 for k in ("architecture", "configuration", "api", "cli", "performance", "development", "testing", "deployment", "security") if k in sections or r["section_has"].get(k))
    tech_breadth_c = 0.15 if tech_breadth_n == 0 else (0.4 if tech_breadth_n == 1 else (0.65 if tech_breadth_n == 2 else (0.85 if tech_breadth_n == 3 else 1.0)))
    perf_c = 1.0 if r["has_performance_section"] else (0.3 if ("architecture" in sections or r["has_architecture_section"]) else 0.0)
    docs_deleg_c = 1.0 if (r["docs_link_count"] >= 2 or r["has_api_section"] or r["has_cli_section"]) else (0.6 if r["docs_link_count"] == 1 else 0.2)
    dev_build_c = 1.0 if (r["has_development_section"] or r["has_source_build"]) else (0.6 if r["has_git_clone"] else (0.25 if r["install_code_block_count"] >= 1 else 0.0))
    depth_sub_c = ramp(wc, 200, 1200)
    diagrams_tables_c = 1.0 if (r["has_architecture_image"] or r["has_tables"]) else (0.8 if r["has_architecture_diagram"] else 0.2)
    if cat in ("ai_ml", "robotics_automation", "scientific_engineering", "database_storage", "networking_distributed", "infrastructure_devops_cloud", "security_crypto", "embedded_hardware", "os_kernel"):
        domain_c = 1.0 if any(k in sections for k in ("models_data", "architecture", "configuration", "performance", "deployment", "security", "development")) else 0.4
    else:
        domain_c = 0.75
    c_tech = [
        ("architecture", 0.14, arch_c),
        ("configuration", 0.10, cfg_c),
        ("api_cli", 0.12, api_cli_c),
        ("technical_breadth", 0.16, tech_breadth_c),
        ("performance", 0.06, perf_c),
        ("docs_delegation", 0.12, docs_deleg_c),
        ("development_build", 0.08, dev_build_c),
        ("depth_substance", 0.10, depth_sub_c),
        ("diagrams_tables", 0.04, diagrams_tables_c),
        ("domain_context", 0.08, domain_c),
    ]
    dims["technical_depth"] = c_tech

    # ---------------- Maintainability ----------------
    if wc < 700:
        toc_m_c = 0.85 + (0.15 if r["has_toc"] else 0.0)
    elif wc < 1500:
        toc_m_c = 0.85 if r["has_toc"] else 0.45
    elif wc < 2500:
        toc_m_c = 1.0 if r["has_toc"] else 0.25
    else:
        toc_m_c = 1.0 if r["has_toc"] else 0.1
    if wc < 80:
        modular_c = 0.0
    elif 3 <= r["top_section_count"] <= 15:
        modular_c = 1.0
    elif r["top_section_count"] == 2:
        modular_c = 0.65
    elif r["top_section_count"] > 15:
        modular_c = 0.7
    else:
        modular_c = 0.35
    if wc < 80:
        wall_c = 0.0
    elif r["max_section_words"] <= 1200:
        wall_c = 1.0
    elif r["max_section_words"] <= 2500:
        wall_c = 0.65
    elif r["max_section_words"] <= 5000:
        wall_c = 0.35
    else:
        wall_c = 0.15
    if wc < 800:
        ext_c = 0.8
    elif r["docs_link_count"] >= 1 or r["has_external_docs"]:
        ext_c = 1.0
    else:
        ext_c = 0.25
    dev_present = r["has_development_section"] or r["has_testing_section"] or r["has_source_build"]
    contrib_present = r["has_contributing_info"]
    dev_contrib_c = 1.0 if (dev_present and contrib_present) else (0.55 if (dev_present or contrib_present) else 0.0)
    lic_c = 1.0 if r["has_license_info"] else 0.2
    placeholders_n = r["todo_placeholder_matches"]
    placeholder_c = 1.0 if placeholders_n == 0 else (0.4 if placeholders_n == 1 else 0.1)
    fmt_cons_c = fmt_score * (1.0 - 0.4 * (r["code_blocks_without_language"] / max(1, r["code_block_count"]))) if r["code_block_count"] > 0 else fmt_score
    evo_c = 1.0 if (r["has_changelog_info"] or r["has_roadmap_section"]) else 0.4
    link_nav_c = 0.6 * ramp(r["link_count"], 0, 8) + 0.4 * (1.0 if (r["has_toc"] or r["anchor_link_count"] >= 3) else 0.0)
    c_maint = [
        ("toc_for_length", 0.14, toc_m_c),
        ("modular_sections", 0.14, modular_c),
        ("no_wall_of_text", 0.12, wall_c),
        ("externalizes_content", 0.10, ext_c),
        ("development_contrib", 0.12, dev_contrib_c),
        ("license_clear", 0.08, lic_c),
        ("no_placeholders", 0.06, placeholder_c),
        ("format_consistency", 0.08, fmt_cons_c),
        ("evolution_signals", 0.08, evo_c),
        ("link_navigation", 0.08, link_nav_c),
    ]
    dims["maintainability"] = c_maint

    # ---------------- Professionalism ----------------
    title_struct_c = 1.0 if (has_title_project and r["duplicate_h1_count"] == 0 and r["skipped_heading_transitions"] == 0) else (0.68 if has_title_project else 0.1)
    prose_sub_c = 1.0 if (wc >= 150 and r["paragraph_count"] >= 2) else (0.6 if wc >= 40 else 0.15)
    hype_n = r["hype_word_matches"]
    hype_c = 1.0 if hype_n == 0 else (0.65 if hype_n <= 2 else (0.35 if hype_n <= 5 else 0.15))
    if r["exclamation_count"] > 15:
        hype_c *= 0.75
    badge_taste_c = badge_total * 0.7 + badge_header * 0.3
    em = r["emoji_count"]
    hem = r["heading_emoji_count"]
    if em == 0:
        emoji_c = 1.0
    elif em <= 8 and hem <= 3:
        emoji_c = 0.95
    elif em <= 20 and hem <= max(3, 0.25 * max(1, r["heading_count"])):
        emoji_c = 0.7
    else:
        emoji_c = 0.35
    prof_fmt_c = fmt_score * (0.4 + 0.6 * tag_ratio if tag_ratio is not None else 1.0) * (1.0 if r["skipped_heading_transitions"] == 0 else 0.8)
    trust_c = (0.45 if r["has_license_info"] else 0.0) + (0.25 if r["has_contributing_info"] else 0.0) + (0.2 if (r["has_security_info"] or r["has_citation_info"] or r["has_changelog_info"]) else 0.0) + (0.1 if has_desc else 0.0)
    no_ph_c = 1.0 if (placeholders_n == 0 and wc >= 60) else (0.3 if (placeholders_n > 0 or stub) else 0.5)
    lang_coh_c = 1.0 if (r["likely_english"] or r["non_ascii_ratio"] < 0.08 or r["language_guess"] in ("zh", "ja", "ko", "ru")) else 0.8
    c_prof = [
        ("title_structure", 0.12, title_struct_c),
        ("prose_substance", 0.10, prose_sub_c),
        ("hype_control", 0.12, hype_c),
        ("badge_taste", 0.10, badge_taste_c),
        ("emoji_control", 0.10, emoji_c),
        ("formatting_consistency", 0.14, prof_fmt_c),
        ("trust_signals", 0.12, clip(trust_c)),
        ("no_placeholders", 0.10, no_ph_c),
        ("language_coherence", 0.10, lang_coh_c),
    ]
    dims["professionalism"] = c_prof

    # ---------------- Finalize ----------------
    stub_caps = {"clarity": 2.0, "structure": 2.0, "first_impression": 2.5, "onboarding": 1.5, "installation": 1.5, "examples": 1.5, "documentation": 3.0, "visual_presentation": 2.0, "technical_depth": 2.0, "maintainability": 3.0, "professionalism": 3.0}
    dim_scores = {}
    dim_evidence = {}
    dim_components = {}
    for dname, comps in dims.items():
        wsum = sum(w for _, w, _ in comps)
        assert abs(wsum - 1.0) < 1e-9, (dname, wsum)
        rawv = sum(w * clip(v) for _, w, v in comps)
        sc = 1.0 + 9.0 * (clip(rawv) ** CALIBRATION[dname])
        if stub:
            sc = min(sc, stub_caps[dname])
        sc = round(clip(sc, 1.0, 10.0), 2)
        dim_scores[dname] = sc
        comp_list = []
        for label, w, v in comps:
            v = round(clip(v), 3)
            comp_list.append({"component": label, "weight": w, "score": v, "contribution": round(w * v, 4)})
        dim_components[dname] = comp_list
        pos = [c for c in comp_list if c["score"] >= 0.7]
        pos.sort(key=lambda c: -c["contribution"])
        gaps = [c for c in comp_list if c["score"] <= 0.4]
        gaps.sort(key=lambda c: -(c["weight"] * (1 - c["score"])))
        p_txt = ", ".join(f"{c['component'].replace('_', ' ')} ({c['score']:.2f})" for c in pos[:3]) or "no strong signals"
        g_txt = ", ".join(f"{c['component'].replace('_', ' ')} ({c['score']:.2f})" for c in gaps[:2]) or "no major gaps"
        dim_evidence[dname] = f"Positive: {p_txt}. Gaps: {g_txt}."

    overall = round(sum(dim_scores[d] * DIM_WEIGHTS[d] for d in DIM_WEIGHTS), 2)
    dim_mean = round(statistics.mean(dim_scores.values()), 2)
    # rank order of dimensions
    weakest = min(dim_scores, key=dim_scores.get)
    strongest = max(dim_scores, key=dim_scores.get)
    return {
        "global_rank": r["global_rank"],
        "full_name": r["full_name"],
        "stars": r["stars"],
        "category": r["category"],
        "project_type": r["project_type"],
        "readme_format": fmt,
        "is_stub_readme": stub,
        "word_count": wc,
        "heading_count": r["heading_count"],
        "scores": dim_scores,
        "dimension_mean": dim_mean,
        "overall_weighted_score": overall,
        "strongest_dimension": strongest,
        "weakest_dimension": weakest,
        "evidence": dim_evidence,
        "components": dim_components,
        "context_notes": {
            "project_type": pt,
            "category": cat,
            "is_stub_readme": stub,
            "external_docs_links": r["docs_link_count"],
            "docs_first_strategy": docs_first,
            "readme_language_guess": r["language_guess"],
            "archived_repo": bool(r.get("is_archived")),
        },
    }


def main() -> None:
    feats = [json.loads(l) for l in (DATA / "readme_features.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    metas = {m["global_rank"]: m for m in json.loads((ROOT / "manifest" / "repositories_final.json").read_text(encoding="utf-8"))}
    assert len(feats) == 1000
    rows = []
    for r in feats:
        rows.append(score_one(r, metas[r["global_rank"]]))
    rows.sort(key=lambda x: x["global_rank"])
    with (DATA / "quality_scores.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    dims = list(DIM_WEIGHTS.keys())
    dim_stats = {}
    for d in dims:
        vals = [r["scores"][d] for r in rows]
        dim_stats[d] = {
            "mean": round(statistics.mean(vals), 2),
            "median": round(statistics.median(vals), 2),
            "stdev": round(statistics.pstdev(vals), 2),
            "min": min(vals), "max": max(vals),
            "p25": round(sorted(vals)[250], 2), "p75": round(sorted(vals)[750], 2),
            "weight": DIM_WEIGHTS[d],
        }
    overall_vals = [r["overall_weighted_score"] for r in rows]
    overall_buckets = Counter(
        ("1-2" if v < 3 else "3-4" if v < 5 else "5-6" if v < 7 else "7-8" if v < 9 else "9-10")
        for v in overall_vals
    )
    dim_buckets = {d: dict(Counter(("1-2" if r["scores"][d] < 3 else "3-4" if r["scores"][d] < 5 else "5-6" if r["scores"][d] < 7 else "7-8" if r["scores"][d] < 9 else "9-10") for r in rows)) for d in dims}
    # correlations (Pearson) with stars, words, headings
    def pearson(xs, ys):
        n = len(xs)
        mx, my = sum(xs) / n, sum(ys) / n
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
        dy = math.sqrt(sum((y - my) ** 2 for y in ys))
        return round(num / (dx * dy), 3) if dx and dy else 0.0
    corr = {
        "stars_vs_overall": pearson([r["stars"] for r in rows], overall_vals),
        "words_vs_overall": pearson([r["word_count"] for r in rows], overall_vals),
        "headings_vs_overall": pearson([r["heading_count"] for r in rows], overall_vals),
        "words_vs_stars": pearson([r["word_count"] for r in rows], [r["stars"] for r in rows]),
    }
    top10 = sorted(rows, key=lambda r: (-r["overall_weighted_score"], r["global_rank"]))[:20]
    bottom10 = sorted(rows, key=lambda r: (r["overall_weighted_score"], r["global_rank"]))[:20]
    summary = {
        "n": len(rows),
        "rubric": RUBRIC,
        "overall_weighted_score": {
            "mean": round(statistics.mean(overall_vals), 2),
            "median": round(statistics.median(overall_vals), 2),
            "stdev": round(statistics.pstdev(overall_vals), 2),
            "min": min(overall_vals), "max": max(overall_vals),
            "p10": round(sorted(overall_vals)[100], 2), "p25": round(sorted(overall_vals)[250], 2),
            "p75": round(sorted(overall_vals)[750], 2), "p90": round(sorted(overall_vals)[900], 2),
            "buckets": {k: {"count": overall_buckets.get(k, 0), "percent": round(100 * overall_buckets.get(k, 0) / len(rows), 2)} for k in ["1-2", "3-4", "5-6", "7-8", "9-10"]},
        },
        "dimension_stats": dim_stats,
        "dimension_score_buckets": dim_buckets,
        "stub_readmes": {"count": sum(1 for r in rows if r["is_stub_readme"]), "percent": round(100 * sum(1 for r in rows if r["is_stub_readme"]) / len(rows), 2), "repos": [{"global_rank": r["global_rank"], "full_name": r["full_name"], "word_count": r["word_count"]} for r in rows if r["is_stub_readme"]]},
        "correlations": corr,
        "top_20_by_score": [{"global_rank": r["global_rank"], "full_name": r["full_name"], "overall_score": r["overall_weighted_score"], "words": r["word_count"], "category": r["category"]} for r in top10],
        "bottom_20_by_score": [{"global_rank": r["global_rank"], "full_name": r["full_name"], "overall_score": r["overall_weighted_score"], "words": r["word_count"], "category": r["category"]} for r in bottom10],
        "scores": [{k: r[k] for k in ("global_rank", "full_name", "category", "project_type", "overall_weighted_score", "dimension_mean", "scores", "strongest_dimension", "weakest_dimension", "evidence", "context_notes")} for r in rows],
        "note": "See datasets/quality_scores.jsonl for full component-level audit evidence.",
    }
    (AN / "quality_scores.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    (AN / "quality_rubric.json").write_text(json.dumps(RUBRIC, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Overall:", summary["overall_weighted_score"])
    print("Dimension means:")
    for d in dims:
        print(f"  {d:20s} mean {dim_stats[d]['mean']:.2f} med {dim_stats[d]['median']:.2f} min {dim_stats[d]['min']} max {dim_stats[d]['max']} buckets {dim_buckets[d]}")
    print("Correlations:", corr)
    print("Stubs:", summary["stub_readmes"]["count"])
    print("Top 15:", [(r["full_name"], r["overall_weighted_score"]) for r in top10[:15]])
    print("Bottom 10:", [(r["full_name"], r["overall_weighted_score"]) for r in bottom10[:10]])


if __name__ == "__main__":
    main()
