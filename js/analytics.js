/**
 * Nirvana Physiotherapy — Privacy-Conscious Optional Google Analytics 4 (GA4)
 * --------------------------------------------------------------------------
 * - Disabled by default (zero external requests, zero cookies) until the owner
 *   sets a valid GA4 Measurement ID ("G-XXXXXXXXXX") in js/config.js.
 * - Respects browser Do Not Track preference.
 * - NEVER sends patient names, phone numbers, emails, addresses, symptoms, or
 *   medical notes to any analytics service.
 */
(() => {
  "use strict";

  const CFG = window.NIRVANA_CONFIG || {};
  const MEASUREMENT_ID = String(CFG.ga4MeasurementId || "").trim();
  const dnt = navigator.doNotTrack === "1" || window.doNotTrack === "1";
  const validId = /^G-[A-Z0-9]{6,}$/i.test(MEASUREMENT_ID);

  window.nirvanaTrack = function nirvanaTrack(eventName, params = {}) {
    if (!validId || dnt || typeof window.gtag !== "function") return;
    // Allowlist strictly non-sensitive metadata only
    const safe = {};
    if (params.care_mode) safe.care_mode = String(params.care_mode).slice(0, 32);
    if (params.service_category) safe.service_category = String(params.service_category).slice(0, 48);
    if (params.page_location_group) safe.page_location_group = String(params.page_location_group).slice(0, 64);
    if (params.link_type) safe.link_type = String(params.link_type).slice(0, 32);
    window.gtag("event", eventName, safe);
  };

  // Load gtag.js ONLY when Measurement ID is explicitly configured and DNT is off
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
    const link = e.target.closest("a[href]");
    if (!link) return;
    const href = link.getAttribute("href") || "";
    if (href.startsWith("tel:")) {
      window.nirvanaTrack("phone_click", {
        link_type: "tel",
        page_location_group: document.body.dataset.pageGroup || "site"
      });
    } else if (href.includes("wa.me/")) {
      window.nirvanaTrack("whatsapp_click", {
        link_type: "whatsapp",
        page_location_group: document.body.dataset.pageGroup || "site"
      });
    }
  });
})();
