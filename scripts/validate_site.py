#!/usr/bin/env python3
"""
Automated Technical & On-Page SEO Validator
for Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "seo.config.json").read_text(encoding="utf-8"))
BASE_URL = CFG["baseUrl"].rstrip("/")
BASE_PATH = CFG["basePath"].rstrip("/")


class SEOParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.lang = ""
        self.in_title = False
        self.title = ""
        self.metas: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []
        self.h1_count = 0
        self.headings: list[int] = []
        self.imgs: list[dict[str, str]] = []
        self.anchors: list[str] = []
        self.sources: list[str] = []
        self.scripts_src: list[str] = []
        self.in_ld = False
        self.ld_buf = ""
        self.ld_blocks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "html":
            self.lang = a.get("lang", "")
        elif t == "title":
            self.in_title = True
        elif t == "meta":
            self.metas.append(a)
        elif t == "link":
            self.links.append(a)
        elif t in ("h1", "h2", "h3", "h4", "h5", "h6"):
            lvl = int(t[1])
            self.headings.append(lvl)
            if lvl == 1:
                self.h1_count += 1
        elif t == "img":
            self.imgs.append(a)
        elif t == "a" and "href" in a:
            self.anchors.append(a["href"])
        elif t == "source" and "srcset" in a:
            self.sources.append(a["srcset"])
        elif t == "script":
            if a.get("type", "").lower() == "application/ld+json":
                self.in_ld = True
                self.ld_buf = ""
            elif a.get("src"):
                self.scripts_src.append(a["src"])

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        if self.in_ld:
            self.ld_buf += data

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self.in_title = False
        elif t == "script" and self.in_ld:
            self.in_ld = False
            self.ld_blocks.append(self.ld_buf.strip())


def resolve_local(page_file: Path, raw_href: str) -> Path | None:
    href = raw_href.strip()
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:", "http://", "https://")):
        return None
    href = href.split("#", 1)[0].split("?", 1)[0]
    if not href:
        return None
    if href.startswith(f"{BASE_PATH}/"):
        rel = href[len(BASE_PATH) + 1 :]
        target = ROOT / rel
    elif href.startswith("/"):
        target = ROOT / href.lstrip("/")
    else:
        target = (page_file.parent / href).resolve()
    if target.is_dir():
        return target / "index.html"
    return target


def main() -> None:
    html_files = sorted(
        p for p in ROOT.rglob("*.html")
        if ".git" not in p.parts
        and "scripts" not in p.parts
        and not (p.parent == ROOT and re.fullmatch(r"google[0-9a-f]{16}\.html", p.name))
    )
    errors: list[str] = []
    warnings: list[str] = []
    titles: dict[str, Path] = {}
    descs: dict[str, Path] = {}
    canonicals: dict[str, Path] = {}
    ld_count = 0
    img_count = 0
    link_count = 0

    for hf in html_files:
        rel_str = str(hf.relative_to(ROOT))
        is_404 = rel_str == "404.html"
        raw_html = hf.read_text(encoding="utf-8")
        p = SEOParser()
        p.feed(raw_html)

        # Legacy GitHub Pages references check
        if "github.io" in raw_html.lower():
            errors.append(f"[{rel_str}] Legacy github.io reference found")

        # Language
        if not p.lang:
            errors.append(f"[{rel_str}] Missing <html lang>")

        # Title
        title = p.title.strip()
        if not title:
            errors.append(f"[{rel_str}] Missing <title>")
        elif title in titles:
            errors.append(f"[{rel_str}] Duplicate title with {titles[title].relative_to(ROOT)}: {title}")
        else:
            titles[title] = hf
            if len(title) > 65:
                warnings.append(f"[{rel_str}] Title > 65 chars ({len(title)}): {title}")

        # Description
        desc = next((m.get("content", "").strip() for m in p.metas if m.get("name", "").lower() == "description"), "")
        if not desc:
            errors.append(f"[{rel_str}] Missing meta description")
        elif desc in descs:
            errors.append(f"[{rel_str}] Duplicate description with {descs[desc].relative_to(ROOT)}")
        else:
            descs[desc] = hf
            if len(desc) > 160:
                warnings.append(f"[{rel_str}] Meta description > 160 chars ({len(desc)})")

        # Robots
        robots = next((m.get("content", "").lower() for m in p.metas if m.get("name", "").lower() == "robots"), "")
        if is_404:
            if "noindex" not in robots:
                errors.append(f"[{rel_str}] 404.html should contain noindex")
        else:
            if "noindex" in robots:
                errors.append(f"[{rel_str}] Accidental noindex on indexable page")

        # Canonical
        canon = next((l.get("href", "") for l in p.links if "canonical" in l.get("rel", "").lower().split()), "")
        if not canon:
            errors.append(f"[{rel_str}] Missing canonical URL")
        elif not canon.startswith("https://"):
            errors.append(f"[{rel_str}] Canonical is not absolute HTTPS: {canon}")
        elif not canon.startswith(f"{BASE_URL}/"):
            errors.append(f"[{rel_str}] Canonical does not match baseUrl {BASE_URL}: {canon}")
        else:
            if not is_404:
                canonicals[canon] = hf
            if "#" in canon:
                errors.append(f"[{rel_str}] Canonical contains fragment: {canon}")

        # OG tags
        og_props = {m.get("property", "").lower(): m.get("content", "") for m in p.metas if m.get("property")}
        for req in ("og:title", "og:description", "og:url", "og:image"):
            if not og_props.get(req):
                errors.append(f"[{rel_str}] Missing {req}")
        if og_props.get("og:image") and not og_props["og:image"].startswith("https://"):
            errors.append(f"[{rel_str}] og:image is not absolute HTTPS: {og_props['og:image']}")
        if canon and og_props.get("og:url") and canon != og_props["og:url"]:
            errors.append(f"[{rel_str}] og:url does not match canonical: {og_props['og:url']} != {canon}")

        # H1 & Heading Hierarchy
        if p.h1_count != 1:
            errors.append(f"[{rel_str}] Expected exactly 1 <h1>, found {p.h1_count}")
        prev_lvl = 0
        for lvl in p.headings:
            if prev_lvl and lvl > prev_lvl + 1:
                errors.append(f"[{rel_str}] Heading level skip: h{prev_lvl} -> h{lvl}")
            prev_lvl = lvl

        # JSON-LD
        for idx, block in enumerate(p.ld_blocks):
            try:
                parsed = json.loads(block)
                assert isinstance(parsed, dict) and "@context" in parsed
                ld_count += 1
            except Exception as exc:
                errors.append(f"[{rel_str}] Invalid JSON-LD block #{idx+1}: {exc}")

        # Images
        for img in p.imgs:
            img_count += 1
            src = img.get("src", "")
            if not img.get("alt", "").strip():
                errors.append(f"[{rel_str}] Missing alt attribute on img: {src}")
            if not img.get("width") or not img.get("height"):
                warnings.append(f"[{rel_str}] Missing width/height on img: {src}")
            target = resolve_local(hf, src)
            if target and not target.exists():
                errors.append(f"[{rel_str}] Broken image path: {src} -> {target}")

        # Responsive <source srcset>
        for srcset in p.sources:
            for part in srcset.split(","):
                url_tok = part.strip().split(" ", 1)[0]
                target = resolve_local(hf, url_tok)
                if target and not target.exists():
                    errors.append(f"[{rel_str}] Broken srcset path: {url_tok} -> {target}")

        # Stylesheets & Scripts
        for l in p.links:
            if "stylesheet" in l.get("rel", "").lower().split():
                target = resolve_local(hf, l.get("href", ""))
                if target and not target.exists():
                    errors.append(f"[{rel_str}] Broken stylesheet: {l.get('href')}")
        for s_src in p.scripts_src:
            target = resolve_local(hf, s_src)
            if target and not target.exists():
                errors.append(f"[{rel_str}] Broken script: {s_src}")

        # Internal links & insecure HTTP check
        for href in p.anchors:
            link_count += 1
            if href.strip().lower().startswith("http://"):
                errors.append(f"[{rel_str}] Insecure http:// link: {href}")
            target = resolve_local(hf, href)
            if target and not target.exists():
                errors.append(f"[{rel_str}] Broken internal link: {href} -> {target}")

    # Sitemap validation
    sm_path = ROOT / "sitemap.xml"
    sm_locs: list[str] = []
    sm_set: set[str] = set()
    if not sm_path.exists():
        errors.append("Missing sitemap.xml")
    else:
        tree = ET.parse(sm_path)
        root = tree.getroot()
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        for loc_el in root.findall(".//s:loc", ns):
            loc = loc_el.text.strip()
            sm_locs.append(loc)
            if loc in sm_set:
                errors.append(f"Duplicate URL in sitemap.xml: {loc}")
            sm_set.add(loc)
            if not loc.startswith(f"{BASE_URL}/"):
                errors.append(f"Sitemap URL does not match baseUrl {BASE_URL}: {loc}")
            if not loc.endswith("/") and not loc.endswith(".html"):
                errors.append(f"Sitemap URL missing trailing slash: {loc}")
        # Ensure every canonical indexable page is in sitemap
        missing_in_sm = set(canonicals.keys()) - sm_set
        extra_in_sm = sm_set - set(canonicals.keys())
        for m in sorted(missing_in_sm):
            errors.append(f"Canonical missing from sitemap.xml: {m}")
        for ex in sorted(extra_in_sm):
            errors.append(f"Sitemap URL has no matching canonical HTML page: {ex}")
        if any("404.html" in u for u in sm_set):
            errors.append("404.html should not be in sitemap.xml")

    # Robots.txt check
    robots_path = ROOT / "robots.txt"
    if not robots_path.exists():
        errors.append("Missing robots.txt")
    else:
        rb = robots_path.read_text(encoding="utf-8")
        if f"Sitemap: {BASE_URL}/sitemap.xml" not in rb:
            errors.append("robots.txt missing absolute Sitemap directive")
        if "github.io" in rb.lower():
            errors.append("robots.txt contains legacy github.io URL")

    # Summary
    print(f"Scanned HTML files: {len(html_files)}")
    print(f"Indexable canonical URLs: {len(canonicals)} | Sitemap URLs: {len(sm_set)}")
    print(f"Validated JSON-LD blocks: {ld_count}")
    print(f"Checked images: {img_count} | Checked anchor refs: {link_count}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    for w in warnings:
        print(f"  WARN: {w}")
    for err in errors:
        print(f"  ERROR: {err}")
    if errors:
        raise SystemExit(1)
    print("ALL SEO & TECHNICAL CHECKS PASSED!")


if __name__ == "__main__":
    main()
