#!/usr/bin/env python3
"""
Static SEO Page, Sitemap & Robots.txt Generator
for Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping.

Reads seo.config.json, scripts/services_data.py, and scripts/blog_data.py
and generates all service landing pages, blog articles, trust/E-E-A-T pages,
Nepali localized pages, custom 404.html, robots.txt, and sitemap.xml.

Usage:
  python3 scripts/build_site.py
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path
from typing import Iterable

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from services_data import SERVICES  # noqa: E402
from blog_data import ARTICLES  # noqa: E402

CFG = json.loads((ROOT / "seo.config.json").read_text(encoding="utf-8"))
BASE_URL = CFG["baseUrl"].rstrip("/")
BASE_PATH = CFG["basePath"].rstrip("/")
SITE_NAME = CFG["siteName"]
ORG = CFG["organization"]
PRACTITIONERS = {p["id"]: p for p in CFG["practitioners"]}
SERVICE_MAP = {s["slug"]: s for s in SERVICES}
ARTICLE_MAP = {a["slug"]: a for a in ARTICLES}
LAST_REVIEWED = CFG["lastReviewed"]
MAPS_URL = f"https://www.google.com/maps/search/?api=1&query={ORG['geo']['latitude']},{ORG['geo']['longitude']}"
WA_BASE = f"https://wa.me/{ORG['whatsappNumber']}"


def e(val: str) -> str:
    return html.escape(str(val), quote=True)


def abs_url(path: str) -> str:
    clean = path.lstrip("/")
    if not clean:
        return f"{BASE_URL}/"
    if clean.endswith(".html"):
        return f"{BASE_URL}/{clean}"
    return f"{BASE_URL}/{clean.rstrip('/')}/"


def picture_html(prefix: str, jpg_name: str, alt: str, lazy: bool = True, sizes: str = "(max-width: 680px) 100vw, 45vw") -> str:
    stem = jpg_name.rsplit(".", 1)[0]
    is_hero = stem == "hero-sanctuary"
    w, h = (1344, 756) if is_hero else (960, 720)
    sm_w, full_w = (640, 1200) if is_hero else (480, 960)
    load_attr = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    return (
        f'<picture>'
        f'<source type="image/avif" srcset="{prefix}assets/images/{stem}.avif">'
        f'<source type="image/webp" srcset="{prefix}assets/images/{stem}-{sm_w}w.webp {sm_w}w, {prefix}assets/images/{stem}.webp {full_w}w" sizes="{sizes}">'
        f'<img src="{prefix}assets/images/{jpg_name}" alt="{e(alt)}" width="{w}" height="{h}" {load_attr}>'
        f'</picture>'
    )


def json_ld_script(data: dict) -> str:
    return f'<script type="application/ld+json">\n{json.dumps(data, ensure_ascii=False, indent=2)}\n</script>'


def clinic_ref_ld() -> dict:
    data = {
        "@type": "MedicalBusiness",
        "@id": f"{BASE_URL}/#clinic",
        "name": SITE_NAME,
        "alternateName": "Nirvana Physiotherapy",
        "url": f"{BASE_URL}/",
        "image": CFG["defaultOgImage"],
        "telephone": ORG["primaryPhone"],
        "email": ORG["email"],
        "priceRange": ORG["priceRange"],
        "address": {
            "@type": "PostalAddress",
            **ORG["address"],
        },
        "geo": {
            "@type": "GeoCoordinates",
            **ORG["geo"],
        },
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", **spec}
            for spec in ORG["openingHoursSpec"]
        ],
        "areaServed": [{"@type": "Place", "name": area} for area in ORG["areaServed"]],
        "medicalSpecialty": ORG["medicalSpecialties"],
        "hasMap": MAPS_URL,
    }
    if ORG.get("sameAs"):
        data["sameAs"] = ORG["sameAs"]
    return data


def webpage_ld(rel_path: str, name: str, description: str, lang: str = "en", page_type: str = "WebPage") -> dict:
    url = abs_url(rel_path)
    return {
        "@type": page_type,
        "@id": f"{url}#webpage",
        "url": url,
        "name": name,
        "description": description,
        "inLanguage": lang,
        "isPartOf": {"@id": f"{BASE_URL}/#website"},
        "about": {"@id": f"{BASE_URL}/#clinic"},
    }


def person_ld(pid: str) -> dict:
    pr = PRACTITIONERS[pid]
    return {
        "@type": "Person",
        "@id": f"{BASE_URL}/practitioners/#{pid}",
        "name": pr["name"],
        "jobTitle": pr["jobTitle"],
        "telephone": pr["telephone"],
        "knowsLanguage": pr["languages"],
        "worksFor": {"@id": f"{BASE_URL}/#clinic"},
    }


def breadcrumb_ld(items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": name,
                "item": abs_url(url_path),
            }
            for i, (name, url_path) in enumerate(items)
        ],
    }


def wa_link(message: str) -> str:
    from urllib.parse import quote
    return f"{WA_BASE}?text={quote(message)}"


def render_shell(
    *,
    rel_path: str,
    prefix: str,
    title: str,
    description: str,
    body_html: str,
    page_group: str = "subpage",
    lang: str = "en",
    og_type: str = "website",
    og_image: str | None = None,
    og_image_alt: str | None = None,
    preload_image: str | None = None,
    robots: str = "index, follow, max-image-preview:large",
    hreflangs: list[tuple[str, str]] | None = None,
    ld_graph: list[dict] | None = None,
    active_nav: str = "",
) -> str:
    canonical = abs_url(rel_path)
    img_url = og_image or CFG["defaultOgImage"]
    img_alt = og_image_alt or CFG["defaultOgImageAlt"]
    img_is_hero = "hero-sanctuary" in img_url
    img_w, img_h = (1344, 756) if img_is_hero else (960, 720)
    preload_tag = (
        f'<link rel="preload" as="image" type="image/avif" href="{e(preload_image)}" fetchpriority="high">'
        if preload_image else ""
    )
    og_locale = "ne_NP" if lang == "ne" else "en_US"
    hreflang_tags = ""
    if hreflangs:
        hreflang_tags = "\n  ".join(
            f'<link rel="alternate" hreflang="{e(code)}" href="{e(abs_url(path))}">'
            for code, path in hreflangs
        )
    font_url = (
        "https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600&family=Noto+Sans+Devanagari:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap"
        if lang == "ne"
        else "https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap"
    )

    ld_block = ""
    if ld_graph:
        ld_block = json_ld_script({"@context": "https://schema.org", "@graph": ld_graph})

    nav_home = f"{prefix}ne/" if lang == "ne" else f"{prefix}"
    switch_href = f"{prefix}" if lang == "ne" else f"{prefix}ne/"
    switch_html = (
        f'<a href="{switch_href}" class="lang-switch" hreflang="en" aria-label="Switch to English version">EN | <strong>ने</strong></a>'
        if lang == "ne"
        else f'<a href="{switch_href}" class="lang-switch" hreflang="ne" aria-label="Switch to Nepali version"><strong>EN</strong> | ने</a>'
    )

    if lang == "ne":
        nav_items = f"""
          <li><a href="{prefix}ne/" {'class="active"' if active_nav == 'home' else ''}>गृहपृष्ठ</a></li>
          <li><a href="{prefix}ne/services/" {'class="active"' if active_nav == 'services' else ''}>सेवाहरू</a></li>
          <li><a href="{prefix}blog/">स्वास्थ्य लेख</a></li>
          <li><a href="{prefix}about/">हाम्रो बारेमा</a></li>
          <li><a href="{prefix}contact/">सम्पर्क</a></li>"""
        cta_label = "अपोइन्टमेन्ट बुक"
        cta_href = f"{prefix}#booking"
        mobile_items = f"""
    <a href="{prefix}ne/">गृहपृष्ठ</a>
    <a href="{prefix}ne/services/">सेवा र शुल्कहरू</a>
    <a href="{prefix}blog/">स्वास्थ्य तथा पुनर्स्थापना लेख (English)</a>
    <a href="{prefix}about/">हाम्रो बारेमा</a>
    <a href="{prefix}practitioners/">चिकित्सक टोली</a>
    <a href="{prefix}contact/">सम्पर्क र नक्सा</a>
    <a href="{prefix}" hreflang="en">English Version</a>
    <div class="mobile-cta">
      <a href="{prefix}#booking" class="btn btn-primary btn-block">अपोइन्टमेन्ट बुक गर्नुहोस्</a>
    </div>"""
        footer_col1 = f"""
          <p class="footer-heading">प्रमुख सेवाहरू</p>
          <ul class="footer-links">
            <li><a href="{prefix}services/home-visit-physiotherapy/">घरमै फिजियोथेरापी सेवा</a></li>
            <li><a href="{prefix}services/stroke-rehabilitation/">स्ट्रोक पुनर्स्थापना</a></li>
            <li><a href="{prefix}services/back-pain-physiotherapy/">कम्मर दुखाइको फिजियोथेरापी</a></li>
            <li><a href="{prefix}services/acupuncture-treatment/">एक्युपञ्चर उपचार</a></li>
            <li><a href="{prefix}services/cupping-therapy/">कपिङ थेरापी</a></li>
          </ul>"""
        footer_col2 = f"""
          <p class="footer-heading">लिङ्कहरू</p>
          <ul class="footer-links">
            <li><a href="{prefix}ne/services/">सेवा र शुल्कहरू</a></li>
            <li><a href="{prefix}services/">सबै १२ सेवाहरू (EN)</a></li>
            <li><a href="{prefix}blog/">स्वास्थ्य लेख (EN)</a></li>
            <li><a href="{prefix}about/">हाम्रो बारेमा</a></li>
            <li><a href="{prefix}contact/">सम्पर्क</a></li>
            <li><a href="{prefix}" hreflang="en">English Version</a></li>
          </ul>"""
        footer_desc = "गोंगबु (चिया तन्त्र नजिक), काठमाडौंमा क्लिनिक तथा काठमाडौं उपत्यकाभरि घरमै फिजियोथेरापी, एक्युपञ्चर, प्राकृतिक चिकित्सा र कपिङ सेवा।"
    else:
        nav_items = f"""
          <li><a href="{prefix}services/" {'class="active"' if active_nav == 'services' else ''}>Services</a></li>
          <li><a href="{prefix}services/home-visit-physiotherapy/">Home Visits</a></li>
          <li><a href="{prefix}blog/" {'class="active"' if active_nav == 'blog' else ''}>Blog</a></li>
          <li><a href="{prefix}about/" {'class="active"' if active_nav == 'about' else ''}>About</a></li>
          <li><a href="{prefix}practitioners/" {'class="active"' if active_nav == 'practitioners' else ''}>Practitioners</a></li>
          <li><a href="{prefix}contact/" {'class="active"' if active_nav == 'contact' else ''}>Contact</a></li>"""
        cta_label = "Book Session"
        cta_href = f"{prefix}#booking"
        mobile_items = f"""
    <a href="{prefix}">Home</a>
    <a href="{prefix}services/">All 12 Services</a>
    <a href="{prefix}services/home-visit-physiotherapy/">Home Visit Physiotherapy</a>
    <a href="{prefix}blog/">Health &amp; Recovery Blog</a>
    <a href="{prefix}about/">About Us</a>
    <a href="{prefix}practitioners/">Our Practitioners</a>
    <a href="{prefix}contact/">Contact &amp; Map</a>
    <a href="{prefix}ne/" hreflang="ne">नेपाली संस्करण (Nepali)</a>
    <div class="mobile-cta">
      <a href="{prefix}#booking" class="btn btn-primary btn-block">Book an Appointment</a>
    </div>"""
        footer_col1 = f"""
          <p class="footer-heading">Therapies</p>
          <ul class="footer-links">
            <li><a href="{prefix}services/home-visit-physiotherapy/">Home Visit Physiotherapy</a></li>
            <li><a href="{prefix}services/orthopedic-physiotherapy/">Orthopedic Physiotherapy</a></li>
            <li><a href="{prefix}services/stroke-rehabilitation/">Stroke Rehabilitation</a></li>
            <li><a href="{prefix}services/acupuncture-treatment/">Acupuncture Treatment</a></li>
            <li><a href="{prefix}services/cupping-therapy/">Cupping Therapy</a></li>
            <li><a href="{prefix}services/naturopathy-services/">Naturopathy Services</a></li>
          </ul>"""
        footer_col2 = f"""
          <p class="footer-heading">Explore &amp; Trust</p>
          <ul class="footer-links">
            <li><a href="{prefix}services/">All 12 Services</a></li>
            <li><a href="{prefix}blog/">Health &amp; Recovery Blog</a></li>
            <li><a href="{prefix}about/">About Our Clinic</a></li>
            <li><a href="{prefix}practitioners/">Our Practitioners</a></li>
            <li><a href="{prefix}contact/">Contact &amp; Directions</a></li>
            <li><a href="{prefix}ne/" hreflang="ne">नेपाली संस्करण</a></li>
          </ul>"""
        footer_desc = "Restorative physiotherapy, sterile acupuncture, naturopathy, and cupping therapy — thoughtfully delivered in Gangabu, near Chiya Tantra, and at homes across Kathmandu Valley."

    wa_msg = f"Hello {SITE_NAME}, I would like to inquire about physiotherapy, acupuncture, naturopathy, cupping, or home visit availability."
    wa_href = wa_link(wa_msg)

    return f"""<!DOCTYPE html>
<html lang="{e(lang)}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="robots" content="{e(robots)}">
  <meta name="author" content="{e(SITE_NAME)}">
  <link rel="canonical" href="{e(canonical)}">
  {hreflang_tags}

  <!-- Open Graph & Social Sharing -->
  <meta property="og:site_name" content="{e(SITE_NAME)}">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:type" content="{e(og_type)}">
  <meta property="og:url" content="{e(canonical)}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:image" content="{e(img_url)}">
  <meta property="og:image:width" content="{img_w}">
  <meta property="og:image:height" content="{img_h}">
  <meta property="og:image:alt" content="{e(img_alt)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{e(img_url)}">
  <meta name="theme-color" content="{e(CFG['themeColor'])}">

  <link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">
  <link rel="manifest" href="{prefix}site.webmanifest">
  {preload_tag}

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{font_url}" rel="stylesheet">

  <link rel="stylesheet" href="{prefix}css/styles.css?v=20261227">
  <link rel="stylesheet" href="{prefix}css/pages.css">

  {ld_block}
</head>
<body data-page-group="{e(page_group)}">
  <header class="site-header" id="siteHeader">
    <div class="container header-inner">
      <a href="{nav_home}" class="brand" aria-label="{e(SITE_NAME)} Home">
        <span class="brand-mark" aria-hidden="true">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 3c-3 4.2-4.5 8-4.5 11.2a4.5 4.5 0 0 0 9 0C16.5 11 15 7.2 12 3z"/>
            <path d="M4.5 14c3 0 5.6 1.5 7.5 4.8 1.9-3.3 4.5-4.8 7.5-4.8-1.5 4.3-4.3 6.2-7.5 6.2S6 18.3 4.5 14z"/>
          </svg>
        </span>
        <span class="brand-text">
          <span class="brand-name">Nirvana</span>
          <span class="brand-sub">Physio · Acu · Naturopathy</span>
        </span>
      </a>

      <nav aria-label="Primary navigation">
        <ul class="nav-links">{nav_items}
        </ul>
      </nav>

      <div class="header-actions">
        {switch_html}
        <a href="{cta_href}" class="btn btn-primary btn-sm">{e(cta_label)}</a>
        <button type="button" class="menu-toggle" id="menuToggle" aria-label="Toggle menu" aria-expanded="false" aria-controls="mobileNav">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <line x1="4" y1="7" x2="20" y2="7"/>
            <line x1="4" y1="12" x2="20" y2="12"/>
            <line x1="4" y1="17" x2="20" y2="17"/>
          </svg>
        </button>
      </div>
    </div>
  </header>

  <div class="mobile-nav" id="mobileNav" aria-label="Mobile navigation">{mobile_items}
  </div>

  <main id="top">
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-brand">
          <a href="{nav_home}" class="brand">
            <span class="brand-mark" aria-hidden="true">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 3c-3 4.2-4.5 8-4.5 11.2a4.5 4.5 0 0 0 9 0C16.5 11 15 7.2 12 3z"/>
                <path d="M4.5 14c3 0 5.6 1.5 7.5 4.8 1.9-3.3 4.5-4.8 7.5-4.8-1.5 4.3-4.3 6.2-7.5 6.2S6 18.3 4.5 14z"/>
              </svg>
            </span>
            <span class="brand-text">
              <span class="brand-name">Nirvana</span>
              <span class="brand-sub">Physio · Acu · Naturopathy</span>
            </span>
          </a>
          <p>{e(footer_desc)}</p>
        </div>

        <div>{footer_col1}
        </div>

        <div>{footer_col2}
        </div>

        <div>
          <p class="footer-heading">Clinic &amp; Hours</p>
          <ul class="footer-links">
            <li>Gangabu, near Chiya Tantra, Kathmandu, Nepal</li>
            <li>Dr. Bimal: <a href="tel:+9779763992967">9763992967</a> / <a href="tel:+9779810393907">9810393907</a></li>
            <li>Dr. Binod: <a href="tel:+9779844462725">9844462725</a></li>
            <li><a href="mailto:{e(ORG['email'])}">{e(ORG['email'])}</a></li>
            <li>Sun – Fri: 7:00 AM – 7:00 PM · Sat: Emergency Home Visits</li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom" style="justify-content:space-between;">
        <span>© <span id="yearNow">2026</span> {e(SITE_NAME)} · Gangabu, Kathmandu.</span>
        <div class="footer-legal-links">
          <a href="{prefix}privacy-policy/">Privacy Policy</a>
          <a href="{prefix}terms/">Terms &amp; Conditions</a>
          <a href="{prefix}medical-disclaimer/">Medical Disclaimer</a>
        </div>
      </div>
    </div>
  </footer>

  <a href="{e(wa_href)}" class="wa-float" target="_blank" rel="noopener" aria-label="Chat with Nirvana Physiotherapy on WhatsApp">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
      <path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2 22l5.25-1.38a9.9 9.9 0 0 0 4.79 1.22h.01c5.46 0 9.91-4.45 9.91-9.91 0-2.65-1.03-5.14-2.9-7.01A9.85 9.85 0 0 0 12.04 2zm5.79 14.12c-.24.68-1.42 1.3-1.96 1.38-.5.07-1.13.1-1.82-.11-.42-.13-.96-.31-1.65-.61-2.9-1.25-4.79-4.18-4.94-4.38-.14-.19-1.18-1.57-1.18-2.99 0-1.42.75-2.12 1.01-2.41.27-.29.58-.36.77-.36h.56c.18 0 .42-.07.66.5.24.58.82 2 .89 2.14.07.15.12.32.02.51-.1.19-.15.31-.29.48-.14.17-.3.38-.43.51-.14.14-.29.3-.13.59.17.29.75 1.23 1.6 1.99 1.1.98 2.02 1.29 2.31 1.43.29.14.46.12.63-.07.17-.19.72-.84.91-1.13.19-.29.39-.24.65-.14.27.1 1.69.8 1.98.94.29.15.48.22.55.34.07.12.07.7-.17 1.38z"/>
    </svg>
    <span>WhatsApp</span>
  </a>

  <script src="{prefix}js/config.js?v=20261227"></script>
  <script src="{prefix}js/analytics.js" defer></script>
  <script src="{prefix}js/site.js" defer></script>
</body>
</html>
"""


def write_page(out_rel: str, content: str) -> None:
    target = ROOT / out_rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def breadcrumbs_html(prefix: str, items: list[tuple[str, str]]) -> str:
    lis = []
    for i, (label, path) in enumerate(items):
        if i == len(items) - 1:
            lis.append(f'<li aria-current="page">{e(label)}</li>')
        else:
            href = prefix if path == "" else f"{prefix}{path.lstrip('/')}"
            lis.append(f'<li><a href="{e(href)}">{e(label)}</a></li>')
    return f'<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>'


def build_services() -> list[tuple[str, str, str]]:
    urls = []
    # Hub page
    prefix = "../"
    cards = []
    for s in SERVICES:
        cards.append(f"""
          <a class="hub-card" href="{s['slug']}/">
            <span class="hub-card-eyebrow">{e(s['eyebrow'])}</span>
            <h3>{e(s['h1'])}</h3>
            <p>{e(s['description'])}</p>
            <div class="hub-card-foot"><span>Clinic {e(s['clinic_rate'])}</span><span>View guide →</span></div>
          </a>""")

    bc = [("Home", ""), ("Services", "services/")]
    body = f"""
    <section class="page-hero">
      <div class="container">
        {breadcrumbs_html(prefix, bc)}
        <span class="eyebrow">All 12 Therapies &amp; Condition Guides</span>
        <h1>Physiotherapy, Acupuncture, Naturopathy &amp; Cupping Services in Kathmandu</h1>
        <p class="lead">Clear, evidence-informed guides covering every treatment we offer at our Gangabu clinic (near Chiya Tantra) and via doorstep home visits across Kathmandu Valley.</p>
        <div class="hero-ctas" style="margin-bottom:0;">
          <a href="{prefix}#booking" class="btn btn-primary">Book an Appointment</a>
          <a href="{e(wa_link('Hello Nirvana Physiotherapy, I would like help choosing the right therapy.'))}" class="btn btn-whatsapp" target="_blank" rel="noopener">Ask on WhatsApp</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <h2 class="sr-only">All 12 Therapy and Condition Guides</h2>
        <div class="cards-grid-3">{''.join(cards)}
        </div>
      </div>
    </section>
    <section class="section section-alt">
      <div class="container">
        <div class="section-head">
          <span class="eyebrow">Home Visit Coverage</span>
          <h2>Areas Served Across Kathmandu Valley</h2>
          <p>Transparent round-trip travel charges added to home visit rates when our practitioners travel to your address.</p>
        </div>
        <div class="info-table-wrap">
          <table class="info-table">
            <thead>
              <tr><th>Coverage Zone</th><th>Travel Fee (NPR)</th><th>Est. Arrival</th><th>Same-Day</th></tr>
            </thead>
            <tbody>
              <tr><td>Gangabu, Samakhusi, Tokha, Balaju &amp; Maharajgunj</td><td>Rs. 300</td><td>30 – 45 mins</td><td>Yes</td></tr>
              <tr><td>Inside Ring Road (Lazimpat, Baluwatar, Thamel, Baneshwor, Kalanki)</td><td>Rs. 450</td><td>45 – 75 mins</td><td>Yes</td></tr>
              <tr><td>Lalitpur (Sanepa, Jawalakhel, Kupondole, Jhamsikhel, Pulchowk)</td><td>Rs. 550</td><td>55 – 85 mins</td><td>Yes</td></tr>
              <tr><td>Outside Ring Road / Bhaktapur / Budhanilkantha / Kirtipur</td><td>Rs. 750</td><td>70 – 100 mins</td><td>Next day</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>"""

    write_page(
        "services/index.html",
        render_shell(
            rel_path="services/",
            prefix=prefix,
            title="Physiotherapy & Wellness Services | Nirvana Kathmandu",
            description="Explore all 12 services in Gangabu, Kathmandu: home visit physiotherapy, stroke rehab, orthopedic, back pain, acupuncture, cupping & naturopathy.",
            body_html=body,
            page_group="services-hub",
            active_nav="services",
            hreflangs=[("en", "services/"), ("ne", "ne/services/"), ("x-default", "services/")],
            ld_graph=[
                clinic_ref_ld(),
                webpage_ld("services/", "Physiotherapy & Wellness Services | Nirvana Kathmandu", "Explore all 12 services in Gangabu, Kathmandu: home visit physiotherapy, stroke rehab, orthopedic, back pain, acupuncture, cupping & naturopathy.", page_type="CollectionPage"),
                breadcrumb_ld(bc),
                {
                    "@type": "ItemList",
                    "name": "Nirvana Physiotherapy Services",
                    "itemListElement": [
                        {"@type": "ListItem", "position": idx + 1, "name": svc["h1"], "url": abs_url(f"services/{svc['slug']}/")}
                        for idx, svc in enumerate(SERVICES)
                    ],
                },
            ],
        ),
    )
    urls.append(("services/", "0.9", "monthly"))

    # Individual 12 Service Pages
    for s in SERVICES:
        prefix = "../../"
        rel = f"services/{s['slug']}/"
        doc = PRACTITIONERS[s["practitioner_id"]]
        bc = [("Home", ""), ("Services", "services/"), (s["h1"], rel)]

        sections_html = []
        for heading, paras in s["sections"]:
            if len(paras) >= 3 and not heading.startswith("How ") and not heading.startswith("Why "):
                items = "".join(f"<li>{e(p)}</li>" for p in paras)
                sections_html.append(f"<h2>{e(heading)}</h2><ul>{items}</ul>")
            else:
                ps = "".join(f"<p>{e(p)}</p>" for p in paras)
                sections_html.append(f"<h2>{e(heading)}</h2>{ps}")

        faq_html = "".join(
            f"""
            <div class="faq-item {'open' if i == 0 else ''}">
              <button type="button" class="faq-q" aria-expanded="{'true' if i == 0 else 'false'}">
                <span>{e(q)}</span>
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
              </button>
              <div class="faq-a">{e(a)}</div>
            </div>"""
            for i, (q, a) in enumerate(s["faqs"])
        )

        rel_svcs = "".join(
            f'<li><a href="{prefix}services/{slug}/">{e(SERVICE_MAP[slug]["h1"])}</a></li>'
            for slug in s["related_services"] if slug in SERVICE_MAP
        )
        rel_arts = "".join(
            f'<li><a href="{prefix}blog/{slug}/">{e(ARTICLE_MAP[slug]["h1"])}</a></li>'
            for slug in s["related_articles"] if slug in ARTICLE_MAP
        )

        wa_svc = wa_link(f"Hello {SITE_NAME}, I would like to book or ask about {s['h1']}.")
        body = f"""
        <section class="page-hero">
          <div class="container">
            {breadcrumbs_html(prefix, bc)}
            <div class="page-hero-grid">
              <div>
                <span class="eyebrow">{e(s['eyebrow'])}</span>
                <h1>{e(s['h1'])}</h1>
                <p class="lead">{e(s['lead'])}</p>
                <div class="hero-ctas" style="margin-bottom:0.8rem;">
                  <a href="{prefix}#booking" class="btn btn-primary">Book Clinic or Home Visit</a>
                  <a href="{e(wa_svc)}" class="btn btn-whatsapp" target="_blank" rel="noopener">WhatsApp Inquiry</a>
                </div>
                <div class="page-hero-meta">
                  <span><strong>Clinic:</strong> {e(s['clinic_rate'])}</span>
                  <span><strong>Home:</strong> {e(s['home_rate'])}</span>
                  <span><strong>Duration:</strong> {e(s['duration'])}</span>
                </div>
              </div>
              <div class="page-hero-photo">
                {picture_html(prefix, s['image'], s['image_alt'], lazy=False, sizes="(max-width: 1024px) 100vw, 40vw")}
              </div>
            </div>
          </div>
        </section>

        <section class="section">
          <div class="container content-layout">
            <article class="prose">
              {''.join(sections_html)}

              <div class="callout warn">
                <strong>Treatment Precautions &amp; Safety</strong>
                <p>{e(s['precautions'])}</p>
              </div>

              <div class="author-box">
                <div class="author-avatar" aria-hidden="true">BP</div>
                <div class="author-info">
                  <span class="author-role">Practitioner</span>
                  <strong>{e(doc['name'])}</strong>
                  <p>{e(doc['jobTitle'])} · {e(doc['bio'])} Direct: <a href="tel:{e(doc['telephone'])}">{e(doc['telephone'].replace('+977', ''))}</a></p>
                </div>
              </div>

              <h2>Frequently Asked Questions</h2>
              <div class="faq-list">{faq_html}</div>

              <div class="callout">
                <strong>Medical Information Note</strong>
                <p>This service page provides general educational information and does not replace an in-person clinical evaluation, diagnosis, or emergency medical care. See our full <a href="{prefix}medical-disclaimer/">Medical Disclaimer</a>.</p>
              </div>
            </article>

            <aside class="content-sidebar" aria-label="Booking and related resources">
              <div class="sidebar-card accent">
                <h3>Ready to Book?</h3>
                <p>Transparent NPR pricing. Zero advance payment required — pay after your session.</p>
                <div class="sidebar-rates">
                  <div class="sidebar-rate-row"><span>Clinic (Gangabu)</span><strong>{e(s['clinic_rate'])}</strong></div>
                  <div class="sidebar-rate-row"><span>Home Visit</span><strong>{e(s['home_rate'])}</strong></div>
                  <div class="sidebar-rate-row"><span>Typical Duration</span><strong>{e(s['duration'])}</strong></div>
                </div>
                <a href="{prefix}#booking" class="btn btn-secondary btn-block">Reserve Time Slot</a>
                <a href="{e(wa_svc)}" class="btn btn-whatsapp btn-block" target="_blank" rel="noopener">Chat on WhatsApp</a>
                <p style="font-size:0.8rem;">Gangabu, near Chiya Tantra, Kathmandu<br>Call: <a href="tel:+9779810393907" style="text-decoration:underline;">9810393907</a> / <a href="tel:+9779844462725" style="text-decoration:underline;">9844462725</a></p>
              </div>

              <div class="sidebar-card">
                <h3>Related Services</h3>
                <ul class="sidebar-links">{rel_svcs}</ul>
              </div>

              <div class="sidebar-card">
                <h3>Helpful Guides</h3>
                <ul class="sidebar-links">{rel_arts}</ul>
              </div>
            </aside>
          </div>
        </section>"""

        ld = [
            clinic_ref_ld(),
            webpage_ld(rel, s["title"], s["description"]),
            breadcrumb_ld(bc),
            {
                "@type": "Service",
                "name": s["h1"],
                "serviceType": s["service_type"],
                "description": s["description"],
                "url": abs_url(rel),
                "provider": {"@id": f"{BASE_URL}/#clinic"},
                "areaServed": {"@type": "Place", "name": "Kathmandu Valley, Nepal"},
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in s["faqs"]
                ],
            },
        ]

        write_page(
            f"{rel}index.html",
            render_shell(
                rel_path=rel,
                prefix=prefix,
                title=s["title"],
                description=s["description"],
                body_html=body,
                page_group="service-page",
                og_image=f"{BASE_URL}/assets/images/{s['image']}",
                og_image_alt=s["image_alt"],
                preload_image=f"{prefix}assets/images/{s['image'].rsplit('.', 1)[0]}.avif",
                ld_graph=ld,
                active_nav="services",
            ),
        )
        urls.append((rel, "0.9", "monthly"))

    return urls


def build_blog() -> list[tuple[str, str, str]]:
    urls = []
    # Blog Hub
    prefix = "../"
    cards = []
    for a in ARTICLES:
        cards.append(f"""
          <a class="hub-card" href="{a['slug']}/">
            <span class="hub-card-eyebrow">{e(a['category'])} · {e(a['read_time'])}</span>
            <h3>{e(a['h1'])}</h3>
            <p>{e(a['excerpt'])}</p>
            <div class="hub-card-foot"><span>Published {e(a['published'])}</span><span>Read →</span></div>
          </a>""")

    bc = [("Home", ""), ("Blog", "blog/")]
    body = f"""
    <section class="page-hero">
      <div class="container">
        {breadcrumbs_html(prefix, bc)}
        <span class="eyebrow">Patient Education &amp; Recovery Blog</span>
        <h1>Evidence-Informed Physiotherapy &amp; Wellness Guides</h1>
        <p class="lead">Practical, responsible articles written for patients and families in Kathmandu Valley — covering stroke recovery, fractures, post-surgical rehab, back pain, frozen shoulder, and senior care.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <h2 class="sr-only">Published Health and Recovery Guides</h2>
        <div class="cards-grid-3">{''.join(cards)}</div>
        <div class="callout" style="margin-top:2.2rem;">
          <strong>Medical Disclaimer</strong>
          <p>All articles on this website are for general educational purposes only and do not constitute medical diagnosis, personalized treatment plans, or emergency advice. Always consult a qualified physician or physiotherapist for individual concerns. Read our <a href="{prefix}medical-disclaimer/">full disclaimer</a>.</p>
        </div>
      </div>
    </section>"""

    write_page(
        "blog/index.html",
        render_shell(
            rel_path="blog/",
            prefix=prefix,
            title="Physiotherapy & Health Blog | Nirvana Kathmandu Recovery Guides",
            description="Read evidence-informed physiotherapy, stroke recovery, fracture healing, back pain, frozen shoulder, and home-visit care guides written for patients in Nepal.",
            body_html=body,
            page_group="blog-hub",
            active_nav="blog",
            ld_graph=[
                clinic_ref_ld(),
                webpage_ld("blog/", "Physiotherapy & Health Blog | Nirvana Kathmandu Recovery Guides", "Read evidence-informed physiotherapy, stroke recovery, fracture healing, back pain, frozen shoulder, and home-visit care guides written for patients in Nepal.", page_type="CollectionPage"),
                breadcrumb_ld(bc),
                {
                    "@type": "Blog",
                    "@id": f"{BASE_URL}/blog/#blog",
                    "name": "Nirvana Physiotherapy Health & Recovery Blog",
                    "url": abs_url("blog/"),
                    "publisher": {"@id": f"{BASE_URL}/#clinic"},
                },
            ],
        ),
    )
    urls.append(("blog/", "0.8", "weekly"))

    # Individual 10 Articles
    for a in ARTICLES:
        prefix = "../../"
        rel = f"blog/{a['slug']}/"
        author = PRACTITIONERS[a["author_id"]]
        reviewer = PRACTITIONERS[a["reviewer_id"]]
        bc = [("Home", ""), ("Blog", "blog/"), (a["h1"], rel)]

        sections_html = []
        for heading, paras in a["sections"]:
            ps = "".join(f"<p>{e(p)}</p>" for p in paras)
            sections_html.append(f"<h2>{e(heading)}</h2>{ps}")

        refs_html = "".join(
            f'<li><a href="{e(u)}" target="_blank" rel="noopener nofollow">{e(label)}</a></li>'
            for label, u in a["references"]
        )
        rel_svcs = "".join(
            f'<li><a href="{prefix}services/{slug}/">{e(SERVICE_MAP[slug]["h1"])}</a></li>'
            for slug in a["related_services"] if slug in SERVICE_MAP
        )
        rel_arts = "".join(
            f'<li><a href="{prefix}blog/{slug}/">{e(ARTICLE_MAP[slug]["h1"])}</a></li>'
            for slug in a["related_articles"] if slug in ARTICLE_MAP
        )

        body = f"""
        <section class="page-hero">
          <div class="container">
            {breadcrumbs_html(prefix, bc)}
            <div class="page-hero-grid">
              <div>
                <span class="eyebrow">{e(a['category'])} · {e(a['read_time'])}</span>
                <h1>{e(a['h1'])}</h1>
                <p class="lead">{e(a['excerpt'])}</p>
                <div class="page-hero-meta">
                  <span><strong>Author:</strong> {e(author['name'])}</span>
                  <span><strong>Reviewed by:</strong> {e(reviewer['name'])}</span>
                  <span><strong>Published:</strong> {e(a['published'])}</span>
                  <span><strong>Updated:</strong> {e(a['updated'])}</span>
                </div>
              </div>
              <div class="page-hero-photo">
                {picture_html(prefix, a['image'], a['image_alt'], lazy=False, sizes="(max-width: 1024px) 100vw, 40vw")}
              </div>
            </div>
          </div>
        </section>

        <section class="section">
          <div class="container content-layout">
            <article class="prose">
              {''.join(sections_html)}

              <div class="references-box">
                <h3>Authoritative Health References</h3>
                <ol>{refs_html}</ol>
              </div>

              <div class="callout warn">
                <strong>Medical Disclaimer</strong>
                <p>This article is strictly educational and does not provide medical diagnosis, guaranteed outcomes, or personalized treatment instructions. Always consult a qualified doctor or physiotherapist regarding your symptoms, imaging, or surgery precautions. If you experience severe or emergency symptoms, seek immediate hospital care. <a href="{prefix}medical-disclaimer/">Read full Medical Disclaimer</a>.</p>
              </div>

              <div class="author-box">
                <div class="author-avatar" aria-hidden="true">BP</div>
                <div class="author-info">
                  <span class="author-role">Author &amp; Reviewer</span>
                  <strong>Written by {e(author['name'])} · Reviewed by {e(reviewer['name'])}</strong>
                  <p>Both practitioners deliver clinic and home-visit care at Nirvana Physiotherapy, Acupuncture, Naturopathy &amp; Cupping in Gangabu, Kathmandu. <a href="{prefix}practitioners/">View practitioner profiles</a>.</p>
                </div>
              </div>
            </article>

            <aside class="content-sidebar" aria-label="Related treatments and articles">
              <div class="sidebar-card accent">
                <h3>Need Personal Guidance?</h3>
                <p>Book a one-on-one assessment at our Gangabu clinic or request a home visit anywhere in Kathmandu Valley.</p>
                <a href="{prefix}#booking" class="btn btn-secondary btn-block">Book Appointment</a>
                <a href="{e(wa_link('Hello Nirvana Physiotherapy, I read your guide on ' + a['h1'] + ' and would like to ask a question.'))}" class="btn btn-whatsapp btn-block" target="_blank" rel="noopener">Ask on WhatsApp</a>
              </div>

              <div class="sidebar-card">
                <h3>Related Services</h3>
                <ul class="sidebar-links">{rel_svcs}</ul>
              </div>

              <div class="sidebar-card">
                <h3>More Recovery Guides</h3>
                <ul class="sidebar-links">{rel_arts}</ul>
              </div>
            </aside>
          </div>
        </section>"""

        ld = [
            clinic_ref_ld(),
            webpage_ld(rel, a["title"], a["description"]),
            breadcrumb_ld(bc),
            {
                "@type": "BlogPosting",
                "headline": a["h1"],
                "description": a["description"],
                "image": f"{BASE_URL}/assets/images/{a['image']}",
                "datePublished": a["published"],
                "dateModified": a["updated"],
                "author": person_ld(a["author_id"]),
                "reviewedBy": person_ld(a["reviewer_id"]),
                "publisher": {"@id": f"{BASE_URL}/#clinic"},
                "mainEntityOfPage": {"@id": f"{abs_url(rel)}#webpage"},
                "isPartOf": {"@id": f"{BASE_URL}/blog/#blog"},
                "inLanguage": "en",
            },
        ]

        write_page(
            f"{rel}index.html",
            render_shell(
                rel_path=rel,
                prefix=prefix,
                title=a["title"],
                description=a["description"],
                body_html=body,
                page_group="blog-article",
                og_type="article",
                og_image=f"{BASE_URL}/assets/images/{a['image']}",
                og_image_alt=a["image_alt"],
                preload_image=f"{prefix}assets/images/{a['image'].rsplit('.', 1)[0]}.avif",
                ld_graph=ld,
                active_nav="blog",
            ),
        )
        urls.append((rel, "0.7", "monthly"))

    return urls


def build_trust_pages() -> list[tuple[str, str, str]]:
    urls = []
    prefix = "../"

    # ABOUT
    bc = [("Home", ""), ("About Us", "about/")]
    about_body = f"""
    <section class="page-hero">
      <div class="container">
        {breadcrumbs_html(prefix, bc)}
        <div class="page-hero-grid">
          <div>
            <span class="eyebrow">About Nirvana · Gangabu, Kathmandu</span>
            <h1>Calm, Integrated Rehabilitation at Clinic or Home</h1>
            <p class="lead">Nirvana Physiotherapy, Acupuncture, Naturopathy &amp; Cupping brings together hands-on orthopedic and neurological physiotherapy, sterile single-use acupuncture, cupping therapy, and holistic lifestyle care in Gangabu, near Chiya Tantra — and across Kathmandu Valley via doorstep visits.</p>
          </div>
          <div class="page-hero-photo">
            {picture_html(prefix, 'hero-sanctuary.jpg', 'Interior of Nirvana Physiotherapy clinic in Gangabu, Kathmandu', lazy=False, sizes='(max-width: 1024px) 100vw, 40vw')}
          </div>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container prose" style="max-width:820px;">
        <h2>Our Care Philosophy</h2>
        <p>Recovery works best when patients feel heard, safe, and unhurried. Every session at Nirvana starts with a calm one-on-one assessment, transparent NPR pricing (with zero advance online payment), and clear practical guidance you can keep using at home.</p>
        <h2>Strict Hygiene &amp; Safety Standards</h2>
        <ul>
          <li><strong>Acupuncture &amp; Dry Needling:</strong> Brand-new, sealed, single-use sterile stainless-steel needles opened in front of you and discarded into a medical sharps container.</li>
          <li><strong>Cupping Therapy:</strong> Sanitized glass cups for dry/fire cupping, and fresh disposable single-use cups, blades, gloves, and antiseptic dressings for wet (Hijama) cupping after health screening.</li>
          <li><strong>Home Visits:</strong> Portable sanitized kits containing single-use consumables, TENS/electro-acupuncture unit, resistance bands, kinesio tape, and warm massage oils.</li>
        </ul>
        <h2>Location &amp; Hours</h2>
        <p><strong>Clinic Address:</strong> Gangabu, near Chiya Tantra, Kathmandu, Nepal<br>
        <strong>Clinic Hours:</strong> Sunday – Friday, 7:00 AM – 7:00 PM<br>
        <strong>Saturday:</strong> Emergency &amp; scheduled home visits available<br>
        <strong>Payment Options:</strong> Pay after your session via Cash, eSewa, Khalti, or Bank QR.</p>
        <div class="callout">
          <strong>Editorial &amp; Clinical Transparency</strong>
          <p>We publish only verifiable clinic information and evidence-informed educational content. We do not make guaranteed cure claims, fabricate patient testimonials, or invent practitioner credentials. Learn more on our <a href="{prefix}practitioners/">Practitioners</a> and <a href="{prefix}medical-disclaimer/">Medical Disclaimer</a> pages.</p>
        </div>
      </div>
    </section>"""
    write_page(
        "about/index.html",
        render_shell(
            rel_path="about/",
            prefix=prefix,
            title="About Us | Nirvana Physiotherapy, Acupuncture & Cupping — Gangabu",
            description="Learn about Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping in Gangabu, Kathmandu — our care philosophy, hygiene protocols, and home visit standards.",
            body_html=about_body,
            page_group="about",
            active_nav="about",
            preload_image=f"{prefix}assets/images/hero-sanctuary.avif",
            ld_graph=[
                clinic_ref_ld(),
                webpage_ld("about/", "About Us | Nirvana Physiotherapy, Acupuncture & Cupping — Gangabu", "Learn about Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping in Gangabu, Kathmandu — our care philosophy, hygiene protocols, and home visit standards.", page_type="AboutPage"),
                breadcrumb_ld(bc),
            ],
        ),
    )
    urls.append(("about/", "0.8", "monthly"))

    # PRACTITIONERS
    bc = [("Home", ""), ("Our Practitioners", "practitioners/")]
    p_cards = []
    p_ld = []
    for pid, p in PRACTITIONERS.items():
        phones_html = e(p["telephone"].replace("+977", ""))
        if p.get("altTelephone"):
            phones_html += f' / {e(p["altTelephone"].replace("+977", ""))}'
        wa_btn = (
            f'<a class="btn btn-whatsapp btn-sm" href="{e(wa_link("Hello " + p["name"] + ", I would like to ask about an appointment."))}" target="_blank" rel="noopener">WhatsApp</a>'
            if pid == "dr-bimal" else ""
        )
        p_cards.append(f"""
          <article class="team-card">
            <div class="team-monogram" aria-hidden="true">BP</div>
            <div class="team-body">
              <span class="team-role">{e(p['jobTitle'])}</span>
              <h2>{e(p['name'])}</h2>
              <p>{e(p['bio'])}</p>
              <div class="team-meta">
                <span><strong>Specialties:</strong> {e(', '.join(p['specialties']))}</span>
                <span><strong>Languages:</strong> {e(', '.join(p['languages']))}</span>
                <span><strong>Direct Phone:</strong> <a href="tel:{e(p['telephone'])}">{phones_html}</a></span>
                <span><strong>Setting:</strong> Clinic (Gangabu, near Chiya Tantra) &amp; Home Visits</span>
              </div>
              <div class="team-actions">
                <a href="{prefix}#booking" class="btn btn-primary btn-sm">Book Appointment</a>
                {wa_btn}
              </div>
            </div>
          </article>""")
        p_ld.append(person_ld(pid))

    prac_body = f"""
    <section class="page-hero">
      <div class="container">
        {breadcrumbs_html(prefix, bc)}
        <span class="eyebrow">Our Practitioners</span>
        <h1>Meet the Clinicians Behind Nirvana</h1>
        <p class="lead">Both clinic appointments in Gangabu and doorstep home visits across Kathmandu Valley are delivered directly by Dr. Bimal Poudel and Dr. Binod Poudel — never delegated to untrained aides.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="team-grid">{''.join(p_cards)}</div>
        <div class="callout" style="margin-top:2rem;max-width:820px;">
          <strong>Credentials &amp; Verification Notice</strong>
          <p>Formal academic degrees, professional council registration numbers (e.g., Nepal Health Professional Council / relevant bodies), and verified practitioner photographs are maintained directly by the clinic owners and can be requested during your appointment. No unverified credentials are displayed on this website.</p>
        </div>
      </div>
    </section>"""
    write_page(
        "practitioners/index.html",
        render_shell(
            rel_path="practitioners/",
            prefix=prefix,
            title="Our Practitioners | Dr. Bimal Poudel & Dr. Binod Poudel — Nirvana",
            description="Meet Dr. Bimal Poudel and Dr. Binod Poudel — physiotherapists in Gangabu, Kathmandu offering clinic and home visit acupuncture, naturopathy & cupping.",
            body_html=prac_body,
            page_group="practitioners",
            active_nav="practitioners",
            ld_graph=[
                clinic_ref_ld(),
                webpage_ld("practitioners/", "Our Practitioners | Dr. Bimal Poudel & Dr. Binod Poudel — Nirvana", "Meet Dr. Bimal Poudel and Dr. Binod Poudel — physiotherapists in Gangabu, Kathmandu offering clinic and home visit acupuncture, naturopathy & cupping."),
                breadcrumb_ld(bc),
                *p_ld,
            ],
        ),
    )
    urls.append(("practitioners/", "0.8", "monthly"))

    # CONTACT
    bc = [("Home", ""), ("Contact", "contact/")]
    bbox = f"{ORG['geo']['longitude'] - 0.012}%2C{ORG['geo']['latitude'] - 0.008}%2C{ORG['geo']['longitude'] + 0.012}%2C{ORG['geo']['latitude'] + 0.008}"
    osm_url = f"https://www.openstreetmap.org/export/embed.html?bbox={bbox}&layer=mapnik&marker={ORG['geo']['latitude']}%2C{ORG['geo']['longitude']}"
    areas_chips = "".join(f'<span class="area-chip">{e(area)}</span>' for area in ORG["areaServed"])

    contact_body = f"""
    <section class="page-hero">
      <div class="container">
        {breadcrumbs_html(prefix, bc)}
        <span class="eyebrow">Contact &amp; Location</span>
        <h1>Visit Our Gangabu Clinic or Request a Home Visit</h1>
        <p class="lead">Located in Gangabu, near Chiya Tantra, Kathmandu — with home-visit coverage across Kathmandu Valley, Lalitpur, and outer valley areas.</p>
      </div>
    </section>
    <section class="section">
      <div class="container contact-grid">
        <div>
          <div class="contact-details">
            <div class="contact-row"><span>Clinic Address</span><strong>Gangabu, near Chiya Tantra, Kathmandu, Nepal</strong></div>
            <div class="contact-row"><span>Dr. Bimal Poudel</span><div><a href="tel:+9779763992967">9763992967</a> · <a href="tel:+9779810393907">9810393907</a> (WhatsApp)</div></div>
            <div class="contact-row"><span>Dr. Binod Poudel</span><a href="tel:+9779844462725">9844462725</a></div>
            <div class="contact-row"><span>Email</span><a href="mailto:{e(ORG['email'])}">{e(ORG['email'])}</a></div>
            <div class="contact-row"><span>Opening Hours</span><strong>Sun – Fri: 7:00 AM – 7:00 PM · Sat: Emergency Home Visits</strong></div>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:0.7rem;margin-bottom:1.5rem;">
            <a href="{prefix}#booking" class="btn btn-primary">Book Online Slot</a>
            <a href="{e(wa_link('Hello Nirvana Physiotherapy, I would like to book an appointment or ask about home visit availability.'))}" class="btn btn-whatsapp" target="_blank" rel="noopener">Chat on WhatsApp</a>
          </div>
          <h2 style="font-size:1.25rem;">Home Visit Service Areas</h2>
          <div class="chip-grid" style="margin-top:0.75rem;">{areas_chips}</div>
        </div>
        <div>
          <div class="map-frame" style="height:340px;" aria-label="Map of Gangabu, Kathmandu clinic location">
            <iframe src="{e(osm_url)}" title="Nirvana Physiotherapy location map in Gangabu, Kathmandu" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
          </div>
          <div class="map-actions">
            <a href="{e(MAPS_URL)}" class="btn btn-secondary btn-sm" target="_blank" rel="noopener">Open in Google Maps</a>
            <a href="https://www.openstreetmap.org/?mlat={ORG['geo']['latitude']}&amp;mlon={ORG['geo']['longitude']}#map=16/{ORG['geo']['latitude']}/{ORG['geo']['longitude']}" class="btn btn-ghost btn-sm" target="_blank" rel="noopener">Open in OpenStreetMap →</a>
          </div>
          <p style="font-size:0.86rem;color:var(--ink-subtle);margin-top:0.85rem;">Note: Coordinates point to the Gangabu / Gongabu area near Chiya Tantra in Kathmandu. Message us on WhatsApp before your first visit for exact pin sharing and landmark guidance.</p>
        </div>
      </div>
    </section>"""
    write_page(
        "contact/index.html",
        render_shell(
            rel_path="contact/",
            prefix=prefix,
            title="Contact Us & Map | Nirvana Physiotherapy Gangabu, Kathmandu",
            description="Phone numbers, WhatsApp, email, opening hours, Google Maps link, and Kathmandu Valley home visit coverage for Nirvana Physiotherapy in Gangabu.",
            body_html=contact_body,
            page_group="contact",
            active_nav="contact",
            ld_graph=[
                clinic_ref_ld(),
                breadcrumb_ld(bc),
                webpage_ld("contact/", "Contact Us & Map | Nirvana Physiotherapy Gangabu, Kathmandu", "Phone numbers, WhatsApp, email, opening hours, Google Maps link, and Kathmandu Valley home visit coverage for Nirvana Physiotherapy in Gangabu.", page_type="ContactPage"),
            ],
        ),
    )
    urls.append(("contact/", "0.8", "monthly"))

    # LEGAL / POLICY PAGES
    legal_specs = [
        (
            "privacy-policy/",
            "Privacy Policy | Nirvana Physiotherapy Kathmandu",
            "How Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping handles booking details, browser localStorage, contact messages, and optional analytics.",
            "Privacy Policy",
            [
                ("Information You Enter on This Website", "Our appointment booking form and contact form are hosted as a static website at nirvanahomephysio.com. When you submit a reservation on the homepage, your booking details are saved locally in your browser's localStorage so you can view, print receipts, download a calendar invite (.ics), or cancel later. We do not operate a hidden backend database storing your medical records on this website."),
                ("WhatsApp, Phone & Email Communications", "When you tap WhatsApp confirmation, call us directly, or send an email, your message goes through your chosen communication provider (WhatsApp, telephone carrier, or email service). Please avoid sharing unnecessary sensitive medical images or ID documents over public channels."),
                ("Optional Analytics Privacy", "This website includes an optional Google Analytics 4 (GA4) integration that is disabled by default until explicitly enabled by the clinic owner. When enabled, it respects browser Do Not Track signals and only logs non-sensitive interaction events (such as tapping a call, WhatsApp, appointment, or home-visit button, or submitting a form). Names, phone numbers, emails, addresses, symptoms, and medical notes are never sent to analytics services."),
                ("Contact for Privacy Questions", f"If you have questions about how your information is handled, email us at {ORG['email']} or call +977 9810393907.")
            ]
        ),
        (
            "terms/",
            "Terms & Conditions | Nirvana Physiotherapy Kathmandu",
            "Appointment scheduling, rescheduling, cancellation, NPR payment terms, and home visit guidelines for Nirvana Physiotherapy in Gangabu, Kathmandu.",
            "Terms & Conditions",
            [
                ("Appointment Reservations", "Submitting a time slot through this website creates a local reservation reference and prepares a confirmation message for WhatsApp or email. Appointments are finalized once acknowledged by our clinic team via phone, WhatsApp, or email."),
                ("Payments & Transparent Rates", "All displayed clinic and home-visit rates are listed in Nepali Rupees (NPR). No upfront online payment is collected on this website. Payment is made directly after your session via Cash, eSewa, Khalti, or Bank QR."),
                ("Cancellations & Rescheduling", "Please cancel or reschedule at least 4 hours before your scheduled clinic or home visit via the 'My Bookings' drawer or by contacting us on WhatsApp so other patients can use the time slot."),
                ("Home Visit Safety & Conduct", "For home visits, please provide an accurate address, landmark, and safe treatment space. Our practitioners reserve the right to decline or pause a session if clinical safety concerns or urgent medical red flags are present."),
                ("Website Content", "Educational content is kept accurate to the best of our ability, though pricing, hours, and service availability may be updated periodically. Contact us directly to confirm current details.")
            ]
        ),
        (
            "medical-disclaimer/",
            "Medical Disclaimer | Nirvana Physiotherapy Kathmandu",
            "Important medical disclaimer explaining that educational guides on Nirvana Physiotherapy's website do not replace clinical diagnosis or emergency care.",
            "Medical Disclaimer",
            [
                ("Educational Information Only", "All service descriptions, care guides, FAQs, and blog articles on this website are published strictly for general health education. They do not constitute a medical diagnosis, individualized prescription, or substitute for consulting a qualified physician or physiotherapist."),
                ("No Guaranteed Cure Claims", "Every patient's body, medical history, and recovery pace are unique. Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping never guarantees specific recovery timelines or cures."),
                ("Emergency Symptoms", "This website and our home visit service are NOT emergency medical services. If you or someone around you experiences chest pain, shortness of breath, sudden stroke symptoms (facial drooping, arm weakness, slurred speech), severe trauma, suspected fractures, high fever with stiff neck, or sudden loss of bladder/bowel control, seek immediate emergency hospital care."),
                ("Complementary Therapies", "Acupuncture, cupping therapy, and naturopathy lifestyle practices are offered as supportive care. Do not stop or modify prescribed medications without discussing it with your prescribing doctor.")
            ]
        ),
    ]

    for rel, title, desc, h1, sections in legal_specs:
        bc = [("Home", ""), (h1, rel)]
        body_sec = "".join(f"<h2>{e(h)}</h2><p>{e(t)}</p>" for h, t in sections)
        body = f"""
        <section class="page-hero">
          <div class="container">
            {breadcrumbs_html(prefix, bc)}
            <span class="eyebrow">Trust &amp; Policies</span>
            <h1>{e(h1)}</h1>
            <p class="lead">Last updated: {LAST_REVIEWED}</p>
          </div>
        </section>
        <section class="section">
          <div class="container prose" style="max-width:820px;">
            {body_sec}
          </div>
        </section>"""
        write_page(
            f"{rel}index.html",
            render_shell(
                rel_path=rel,
                prefix=prefix,
                title=title,
                description=desc,
                body_html=body,
                page_group="legal",
                ld_graph=[clinic_ref_ld(), webpage_ld(rel, title, desc), breadcrumb_ld(bc)],
            ),
        )
        urls.append((rel, "0.3", "yearly"))

    return urls


def build_nepali_and_404() -> list[tuple[str, str, str]]:
    urls = []

    # Nepali Homepage (/ne/)
    prefix = "../"
    ne_body = f"""
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <span class="eyebrow">गोंगबु, काठमाडौं · क्लिनिक र घरमै सेवा</span>
          <h1>काठमाडौंमा फिजियोथेरापी र <em>घरमै पुनर्स्थापना</em> सेवा।</h1>
          <p class="hero-lead">
            निर्वाण फिजियोथेरापी, एक्युपञ्चर, नेचुरोप्याथी एण्ड कपिङले गोंगबु (चिया तन्त्र नजिक) स्थित क्लिनिक तथा काठमाडौं उपत्यकाभरि घरमै दक्ष फिजियोथेरापी, स्ट्रोक पुनर्स्थापना, स्टराइल एक्युपञ्चर, कपिङ र प्राकृतिक उपचार सेवा प्रदान गर्दछ।
          </p>
          <div class="hero-ctas">
            <a href="{prefix}#booking" class="btn btn-primary">अपोइन्टमेन्ट बुक गर्नुहोस्</a>
            <a href="{e(wa_link('नमस्ते निर्वाण फिजियोथेरापी, म फिजियोथेरापी वा घरमै सेवाबारे जानकारी लिन चाहन्छु।'))}" class="btn btn-whatsapp" target="_blank" rel="noopener">WhatsApp मा सन्देश पठाउनुहोस्</a>
          </div>
          <div class="hero-facts">
            <div class="hero-fact">
              <strong>क्लिनिक र होम भिजिट</strong>
              <span>सफा र सुरक्षित पोर्टेबल किट सहित घरमै सेवा</span>
            </div>
            <div class="hero-fact">
              <strong>रु. १,००० बाट सुरु</strong>
              <span>स्पष्ट शुल्क — उपचारपछि मात्र भुक्तानी</span>
            </div>
            <div class="hero-fact">
              <strong>आइत – शुक्र, ७–७</strong>
              <span>शनिबार आपत्कालीन होम भिजिट उपलब्ध</span>
            </div>
          </div>
        </div>
        <div class="hero-visual">
          <div class="hero-frame">
            {picture_html(prefix, 'hero-sanctuary.jpg', 'निर्वाण फिजियोथेरापी, एक्युपञ्चर, नेचुरोप्याथी तथा कपिङ क्लिनिक, गोंगबु, काठमाडौं', lazy=False, sizes='(max-width: 1024px) 100vw, 52vw')}
          </div>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        <div class="section-head">
          <span class="eyebrow">हाम्रा प्रमुख सेवाहरू</span>
          <h2>नेपाली परिवारका लागि भरपर्दो पुनर्स्थापना र दुखाइ व्यवस्थापन</h2>
          <p>सबै उपचार डा. बिमल पौडेल र डा. बिनोद पौडेलद्वारा प्रत्यक्ष रूपमा प्रदान गरिन्छ।</p>
        </div>
        <div class="cards-grid-3">
          <a class="hub-card" href="{prefix}services/home-visit-physiotherapy/">
            <span class="hub-card-eyebrow">घरमै सेवा</span>
            <h3>घरमै फिजियोथेरापी सेवा</h3>
            <p>अप्रेशनपछि, वृद्धवृद्धा वा हिँडडुल गर्न कठिन बिरामीका लागि काठमाडौं उपत्यकाभरि घरमै फिजियोथेरापी र एक्युपञ्चर सेवा।</p>
            <div class="hub-card-foot"><span>रु. १,६०० बाट + यातायात</span><span>विवरण →</span></div>
          </a>
          <a class="hub-card" href="{prefix}services/stroke-rehabilitation/">
            <span class="hub-card-eyebrow">न्यूरो पुनर्स्थापना</span>
            <h3>स्ट्रोक पुनर्स्थापना</h3>
            <p>पक्षघात (स्ट्रोक) पछि सन्तुलन, हिँडडुल, जोर्नीको चलायमानता र परिवारलाई सुरक्षित हेरचाह प्रशिक्षण।</p>
            <div class="hub-card-foot"><span>क्लिनिक रु. १,५०० · घर रु. २,२००</span><span>विवरण →</span></div>
          </a>
          <a class="hub-card" href="{prefix}services/back-pain-physiotherapy/">
            <span class="hub-card-eyebrow">मेरुदण्ड र नसा</span>
            <h3>कम्मर दुखाइको फिजियोथेरापी</h3>
            <p>कम्मर दुखाइ, साइटिका, डिस्क समस्या र गर्धन–काँधको कडाइका लागि व्यक्तिगत फिजियोथेरापी तथा म्यानुअल थेरापी।</p>
            <div class="hub-card-foot"><span>क्लिनिक रु. १,२०० · घर रु. १,८००</span><span>विवरण →</span></div>
          </a>
          <a class="hub-card" href="{prefix}services/orthopedic-physiotherapy/">
            <span class="hub-card-eyebrow">हाडजोर्नी</span>
            <h3>अर्थोपेडिक तथा घुँडा/काँध उपचार</h3>
            <p>फ्रोजन सोल्डर, बाथ/घुँडा दुखाइ, हड्डी भाँचिएपछि र अप्रेशनपछिको सुरक्षित पुनर्स्थापना।</p>
            <div class="hub-card-foot"><span>क्लिनिक रु. १,२००</span><span>विवरण →</span></div>
          </a>
          <a class="hub-card" href="{prefix}services/acupuncture-treatment/">
            <span class="hub-card-eyebrow">एक्युपञ्चर</span>
            <h3>सुरक्षित स्टराइल एक्युपञ्चर</h3>
            <p>प्रत्येक पटक नयाँ, एकपटक मात्र प्रयोग हुने स्टराइल सियोद्वारा नसा, माइग्रेन र दीर्घकालीन दुखाइमा सहयोगी उपचार।</p>
            <div class="hub-card-foot"><span>क्लिनिक रु. १,१०० बाट</span><span>विवरण →</span></div>
          </a>
          <a class="hub-card" href="{prefix}services/cupping-therapy/">
            <span class="hub-card-eyebrow">कपिङ थेरापी</span>
            <h3>फायर तथा सुरक्षित वेट कपिङ</h3>
            <p>मांसपेशीको कडाइ घटाउन ग्लास फायर कपिङ र स्वास्थ्य जाँचपछि पूर्ण डिस्पोजेबल किट सहित वेट (हिजामा) कपिङ।</p>
            <div class="hub-card-foot"><span>क्लिनिक रु. १,००० बाट</span><span>विवरण →</span></div>
          </a>
        </div>
        <div style="margin-top:1.8rem;">
          <a href="{prefix}ne/services/" class="btn btn-secondary">सबै सेवा र होम भिजिट शुल्क हेर्नुहोस् →</a>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container contact-grid">
        <div>
          <span class="eyebrow">सम्पर्क विवरण</span>
          <h2 style="font-size:clamp(1.85rem,3.4vw,2.5rem);margin-bottom:1rem;">आजै सल्लाह वा समय लिनुहोस्</h2>
          <div class="contact-details">
            <div class="contact-row"><span>ठेगाना</span><strong>गोंगबु, चिया तन्त्र नजिक, काठमाडौं, नेपाल</strong></div>
            <div class="contact-row"><span>डा. बिमल पौडेल</span><div><a href="tel:+9779763992967">9763992967</a> · <a href="tel:+9779810393907">9810393907</a> (WhatsApp)</div></div>
            <div class="contact-row"><span>डा. बिनोद पौडेल</span><a href="tel:+9779844462725">9844462725</a></div>
            <div class="contact-row"><span>इमेल</span><a href="mailto:{e(ORG['email'])}">{e(ORG['email'])}</a></div>
            <div class="contact-row"><span>समय</span><strong>आइतबार – शुक्रबार: बिहान ७:०० – बेलुका ७:०० (शनिबार: आपत्कालीन होम भिजिट)</strong></div>
          </div>
          <a href="{e(MAPS_URL)}" class="btn btn-secondary btn-sm" target="_blank" rel="noopener">Google Maps मा हेर्नुहोस्</a>
        </div>
        <div class="callout">
          <strong>महत्त्वपूर्ण स्वास्थ्य सूचना</strong>
          <p>यस वेबसाइटमा दिइएको जानकारी सामान्य स्वास्थ्य शिक्षाका लागि मात्र हो। आकस्मिक स्वास्थ्य समस्या (जस्तै छाती दुखाइ, श्वास फेर्न गाह्रो, अचानक पक्षघातका लक्षण वा गम्भीर चोट) भएमा तुरुन्तै नजिकको अस्पतालको आकस्मिक कक्षमा सम्पर्क गर्नुहोस्।</p>
        </div>
      </div>
    </section>"""

    write_page(
        "ne/index.html",
        render_shell(
            rel_path="ne/",
            prefix=prefix,
            title="काठमाडौंमा फिजियोथेरापी | घरमै सेवा — निर्वाण गोंगबु",
            description="काठमाडौंमा फिजियोथेरापी, घरमै फिजियोथेरापी सेवा, स्ट्रोक पुनर्स्थापना, कम्मर दुखाइको फिजियोथेरापी, एक्युपञ्चर र कपिङ — गोंगबु, चिया तन्त्र नजिक।",
            body_html=ne_body,
            page_group="ne-home",
            lang="ne",
            active_nav="home",
            preload_image=f"{prefix}assets/images/hero-sanctuary.avif",
            hreflangs=[("en", ""), ("ne", "ne/"), ("x-default", "")],
            ld_graph=[
                clinic_ref_ld(),
                {"@type": "WebSite", "url": abs_url("ne/"), "name": SITE_NAME, "inLanguage": "ne", "publisher": {"@id": f"{BASE_URL}/#clinic"}},
                webpage_ld("ne/", "काठमाडौंमा फिजियोथेरापी | घरमै सेवा — निर्वाण गोंगबु", "काठमाडौंमा फिजियोथेरापी, घरमै फिजियोथेरापी सेवा, स्ट्रोक पुनर्स्थापना, कम्मर दुखाइको फिजियोथेरापी, एक्युपञ्चर र कपिङ — गोंगबु, चिया तन्त्र नजिक।", lang="ne"),
            ],
        ),
    )
    urls.append(("ne/", "0.9", "monthly"))

    # Nepali Services Page (/ne/services/)
    prefix = "../../"
    bc_ne = [("गृहपृष्ठ", "ne/"), ("सेवा र शुल्कहरू", "ne/services/")]
    ne_svc_body = f"""
    <section class="page-hero">
      <div class="container">
        {breadcrumbs_html(prefix, bc_ne)}
        <span class="eyebrow">सेवा र पारदर्शी शुल्क</span>
        <h1>निर्वाणका फिजियोथेरापी, एक्युपञ्चर, नेचुरोप्याथी र कपिङ सेवाहरू</h1>
        <p class="lead">गोंगबु क्लिनिक तथा काठमाडौं उपत्यकाका लागि स्पष्ट नेपाली रुपैयाँ (NPR) शुल्क सूची।</p>
      </div>
    </section>
    <section class="section">
      <div class="container prose" style="max-width:960px;">
        <h2>उपचार शुल्क तालिका (NPR)</h2>
        <div class="info-table-wrap">
          <table class="info-table">
            <thead>
              <tr><th>सेवा</th><th>समय</th><th>क्लिनिक शुल्क</th><th>होम भिजिट शुल्क (+ यातायात)</th></tr>
            </thead>
            <tbody>
              <tr><td>अर्थोपेडिक र मेरुदण्ड फिजियोथेरापी</td><td>५० मिनेट</td><td>रु. १,२००</td><td>रु. १,८००</td></tr>
              <tr><td>अप्रेशनपछि तथा स्ट्रोक पुनर्स्थापना</td><td>६० मिनेट</td><td>रु. १,५००</td><td>रु. २,२००</td></tr>
              <tr><td>खेलकुद चोट तथा ड्राई निडलिङ</td><td>४५ मिनेट</td><td>रु. १,३५०</td><td>रु. १,९५०</td></tr>
              <tr><td>पेन तथा नर्भ एक्युपञ्चर</td><td>४५ मिनेट</td><td>रु. १,१००</td><td>रु. १,७००</td></tr>
              <tr><td>इलेक्ट्रो-एक्युपञ्चर थेरापी</td><td>५० मिनेट</td><td>रु. १,४००</td><td>रु. २,०००</td></tr>
              <tr><td>शान्ति, निद्रा र पाचन सन्तुलन</td><td>५० मिनेट</td><td>रु. १,१५०</td><td>रु. १,७५०</td></tr>
              <tr><td>ग्लास फायर तथा भ्याकुम कपिङ</td><td>४० मिनेट</td><td>रु. १,०००</td><td>रु. १,६००</td></tr>
              <tr><td>सुरक्षित वेट (हिजामा) कपिङ</td><td>५० मिनेट</td><td>रु. १,६००</td><td>रु. २,३००</td></tr>
              <tr><td>निर्वाण ट्रायड प्याकेज (फिजियो + एक्यु + कपिङ)</td><td>७५ मिनेट</td><td>रु. २,२००</td><td>रु. ३,०००</td></tr>
            </tbody>
          </table>
        </div>

        <h2>होम भिजिट यातायात शुल्क (आउजाउ)</h2>
        <ul>
          <li><strong>गोंगबु, सामाखुसी, टोखा, बालाजु, महाराजगञ्ज:</strong> रु. ३०० (अनुमानित ३०–४५ मिनेट)</li>
          <li><strong>रिङरोड भित्र (लाजिम्पाट, बालुवाटार, ठमेल, बानेश्वर, कलंकी):</strong> रु. ४५० (अनुमानित ४५–७५ मिनेट)</li>
          <li><strong>ललितपुर मुख्य क्षेत्र (सानेपा, जावलाखेल, कुपण्डोल, झम्सिखेल, पुल्चोक):</strong> रु. ५५० (अनुमानित ५५–८५ मिनेट)</li>
          <li><strong>रिङरोड बाहिर / भक्तपुर / बुढानिलकण्ठ / कीर्तिपुर:</strong> रु. ७५० (अनुमानित ७०–१०० मिनेट)</li>
        </ul>

        <p><strong>भुक्तानी विधि:</strong> उपचारपछि नगद (Cash), eSewa, Khalti वा Bank QR मार्फत भुक्तानी गर्न सकिन्छ।</p>
        <div style="display:flex;flex-wrap:wrap;gap:0.75rem;margin-top:0.5rem;">
          <a href="{prefix}#booking" class="btn btn-primary">अपोइन्टमेन्ट बुक गर्नुहोस्</a>
          <a href="{prefix}services/" class="btn btn-secondary">All 12 Service Guides (English)</a>
        </div>
      </div>
    </section>"""

    write_page(
        "ne/services/index.html",
        render_shell(
            rel_path="ne/services/",
            prefix=prefix,
            title="सेवा र शुल्कहरू | फिजियोथेरापी काठमाडौं — निर्वाण",
            description="निर्वाण फिजियोथेरापी गोंगबु र घरमै सेवाको स्पष्ट नेपाली रुपैयाँ शुल्क — अर्थोपेडिक, स्ट्रोक पुनर्स्थापना, कम्मर दुखाइ, एक्युपञ्चर र कपिङ।",
            body_html=ne_svc_body,
            page_group="ne-services",
            lang="ne",
            active_nav="services",
            hreflangs=[("en", "services/"), ("ne", "ne/services/"), ("x-default", "services/")],
            ld_graph=[
                clinic_ref_ld(),
                webpage_ld("ne/services/", "सेवा र शुल्कहरू | फिजियोथेरापी काठमाडौं — निर्वाण", "निर्वाण फिजियोथेरापी गोंगबु र घरमै सेवाको स्पष्ट नेपाली रुपैयाँ शुल्क — अर्थोपेडिक, स्ट्रोक पुनर्स्थापना, कम्मर दुखाइ, एक्युपञ्चर र कपिङ।", lang="ne"),
                breadcrumb_ld(bc_ne),
            ],
        ),
    )
    urls.append(("ne/services/", "0.8", "monthly"))

    # Custom 404 Page (uses absolute BASE_PATH prefix so nested missing paths stay styled!)
    abs_prefix = f"{BASE_PATH}/"
    not_found_body = f"""
    <section class="not-found-wrap">
      <div class="container" style="max-width:640px;">
        <div class="not-found-code">404</div>
        <h1 style="font-size:clamp(1.75rem,3.5vw,2.4rem);margin-bottom:0.85rem;">Page Not Found</h1>
        <p style="color:var(--ink-muted);margin-bottom:1.6rem;">Sorry, the page you are looking for may have moved or does not exist. Use the links below to return to our clinic services, recovery guides, or booking page.</p>
        <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:0.75rem;">
          <a href="{abs_prefix}" class="btn btn-primary">Back to Home</a>
          <a href="{abs_prefix}services/" class="btn btn-secondary">All 12 Services</a>
          <a href="{abs_prefix}blog/" class="btn btn-secondary">Health Blog</a>
          <a href="{abs_prefix}contact/" class="btn btn-ghost">Contact Us</a>
        </div>
      </div>
    </section>"""
    write_page(
        "404.html",
        render_shell(
            rel_path="404.html",
            prefix=abs_prefix,
            title="Page Not Found (404) | Nirvana Physiotherapy Kathmandu",
            description="The requested page could not be found on Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping.",
            body_html=not_found_body,
            page_group="404",
            robots="noindex, follow",
        ),
    )
    # Note: 404.html intentionally NOT added to sitemap.xml

    return urls


def build_sitemap_and_robots(sub_urls: Iterable[tuple[str, str, str]]) -> None:
    entries = [("", "1.0", "weekly"), *list(sub_urls)]
    xml_items = []
    for path, priority, changefreq in entries:
        loc = abs_url(path)
        xml_items.append(
            f"""  <url>
    <loc>{e(loc)}</loc>
    <lastmod>{LAST_REVIEWED}</lastmod>
    <changefreq>{changefreq}</changefreq>
    <priority>{priority}</priority>
  </url>"""
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(xml_items)
        + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    disallow_lines = "\n".join(f"Disallow: {p}" for p in CFG["robots"]["disallow"])
    robots_txt = f"""User-agent: *
Allow: /
{disallow_lines}

Sitemap: {BASE_URL}/sitemap.xml
"""
    (ROOT / "robots.txt").write_text(robots_txt, encoding="utf-8")


def main() -> None:
    urls: list[tuple[str, str, str]] = []
    urls.extend(build_services())
    urls.extend(build_blog())
    urls.extend(build_trust_pages())
    urls.extend(build_nepali_and_404())
    build_sitemap_and_robots(urls)
    print(f"Generated {len(urls)} subpages + 404.html + sitemap.xml ({len(urls) + 1} total canonical URLs) + robots.txt")


if __name__ == "__main__":
    main()
