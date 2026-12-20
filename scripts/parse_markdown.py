"""Deterministic Markdown/RST/AsciiDoc README structural parser and feature extractor.

Reads datasets/collected_readmes.jsonl and writes datasets/readme_features.jsonl.
Original README bytes are never modified. Non-Markdown formats are converted to a
synthetic Markdown view only in memory for structural parsing.
"""
from __future__ import annotations

import html as html_lib
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datasets"

MD = MarkdownIt("commonmark", {"html": True, "linkify": False}).enable(["table", "strikethrough"])

EMOJI_RE = re.compile(
    "[" 
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0001F000-\U0001F02F"
    "\U00002190-\U000021FF"
    "\U00002B00-\U00002BFF"
    "\U0000FE0F"
    "]+",
    flags=re.UNICODE,
)
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
HIRAGANA_KATAKANA_RE = re.compile(r"[\u3040-\u30ff]")
HANGUL_RE = re.compile(r"[\uac00-\ud7af]")
CYRILLIC_RE = re.compile(r"[\u0400-\u04ff]")
LATIN_RE = re.compile(r"[A-Za-z]")
STOPWORDS = {"the", "and", "to", "of", "a", "in", "is", "for", "you", "your", "with", "this", "that", "it", "on", "or", "as", "be", "are", "from", "by", "an", "can", "if", "use", "using"}

SECTION_PATTERNS = [
    ("toc", r"^(table of )?contents$|^toc$|目录"),
    ("star_history", r"star history|star-history|trending"),
    ("license", r"\blicen[cs]e\b|licensing|许可证|许可协议"),
    ("citation", r"\bcitation\b|\bcite\b|\bciting\b|引用"),
    ("security", r"\bsecur(e|ity)\b|vulnerabilit|安全"),
    ("contributing", r"\bcontribut|pull request|hacktoberfest|贡献"),
    ("prerequisites", r"prereq|requirement|dependenc|system requirement|before you begin|环境要求|前置"),
    ("installation", r"\binstall|setup|set up|getting the|download|安装"),
    ("quickstart", r"quick ?start|getting started|get started|start here|first steps|快速开始|快速上手|入门"),
    ("usage", r"\busage\b|how to use|how to run|how do i|running|run it|basic use|使用|运行"),
    ("examples", r"\bexample|demo|showcase|sample|walkthrough|tutorial|示例|演示"),
    ("screenshots", r"screenshot|screen shot|preview|gallery|界面|截图"),
    ("features", r"\bfeature|highlight|what you get|capabilities|功能|特性|优势"),
    ("about", r"\babout\b|overview|introduction|\bintro\b|what is|why\b|motivation|background|简介|关于|概述"),
    ("documentation", r"documentation|\bdocs\b|\bresources\b|learn more|references?$|^guides?$|user guide|developer guide|manual$|handbook|文档"),
    ("architecture", r"architect|design|how it works?|how it work|internals|under the hood|technical|system overview|pipeline|workflow|架构|原理|设计"),
    ("configuration", r"config|options|settings|environment variable|env var|customi[sz]|配置|设置"),
    ("api", r"\bapi\b|\bsdk\b|endpoints|interface reference|接口"),
    ("cli", r"\bcli\b|command line|commands|terminal|flags|命令行|命令"),
    ("deployment", r"deploy|hosting|docker|kubernetes|cloud|production|server|部署"),
    ("performance", r"benchmark|performance|speed|latency|scalab|optimi[sz]|性能"),
    ("models_data", r"\bmodel|dataset|\bdata\b|training|inference|checkpoint|weights|模型|数据|训练"),
    ("plugins", r"plugin|extension|integration|add-on|addon|插件|集成"),
    ("testing", r"\btest(s|ing)?\b|quality|continuous integration|\bci\b|测试"),
    ("development", r"develop|dev setup|local development|build from source|building|from source|源码|开发"),
    ("roadmap", r"roadmap|\btodo\b|future|planned|milestone|路线图|计划"),
    ("changelog", r"change ?log|release|version|updates|news|更新日志|版本"),
    ("faq", r"\bfaq\b|frequently asked|questions|q ?& ?a|常见问题"),
    ("troubleshooting", r"troubleshoot|known issue|problem|debug|help|故障|问题排查"),
    ("community", r"community|discussion|forum|chat|discord|slack|telegram|social|社区|交流"),
    ("support", r"^(?:support|support (?:the project|us|and community|and sponsors|and feedback)|supporters?|get(?:ting)? help|need help|help(?: and| &)? support|help|contact(?: us)?|community (?:and|&) support|赞助|支持)(?:[!?&:].*)?$"),
    ("sponsors", r"sponsor|backer|funding|donat|赞助"),
    ("acknowledgements", r"acknowledg|credit|thanks|contributors|authors|maintainers|致谢|贡献者"),
]
SECTION_PATTERNS = [(name, re.compile(p, re.I)) for name, p in SECTION_PATTERNS]

LINK_DOCS_DOMAINS = ("readthedocs.io", "readthedocs.org", "gitbook.io", "gitbook.com", "docs.", "documentation.", "docs.rs", "pkg.go.dev", "godoc.org", "developer.mozilla.org", "learn.microsoft.com", "docs.github.com")
LINK_COMMUNITY = ("discord.gg", "discord.com", "slack.com", "reddit.com", "t.me", "telegram.me", "matrix.to", "gitter.im", "community.", "forum.", "twitter.com", "x.com", "mastodon", "bsky.app", "linkedin.com")
LINK_SPONSOR = ("github.com/sponsors", "opencollective.com", "patreon.com", "ko-fi.com", "buymeacoffee.com", "paypal.me", "liberapay.com")
LINK_REGISTRY = ("npmjs.com", "pypi.org", "crates.io", "packagist.org", "rubygems.org", "nuget.org", "search.maven.org", "central.sonatype.com", "hub.docker.com", "anaconda.org", "pub.dev", "hex.pm", "golang.org/pkg", "pkg.go.dev")
BADGE_HINTS = ("img.shields.io", "shields.io", "badgen.net", "badge.fury.io", "codecov.io", "coveralls.io", "travis-ci", "api.star-history.com/badge", "trendshift.io/api/badge", "pepy.tech", "packagephobia", "bundlephobia", "socket.dev", "goreportcard", "deepsource", "sonarcloud", "codeclimate", "opencollective.com", "badge.svg", "badge.png", "badge?", "/workflows/", "/actions/workflows/", "awesome.re", "discord.com/api", "img.badgesize.io", "coderabbit", "skills.sh/b/")

HYPE_RE = re.compile(r"revolutionary|game[- ]changing|blazing(?:ly)? fast|world'?s (?:best|fastest|first)|cutting[- ]edge|state[- ]of[- ]the[- ]art|supercharg|10x|magic(?:al)?|effortless|seamless|ultimate|next[- ]generation|unleash|empower|reimagine|everything you need|production[- ]ready|insanely|simply the best", re.I)
MARKETING_EXCLAIM_RE = re.compile(r"!")
TODO_RE = re.compile(r"\b(?:TODO|TBD|FIXME|Lorem ipsum)\b")


def clean_heading(title: str) -> str:
    s = title or ""
    s = re.sub(r"image:\S+?\[[^\]]*\]", " ", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\|[^|\s][^|]{0,40}\|", " ", s)
    s = re.sub(r"https?://\S+", " ", s)
    s = re.sub(r"[`*_~<>]", "", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = EMOJI_RE.sub(" ", s)
    s = re.sub(r"\s+", " ", s).strip(" :|-")
    return s


def normalize_heading(title: str) -> str:
    s = clean_heading(title).lower()
    s = s.replace("&", " and ")
    s = re.sub(r"^\s*(?:\d+(?:\.\d+)*|[ivxlcdm]+)[\.\)\-:]\s*", "", s)
    s = re.sub(r"[^a-z0-9\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def classify_heading(title: str) -> tuple[str, list[str]]:
    norm = normalize_heading(title)
    if not norm:
        return "other", []
    cats = [name for name, pat in SECTION_PATTERNS if pat.search(norm)]
    # Priority differs slightly from pattern listing for primary category.
    priority = ["toc", "license", "citation", "security", "prerequisites", "contributing", "development", "testing",
                "installation", "quickstart", "usage", "examples", "screenshots", "features", "about", "documentation",
                "architecture", "configuration", "api", "cli", "deployment", "performance", "models_data", "plugins",
                "roadmap", "changelog", "faq", "troubleshooting", "community", "support", "sponsors",
                "acknowledgements", "star_history"]
    for p in priority:
        if p in cats:
            return p, cats
    return "other", cats


def convert_rst_to_md(text: str) -> str:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    targets: dict[str, str] = {}
    subs: dict[str, str] = {}
    skip_lines: set[int] = set()
    # Pass 1: collect hyperlink targets and substitution definitions.
    for idx, line in enumerate(lines):
        mt = re.match(r"^\s*\.\.\s+_([^:]+):\s*(\S+)\s*$", line)
        if mt:
            targets[mt.group(1).strip().strip("`").lower()] = mt.group(2).strip()
            skip_lines.add(idx)
            continue
        ms = re.match(r"^\s*\.\.\s+\|([^|]+)\|\s+image::\s*(\S+)", line)
        if ms:
            name, url = ms.group(1).strip(), ms.group(2).strip()
            alt, target = name, None
            j = idx + 1
            while j < len(lines) and re.match(r"^\s+:[a-zA-Z_-]+:", lines[j]):
                opt = lines[j].strip()
                am = re.match(r":alt:\s*(.+)", opt)
                if am:
                    alt = am.group(1).strip()
                tm = re.match(r":target:\s*(\S+)", opt)
                if tm:
                    target = tm.group(1).strip()
                skip_lines.add(j)
                j += 1
            repl = f"[![{alt}]({url})]({target})" if target else f"![{alt}]({url})"
            subs[name] = repl
            skip_lines.add(idx)
            continue
        mr = re.match(r"^\s*\.\.\s+\|([^|]+)\|\s+(?:replace|unicode)::\s*(.+)", line)
        if mr:
            subs[mr.group(1).strip()] = mr.group(2).strip()
            skip_lines.add(idx)

    url_re = re.compile(r"(?<![\w/\"'=(<])https?://[^\s<>)\]]+")

    def inline_convert(s: str) -> str:
        for name in sorted(subs, key=len, reverse=True):
            s = s.replace(f"|{name}|", subs[name])
        s = re.sub(r"`([^`<]+?)\s*<([^>]+)>`__?", lambda m: f"[{m.group(1).strip()}]({m.group(2).strip()})", s)
        s = re.sub(r"<((?:https?|ftp)://[^>]+)>__?", lambda m: f"[{m.group(1)}]({m.group(1)})", s)

        def named(m):
            text = m.group(1).strip()
            target = targets.get(text.lower()) or targets.get(text)
            return f"[{text}]({target})" if target else text

        s = re.sub(r"`([^`<]+?)`__?", named, s)

        def bare_ref(m):
            name = m.group(1)
            target = targets.get(name.lower())
            return f"[{name}]({target})" if target else m.group(0)

        s = re.sub(r"(?<![\w`/])([A-Za-z][A-Za-z0-9.-]*)_(?![\w])", bare_ref, s)

        def auto(m):
            raw = m.group(0)
            tail = ""
            url = raw
            while url and url[-1] in ".,;:!?":
                tail = url[-1] + tail
                url = url[:-1]
            return f"<{url}>{tail}"

        s = url_re.sub(auto, s)
        return s

    out: list[str] = []
    level_chars: list[str] = []
    i = 0
    while i < len(lines):
        if i in skip_lines:
            i += 1
            continue
        line = lines[i]
        # code-block directive
        m = re.match(r"^\s*\.\.\s+code(?:-block)?::\s*(\S*)", line)
        if m:
            lang = m.group(1).strip()
            i += 1
            while i < len(lines) and (not lines[i].strip() or re.match(r"^\s+:", lines[i])):
                i += 1
            block = []
            while i < len(lines):
                if lines[i].startswith((" ", "\t")) or not lines[i].strip():
                    block.append(lines[i][1:] if lines[i].startswith(" ") else lines[i])
                    i += 1
                else:
                    break
            while block and not block[-1].strip():
                block.pop()
            out.append("```" + lang)
            out.extend(block)
            out.append("```")
            continue
        # overline + underline heading
        if i + 2 < len(lines) and re.match(r"^\s*([=\-~^\"'`#*+])\1{2,}\s*$", line):
            ch0 = line.strip()[0]
            under = lines[i + 2].strip()
            if lines[i + 1].strip() and under and set(under) == {ch0} and len(under) >= min(3, len(lines[i + 1].strip())):
                if ch0 not in level_chars:
                    level_chars.append(ch0)
                lvl = min(6, level_chars.index(ch0) + 1)
                out.append("#" * lvl + " " + inline_convert(lines[i + 1].strip()))
                i += 3
                continue
        # underline heading
        if i + 1 < len(lines) and line.strip() and re.match(r"^\s*([=\-~^\"'`#*+])\1{2,}\s*$", lines[i + 1]) and len(lines[i + 1].strip()) >= min(3, len(line.strip())):
            ch = lines[i + 1].strip()[0]
            if ch not in level_chars:
                level_chars.append(ch)
            lvl = min(6, level_chars.index(ch) + 1)
            out.append("#" * lvl + " " + inline_convert(line.strip()))
            i += 2
            continue
        # image/figure directive
        mi = re.match(r"^\s*\.\.\s+(?:image|figure)::\s*(\S+)", line)
        if mi:
            alt = "image"
            target = None
            j = i + 1
            while j < len(lines) and re.match(r"^\s+:[a-zA-Z_-]+:", lines[j]):
                opt = lines[j].strip()
                am = re.match(r":alt:\s*(.+)", opt)
                if am:
                    alt = am.group(1).strip()
                tm = re.match(r":target:\s*(\S+)", opt)
                if tm:
                    target = tm.group(1).strip()
                j += 1
            repl = f"[![{alt}]({mi.group(1)})]({target})" if target else f"![{alt}]({mi.group(1)})"
            out.append(repl)
            i = j
            continue
        # Other directives: keep body text for admonitions/notes, skip pure comments
        if re.match(r"^\s*\.\.\s+", line):
            i += 1
            continue
        out.append(inline_convert(line))
        i += 1
    return "\n".join(out)


def convert_asciidoc_to_md(text: str) -> str:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    in_listing = False
    pending_lang = ""
    for line in lines:
        m = re.match(r"^(=+)\s+(.+)$", line)
        if m and not in_listing:
            out.append("#" * min(6, len(m.group(1))) + " " + m.group(2).strip())
            continue
        sm = re.match(r"^\[source,\s*([^\]]+)\]\s*$", line)
        if sm and not in_listing:
            pending_lang = sm.group(1).strip().split(",")[0].strip()
            continue
        if re.match(r"^\s*-{4,}\s*$", line):
            if not in_listing:
                out.append("```" + pending_lang)
                pending_lang = ""
                in_listing = True
            else:
                out.append("```")
                in_listing = False
            continue
        if in_listing:
            out.append(line)
            continue
        # image:URL[alt, link="..."] and image::URL[...]
        def img_repl(mm):
            url = mm.group(1)
            opts = mm.group(2) or ""
            alt_m = re.match(r"\s*([^,\]]*)", opts)
            alt = (alt_m.group(1).strip() if alt_m else "") or "image"
            lk = re.search(r"link\s*=\s*\"([^\"]+)\"", opts)
            if not lk:
                lk = re.search(r"link\s*=\s*([^,\]]+)", opts)
            if lk and lk.group(1).strip():
                return f"[![{alt}]({url})]({lk.group(1).strip()})"
            return f"![{alt}]({url})"

        line = re.sub(r"image::?([^\s\[]+)\[([^\]]*)\]", img_repl, line)
        # link:URL[text] / https://URL[text]
        line = re.sub(r"(?:link:)?(https?://[^\s\[]+)\[([^\]]+)\]", lambda mm: f"[{mm.group(2)}]({mm.group(1)})", line)
        # bare URLs
        def auto_adoc(mm):
            raw = mm.group(0)
            tail = ""
            while raw and raw[-1] in ".,;:!?)":
                tail = raw[-1] + tail
                raw = raw[:-1]
            return f"<{raw}>{tail}"
        line = re.sub(r"(?<![\w/\"'=(<])https?://[^\s<>)\]]+", auto_adoc, line)
        out.append(line)
    if in_listing:
        out.append("```")
    return "\n".join(out)


def prepare_text(text: str, filename: str) -> tuple[str, str]:
    fn = (filename or "").lower()
    if fn.endswith(".rst"):
        return convert_rst_to_md(text), "rst_converted"
    if fn.endswith(".adoc") or fn.endswith(".asciidoc"):
        return convert_asciidoc_to_md(text), "asciidoc_converted"
    if fn.endswith((".md", ".markdown")) or fn == "readme" or fn.endswith(".mdown"):
        if fn == "readme":
            # Distinguish plain-text README from extensionless Markdown: plain if no Markdown headings/fences/links
            if not re.search(r"(?m)^(#{1,6}\s|\S+\n[=\-]{3,}$|```|\[[^\]]+\]\([^)]+\))", text):
                return text, "plain_text"
        return text, "markdown"
    return text, "plain_text"


def inline_plain(tok) -> str:
    parts = []
    for ch in (tok.children or []):
        t = ch.type
        if t in ("text", "code_inline"):
            parts.append(ch.content or "")
        elif t in ("softbreak", "hardbreak"):
            parts.append(" ")
        elif t == "html_inline":
            continue
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def is_badge_url(src: str) -> bool:
    s = (src or "").lower()
    return any(h in s for h in BADGE_HINTS)


def analyze_text(text: str, filename: str, project_type: str | None = None, full_name: str | None = None) -> dict:
    original = text
    text_md, fmt = prepare_text(text, filename)
    lines_md = text_md.split("\n")
    total_lines_md = max(1, len(lines_md))
    tokens = MD.parse(text_md)

    sections = []
    html_sections = []
    code_blocks = []
    images = []
    links = []
    link_pairs = []
    tables = 0
    collapsible = 0
    html_blocks = 0
    html_tags = 0
    paragraphs = 0
    inline_codes = []
    prose_parts = []
    heading_token_indices = []

    def add_html_sections(content: str, line_no: int) -> None:
        for hm in re.finditer(r"<h([1-6])\b[^>]*>(.*?)</h\1\s*>", content or "", re.I | re.S):
            inner = hm.group(2) or ""
            raw_title = re.sub(r"<[^>]+>", " ", inner)
            raw_title = html_lib.unescape(re.sub(r"\s+", " ", raw_title)).strip()
            if not raw_title:
                alts = re.findall(r"<img\b[^>]*\balt\s*=\s*[\"']([^\"']+)[\"']", inner, re.I)
                raw_title = " ".join(alts).strip()
            if raw_title:
                html_sections.append({"level": int(hm.group(1)), "title": clean_heading(raw_title), "raw_title": raw_title, "line": line_no, "from_html": True})

    def add_html_images(content: str, line_no: int) -> None:
        for m in re.finditer(r"<img\b[^>]*>", content or "", re.I):
            tag = m.group(0)
            src_m = re.search(r"src\s*=\s*[\"']([^\"']+)[\"']", tag, re.I)
            if not src_m:
                continue
            alt_m = re.search(r"alt\s*=\s*[\"']([^\"']*)[\"']", tag, re.I)
            w_m = re.search(r"\bwidth\s*=\s*[\"']?(\d+)", tag, re.I)
            h_m = re.search(r"\bheight\s*=\s*[\"']?(\d+)", tag, re.I)
            w = int(w_m.group(1)) if w_m else None
            h = int(h_m.group(1)) if h_m else None
            icon = bool((w is not None and w <= 40) or (h is not None and h <= 40))
            images.append({
                "src": src_m.group(1), "alt": html_lib.unescape(alt_m.group(1)) if alt_m else "",
                "line": line_no, "html": True, "width": w, "height": h, "icon": icon,
            })

    last_heading = None
    # First pass: gather headings, token-level items.
    for idx, tok in enumerate(tokens):
        typ = tok.type
        if typ == "heading_open":
            level = int(tok.tag[1])
            title = ""
            if idx + 1 < len(tokens) and tokens[idx + 1].type == "inline":
                title = inline_plain(tokens[idx + 1]) or tokens[idx + 1].content
            line_no = tok.map[0] if tok.map else 0
            primary, cats = classify_heading(title)
            sec = {
                "level": level,
                "title": clean_heading(title),
                "raw_title": title,
                "line": line_no,
                "primary_category": primary,
                "categories": cats,
            }
            sections.append(sec)
            last_heading = sec
            heading_token_indices.append(idx)
        elif typ in ("fence", "code_block"):
            info = (tok.info or "").strip()
            lang = info.split()[0].lower() if typ == "fence" and info else ""
            content = tok.content or ""
            line_no = tok.map[0] if tok.map else 0
            cb = {"lang": lang or None, "content": content, "lines": len(content.splitlines()), "line": line_no,
                  "section": last_heading["primary_category"] if last_heading else "none"}
            code_blocks.append(cb)
        elif typ == "table_open":
            tables += 1
        elif typ == "html_block":
            html_blocks += 1
            content = tok.content or ""
            add_html_sections(content, tok.map[0] if tok.map else 0)
            add_html_images(content, tok.map[0] if tok.map else 0)
            collapsible += len(re.findall(r"<details\b", content, re.I))
            for m in re.finditer(r"<a\b[^>]*href\s*=\s*[\"']([^\"']+)[\"'][^>]*>(.*?)</a\s*>", content, re.I | re.S):
                href = m.group(1)
                anchor = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2) or ""))).strip()
                links.append(href)
                link_pairs.append((href, anchor))
        elif typ == "paragraph_open":
            paragraphs += 1
        elif typ == "inline":
            line_no = tok.map[0] if tok.map else 0
            children = tok.children or []
            # if this inline token belongs to a heading, skip image/link counting? Headings may contain links; count them.
            is_heading = (idx > 0 and tokens[idx - 1].type == "heading_open")
            prose_parts.append(inline_plain(tok))
            for ch in children:
                ct = ch.type
                if ct == "image":
                    src = ch.attrGet("src") or ""
                    alt = ch.content or ""
                    if not alt and ch.children:
                        alt = "".join(c.content or "" for c in ch.children if c.type in ("text", "code_inline"))
                    images.append({"src": src, "alt": alt, "line": line_no, "html": False, "width": None, "height": None, "icon": False})
                elif ct == "link_open":
                    href = ch.attrGet("href") or ""
                    if href:
                        links.append(href)
                elif ct == "code_inline":
                    inline_codes.append(ch.content or "")
                elif ct == "html_inline":
                    h = ch.content or ""
                    html_tags += 1
                    add_html_sections(h, line_no)
                    add_html_images(h, line_no)
                    collapsible += len(re.findall(r"<details\b", h, re.I))
                    for m in re.finditer(r"<a\b[^>]*href\s*=\s*[\"']([^\"']+)[\"'][^>]*>(.*?)</a\s*>", h, re.I | re.S):
                        links.append(m.group(1))
                        anchor = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2) or ""))).strip()
                        link_pairs.append((m.group(1), anchor))
            # Collect anchor text for Markdown links from the child stream.
            active_href = None
            active_parts: list[str] = []
            for ch in children:
                if ch.type == "link_open":
                    active_href = ch.attrGet("href") or ""
                    active_parts = []
                elif ch.type == "link_close":
                    if active_href:
                        link_pairs.append((active_href, " ".join(p for p in active_parts if p).strip()))
                    active_href = None
                    active_parts = []
                elif active_href is not None:
                    if ch.type in ("text", "code_inline"):
                        active_parts.append(ch.content or "")
                    elif ch.type == "image":
                        alt = ch.content or ""
                        if alt:
                            active_parts.append(alt)

    # Merge Markdown and HTML headings, assign categories, and sort by source line.
    for s in sections:
        s["from_html"] = False
    for s in html_sections:
        s["primary_category"], s["categories"] = classify_heading(s["raw_title"])
    sections = sorted(sections + html_sections, key=lambda s: (s["line"], 0 if not s.get("from_html") else 1))
    for i, s in enumerate(sections):
        s["_order"] = i

    # Raw details regexes
    raw_details = len(re.findall(r"<details\b", original, re.I))
    raw_summary = len(re.findall(r"<summary\b", original, re.I))
    collapsible = max(collapsible, raw_details)
    has_html = bool(re.search(r"<[a-zA-Z][^>]*>", original))
    has_centered = bool(re.search(r"<(?:div|p|h[1-6])\s+align\s*=\s*[\"']?center", original[:3000], re.I))

    # Headings / structure
    heading_count = len(sections)
    max_depth = max([s["level"] for s in sections], default=0)
    level_counts = Counter(s["level"] for s in sections)
    h1_count = level_counts.get(1, 0)
    h2_count = level_counts.get(2, 0)
    h3_count = level_counts.get(3, 0)
    h3_plus = sum(v for k, v in level_counts.items() if k >= 3)
    skipped_transitions = sum(1 for a, b in zip(sections, sections[1:]) if b["level"] - a["level"] > 1)
    first_heading = sections[0] if sections else None
    starts_with_h1 = bool(first_heading and first_heading["level"] == 1)
    repo_short = (full_name or "").split("/")[-1].strip()
    repo_title = re.sub(r"\s+", " ", repo_short.replace("-", " ").replace("_", " ")).strip()
    GENERIC_TITLES = re.compile(r"^(introduction|overview|about|documentation|docs|installation|install|setup|usage|features|getting started|quick ?start|license|contributing|table of contents|contents|readme|welcome|summary)$", re.I)
    title = ""
    title_source = "none"
    title_heading_idx = None
    first_h1_idx = next((i for i, s in enumerate(sections) if s["level"] == 1), None)
    if sections:
        h1_indices = [i for i, s in enumerate(sections) if s["level"] == 1]
        if h1_indices:
            i0 = h1_indices[0]
            s0 = sections[i0]
            if len(h1_indices) >= 2 and s0["line"] > 12 and not any(s["line"] <= 12 for s in sections if s["level"] == 1):
                # A tagline/HTML header precedes multiple H1 section headings (e.g., Twenty).
                title = repo_title or s0["title"]
                title_source = "repo_name"
            else:
                title = s0["title"] or repo_title
                title_source = "h1"
                title_heading_idx = i0
        if title_source == "none":
            if first_heading["level"] == 1:
                title = first_heading["title"] or repo_title
                title_source = "h1"
                title_heading_idx = 0
            elif first_heading["primary_category"] in ("other", "about") and first_heading["level"] <= 3 and first_heading["line"] <= 12 and not GENERIC_TITLES.match(first_heading["title"].strip()):
                title = first_heading["title"]
                title_source = "first_heading"
                title_heading_idx = 0
            else:
                title = repo_title
                title_source = "repo_name"
    else:
        title = repo_title
        title_source = "repo_name"
    if not title:
        title = repo_title
    top_text_norm = original[:2500].lower().replace("-", " ").replace("_", " ")
    has_project_title = bool(title_source in ("h1", "first_heading") or (repo_short and (repo_short.lower() in original[:2500].lower() or repo_title.lower() in top_text_norm)))
    has_h1 = h1_count > 0

    # Top-level section level. Handle consistent H1-section styles and title/TOC-H2 + H3-content styles.
    h2_nonheader = []
    for i, s in enumerate(sections):
        if s["level"] != 2:
            continue
        if title_heading_idx is not None and i == title_heading_idx:
            continue
        if s["primary_category"] == "toc":
            continue
        # Skip a leading tagline heading when multiple H1 section headings follow it.
        if i == 0 and s["primary_category"] in ("other", "about") and h1_count >= 2 and all(h["line"] > s["line"] for h in sections if h["level"] == 1):
            continue
        h2_nonheader.append(i)
    if h1_count >= 2 and h2_count <= 2 and not h2_nonheader:
        top_level = 1
        top_sections = [s for i, s in enumerate(sections) if s["level"] == 1 and i != title_heading_idx]
    elif h2_count > 0 and not h2_nonheader and h3_count >= 3:
        top_level = 3
        top_sections = [s for s in sections if s["level"] == 3]
    elif h2_count > 0:
        top_level = 2
        top_sections = [s for s in sections if s["level"] == 2]
    elif h1_count > 0:
        non_title_h1 = [s for i, s in enumerate(sections) if s["level"] == 1 and i != title_heading_idx]
        if len(non_title_h1) >= 2:
            top_level = 1
            top_sections = non_title_h1
        else:
            non_h1_levels = [k for k in level_counts if k >= 2]
            top_level = min(non_h1_levels) if non_h1_levels else 1
            top_sections = [s for s in sections if s["level"] == top_level]
    else:
        non_h1_levels = [k for k in level_counts if k >= 2]
        top_level = min(non_h1_levels) if non_h1_levels else (1 if h1_count else None)
        top_sections = [s for s in sections if top_level is not None and s["level"] == top_level]
    if not top_sections:
        top_sections = sections[:]
    h1_section_style = bool(top_level == 1 and h1_count >= 2 and len(top_sections) >= 2)
    duplicate_h1 = 0 if h1_section_style else max(0, h1_count - (1 if title_source == "h1" else 0))
    top_primary = [s["primary_category"] for s in top_sections]
    top_section_titles = [s["title"] for s in top_sections]

    # Section categories (all headings and top-level only)
    cat_set_any = set()
    cat_set_top = set()
    cat_first_line = {}
    for s in sections:
        for c in s["categories"] or ([s["primary_category"]] if s["primary_category"] != "other" else []):
            cat_set_any.add(c)
        if s["primary_category"] != "other":
            cat_set_any.add(s["primary_category"])
        if s in top_sections:
            for c in s["categories"] or ([s["primary_category"]] if s["primary_category"] != "other" else []):
                cat_set_top.add(c)
            if s["primary_category"] != "other":
                cat_set_top.add(s["primary_category"])
        if s["primary_category"] != "other" and s["primary_category"] not in cat_first_line:
            cat_first_line[s["primary_category"]] = s["line"]
    # Category positions among top sections (index, relative)
    cat_top_index = {}
    cat_top_relpos = {}
    for i, s in enumerate(top_sections):
        p = s["primary_category"]
        if p != "other" and p not in cat_top_index:
            cat_top_index[p] = i
            cat_top_relpos[p] = round(i / max(1, len(top_sections) - 1), 4)

    # Section word lengths at top level using line ranges in converted markdown
    total_lines_md = max(1, len(lines_md))
    top_bounds = [(s["line"], (top_sections[i + 1]["line"] if i + 1 < len(top_sections) else total_lines_md)) for i, s in enumerate(top_sections)]
    top_section_word_counts = []
    for start, end in top_bounds:
        chunk = "\n".join(lines_md[start:end])
        top_section_word_counts.append(len(chunk.split()))
    max_section_words = max(top_section_word_counts, default=0)
    median_section_words = float(statistics.median(top_section_word_counts)) if top_section_word_counts else 0.0
    section_word_cv = 0.0
    if len(top_section_word_counts) >= 2 and statistics.mean(top_section_word_counts) > 0:
        section_word_cv = round(statistics.pstdev(top_section_word_counts) / statistics.mean(top_section_word_counts), 3)

    # Intro: text following the title/tagline (or first heading), up to the next heading.
    if not sections:
        intro_start, intro_end = 0, total_lines_md
    else:
        fh = sections[0]
        header_like = bool(fh["level"] == 1 or fh["primary_category"] in ("other", "about", "toc") or title_source == "first_heading")
        intro_start = fh["line"] + 1 if header_like else fh["line"]
        intro_end = total_lines_md
        for s in sections[1:]:
            if s["line"] > fh["line"]:
                intro_end = s["line"]
                break
    intro_raw = "\n".join(lines_md[intro_start:max(intro_start, intro_end)])
    intro_clean = re.sub(r"(?s)<[^>]+>", " ", intro_raw)
    intro_clean = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", intro_clean)
    intro_clean = re.sub(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)", " ", intro_clean)
    intro_clean = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", intro_clean)
    intro_clean = re.sub(r"[`*_>#|]+", " ", intro_clean)
    intro_clean = re.sub(r"\s+", " ", intro_clean).strip()
    intro_words_raw = len(intro_clean.split())
    intro_cjk = len(CJK_RE.findall(intro_clean)) + len(HIRAGANA_KATAKANA_RE.findall(intro_clean)) + len(HANGUL_RE.findall(intro_clean))
    intro_words = intro_words_raw + (int(round(intro_cjk / 1.5)) if intro_cjk else 0)
    intro_chars = len(intro_clean)
    intro_preview = intro_clean[:320]
    intro_list_items = sum(1 for ln in lines_md[intro_start:max(intro_start, intro_end)] if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+\S", ln))
    list_item_count = sum(1 for ln in lines_md if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+\S", ln))
    first_h2_line = min([s["line"] for s in sections if s["level"] == 2], default=total_lines_md)
    header_zone_lines = min(total_lines_md, max(15, min(first_h2_line, 80)))

    # Basic text stats
    text_words = len(original.split())
    all_cjk = len(CJK_RE.findall(original)) + len(HIRAGANA_KATAKANA_RE.findall(original)) + len(HANGUL_RE.findall(original))
    text_words_cjk_adjusted = text_words + (int(round(all_cjk / 1.5)) if all_cjk else 0)
    text_chars = len(original)
    text_lines = original.count("\n") + (0 if original.endswith("\n") else 1)
    non_ws = len(re.sub(r"\s", "", original))

    # Code blocks
    code_count = len(code_blocks)
    code_lines_total = sum(cb["lines"] for cb in code_blocks)
    code_languages = sorted({cb["lang"] for cb in code_blocks if cb["lang"]})
    code_blocks_without_lang = sum(1 for cb in code_blocks if not cb["lang"])
    code_blocks_by_section = Counter(cb["section"] for cb in code_blocks)
    inline_code_count = len(inline_codes)
    first_code_line = min([cb["line"] for cb in code_blocks], default=None)
    code_ratio = round(code_lines_total / max(1, text_lines), 4)

    # Images / badges / visuals (exclude badges, tiny inline icons, avatars/contributor walls)
    image_count = len(images)
    badge_images = [im for im in images if is_badge_url(im["src"])]
    badge_count = len(badge_images)
    nonbadge_images = [im for im in images if not is_badge_url(im["src"])]
    DECORATIVE_RE = re.compile(r"avatars\.githubusercontent|contrib\.rocks|opencollective\.com|/sponsor|/backers?/|star-history|trendshift|shields\.io|badgen\.net", re.I)

    def is_icon_image(im) -> bool:
        return bool(im.get("icon")) or bool(re.search(r"\.ico(?:$|\?)|/icons?/|icon-[^/]*\.(?:svg|png)", im["src"], re.I))

    icon_images = [im for im in nonbadge_images if is_icon_image(im)]
    decorative_images = [im for im in nonbadge_images if not is_icon_image(im) and DECORATIVE_RE.search(im["src"])]
    content_candidates = [im for im in nonbadge_images if not is_icon_image(im) and not DECORATIVE_RE.search(im["src"])]
    logo_like = [im for im in content_candidates if re.search(r"logo|banner|hero|cover|brand|wordmark", (im["src"] + " " + im["alt"]), re.I)]
    content_images = [im for im in content_candidates if im not in logo_like]
    visual_image_count = len(content_candidates)
    content_image_count = len(content_images)
    header_img_lines = [im for im in images if im["line"] < header_zone_lines]
    badge_count_header = sum(1 for im in header_img_lines if is_badge_url(im["src"]))
    header_nonbadge = [im for im in header_img_lines if not is_badge_url(im["src"]) and not is_icon_image(im) and not DECORATIVE_RE.search(im["src"])]
    has_logo_or_banner = bool(logo_like) or bool(header_nonbadge)
    gif_images = [im for im in content_candidates if ".gif" in im["src"].lower().split("?")[0] or "gif" in im["src"].lower()]

    def looks_screenshot(im) -> bool:
        txt = (im["src"] + " " + im["alt"]).lower()
        if re.search(r"logo|banner|hero|cover|wordmark|badge|avatar|architecture|diagram|flowchart", txt):
            return False
        if re.search(r"screenshot|screen[ _-]?shot|demo|preview|showcase|interface|\bui\b|dashboard|terminal|example|usage|screencast|product|editor|console|window|crm", txt):
            return True
        ext = im["src"].lower().split("?")[0]
        return bool(re.search(r"\.(?:png|jpe?g|webp|gif)$", ext)) and bool((im.get("alt") or "").strip()) and im["line"] > 15

    screenshot_like = [im for im in content_candidates if looks_screenshot(im)]
    architecture_imgs = [im for im in content_candidates if re.search(r"architect|diagram|flowchart|pipeline|workflow|overview|structure|design|system", (im["src"] + " " + im["alt"]), re.I)]
    images_missing_alt = sum(1 for im in content_candidates if not (im.get("alt") or "").strip())
    has_screenshots = bool(screenshot_like)
    gif_count = len(gif_images)
    has_gif = gif_count > 0
    screenshot_count = len(screenshot_like)
    images_in_first_half = sum(1 for im in content_candidates if im["line"] < total_lines_md / 2)
    has_architecture_image = bool(architecture_imgs)
    badge_density_per_100_words = round(100 * badge_count / max(1, text_words_cjk_adjusted), 2)
    image_alt_ratio = round(sum(1 for im in content_candidates if (im.get("alt") or "").strip()) / max(1, len(content_candidates)), 3) if content_candidates else None

    # Details / tables / layout
    table_count = tables
    has_tables = table_count > 0
    has_collapsible = collapsible > 0
    collapsible_count = collapsible

    # Links & domains
    link_count = len(links)
    external_links = []
    domains = Counter()
    anchor_links = 0
    relative_links = 0
    mailto_links = 0
    for href in links:
        h = (href or "").strip()
        if not h:
            continue
        if h.startswith("#"):
            anchor_links += 1
            continue
        if h.lower().startswith("mailto:"):
            mailto_links += 1
            continue
        try:
            pu = urlparse(h if "://" in h or h.startswith("//") else "https://placeholder.invalid/" + h.lstrip("/"))
        except ValueError:
            relative_links += 1
            continue
        dom = (pu.netloc or "").lower()
        if not dom or dom == "placeholder.invalid":
            relative_links += 1
        else:
            external_links.append(h)
            domains[dom.removeprefix("www.")] += 1
    external_link_count = len(external_links)
    distinct_domains = len(domains)
    link_anchor_map: dict[str, list[str]] = defaultdict(list)
    for href, anchor in link_pairs:
        if href:
            link_anchor_map[href].append(anchor or "")

    def anchor_text(u: str) -> str:
        return " ".join(link_anchor_map.get(u, [])).lower()

    DOC_PATH_RE = re.compile(r"/(?:docs|documentation|guide|guides|learn|reference|api|manual|tutorial|handbook|book|get-started|getting-started)(?:/|$|\?|#)", re.I)
    docs_links = [
        u for u in external_links
        if any(d in u.lower() for d in LINK_DOCS_DOMAINS)
        or DOC_PATH_RE.search(urlparse(u).path or "")
        or "/wiki" in u.lower()
        or re.search(r"documentation|\bdocs\b|\bguide\b|\bmanual\b|\breference\b|\bfaq\b|\btutorial\b|\blearn\b|\bhandbook\b|\bwebsite\b", anchor_text(u))
    ]
    community_links = [
        u for u in external_links
        if any(d in u.lower() for d in LINK_COMMUNITY)
        or re.search(r"discord|slack|reddit|forum|community|telegram|matrix|chat|twitter|bluesky|mastodon", anchor_text(u))
    ]
    sponsor_links = [
        u for u in external_links
        if any(d in u.lower() for d in LINK_SPONSOR)
        or "/sponsor" in u.lower()
        or re.search(r"sponsor|donate|funding|backer|support (?:us|the project)", anchor_text(u))
    ]
    registry_links = [u for u in external_links if any(d in u.lower() for d in LINK_REGISTRY)]
    demo_links = [
        u for u in external_links
        if re.search(r"demo|playground|live|example|showcase|try it|sandbox", u, re.I)
        or re.search(r"\bdemo\b|playground|live demo|try it|showcase|sandbox", anchor_text(u))
    ]
    download_links = [
        u for u in external_links
        if re.search(r"/releases|/download|apps\.apple\.com|play\.google\.com|flathub\.org|snapcraft\.io|f-droid\.org|microsoft\.com/store|apps\.microsoft\.com", u, re.I)
        or re.search(r"\bdownload\b|\breleases?\b|app store|google play|f-droid|flathub", anchor_text(u))
    ]
    video_links = [u for u in external_links if re.search(r"youtube\.com|youtu\.be|vimeo\.com|asciinema\.org|loom\.com", u, re.I)]
    repo_links = [u for u in external_links if "github.com" in u.lower()]
    contributing_links = [u for u in external_links if "contributing" in u.lower() or re.search(r"contribut", anchor_text(u))]
    license_links = [u for u in external_links if re.search(r"licen[cs]e|copying", u, re.I) or "choosealicense.com" in u.lower() or re.search(r"licen[cs]e", anchor_text(u))]
    security_links = [u for u in external_links if "security" in u.lower() or re.search(r"security|vulnerabilit", anchor_text(u))]
    changelog_links = [u for u in external_links if re.search(r"changelog|change-log|releases", u, re.I) or re.search(r"changelog|release notes?", anchor_text(u))]
    code_of_conduct_links = [u for u in external_links if "code_of_conduct" in u.lower() or "code-of-conduct" in u.lower() or "code of conduct" in anchor_text(u)]
    citation_links = [u for u in external_links if "citation" in u.lower() or "doi.org" in u.lower() or "zenodo" in u.lower() or re.search(r"\bcit(?:e|ation)\b", anchor_text(u))]

    # TOC
    toc_heading = "toc" in cat_set_any
    toc_anchor_count = anchor_links
    has_toc = bool(toc_heading or (anchor_links >= 5))
    toc_strategy = "heading" if toc_heading else ("anchor_list" if anchor_links >= 5 else "none")

    # Readme code / command analysis
    all_code_text = "\n".join([cb["content"] for cb in code_blocks] + inline_codes)
    code_lines = all_code_text.splitlines()
    INSTALL_PATTERNS = {
        "npm": r"\b(?:npm (?:install|i|ci|create)|npx\b|yarn (?:add|install|create)|pnpm (?:add|install|i|create|dlx)|bun (?:add|install|create|x)\b)",
        "pip_python": r"\b(?:pip3? install|pipx install|uv (?:add|pip install|tool install|sync)|poetry (?:add|install)|conda install|mamba install|python -m pip)\b",
        "brew": r"\bbrew (?:install|tap)\b",
        "linux_pkg": r"\b(?:apt(?:-get)? install|dnf install|yum install|pacman -S|zypper install|apk add)\b",
        "windows_pkg": r"\b(?:winget install|choco install|scoop install)\b",
        "cargo_rust": r"\bcargo (?:install|add|build|run)\b",
        "go": r"\bgo (?:install|get|build|run|mod)\b",
        "gem_ruby": r"\bgem install\b|\bbundle install\b",
        "composer_php": r"\bcomposer (?:require|install|create-project)\b",
        "dotnet": r"\b(?:dotnet (?:add package|build|run|tool install)|nuget install|Install-Package)\b",
        "maven_gradle": r"\b(?:mvn\b|gradle\b|\./gradlew\b)",
        "docker": r"\bdocker(?:-compose)? (?:run|build|pull|compose|exec)\b|\bdocker compose\b",
        "iac_k8s": r"\b(?:kubectl (?:apply|create|run|get)|helm (?:install|upgrade|repo add)|kustomize build|terraform (?:init|apply|plan)|ansible(?:-playbook)?|pulumi up)\b",
        "git_clone": r"\bgit clone\b",
        "source_build": r"\b(?:make\b|cmake\b|meson\b|ninja\b|autoreconf\b|\./configure\b|npm run build|pnpm (?:run )?build|yarn build|cargo build|gradle build|mvn package|go build)\b",
        "install_script": r"(?:curl|wget)[^\n|]*\|\s*(?:sudo\s+)?(?:ba)?sh\b|\b(?:irm|iwr)[^\n|]*\|\s*iex\b|bash\s+install\.sh|\./install\.sh|install\.ps1",
    }
    install_methods = [m for m, p in INSTALL_PATTERNS.items() if re.search(p, all_code_text, re.I | re.M)]
    install_command_count = 0
    install_matches = []
    for ln in code_lines:
        for m, p in INSTALL_PATTERNS.items():
            if re.search(p, ln, re.I):
                install_command_count += 1
                install_matches.append((m, ln.strip()[:160]))
                break
    package_install_methods = [m for m in install_methods if m not in ("git_clone", "source_build")]
    has_package_manager_install = bool(package_install_methods)
    has_docker = "docker" in install_methods
    has_git_clone = "git_clone" in install_methods
    has_source_build = "source_build" in install_methods
    has_install_script = "install_script" in install_methods
    install_sections = [s for s in sections if s["primary_category"] in ("installation", "prerequisites") or "installation" in (s["categories"] or [])]
    install_code_blocks = code_blocks_by_section.get("installation", 0) + code_blocks_by_section.get("prerequisites", 0)
    quick_code_blocks = code_blocks_by_section.get("quickstart", 0) + code_blocks_by_section.get("usage", 0) + code_blocks_by_section.get("examples", 0)
    install_heading_first = min([s["line"] for s in install_sections], default=None)
    usage_heading_first = min([s["line"] for s in sections if s["primary_category"] in ("quickstart", "usage")], default=None)
    first_cb_section = code_blocks[0]["section"] if code_blocks else None
    first_cb_line = code_blocks[0]["line"] if code_blocks else None
    example_like_sections = [s for s in sections if s["primary_category"] in ("quickstart", "usage", "examples") or "examples" in (s["categories"] or [])]
    quickstart_terms_in_code = len(re.findall(r"\b(?:run|start|usage|example|import|require|from .* import|curl|http)\b", all_code_text, re.I))
    has_cli_code = bool(re.search(r"(?m)^\s*(\$ |>\s*)?[a-z][\w.-]*\s+(?:--?\w+|install|run|build|start|init|create)\b", all_code_text))
    has_api_code = bool(re.search(r"\b(?:import|require|from|curl|fetch|requests\.|client\.|HttpClient|axios)\b", all_code_text))
    minimal_example = bool(quick_code_blocks >= 1 and any(cb["lines"] <= 30 for cb in code_blocks if cb["section"] in ("quickstart", "usage", "examples")))

    # Prose / quality signals
    prose = " ".join(prose_parts)
    prose_clean = re.sub(r"https?://\S+", " ", prose)
    prose_words = len(prose_clean.split())
    words_lower = re.findall(r"[a-z][a-z'\-]+", prose_clean.lower())
    stop_count = sum(1 for w in words_lower[:400] if w in STOPWORDS)
    hype_matches = HYPE_RE.findall(prose_clean)
    exclamations = len(re.findall(r"!", prose_clean))
    todo_matches = TODO_RE.findall(prose_clean)
    emoji_count_raw = len(EMOJI_RE.findall(original))
    heading_emojis = sum(1 for s in sections if EMOJI_RE.search(s["raw_title"] or ""))
    raw_non_ascii = sum(1 for ch in original if ord(ch) > 127)
    non_ascii_ratio = round(raw_non_ascii / max(1, len(original)), 4)
    cjk_chars = len(CJK_RE.findall(original))
    cjk_ratio = round(cjk_chars / max(1, len(original)), 4)
    lead_plain = re.sub(r"https?://\S+", " ", re.sub(r"<[^>]+>", " ", original[:3500]))
    lead_plain = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", lead_plain)
    lead_plain = html_lib.unescape(lead_plain)
    lead_plain_sample = lead_plain[:1400]
    lead_cjk_ratio = round(len(CJK_RE.findall(lead_plain_sample)) / max(1, len(lead_plain_sample)), 4)
    lead_stop_count = sum(1 for w in re.findall(r"[a-z][a-z'\-]+", lead_plain_sample.lower()) if w in STOPWORDS)
    if len(HIRAGANA_KATAKANA_RE.findall(lead_plain_sample)) > 8:
        lang_guess = "ja"
    elif len(HANGUL_RE.findall(lead_plain_sample)) > 15:
        lang_guess = "ko"
    elif len(CJK_RE.findall(lead_plain_sample)) > 25 and lead_cjk_ratio > 0.08:
        lang_guess = "zh"
    elif len(CYRILLIC_RE.findall(lead_plain_sample)) > 30:
        lang_guess = "ru"
    elif lead_stop_count >= 3:
        lang_guess = "en"
    else:
        lang_guess = "other"
    likely_english = lang_guess == "en"

    # Section presence signals
    def sec_present(*cats):
        return any(c in cat_set_any for c in cats)

    # Filename / format
    has_h2 = h2_count > 0
    # Long doc checks
    mentions_prerequisites = bool(re.search(r"prerequisit|requirements|requires?\b|before you begin|dependencies", "\n".join(lines_md[:min(total_lines_md, 160)]), re.I))
    has_install_section = "installation" in cat_set_any
    has_quickstart_section = "quickstart" in cat_set_any
    has_usage_section = "usage" in cat_set_any
    has_getting_started = bool(re.search(r"getting started|get started|quick ?start", " ".join(s["title"] for s in sections), re.I))
    has_features_section = "features" in cat_set_any
    has_about_section = "about" in cat_set_any
    has_docs_section = "documentation" in cat_set_any
    has_architecture_section = "architecture" in cat_set_any
    has_configuration_section = "configuration" in cat_set_any
    has_api_section = "api" in cat_set_any
    has_cli_section = "cli" in cat_set_any
    has_prerequisites_section = "prerequisites" in cat_set_any
    has_development_section = "development" in cat_set_any
    has_testing_section = "testing" in cat_set_any
    has_contributing_section = "contributing" in cat_set_any
    has_license_section = "license" in cat_set_any
    has_security_section = "security" in cat_set_any
    has_roadmap_section = "roadmap" in cat_set_any
    has_changelog_section = "changelog" in cat_set_any
    has_faq_section = "faq" in cat_set_any
    has_troubleshooting_section = "troubleshooting" in cat_set_any
    has_community_section = "community" in cat_set_any
    has_support_section = "support" in cat_set_any
    has_screenshots_section = "screenshots" in cat_set_any
    has_deployment_section = "deployment" in cat_set_any
    has_performance_section = "performance" in cat_set_any
    has_models_data_section = "models_data" in cat_set_any
    has_plugins_section = "plugins" in cat_set_any

    # License/contributing/etc via links too
    has_license_info = has_license_section or bool(license_links) or bool(re.search(r"\blicen[cs]e\b", original[-4000:], re.I))
    has_contributing_info = has_contributing_section or bool(contributing_links) or bool(re.search(r"contributing", original, re.I))
    has_security_info = has_security_section or bool(security_links) or bool(re.search(r"SECURITY\.md|security policy|report a vulnerability", original, re.I))
    has_citation_info = "citation" in cat_set_any or bool(citation_links) or bool(re.search(r"CITATION\.cff|@misc|bibtex", original, re.I))
    has_changelog_info = has_changelog_section or bool(changelog_links) or bool(re.search(r"CHANGELOG|release notes", original, re.I))
    has_contributing_section_or_link = has_contributing_info
    has_code_of_conduct = bool(code_of_conduct_links) or bool(re.search(r"code of conduct", original, re.I))
    has_prerequisites_info = has_prerequisites_section or mentions_prerequisites or "prerequisites" in " ".join(s["title"].lower() for s in sections)
    has_external_docs = bool(docs_links) or has_docs_section
    docs_link_count = len(docs_links)
    has_demo = bool(demo_links) or has_screenshots or has_gif
    has_video = bool(video_links)
    has_toc_flag = has_toc
    has_contributing = has_contributing_section or bool(contributing_links)

    # Feature flags useful for category analysis
    has_star_history = "star_history" in cat_set_any or bool(re.search(r"star-history|star history", original, re.I))
    has_header_badge_wall = badge_count_header >= 8
    clean_header = bool(intro_words > 0 and badge_count_header <= 6)

    return {
        "readme_format": fmt,
        "word_count": text_words_cjk_adjusted,
        "word_count_raw": text_words,
        "cjk_chars": all_cjk,
        "char_count": text_chars,
        "line_count": text_lines,
        "non_whitespace_chars": non_ws,
        "paragraph_count": paragraphs,
        "heading_count": heading_count,
        "max_heading_depth": max_depth,
        "h1_count": h1_count,
        "h2_count": h2_count,
        "h3_plus_count": h3_plus,
        "heading_level_counts": {str(k): v for k, v in sorted(level_counts.items())},
        "top_level_heading": top_level or 0,
        "top_section_count": len(top_sections),
        "top_section_titles": top_section_titles[:30],
        "top_section_categories": top_primary[:30],
        "section_sequence": " > ".join(top_primary[:8]),
        "skipped_heading_transitions": skipped_transitions,
        "duplicate_h1_count": duplicate_h1,
        "h1_section_style": h1_section_style,
        "starts_with_h1": starts_with_h1,
        "has_h1": has_h1,
        "has_project_title": has_project_title,
        "title_source": title_source,
        "title_heading_index": title_heading_idx,
        "title": title[:180],
        "first_h1_index": first_h1_idx,
        "heading_count_per_1000_words": round(1000 * heading_count / max(1, text_words_cjk_adjusted), 2),
        "intro_words": intro_words,
        "intro_words_raw": intro_words_raw,
        "intro_chars": intro_chars,
        "intro_preview": intro_preview,
        "intro_cjk_chars": intro_cjk,
        "intro_list_items": intro_list_items,
        "list_item_count": list_item_count,
        "first_h2_line": first_h2_line if first_h2_line < total_lines_md else None,
        "header_zone_lines": header_zone_lines,
        "max_section_words": max_section_words,
        "median_section_words": round(median_section_words, 1),
        "section_word_cv": section_word_cv,
        "sections": sections,
        "section_categories_any": sorted(cat_set_any),
        "section_categories_top": sorted(cat_set_top),
        "section_category_first_line": cat_first_line,
        "section_category_top_index": cat_top_index,
        "section_category_top_relpos": cat_top_relpos,
        "section_has": {k: sec_present(k) for k in [
            "about", "features", "installation", "quickstart", "usage", "examples", "screenshots", "documentation",
            "architecture", "configuration", "api", "cli", "prerequisites", "development", "testing", "contributing",
            "deployment", "performance", "models_data", "plugins", "roadmap", "changelog", "faq", "troubleshooting",
            "community", "support", "security", "license", "citation", "acknowledgements", "sponsors", "toc",
            "star_history"]},
        "code_block_count": code_count,
        "code_block_languages": code_languages,
        "code_block_language_count": len(code_languages),
        "code_blocks_without_language": code_blocks_without_lang,
        "code_lines_total": code_lines_total,
        "code_ratio_of_lines": code_ratio,
        "inline_code_count": inline_code_count,
        "first_code_block_line": first_code_line,
        "first_code_block_section": first_cb_section,
        "code_blocks_by_section": dict(code_blocks_by_section),
        "install_code_block_count": install_code_blocks,
        "quick_usage_code_block_count": quick_code_blocks,
        "example_like_section_count": len(example_like_sections),
        "has_minimal_example": minimal_example,
        "has_cli_code": has_cli_code,
        "has_api_code": has_api_code,
        "install_methods": install_methods,
        "install_method_count": len(install_methods),
        "install_command_count": install_command_count,
        "package_install_methods": package_install_methods,
        "has_package_manager_install": has_package_manager_install,
        "has_docker_install": has_docker,
        "has_git_clone": has_git_clone,
        "has_source_build": has_source_build,
        "has_install_script": has_install_script,
        "has_install_command": bool(install_methods),
        "has_prerequisites_info": has_prerequisites_info,
        "has_install_section": has_install_section,
        "install_section_line": install_heading_first,
        "usage_section_line": usage_heading_first,
        "install_before_usage": bool(install_heading_first is not None and usage_heading_first is not None and install_heading_first < usage_heading_first),
        "has_quickstart_section": has_quickstart_section,
        "has_usage_section": has_usage_section,
        "has_getting_started": has_getting_started,
        "has_features_section": has_features_section,
        "has_about_section": has_about_section,
        "has_docs_section": has_docs_section,
        "has_architecture_section": has_architecture_section,
        "has_configuration_section": has_configuration_section,
        "has_api_section": has_api_section,
        "has_cli_section": has_cli_section,
        "has_prerequisites_section": has_prerequisites_section,
        "has_development_section": has_development_section,
        "has_testing_section": has_testing_section,
        "has_contributing_section": has_contributing_section,
        "has_license_section": has_license_section,
        "has_security_section": has_security_section,
        "has_roadmap_section": has_roadmap_section,
        "has_changelog_section": has_changelog_section,
        "has_faq_section": has_faq_section,
        "has_troubleshooting_section": has_troubleshooting_section,
        "has_community_section": has_community_section,
        "has_support_section": has_support_section,
        "has_screenshots_section": has_screenshots_section,
        "has_deployment_section": has_deployment_section,
        "has_performance_section": has_performance_section,
        "has_models_data_section": has_models_data_section,
        "has_plugins_section": has_plugins_section,
        "has_license_info": has_license_info,
        "has_contributing_info": has_contributing_info,
        "has_security_info": has_security_info,
        "has_citation_info": has_citation_info,
        "has_changelog_info": has_changelog_info,
        "has_code_of_conduct": has_code_of_conduct,
        "has_external_docs": has_external_docs,
        "has_demo": has_demo,
        "has_video": has_video,
        "has_star_history": has_star_history,
        "has_header_badge_wall": has_header_badge_wall,
        "has_clean_header": clean_header,
        "image_count": image_count,
        "visual_image_count": visual_image_count,
        "content_image_count": content_image_count,
        "icon_image_count": len(icon_images),
        "decorative_image_count": len(decorative_images),
        "badge_count": badge_count,
        "badge_count_header": badge_count_header,
        "badge_density_per_100_words": badge_density_per_100_words,
        "has_badges": badge_count > 0,
        "gif_count": gif_count,
        "has_gif": has_gif,
        "screenshot_count": screenshot_count,
        "has_screenshots": has_screenshots,
        "has_logo_or_banner": has_logo_or_banner,
        "logo_image_count": len(logo_like),
        "header_nonbadge_image_count": len(header_nonbadge),
        "has_architecture_image": has_architecture_image,
        "has_architecture_diagram": bool(has_architecture_image or has_architecture_section),
        "architecture_image_count": len(architecture_imgs),
        "images_missing_alt": images_missing_alt,
        "image_alt_ratio": image_alt_ratio,
        "images_in_first_half": images_in_first_half,
        "table_count": table_count,
        "has_tables": has_tables,
        "collapsible_count": collapsible_count,
        "has_collapsible": has_collapsible,
        "html_summary_count": raw_summary,
        "has_html": has_html,
        "has_centered_header": has_centered,
        "toc_heading": toc_heading,
        "has_toc": has_toc_flag,
        "toc_strategy": toc_strategy,
        "toc_anchor_count": toc_anchor_count,
        "link_count": link_count,
        "external_link_count": external_link_count,
        "relative_link_count": relative_links,
        "anchor_link_count": anchor_links,
        "distinct_external_domains": distinct_domains,
        "top_external_domains": [d for d, _ in domains.most_common(10)],
        "docs_link_count": docs_link_count,
        "community_link_count": len(community_links),
        "sponsor_link_count": len(sponsor_links),
        "registry_link_count": len(registry_links),
        "demo_link_count": len(demo_links),
        "download_link_count": len(download_links),
        "has_download_link": bool(download_links),
        "video_link_count": len(video_links),
        "repo_link_count": len(repo_links),
        "contributing_link_count": len(contributing_links),
        "license_link_count": len(license_links),
        "security_link_count": len(security_links),
        "changelog_link_count": len(changelog_links),
        "code_of_conduct_link_count": len(code_of_conduct_links),
        "citation_link_count": len(citation_links),
        "emoji_count": emoji_count_raw,
        "has_emoji": emoji_count_raw > 0,
        "heading_emoji_count": heading_emojis,
        "hype_word_matches": len(hype_matches),
        "hype_word_examples": list(dict.fromkeys([h.lower() for h in hype_matches]))[:8],
        "exclamation_count": exclamations,
        "todo_placeholder_matches": len(todo_matches),
        "non_ascii_ratio": non_ascii_ratio,
        "cjk_ratio": cjk_ratio,
        "lead_cjk_ratio": lead_cjk_ratio,
        "english_stopword_count_lead": lead_stop_count,
        "language_guess": lang_guess,
        "likely_english": likely_english,
        "prose_words": len(prose.split()),
    }


def main() -> None:
    recs = [json.loads(line) for line in (DATA / "collected_readmes.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    out = []
    for i, rec in enumerate(recs, start=1):
        feats = analyze_text(rec.get("readme_text", ""), rec.get("readme_final_filename") or "README.md", rec.get("project_type"), rec.get("full_name"))
        row = {
            "global_rank": rec["global_rank"],
            "full_name": rec["full_name"],
            "stars": rec["stars"],
            "category": rec["category"],
            "project_type": rec["project_type"],
            "language": rec.get("language"),
            "readme_filename": rec.get("readme_final_filename"),
            "is_archived": rec.get("is_archived"),
            **feats,
        }
        out.append(row)
        if i % 100 == 0:
            print(f"[parse] {i}/1000", flush=True)
    with (DATA / "readme_features.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({
        "count": len(out),
        "avg_words": round(sum(r["word_count"] for r in out) / len(out), 1),
        "median_words": statistics.median([r["word_count"] for r in out]),
        "avg_headings": round(sum(r["heading_count"] for r in out) / len(out), 1),
        "formats": dict(Counter(r["readme_format"] for r in out)),
        "top_sections": Counter(c for r in out for c in r["section_categories_any"]).most_common(15),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
