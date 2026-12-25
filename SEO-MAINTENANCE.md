# SEO Maintenance & Search Setup Guide

This guide explains how to maintain, extend, and monitor SEO for **Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping** (`https://bimalmultiverse1.github.io/nirvanahomephysio/`).

## 1. Centralized SEO Configuration

- **[`seo.config.json`](seo.config.json)** — Master source of truth for canonical base URL, default metadata, NAP (Name, Address, Phone, Hours, Geo), practitioners, service areas, `robots.txt` rules, and optional GA4 / Search Console settings.
- **[`js/config.js`](js/config.js)** — Runtime configuration used by the homepage booking engine, therapy finder, contact details, WhatsApp links, and optional privacy-conscious GA4 tracking (`ga4MeasurementId`).
- **[`scripts/services_data.py`](scripts/services_data.py)** — Source data for all 12 dedicated service landing pages under `/services/`.
- **[`scripts/blog_data.py`](scripts/blog_data.py)** — Source data for all 10 educational healthcare articles under `/blog/`.
- **[`scripts/build_site.py`](scripts/build_site.py)** — Zero-dependency generator that rebuilds all service pages, blog pages, trust/policy pages, Nepali pages, `404.html`, `sitemap.xml`, and `robots.txt`.
- **[`scripts/validate_site.py`](scripts/validate_site.py)** — Automated audit verifying unique titles/descriptions, canonicals, JSON-LD syntax, single `<h1>`, image ALTs/dimensions, responsive `<source srcset>` paths, broken internal links, `sitemap.xml`, and `robots.txt`.

## 2. Adding a New Blog Article or Service Page

1. Open `scripts/blog_data.py` (for articles) or `scripts/services_data.py` (for services).
2. Add a new entry dict with a descriptive lowercase `slug`, unique `title` and `description`, `h1`, evidence-informed `sections`, authoritative `references`, `author_id`, `reviewer_id`, `published`, and `updated` dates (`YYYY-MM-DD`).
   - Do **not** fabricate studies, registration numbers, testimonials, or cure claims.
3. Run:
   ```bash
   python3 scripts/build_site.py
   python3 scripts/validate_site.py
   ```
4. Review `git diff` and commit the updated HTML files, `sitemap.xml`, and `robots.txt`. GitHub Pages deploys automatically on push to `main`.

## 3. Google Search Console Setup (Owner Action Required)

1. Go to [Google Search Console](https://search.google.com/search-console) and sign in with the clinic owner's Google account.
2. Add a **URL-prefix property** for:
   `https://bimalmultiverse1.github.io/nirvanahomephysio/`
   *(Note: If you later attach a custom domain such as `nirvanaphysio.com.np`, add a Domain property instead and update `baseUrl` in `seo.config.json` and `js/config.js`.)*
3. Verify ownership using **HTML tag verification**: paste the `content="..."` value Google provides into `seo.config.json` (`googleSiteVerification`) and add `<meta name="google-site-verification" content="...">` to `index.html`, then push to GitHub Pages and click **Verify**.
4. Open **Sitemaps** → submit `sitemap.xml` (full URL: `https://bimalmultiverse1.github.io/nirvanahomephysio/sitemap.xml`).
5. Use **URL Inspection** on key pages (`/`, `/services/home-visit-physiotherapy/`, `/services/stroke-rehabilitation/`, `/services/back-pain-physiotherapy/`, `/ne/`) and click **Request Indexing**.
6. Monitor **Performance** (impressions, clicks, CTR, average position) and **Indexing → Pages** weekly for any crawl or redirect issues.

## 4. Google Analytics 4 (GA4) Setup (Optional Owner Action)

Analytics is **disabled by default** (zero cookies, zero external requests) until you supply a Measurement ID.

1. Create a free property in [Google Analytics](https://analytics.google.com/) and create a **Web Data Stream** for `https://bimalmultiverse1.github.io/nirvanahomephysio/`.
2. Copy your Measurement ID (`G-XXXXXXXXXX`).
3. Paste it into `js/config.js` (`ga4MeasurementId: "G-XXXXXXXXXX"`) and `seo.config.json`.
4. **Privacy guarantee**: [`js/analytics.js`](js/analytics.js) respects browser Do Not Track (`DNT`), sets `anonymize_ip: true`, disables ad personalization, and **never** transmits patient names, phone numbers, emails, addresses, symptoms, or medical notes. Only aggregate conversion events are tracked:
   - `phone_click`
   - `whatsapp_click`
   - `booking_submitted` (only `care_mode` and `service_category`)
   - `contact_form_submitted`

## 5. Google Business Profile Preparation Checklist

Do not attempt automated claiming or verification without owner Google account access. When creating/updating the clinic's profile manually:

- **Business Name**: `Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping` (exact match across website & citations)
- **Primary Category**: `Physiotherapist` (or `Physical therapy clinic`)
- **Additional Categories**: `Acupuncture clinic`, `Naturopathic practitioner` (only select categories genuinely available in Google Business Profile for Nepal)
- **Address**: Gangabu, near Chiya Tantra, Kathmandu, Nepal (exact pin verified by owner on-site)
- **Service Areas**: Gangabu, Samakhusi, Tokha, Balaju, Maharajgunj, Lazimpat, Baluwatar, Thamel, Baneshwor, Kalanki, Lalitpur core, Bhaktapur, Budhanilkantha, Kirtipur
- **Phone**: `+977 9810393907` (and secondary clinic numbers if allowed)
- **Website**: `https://bimalmultiverse1.github.io/nirvanahomephysio/`
- **Hours**: Sun–Fri 7:00 AM–7:00 PM; note Saturday emergency home visits in description/special hours
- **Photos**: Upload genuine clinic interior, exterior signboard, treatment equipment, sterile single-use kits, and consented practitioner portraits
- **Reviews**: Request genuine feedback from real patients after visits — never buy or fabricate reviews

## 6. Note on `robots.txt` on GitHub Pages Project Sites

This repository includes `robots.txt` at `/nirvanahomephysio/robots.txt`. On GitHub Pages project URLs (`username.github.io/repo/`), search engines automatically look for `robots.txt` at the domain root (`https://bimalmultiverse1.github.io/robots.txt`). When you submit `sitemap.xml` directly in Google Search Console or move to a custom domain, search engines discover and respect all rules and sitemap URLs cleanly.
