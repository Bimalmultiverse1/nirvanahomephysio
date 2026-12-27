/**
 * Nirvana Physiotherapy — Privacy-Conscious Optional Google Analytics 4 (GA4)
 * --------------------------------------------------------------------------
 * - Disabled by default (zero external requests, zero cookies) until the owner
 *   sets a valid real GA4 Measurement ID (not placeholder "G-XXXXXXXXXX") in
 *   js/config.js.
 * - Respects browser Do Not Track preference.
 * - NEVER sends patient names, phone numbers, emails, addresses, symptoms, or
 *   medical notes to any analytics service.
 */
(() => {
  "use strict";

  const CFG = window.NIRVANA_CONFIG || {};
  const MEASUREMENT_ID = String(CFG.ga4MeasurementId || "").trim();
  const dnt = navigator.doNotTrack === "1" || window.doNotTrack === "1";
  const isPlaceholder = /^G-X+$/i.test(MEASUREMENT_ID);
  const validId = !isPlaceholder && /^G-[A-Z0-9]{6,}$/i.test(MEASUREMENT_ID);

  window.nirvanaTrack = function nirvanaTrack(eventName, params = {}) {
    if (!validId || dnt || typeof window.gtag !== "function") return;
    // Allowlist strictly non-sensitive metadata only
    const safe = {};
    if (params.care_mode) safe.care_mode = String(params.care_mode).slice(0, 32);
    if (params.service_category) safe.service_category = String(params.service_category).slice(0, 48);
    if (params.page_location_group) safe.page_location_group = String(params.page_location_group).slice(0, 64);
    if (params.link_type) safe.link_type = String(params.link_type).slice(0, 32);
    if (params.cta_location) safe.cta_location = String(params.cta_location).slice(0, 48);
    window.gtag("event", eventName, safe);
  };

  // Load gtag.js ONLY when a real Measurement ID is configured and DNT is off
  if (validId && !dnt) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function gtag() {
      window.dataLayer.push(arguments);
    };
    window.gtag("js", new Date());
    window.gtag("config", MEASUREMENT_ID, {
      anonymize_ip: true,
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });

    const script = document.createElement("script");
    script.async = true;
    script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(MEASUREMENT_ID)}`;
    document.head.appendChild(script);
  }

  // Delegated conversion listeners (safe non-PHI events only)
  document.addEventListener("click", (e) => {
    const pageGroup = document.body.dataset.pageGroup || "site";
    const link = e.target.closest("a[href]");
    if (link) {
      const href = link.getAttribute("href") || "";
      if (href.startsWith("tel:")) {
        window.nirvanaTrack("phone_click", {
          link_type: "tel",
          page_location_group: pageGroup
        });
        return;
      }
      if (href.includes("wa.me/")) {
        window.nirvanaTrack("whatsapp_click", {
          link_type: "whatsapp",
          page_location_group: pageGroup
        });
        return;
      }
      if (href.includes("home-visit-physiotherapy") || href.endsWith("#home-visits")) {
        window.nirvanaTrack("home_visit_click", {
          care_mode: "home",
          link_type: "home_visit_link",
          page_location_group: pageGroup
        });
      }
      if (href.endsWith("#booking")) {
        const ctaLoc = link.closest("header") ? "header"
          : link.closest(".mobile-nav") ? "mobile_nav"
          : link.closest(".content-sidebar") ? "sidebar"
          : link.closest(".hero, .page-hero") ? "hero"
          : "body";
        window.nirvanaTrack("appointment_cta_click", {
          link_type: "booking_anchor",
          cta_location: ctaLoc,
          page_location_group: pageGroup
        });
      }
      return;
    }

    const btn = e.target.closest("button");
    if (!btn) return;
    if (
      btn.id === "heroQuickBookBtn" ||
      btn.id === "finderBookBtn" ||
      btn.id === "modalBookClinicBtn" ||
      btn.hasAttribute("data-book-service") ||
      btn.hasAttribute("data-book-doc")
    ) {
      window.nirvanaTrack("appointment_cta_click", {
        link_type: "booking_button",
        cta_location: btn.id || "card",
        page_location_group: pageGroup
      });
    }
    if (
      btn.id === "zoneBookBtn" ||
      btn.id === "modalBookHomeBtn" ||
      btn.dataset.bookMode === "home" ||
      btn.dataset.heroMode === "home" ||
      btn.dataset.finderMode === "home"
    ) {
      window.nirvanaTrack("home_visit_click", {
        care_mode: "home",
        link_type: "home_visit_button",
        cta_location: btn.id || "toggle",
        page_location_group: pageGroup
      });
    }
  });
})();
