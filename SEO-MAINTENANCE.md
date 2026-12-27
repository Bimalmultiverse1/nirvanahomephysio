# SEO Maintenance & Search Setup Guide

This guide explains how to maintain, extend, and monitor SEO for **Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping** (`https://nirvanahomephysio.com/`).

## 1. Centralized SEO Configuration

- **[`seo.config.json`](seo.config.json)** — Master source of truth for canonical base URL, default metadata, NAP (Name, Address, Phone, Hours, Geo), practitioners, service areas, `robots.txt` rules, and optional GA4 settings.
- **[`js/config.js`](js/config.js)** — Runtime configuration used by the homepage booking engine, therapy finder, contact details, WhatsApp links, and optional privacy-conscious GA4 tracking (`ga4MeasurementId`).
- **[`scripts/services_data.py`](scripts/services_data.py)** — Source data for all 12 dedicated service landing pages under `/services/`.
- **[`scripts/blog_data.py`](scripts/blog_data.py)** — Source data for all 10 educational healthcare articles under `/blog/`.
- **[`scripts/build_site.py`](scripts/build_site.py)** — Zero-dependency generator that rebuilds all service pages, blog pages, trust/policy pages, Nepali pages, `404.html`, `sitemap.xml`, and `robots.txt`.
- **[`scripts/validate_site.py`](scripts/validate_site.py)** — Automated audit verifying unique titles/descriptions, canonicals, heading hierarchy, legacy URL absence, JSON-LD syntax, single `<h1>`, image ALTs/dimensions, responsive `<source srcset>` paths, broken internal links, `sitemap.xml`, and `robots.txt`.
- **[`.htaccess`](.htaccess)** — LiteSpeed/Apache configuration for single-hop HTTP/www → `https://nirvanahomephysio.com/` 301 redirects, custom `404.html` error handling, security headers, defense-in-depth file restrictions, and browser cache lifetimes.

## 2. Adding a New Blog Article or Service Page

1. Open `scripts/blog_data.py` (for articles) or `scripts/services_data.py` (for services).
2. Add a new entry dict with a descriptive lowercase `slug`, unique `title` (≤ 60–65 chars) and `description` (≤ 155–160 chars), `h1`, evidence-informed `sections`, authoritative `references`, `author_id`, `reviewer_id`, `published`, and `updated` dates (`YYYY-MM-DD`).
   - Do **not** fabricate studies, registration numbers, testimonials, or cure claims.
3. Run:
   ```bash
   python3 scripts/build_site.py
   python3 scripts/validate_site.py
   ```
4. Review `git diff` and commit the updated HTML files, `sitemap.xml`, and `robots.txt`. Push to `main` to trigger automatic FTPS deployment to Himalayan Hosting (`deploy-ftp.yml`).

## 3. Google Search Console Monitoring

Domain ownership is already verified for `nirvanahomephysio.com`.

1. Open [Google Search Console](https://search.google.com/search-console) and select your `nirvanahomephysio.com` Domain property.
2. Under **Sitemaps**, verify `https://nirvanahomephysio.com/sitemap.xml` is submitted with **Success** status and lists all 33 canonical URLs.
3. Use **URL Inspection → Request Indexing** for high-priority pages that are not yet indexed (homepage, key services, Nepali landing pages, and core recovery guides).
4. Monitor **Performance** (impressions, clicks, CTR, average position) and **Indexing → Pages** weekly for any crawl, redirect, or duplicate-canonical issues.
5. **Do not** remove `googleee5bb3754331f2c2.html` or DNS TXT verification records.

## 4. Google Analytics 4 (GA4) Setup (Optional Owner Action)

Analytics is **disabled by default** (zero cookies, zero external requests) until you supply a real Measurement ID. Placeholder values like `G-XXXXXXXXXX` are automatically ignored.

1. Create a property in [Google Analytics](https://analytics.google.com/) and add a **Web Data Stream** for `https://nirvanahomephysio.com/`.
2. Copy your real Measurement ID (e.g., `G-AB12CD34EF`).
3. Paste it into `js/config.js` (`ga4MeasurementId`) and `seo.config.json`, then commit and push.
4. **Verify in GA4 Realtime**: Open your live site in a browser (with Do Not Track disabled), click a phone link, WhatsApp link, appointment button, home-visit toggle, and submit a test inquiry. Confirm events appear in **Reports → Realtime** within ~30 seconds.
5. **Privacy guarantee**: [`js/analytics.js`](js/analytics.js) respects browser Do Not Track (`DNT`), sets `anonymize_ip: true`, disables ad personalization, and **never** transmits patient names, phone numbers, emails, addresses, symptoms, or medical notes. Tracked events:
   - `phone_click`
   - `whatsapp_click`
   - `appointment_cta_click`
   - `home_visit_click`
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
- **Website**: `https://nirvanahomephysio.com/`
- **Hours**: Sun–Fri 7:00 AM–7:00 PM; note Saturday emergency home visits in description/special hours
- **Photos**: Upload genuine clinic interior, exterior signboard, treatment equipment, sterile single-use kits, and consented practitioner portraits
- **Reviews**: Request genuine feedback from real patients after visits — never buy or fabricate reviews
