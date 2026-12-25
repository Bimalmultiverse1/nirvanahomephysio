# Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping

A fast, serene, **100% free** website for **Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping** (Gangabu, near Chiya Tantra, Kathmandu, Nepal) supporting both **Clinic-Based Visits** and **Home Visit Services** — hosted free forever on **GitHub Pages**.

- **Dr. Bimal Poudel:** `9763992967` / `9810393907` (WhatsApp)
- **Dr. Binod Poudel:** `9844462725`
- **Email:** `bimalmultiverse2@gmail.com`

## Included Features

- **Dual Care Modes**: Switch seamlessly between **Clinic Visit** and **Home Visit** pricing and availability across the hero, services catalog, therapy finder, and booking form.
- **9 Curated Therapies & Packages**: Orthopedic Physiotherapy, Post-Surgical & Stroke Rehab, Sports Injury & Dry Needling, Pain & Nerve Acupuncture, Electro-Acupuncture, Calm/Sleep Balance, Fire & Vacuum Cupping, Hygienic Wet (Hijama) Cupping, and the **Nirvana Triad** combo package.
- **Interactive Therapy Finder**: Guides undecided patients to the ideal therapy based on their main concern and preferred care mode.
- **Home Visit Coverage & Travel Fee Checker**: Live NPR travel fee, ETA window, and same-day indicator by Kathmandu Valley zone.
- **Full Appointment Booking Engine**:
  - Live date validation and dynamic time slot locking (prevents double-booking in the browser)
  - Instant booking reference (`NPA-YYYY-XXXX`), **printable PDF receipt**, and real **`.ics` calendar invite download**
  - One-click **WhatsApp** and **Email (`mailto:`)** pre-filled booking confirmation
  - Optional **100% free background email notifications** via [Web3Forms](https://web3forms.com)
- **My Bookings Drawer**: View, print, download calendar invite, resend to WhatsApp, or cancel appointments (cancelling releases the time slot immediately).
- **Clinic Staff Portal** (footer button): PIN-protected view (default demo PIN `1234` — change in `js/config.js`) with summary stats, search/filter, status updates, inquiry viewer, and **CSV export**.
- **Free OpenStreetMap Clinic Map**, **Before/After Care Guide**, **Practitioner Profiles**, **Patient Stories**, and **Searchable FAQ**.

## Quick Customization (1 File!)

Open [`js/config.js`](js/config.js) to update:
- `phoneDisplay`, `phoneRaw`, and `whatsappNumber` (digits only with country code, e.g. `97798XXXXXXXX`)
- `email`, `addressLine`, `landmark`, and `mapLat` / `mapLon`
- `homeZones` travel fees and arrival windows (NPR)
- `practitioners` names, credentials, bios, and availability
- `staffPin` (change `"1234"` to your private PIN)
- Optional `web3formsKey`: Get a free access key at [web3forms.com](https://web3forms.com), paste it into `js/config.js`, and every booking/inquiry will automatically email your inbox with zero server costs.

Treatment descriptions, prices (NPR), preparation guides, testimonials, and FAQs live in [`js/data.js`](js/data.js).

## Free Hosting on GitHub Pages

1. Push updates to the `main` branch of your GitHub repository.
2. GitHub Actions (`.github/workflows/deploy-pages.yml`) automatically deploys the site to GitHub Pages whenever you push.
3. Under **Settings → Pages**, make sure **Source** is set to **GitHub Actions**.
4. Your site is live free at `https://<your-username>.github.io/<repo-name>/` (and you can also connect a custom domain for free with automatic HTTPS).

## SEO Architecture & Maintenance

- **12 Dedicated Service Landing Pages** under `services/`
- **10 Evidence-Informed Health Blog Articles** under `blog/`
- **Trust & E-E-A-T Pages**: `about/`, `practitioners/`, `contact/`, `privacy-policy/`, `terms/`, `medical-disclaimer/`
- **Nepali Localized Version**: `ne/` and `ne/services/` with reciprocal `hreflang` tags
- **Technical SEO**: `sitemap.xml`, `robots.txt`, custom `404.html`, `site.webmanifest`, AVIF/WebP responsive images, JSON-LD structured data, and centralized [`seo.config.json`](seo.config.json)
- See [`SEO-MAINTENANCE.md`](SEO-MAINTENANCE.md) for adding new pages/articles, Google Search Console setup, GA4 connection, and Google Business Profile steps.

