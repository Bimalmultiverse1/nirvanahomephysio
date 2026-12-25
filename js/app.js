/**
 * Nirvana Physiotherapy & Acupuncture — Application Logic
 * Zero-dependency Vanilla JS designed for 100% free GitHub Pages hosting.
 */
(() => {
  "use strict";

  const CFG = window.NIRVANA_CONFIG;
  const DATA = window.NIRVANA_DATA;
  const STORAGE_BOOKINGS = "nirvana_bookings_v1";
  const STORAGE_INQUIRIES = "nirvana_inquiries_v1";

  const state = {
    filterCategory: "all",
    rateMode: "clinic", // "clinic" | "home"
    finderConcernId: DATA.finderOptions.concerns[0].id,
    finderMode: "clinic",
    bookMode: "clinic",
    selectedSlot: "",
    activeGuide: "clinic",
    staffUnlocked: false,
    staffFilterStatus: "all",
    staffSearch: "",
    lastConfirmedBooking: null
  };

  // ---------- Helpers ----------
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatNPR(amount) {
    const num = Number(amount) || 0;
    return `${CFG.currencySymbol} ${num.toLocaleString("en-IN")}`;
  }

  function getService(id) {
    return DATA.services.find((s) => s.id === id) || DATA.services[0];
  }

  function getZone(id) {
    return CFG.homeZones.find((z) => z.id === id) || CFG.homeZones[0];
  }

  function getPractitionerName(id) {
    if (!id || id === "any") return "First Available Specialist";
    const p = CFG.practitioners.find((x) => x.id === id);
    return p ? p.name : "First Available Specialist";
  }

  function loadJSON(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  }

  function saveJSON(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      // Ignore storage quota errors gracefully
    }
  }

  function getBookings() {
    return loadJSON(STORAGE_BOOKINGS, []);
  }

  function saveBookings(list) {
    saveJSON(STORAGE_BOOKINGS, list);
    updateBookingsBadge();
  }

  function getInquiries() {
    return loadJSON(STORAGE_INQUIRIES, []);
  }

  function saveInquiries(list) {
    saveJSON(STORAGE_INQUIRIES, list);
  }

  let toastTimer = null;
  function showToast(msg) {
    const el = $("#toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 3200);
  }

  function todayISO() {
    const d = new Date();
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    return `${y}-${m}-${day}`;
  }

  function nextValidDateISO(mode) {
    const d = new Date();
    for (let i = 0; i < 7; i++) {
      const openDays = mode === "clinic" ? CFG.clinicOpenDays : CFG.homeOpenDays;
      if (openDays.includes(d.getDay())) {
        const y = d.getFullYear();
        const m = String(d.getMonth() + 1).padStart(2, "0");
        const day = String(d.getDate()).padStart(2, "0");
        return `${y}-${m}-${day}`;
      }
      d.setDate(d.getDate() + 1);
    }
    return todayISO();
  }

  function generateRef() {
    const yr = new Date().getFullYear();
    const num = Math.floor(1000 + Math.random() * 9000);
    return `NPA-${yr}-${num}`;
  }

  function formatReadableDate(iso) {
    if (!iso) return "—";
    const [y, m, d] = iso.split("-").map(Number);
    const dt = new Date(y, m - 1, d);
    return dt.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric", year: "numeric" });
  }

  function buildWhatsAppUrl(text) {
    return `https://wa.me/${CFG.whatsappNumber}?text=${encodeURIComponent(text)}`;
  }

  function buildBookingMessage(b) {
    const lines = [
      `Hello ${CFG.clinicName},`,
      `I would like to confirm my appointment:`,
      ``,
      `Ref: ${b.ref}`,
      `Care Mode: ${b.mode === "home" ? "Home Visit Service" : "Clinic Visit"}`,
      `Therapy: ${b.serviceTitle} (${b.duration} min)`,
      `Specialist: ${b.practitionerName}`,
      `Date & Time: ${formatReadableDate(b.date)} at ${b.time}`,
      `Patient: ${b.patientName} (${b.patientPhone})`
    ];
    if (b.mode === "home") {
      lines.push(`Area Zone: ${b.zoneName}`);
      lines.push(`Address: ${b.address}${b.landmark ? ` (Landmark: ${b.landmark})` : ""}`);
    }
    if (b.symptoms && b.symptoms.length) {
      lines.push(`Focus: ${b.symptoms.join(", ")}`);
    }
    lines.push(`Estimated Total: ${formatNPR(b.totalFee)}`);
    if (b.notes) lines.push(`Notes: ${b.notes}`);
    return lines.join("\n");
  }

  function downloadICS(b) {
    const [y, m, d] = b.date.split("-").map(Number);
    const match = b.time.match(/^(\d{1,2}):(\d{2})\s*(AM|PM)$/i);
    let hour = 9, minute = 0;
    if (match) {
      hour = parseInt(match[1], 10);
      minute = parseInt(match[2], 10);
      const ampm = match[3].toUpperCase();
      if (ampm === "PM" && hour !== 12) hour += 12;
      if (ampm === "AM" && hour === 12) hour = 0;
    }
    const start = new Date(y, m - 1, d, hour, minute, 0);
    const end = new Date(start.getTime() + (b.duration || 45) * 60000);
    const fmt = (dt) =>
      `${dt.getFullYear()}${String(dt.getMonth() + 1).padStart(2, "0")}${String(dt.getDate()).padStart(2, "0")}T${String(dt.getHours()).padStart(2, "0")}${String(dt.getMinutes()).padStart(2, "0")}00`;

    const loc = b.mode === "home"
      ? `${b.address}, ${b.zoneName}`
      : `${CFG.clinicName}, ${CFG.addressLine}`;
    const desc = `Ref: ${b.ref}\\nMode: ${b.mode === "home" ? "Home Visit" : "Clinic Visit"}\\nSpecialist: ${b.practitionerName}\\nFee: ${formatNPR(b.totalFee)}\\nPhone: ${CFG.phoneDisplay}`;

    const ics = [
      "BEGIN:VCALENDAR",
      "VERSION:2.0",
      "PRODID:-//Nirvana Physiotherapy//Booking//EN",
      "BEGIN:VEVENT",
      `UID:${b.ref}@nirvanaphysio.local`,
      `DTSTAMP:${fmt(new Date())}`,
      `DTSTART:${fmt(start)}`,
      `DTEND:${fmt(end)}`,
      `SUMMARY:${b.serviceTitle} — ${CFG.shortName}`,
      `LOCATION:${loc}`,
      `DESCRIPTION:${desc}`,
      "END:VEVENT",
      "END:VCALENDAR"
    ].join("\r\n");

    const blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${b.ref}-nirvana-appointment.ics`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    showToast("Calendar invite (.ics) downloaded.");
  }

  async function tryWeb3Forms(payload) {
    if (!CFG.web3formsKey) return { sent: false, reason: "no_key" };
    try {
      const res = await fetch("https://api.web3forms.com/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({
          access_key: CFG.web3formsKey,
          ...payload
        })
      });
      const json = await res.json();
      return { sent: Boolean(json && json.success), reason: json?.message || "" };
    } catch {
      return { sent: false, reason: "network" };
    }
  }

  // ---------- Modals ----------
  function openModal(id) {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeModal(el) {
    if (!el) return;
    el.classList.remove("open");
    if (!$$(".modal-backdrop.open").length) {
      document.body.style.overflow = "";
    }
  }

  function bindModals() {
    $$(".modal-backdrop").forEach((backdrop) => {
      backdrop.addEventListener("click", (e) => {
        if (e.target === backdrop) closeModal(backdrop);
      });
    });
    $$("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", () => closeModal(btn.closest(".modal-backdrop")));
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        $$(".modal-backdrop.open").forEach(closeModal);
      }
    });
  }

  // ---------- Header & Mobile Nav ----------
  function initHeader() {
    const header = $("#siteHeader");
    const onScroll = () => header.classList.toggle("scrolled", window.scrollY > 14);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    const toggle = $("#menuToggle");
    const mobileNav = $("#mobileNav");
    toggle.addEventListener("click", () => {
      const open = mobileNav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
      document.body.style.overflow = open ? "hidden" : "";
    });
    $$("a", mobileNav).forEach((a) => {
      a.addEventListener("click", () => {
        mobileNav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
      });
    });

    $("#openBookingsBtn").addEventListener("click", openMyBookings);
    $("#mobileBookingsBtn").addEventListener("click", () => {
      mobileNav.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
      openMyBookings();
    });
  }

  function updateBookingsBadge() {
    const active = getBookings().filter((b) => b.status !== "cancelled").length;
    const badge = $("#bookingsBadge");
    if (!badge) return;
    badge.textContent = active > 0 ? String(active) : "";
    badge.setAttribute("data-zero", active > 0 ? "false" : "true");
  }

  // ---------- Hero Care Mode Toggle ----------
  function initHero() {
    let heroMode = "clinic";
    const detail = $("#heroCareDetail");
    const buttons = $$("[data-hero-mode]");
    const updateHero = () => {
      const minPrice = Math.min(
        ...DATA.services.map((s) => (heroMode === "clinic" ? s.clinicPrice : s.homePrice))
      );
      detail.innerHTML =
        heroMode === "clinic"
          ? `${esc(CFG.addressShort || "Gangabu, near Chiya Tantra")} · Starting <strong>${formatNPR(minPrice)}</strong>`
          : `Home visit kit · Starting <strong>${formatNPR(minPrice)}</strong> + travel`;
    };
    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        heroMode = btn.dataset.heroMode;
        buttons.forEach((b) => b.classList.toggle("active", b === btn));
        updateHero();
      });
    });
    $("#heroQuickBookBtn").addEventListener("click", () => {
      prefillBooking({ mode: heroMode });
    });
    updateHero();
  }

  // ---------- Treatments Section ----------
  function pictureMarkup(jpgPath, alt, width, height, lazy = true) {
    const stem = String(jpgPath || "").replace(/\.jpg$/i, "");
    const isHero = stem.includes("hero-sanctuary");
    const smW = isHero ? 640 : 480;
    const fullW = isHero ? 1200 : 960;
    const loadingAttr = lazy ? 'loading="lazy" decoding="async"' : 'fetchpriority="high" decoding="async"';
    return `<picture>
      <source type="image/avif" srcset="${esc(stem)}.avif">
      <source type="image/webp" srcset="${esc(stem)}-${smW}w.webp ${smW}w, ${esc(stem)}.webp ${fullW}w" sizes="(max-width: 680px) 100vw, (max-width: 1024px) 50vw, 33vw">
      <img src="${esc(jpgPath)}" alt="${esc(alt)}" width="${width}" height="${height}" ${loadingAttr}>
    </picture>`;
  }

  function renderServices() {
    const grid = $("#servicesGrid");
    const list = DATA.services.filter((s) =>
      state.filterCategory === "all" ? true : s.category === state.filterCategory
    );
    grid.innerHTML = list
      .map((s) => {
        const price = state.rateMode === "clinic" ? s.clinicPrice : s.homePrice;
        const rateLabel = state.rateMode === "clinic" ? "At Clinic" : "Home Visit (+ travel)";
        const isHeroImg = s.image.includes("hero-sanctuary");
        const w = isHeroImg ? 1344 : 960;
        const h = isHeroImg ? 756 : 720;
        const alt = s.imageAlt || s.title;
        return `
          <article class="service-card">
            <div class="service-media">
              ${pictureMarkup(s.image, alt, w, h, true)}
            </div>
            <div class="service-body">
              <div class="service-meta-line">
                <span>${esc(s.categoryLabel)}</span>
                <span class="service-duration">${s.duration} min</span>
              </div>
              <h3>${s.pageUrl ? `<a href="${esc(s.pageUrl)}">${esc(s.title)}</a>` : esc(s.title)}</h3>
              <p>${esc(s.subtitle)}</p>
              <div class="service-footer">
                <div class="service-price">
                  <strong>${formatNPR(price)}</strong>
                  <span>${rateLabel}</span>
                </div>
                <div class="service-actions">
                  <button type="button" class="btn btn-ghost btn-sm" data-detail-id="${esc(s.id)}">Details</button>
                  <button type="button" class="btn btn-primary btn-sm" data-book-service="${esc(s.id)}">Book</button>
                </div>
              </div>
            </div>
          </article>`;
      })
      .join("");

    $$("[data-detail-id]", grid).forEach((btn) => {
      btn.addEventListener("click", () => openServiceDetail(btn.dataset.detailId));
    });
    $$("[data-book-service]", grid).forEach((btn) => {
      btn.addEventListener("click", () =>
        prefillBooking({ serviceId: btn.dataset.bookService, mode: state.rateMode })
      );
    });
  }

  function initTreatments() {
    $$("[data-filter]").forEach((tab) => {
      tab.addEventListener("click", () => {
        state.filterCategory = tab.dataset.filter;
        $$("[data-filter]").forEach((t) => {
          const active = t === tab;
          t.classList.toggle("active", active);
          t.setAttribute("aria-selected", String(active));
        });
        renderServices();
      });
    });

    $$("[data-rate-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.rateMode = btn.dataset.rateMode;
        $$("[data-rate-mode]").forEach((b) => b.classList.toggle("active", b === btn));
        renderServices();
      });
    });

    renderServices();
  }

  function openServiceDetail(id) {
    const s = getService(id);
    $("#serviceModalCategory").textContent = `${s.categoryLabel} · ${s.duration} minutes`;
    $("#serviceModalTitle").textContent = s.title;
    const isHeroImg = s.image.includes("hero-sanctuary");
    $("#serviceModalBody").innerHTML = `
      <div class="modal-photo">
        ${pictureMarkup(s.image, s.imageAlt || s.title, isHeroImg ? 1344 : 960, isHeroImg ? 756 : 720, true)}
      </div>
      <p style="color:var(--ink-muted);">${esc(s.summary)}</p>
      <div>
        <strong style="font-size:0.84rem;text-transform:uppercase;letter-spacing:0.08em;color:var(--sage);">Key Benefits</strong>
        <ul class="detail-list" style="margin-top:0.45rem;">
          ${s.benefits.map((b) => `<li>${esc(b)}</li>`).join("")}
        </ul>
      </div>
      <div class="receipt-box">
        <div class="receipt-row"><span>Session Flow</span><strong>${esc(s.flow)}</strong></div>
        <div class="receipt-row"><span>Clinic Visit Rate</span><strong>${formatNPR(s.clinicPrice)}</strong></div>
        <div class="receipt-row"><span>Home Visit Rate</span><strong>${formatNPR(s.homePrice)} + area travel</strong></div>
      </div>
      <p style="font-size:0.84rem;color:var(--ink-subtle);"><strong>Good to know:</strong> ${esc(s.caution)}</p>
      ${s.pageUrl ? `<p style="font-size:0.88rem;"><a href="${esc(s.pageUrl)}" style="color:var(--sage);font-weight:600;text-decoration:underline;">Read full clinical guide &amp; FAQs →</a></p>` : ""}
      <div class="confirm-actions">
        <button type="button" class="btn btn-primary" id="modalBookClinicBtn">Book Clinic Visit</button>
        <button type="button" class="btn btn-secondary" id="modalBookHomeBtn">Book Home Visit</button>
      </div>`;
    $("#modalBookClinicBtn").addEventListener("click", () => {
      closeModal($("#serviceModal"));
      prefillBooking({ serviceId: s.id, mode: "clinic", practitionerId: s.practitionerId });
    });
    $("#modalBookHomeBtn").addEventListener("click", () => {
      closeModal($("#serviceModal"));
      prefillBooking({ serviceId: s.id, mode: "home", practitionerId: s.practitionerId });
    });
    openModal("serviceModal");
  }

  // ---------- Therapy Finder ----------
  function renderFinderResult() {
    const c = DATA.finderOptions.concerns.find((x) => x.id === state.finderConcernId) || DATA.finderOptions.concerns[0];
    const rec = getService(c.recId);
    const alt = getService(c.altId);
    const price = state.finderMode === "clinic" ? rec.clinicPrice : rec.homePrice;
    const label = state.finderMode === "clinic" ? "Clinic Visit" : "Home Visit (+ travel)";

    $("#finderResult").innerHTML = `
      <span class="finder-result-label">Recommended Starting Session</span>
      <h3>${esc(rec.title)}</h3>
      <p>${esc(c.note)}</p>
      <div class="finder-meta">
        <div><strong>${formatNPR(price)}</strong><span>${label} · ${rec.duration} min</span></div>
        <div><strong>${esc(c.sessions)}</strong><span>Typical care plan</span></div>
      </div>
      <p style="font-size:0.84rem;color:var(--ink-subtle);">Often paired with: <strong>${esc(alt.title)}</strong></p>
      <button type="button" class="btn btn-primary btn-block" id="finderBookBtn">Book Recommended Session</button>`;

    $("#finderBookBtn").addEventListener("click", () => {
      prefillBooking({ serviceId: rec.id, mode: state.finderMode, practitionerId: rec.practitionerId });
    });
  }

  function initFinder() {
    const wrap = $("#finderConcerns");
    wrap.innerHTML = DATA.finderOptions.concerns
      .map(
        (c) =>
          `<button type="button" class="finder-choice ${c.id === state.finderConcernId ? "selected" : ""}" data-concern-id="${esc(c.id)}">${esc(c.label)}</button>`
      )
      .join("");

    $$("[data-concern-id]", wrap).forEach((btn) => {
      btn.addEventListener("click", () => {
        state.finderConcernId = btn.dataset.concernId;
        $$("[data-concern-id]", wrap).forEach((b) => b.classList.toggle("selected", b === btn));
        renderFinderResult();
      });
    });

    $$("[data-finder-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.finderMode = btn.dataset.finderMode;
        $$("[data-finder-mode]").forEach((b) => b.classList.toggle("active", b === btn));
        renderFinderResult();
      });
    });

    renderFinderResult();
  }

  // ---------- Home Coverage Checker ----------
  function initCoverageChecker() {
    const select = $("#zoneCheckerSelect");
    select.innerHTML = CFG.homeZones
      .map((z) => `<option value="${esc(z.id)}">${esc(z.name)}</option>`)
      .join("");

    const update = () => {
      const z = getZone(select.value);
      $("#coverageResult").innerHTML = `
        <div class="coverage-stats">
          <div><strong>${formatNPR(z.fee)}</strong><span>Round-trip travel fee</span></div>
          <div><strong>${esc(z.eta)}</strong><span>Est. arrival window</span></div>
          <div><strong>${z.sameDay ? "Open Today" : "Next Day"}</strong><span>Availability</span></div>
        </div>
        <button type="button" class="btn btn-primary btn-sm" id="zoneBookBtn">Book in This Area</button>`;
      $("#zoneBookBtn").addEventListener("click", () => {
        prefillBooking({ mode: "home", zoneId: z.id });
      });
    };

    select.addEventListener("change", update);
    update();
  }

  // ---------- Booking System ----------
  function populateBookingSelects() {
    const svcSelect = $("#bookingService");
    const groups = [
      { key: "physiotherapy", label: "Physiotherapy" },
      { key: "acupuncture", label: "Acupuncture" },
      { key: "cupping", label: "Cupping Therapy" },
      { key: "combo", label: "Integrated Packages" }
    ];
    svcSelect.innerHTML = groups
      .map((g) => {
        const items = DATA.services.filter((s) => s.category === g.key);
        return `<optgroup label="${g.label}">${items
          .map((s) => `<option value="${esc(s.id)}">${esc(s.title)}</option>`)
          .join("")}</optgroup>`;
      })
      .join("");

    const pSelect = $("#bookingPractitioner");
    pSelect.innerHTML =
      `<option value="any">First Available Specialist</option>` +
      CFG.practitioners
        .map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`)
        .join("");

    const zSelect = $("#bookingZone");
    zSelect.innerHTML = CFG.homeZones
      .map((z) => `<option value="${esc(z.id)}">${esc(z.name)} (+${formatNPR(z.fee)})</option>`)
      .join("");
  }

  function renderTimeSlots() {
    const dateVal = $("#bookingDate").value;
    const container = $("#slotsContainer");
    const dateHint = $("#dateHint");
    if (!dateVal) {
      container.innerHTML = "";
      return;
    }

    const [y, m, d] = dateVal.split("-").map(Number);
    const dayOfWeek = new Date(y, m - 1, d).getDay();
    const openDays = state.bookMode === "clinic" ? CFG.clinicOpenDays : CFG.homeOpenDays;

    if (!openDays.includes(dayOfWeek)) {
      state.selectedSlot = "";
      $("#selectedSlotDisplay").value = "";
      dateHint.textContent = "Clinic is closed on Saturdays — switch to Home Visit for emergency care or pick Sun–Fri.";
      container.innerHTML = `<p style="font-size:0.88rem;color:var(--clay);background:var(--clay-soft);padding:0.75rem 1rem;border-radius:var(--r-sm);">No clinic slots on Saturday. Please pick another date or switch to Home Visit Service.</p>`;
      updateSummary();
      return;
    }

    dateHint.textContent = "Clinic open Sun–Fri. Home visits available daily including Saturday.";

    const booked = getBookings()
      .filter((b) => b.status !== "cancelled" && b.date === dateVal && b.mode === state.bookMode)
      .map((b) => b.time);

    if (booked.includes(state.selectedSlot)) {
      state.selectedSlot = "";
      $("#selectedSlotDisplay").value = "";
    }

    container.innerHTML = CFG.timeSlots
      .map(
        (g) => `
        <div>
          <div class="slot-group-label">${esc(g.group)}</div>
          <div class="slot-grid">
            ${g.slots
              .map((slot) => {
                const taken = booked.includes(slot);
                const selected = state.selectedSlot === slot;
                return `<button type="button" class="slot-btn ${selected ? "selected" : ""}" data-slot="${esc(slot)}" ${taken ? "disabled" : ""} title="${taken ? "Already reserved" : "Available"}">${esc(slot)}</button>`;
              })
              .join("")}
          </div>
        </div>`
      )
      .join("");

    $$("[data-slot]", container).forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedSlot = btn.dataset.slot;
        $("#selectedSlotDisplay").value = state.selectedSlot;
        $$("[data-slot]", container).forEach((b) => b.classList.toggle("selected", b === btn));
        updateSummary();
      });
    });

    updateSummary();
  }

  function setBookMode(mode) {
    state.bookMode = mode;
    $$("[data-book-mode]").forEach((card) => {
      const active = card.dataset.bookMode === mode;
      card.classList.toggle("active", active);
      card.setAttribute("aria-pressed", String(active));
    });
    const homeFields = $("#homeAddressFields");
    homeFields.hidden = mode !== "home";
    const dateInput = $("#bookingDate");
    if (!dateInput.value) dateInput.value = nextValidDateISO(mode);
    renderTimeSlots();
    updateSummary();
  }

  function updateSummary() {
    const svc = getService($("#bookingService").value);
    const baseFee = state.bookMode === "clinic" ? svc.clinicPrice : svc.homePrice;
    const travelFee = state.bookMode === "home" ? getZone($("#bookingZone").value).fee : 0;
    const total = baseFee + travelFee;

    $("#sumMode").textContent = state.bookMode === "home" ? "Home Visit Service" : "Clinic Visit";
    $("#sumService").textContent = svc.title;
    $("#sumDuration").textContent = `${svc.duration} min`;
    $("#sumPractitioner").textContent = getPractitionerName($("#bookingPractitioner").value);
    const dt = $("#bookingDate").value;
    $("#sumDateTime").textContent = dt && state.selectedSlot ? `${formatReadableDate(dt)} · ${state.selectedSlot}` : "Select slot";
    $("#sumBaseFee").textContent = formatNPR(baseFee);
    $("#sumTravelRow").hidden = state.bookMode !== "home";
    $("#sumTravelFee").textContent = formatNPR(travelFee);
    $("#sumTotal").textContent = formatNPR(total);
    $("#sumPaymentNote").textContent = CFG.paymentNote;
  }

  function prefillBooking({ serviceId, mode, practitionerId, zoneId } = {}) {
    if (serviceId) $("#bookingService").value = serviceId;
    if (practitionerId) $("#bookingPractitioner").value = practitionerId;
    if (zoneId) $("#bookingZone").value = zoneId;
    if (mode) setBookMode(mode);
    else updateSummary();
    $("#booking").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function initBooking() {
    populateBookingSelects();
    const dateInput = $("#bookingDate");
    dateInput.min = todayISO();
    dateInput.value = nextValidDateISO("clinic");

    $$("[data-book-mode]").forEach((btn) => {
      btn.addEventListener("click", () => setBookMode(btn.dataset.bookMode));
    });
    $("#bookingService").addEventListener("change", updateSummary);
    $("#bookingPractitioner").addEventListener("change", updateSummary);
    $("#bookingZone").addEventListener("change", updateSummary);
    dateInput.addEventListener("change", renderTimeSlots);

    $$(".symptom-chip").forEach((chip) => {
      chip.addEventListener("click", () => chip.classList.toggle("active"));
    });

    setBookMode("clinic");

    $("#bookingForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const errEl = $("#bookingError");
      errEl.classList.remove("show");

      const dateVal = dateInput.value;
      const patientName = $("#patientName").value.trim();
      const patientPhone = $("#patientPhone").value.trim();
      const patientEmail = $("#patientEmail").value.trim();
      const patientAge = $("#patientAge").value.trim();
      const address = $("#patientAddress").value.trim();
      const landmark = $("#patientLandmark").value.trim();
      const notes = $("#patientNotes").value.trim();

      if (!dateVal || !state.selectedSlot) {
        errEl.textContent = "Please choose an appointment date and an available time slot.";
        errEl.classList.add("show");
        return;
      }
      if (!patientName || !patientPhone) {
        errEl.textContent = "Please enter your full name and phone or WhatsApp number.";
        errEl.classList.add("show");
        return;
      }
      if (state.bookMode === "home" && !address) {
        errEl.textContent = "Please enter your street/tole address for the home visit.";
        errEl.classList.add("show");
        $("#patientAddress").focus();
        return;
      }

      const svc = getService($("#bookingService").value);
      const zone = getZone($("#bookingZone").value);
      const baseFee = state.bookMode === "clinic" ? svc.clinicPrice : svc.homePrice;
      const travelFee = state.bookMode === "home" ? zone.fee : 0;
      const symptoms = $$(".symptom-chip.active").map((c) => c.textContent.trim());

      const booking = {
        ref: generateRef(),
        createdAt: new Date().toISOString(),
        status: "confirmed",
        mode: state.bookMode,
        serviceId: svc.id,
        serviceTitle: svc.title,
        duration: svc.duration,
        practitionerId: $("#bookingPractitioner").value,
        practitionerName: getPractitionerName($("#bookingPractitioner").value),
        date: dateVal,
        time: state.selectedSlot,
        patientName,
        patientPhone,
        patientEmail,
        patientAge,
        zoneId: state.bookMode === "home" ? zone.id : "",
        zoneName: state.bookMode === "home" ? zone.name : "",
        address: state.bookMode === "home" ? address : "",
        landmark: state.bookMode === "home" ? landmark : "",
        symptoms,
        notes,
        baseFee,
        travelFee,
        totalFee: baseFee + travelFee
      };

      const btn = $("#submitBookingBtn");
      btn.disabled = true;
      btn.textContent = "Reserving...";

      const all = getBookings();
      all.unshift(booking);
      saveBookings(all);
      if (typeof window.nirvanaTrack === "function") {
        window.nirvanaTrack("booking_submitted", {
          care_mode: booking.mode,
          service_category: svc.category,
          page_location_group: "homepage"
        });
      }

      const web3Res = await tryWeb3Forms({
        subject: `New Nirvana Booking ${booking.ref} — ${booking.serviceTitle}`,
        from_name: booking.patientName,
        message: buildBookingMessage(booking)
      });

      btn.disabled = false;
      btn.textContent = "Confirm & Reserve Appointment";
      state.selectedSlot = "";
      $("#selectedSlotDisplay").value = "";
      renderTimeSlots();

      openConfirmation(booking, web3Res.sent);
      e.target.reset();
      dateInput.value = nextValidDateISO(state.bookMode);
      $$(".symptom-chip.active").forEach((c) => c.classList.remove("active"));
      renderTimeSlots();
    });
  }

  function openConfirmation(b, emailSent) {
    state.lastConfirmedBooking = b;
    const msg = buildBookingMessage(b);
    $("#receiptPrintArea").innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border-strong);padding-bottom:0.65rem;margin-bottom:0.35rem;">
        <strong style="font-family:var(--font-display);font-size:1.15rem;">${esc(CFG.clinicName)}</strong>
        <span class="ref-code">${esc(b.ref)}</span>
      </div>
      <div class="receipt-row"><span>Care Mode</span><strong>${b.mode === "home" ? "Home Visit Service" : "Clinic Visit"}</strong></div>
      <div class="receipt-row"><span>Therapy</span><strong>${esc(b.serviceTitle)} (${b.duration} min)</strong></div>
      <div class="receipt-row"><span>Specialist</span><strong>${esc(b.practitionerName)}</strong></div>
      <div class="receipt-row"><span>Date &amp; Time</span><strong>${esc(formatReadableDate(b.date))} · ${esc(b.time)}</strong></div>
      <div class="receipt-row"><span>Patient</span><strong>${esc(b.patientName)} (${esc(b.patientPhone)})</strong></div>
      ${b.mode === "home" ? `<div class="receipt-row"><span>Home Address</span><strong>${esc(b.address)}${b.landmark ? `, ${esc(b.landmark)}` : ""}</strong></div>` : ""}
      ${b.symptoms.length ? `<div class="receipt-row"><span>Focus</span><strong>${esc(b.symptoms.join(", "))}</strong></div>` : ""}
      <div class="receipt-row" style="border-top:1px solid var(--border-strong);padding-top:0.5rem;margin-top:0.2rem;">
        <span>Estimated Total</span><strong style="color:var(--sage);font-size:1.1rem;">${formatNPR(b.totalFee)}</strong>
      </div>
      <div style="font-size:0.78rem;color:var(--ink-subtle);margin-top:0.2rem;">${esc(CFG.paymentNote)}</div>`;

    $("#confirmDispatchNote").textContent = emailSent
      ? "A copy was sent to the clinic automatically. You can also message us on WhatsApp or save this invite to your calendar."
      : "Your slot is saved locally with a receipt. Tap WhatsApp or Email below to send your reservation straight to the clinic team.";

    $("#confirmWhatsappBtn").href = buildWhatsAppUrl(msg);
    $("#confirmEmailBtn").href = `mailto:${CFG.email}?subject=${encodeURIComponent(`Booking ${b.ref} — ${b.serviceTitle}`)}&body=${encodeURIComponent(msg)}`;
    $("#confirmIcsBtn").onclick = () => downloadICS(b);
    $("#confirmPrintBtn").onclick = () => window.print();
    $("#confirmViewMineBtn").onclick = () => {
      closeModal($("#confirmModal"));
      openMyBookings();
    };

    openModal("confirmModal");
  }

  // ---------- My Bookings Modal ----------
  function openMyBookings() {
    const body = $("#myBookingsBody");
    const list = getBookings();
    if (!list.length) {
      body.innerHTML = `
        <div style="text-align:center;padding:2rem 1rem;color:var(--ink-muted);">
          <p style="margin-bottom:1rem;">You do not have any saved appointments on this device yet.</p>
          <a href="#booking" class="btn btn-primary btn-sm" id="emptyBookNowBtn">Book Your First Session</a>
        </div>`;
      $("#emptyBookNowBtn").addEventListener("click", () => closeModal($("#bookingsModal")));
      openModal("bookingsModal");
      return;
    }

    body.innerHTML = list
      .map(
        (b) => `
      <div class="booking-item">
        <div class="booking-item-top">
          <span class="ref-code">${esc(b.ref)}</span>
          <span class="status-pill status-${esc(b.status)}">${esc(b.status)}</span>
        </div>
        <div class="booking-item-meta">
          <strong>${esc(b.serviceTitle)} · ${b.mode === "home" ? "Home Visit" : "Clinic Visit"}</strong>
          <span>${esc(formatReadableDate(b.date))} at ${esc(b.time)} · ${esc(b.practitionerName)}</span>
          <span>Patient: ${esc(b.patientName)} (${esc(b.patientPhone)}) · Total: ${formatNPR(b.totalFee)}</span>
          ${b.mode === "home" ? `<span>Address: ${esc(b.address)}</span>` : ""}
        </div>
        <div class="booking-item-actions">
          <a class="btn btn-whatsapp btn-sm" href="${buildWhatsAppUrl(buildBookingMessage(b))}" target="_blank" rel="noopener">WhatsApp</a>
          <button type="button" class="btn btn-secondary btn-sm" data-ics-ref="${esc(b.ref)}">.ics Calendar</button>
          <button type="button" class="btn btn-secondary btn-sm" data-receipt-ref="${esc(b.ref)}">Receipt</button>
          ${b.status !== "cancelled" && b.status !== "completed" ? `<button type="button" class="btn btn-ghost btn-sm" style="color:var(--err-ink);" data-cancel-ref="${esc(b.ref)}">Cancel</button>` : ""}
        </div>
      </div>`
      )
      .join("");

    $$("[data-ics-ref]", body).forEach((btn) => {
      btn.addEventListener("click", () => {
        const b = getBookings().find((x) => x.ref === btn.dataset.icsRef);
        if (b) downloadICS(b);
      });
    });
    $$("[data-receipt-ref]", body).forEach((btn) => {
      btn.addEventListener("click", () => {
        const b = getBookings().find((x) => x.ref === btn.dataset.receiptRef);
        if (b) {
          closeModal($("#bookingsModal"));
          openConfirmation(b, false);
        }
      });
    });
    $$("[data-cancel-ref]", body).forEach((btn) => {
      btn.addEventListener("click", () => {
        const all = getBookings();
        const target = all.find((x) => x.ref === btn.dataset.cancelRef);
        if (target) {
          target.status = "cancelled";
          saveBookings(all);
          renderTimeSlots();
          showToast(`Booking ${target.ref} cancelled. Time slot released.`);
          openMyBookings();
        }
      });
    });

    openModal("bookingsModal");
  }

  // ---------- Care Guide Tabs ----------
  function renderGuide() {
    const g = DATA.guides[state.activeGuide];
    $("#guidePanel").innerHTML = `
      <div class="guide-panel-head">
        <h3>${esc(g.title)}</h3>
        <p>${esc(g.intro)}</p>
      </div>
      <div class="guide-steps">
        ${g.steps
          .map(
            (st, i) => `
          <div class="guide-step">
            <span style="font-size:0.75rem;font-weight:700;color:var(--clay);letter-spacing:0.1em;">0${i + 1}</span>
            <strong>${esc(st.label)}</strong>
            <p>${esc(st.detail)}</p>
          </div>`
          )
          .join("")}
      </div>`;
  }

  function initGuides() {
    $$("[data-guide]").forEach((tab) => {
      tab.addEventListener("click", () => {
        state.activeGuide = tab.dataset.guide;
        $$("[data-guide]").forEach((t) => {
          const active = t === tab;
          t.classList.toggle("active", active);
          t.setAttribute("aria-selected", String(active));
        });
        renderGuide();
      });
    });
    renderGuide();
  }

  // ---------- Team & Stories ----------
  function initTeamAndStories() {
    $("#teamGrid").innerHTML = CFG.practitioners
      .map((p) => {
        const phoneLinks = (p.phones || [])
          .map(
            (ph) =>
              `<a href="tel:${esc(ph.raw)}">${esc(ph.number)}</a>${ph.whatsapp ? ` <span style="color:var(--sage);font-size:0.76rem;font-weight:600;">(WhatsApp)</span>` : ""}`
          )
          .join(" · ");
        const waBtn = (p.phones || []).find((ph) => ph.whatsapp)
          ? `<a class="btn btn-whatsapp btn-sm" href="${buildWhatsAppUrl(`Hello ${p.name}, I would like to ask about an appointment at ${CFG.clinicName}.`)}" target="_blank" rel="noopener">WhatsApp</a>`
          : "";
        return `
      <article class="team-card">
        <div class="team-monogram" aria-hidden="true">${esc(p.initials || "NP")}</div>
        <div class="team-body">
          <span class="team-role">${esc(p.role)}</span>
          <h3>${esc(p.name)}</h3>
          <p>${esc(p.bio)}</p>
          <div class="team-meta">
            <span><strong>Direct:</strong> ${phoneLinks}</span>
            <span><strong>Languages:</strong> ${esc(p.languages)}</span>
            <span><strong>Service:</strong> ${esc(p.availability)}</span>
          </div>
          <div class="team-actions">
            <button type="button" class="btn btn-primary btn-sm" data-book-doc="${esc(p.id)}">Book Appointment</button>
            ${waBtn}
          </div>
        </div>
      </article>`;
      })
      .join("");

    $$("[data-book-doc]").forEach((btn) => {
      btn.addEventListener("click", () => prefillBooking({ practitionerId: btn.dataset.bookDoc }));
    });

    $("#storiesGrid").innerHTML = DATA.testimonials
      .map(
        (t) => `
      <article class="story-card">
        <p class="story-quote">“${esc(t.quote)}”</p>
        <div class="story-author">
          <div>
            <strong>${esc(t.name)}</strong>
            <span>${esc(t.meta)}</span>
          </div>
          <span class="story-tag">${esc(t.therapy)}</span>
        </div>
      </article>`
      )
      .join("");
  }

  // ---------- FAQ ----------
  function renderFaqs(query = "") {
    const q = query.trim().toLowerCase();
    const list = DATA.faqs.filter(
      (f) => !q || f.q.toLowerCase().includes(q) || f.a.toLowerCase().includes(q) || f.category.toLowerCase().includes(q)
    );
    const wrap = $("#faqList");
    if (!list.length) {
      wrap.innerHTML = `<p style="text-align:center;color:var(--ink-subtle);padding:1.5rem;">No matching questions. Try messaging us directly on WhatsApp.</p>`;
      return;
    }
    wrap.innerHTML = list
      .map(
        (f, i) => `
      <div class="faq-item ${i === 0 && !q ? "open" : ""}">
        <button type="button" class="faq-q" aria-expanded="${i === 0 && !q ? "true" : "false"}">
          <span>${esc(f.q)}</span>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
            <line x1="12" y1="5" x2="12" y2="19"/>
            <line x1="5" y1="12" x2="19" y2="12"/>
          </svg>
        </button>
        <div class="faq-a">${esc(f.a)}</div>
      </div>`
      )
      .join("");

    $$(".faq-q", wrap).forEach((btn) => {
      btn.addEventListener("click", () => {
        const item = btn.closest(".faq-item");
        const isOpen = item.classList.toggle("open");
        btn.setAttribute("aria-expanded", String(isOpen));
      });
    });
  }

  function initFaqs() {
    renderFaqs();
    $("#faqSearchInput").addEventListener("input", (e) => renderFaqs(e.target.value));
  }

  // ---------- Contact & Free Map ----------
  function initContact() {
    $("#contactDetails").innerHTML = `
      <div class="contact-row">
        <span>Clinic Address</span>
        <strong>${esc(CFG.addressLine)}</strong>
      </div>
      <div class="contact-row">
        <span>Dr. Bimal Poudel</span>
        <div>
          <a href="tel:+9779763992967">9763992967</a> ·
          <a href="tel:+9779810393907">9810393907</a>
          <span style="font-size:0.82rem;color:var(--sage);font-weight:600;margin-left:0.25rem;">(WhatsApp)</span>
        </div>
      </div>
      <div class="contact-row">
        <span>Dr. Binod Poudel</span>
        <a href="tel:+9779844462725">9844462725</a>
      </div>
      <div class="contact-row">
        <span>Email</span>
        <a href="mailto:${esc(CFG.email)}">${esc(CFG.email)}</a>
      </div>
      <div class="contact-row">
        <span>Hours</span>
        <strong>${esc(CFG.hoursLabel)}</strong>
      </div>`;

    const bbox = `${CFG.mapLon - 0.012}%2C${CFG.mapLat - 0.008}%2C${CFG.mapLon + 0.012}%2C${CFG.mapLat + 0.008}`;
    $("#clinicMapFrame").src = `https://www.openstreetmap.org/export/embed.html?bbox=${bbox}&layer=mapnik&marker=${CFG.mapLat}%2C${CFG.mapLon}`;

    const waGreeting = buildWhatsAppUrl(`Hello ${CFG.clinicName}, I would like to ask about physiotherapy, acupuncture, naturopathy, cupping, or home visit availability.`);
    $("#waFloatBtn").href = waGreeting;
    $("#contactWhatsappLink").href = waGreeting;

    $("#footerContactList").innerHTML = `
      <li>${esc(CFG.addressLine)}</li>
      <li>Dr. Bimal: <a href="tel:+9779763992967">9763992967</a> / <a href="tel:+9779810393907">9810393907</a></li>
      <li>Dr. Binod: <a href="tel:+9779844462725">9844462725</a></li>
      <li><a href="mailto:${esc(CFG.email)}">${esc(CFG.email)}</a></li>
      <li>${esc(CFG.hoursLabel)}</li>`;

    $("#yearNow").textContent = String(new Date().getFullYear());

    $("#contactForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const err = $("#contactError");
      const ok = $("#contactSuccessMsg");
      err.classList.remove("show");
      ok.hidden = true;

      const name = $("#contactName").value.trim();
      const contact = $("#contactPhone").value.trim();
      const message = $("#contactMessage").value.trim();

      if (!name || !contact || !message) {
        err.textContent = "Please fill out your name, phone or email, and message.";
        err.classList.add("show");
        return;
      }

      const inquiry = {
        id: `INQ-${Date.now().toString().slice(-5)}`,
        createdAt: new Date().toISOString(),
        name,
        contact,
        message
      };
      const all = getInquiries();
      all.unshift(inquiry);
      saveInquiries(all);
      if (typeof window.nirvanaTrack === "function") {
        window.nirvanaTrack("contact_form_submitted", {
          page_location_group: "homepage"
        });
      }

      const res = await tryWeb3Forms({
        subject: `Nirvana Inquiry from ${name}`,
        from_name: name,
        message: `Contact: ${contact}\n\n${message}`
      });

      ok.hidden = false;
      ok.innerHTML = res.sent
        ? "Thank you — your message was delivered to our clinic team."
        : `Message saved! For the fastest reply, tap <strong>Chat on WhatsApp</strong> or email <a href="mailto:${esc(CFG.email)}" style="color:var(--sage);text-decoration:underline;">${esc(CFG.email)}</a>.`;
      showToast("Message received. Thank you!");
      e.target.reset();
    });
  }

  // ---------- Staff Portal ----------
  function exportBookingsCSV() {
    const list = getBookings();
    const header = ["Ref", "Status", "Mode", "Service", "Date", "Time", "Specialist", "Patient", "Phone", "Zone", "Address", "TotalNPR", "Notes"];
    const rows = list.map((b) =>
      [b.ref, b.status, b.mode, b.serviceTitle, b.date, b.time, b.practitionerName, b.patientName, b.patientPhone, b.zoneName, b.address, b.totalFee, b.notes]
        .map((val) => `"${String(val ?? "").replace(/"/g, '""')}"`)
        .join(",")
    );
    const csv = [header.join(","), ...rows].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `nirvana-bookings-${todayISO()}.csv`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    showToast("Bookings exported to CSV.");
  }

  function renderStaffPortal() {
    const body = $("#staffModalBody");
    if (!state.staffUnlocked) {
      body.innerHTML = `
        <div class="staff-notice">
          <strong>Free Static Hosting Mode:</strong> Bookings are stored in this browser's localStorage. For shared multi-device clinic inbox emails, add a free Web3Forms key in <code>js/config.js</code>. Demo PIN: <strong>${esc(CFG.staffPin)}</strong>
        </div>
        <form id="staffLoginForm" style="display:grid;gap:0.85rem;max-width:340px;">
          <div class="field">
            <label for="staffPinInput">Enter Clinic Staff PIN</label>
            <input type="password" id="staffPinInput" placeholder="••••" required>
          </div>
          <div class="form-error" id="staffPinErr">Incorrect PIN. Try again.</div>
          <button type="submit" class="btn btn-primary btn-sm">Unlock Staff Portal</button>
        </form>`;
      $("#staffLoginForm").addEventListener("submit", (e) => {
        e.preventDefault();
        if ($("#staffPinInput").value === CFG.staffPin) {
          state.staffUnlocked = true;
          renderStaffPortal();
        } else {
          $("#staffPinErr").classList.add("show");
        }
      });
      return;
    }

    const all = getBookings();
    const inquiries = getInquiries();
    const active = all.filter((b) => b.status !== "cancelled");
    const homeCount = active.filter((b) => b.mode === "home").length;
    const revenue = active.reduce((sum, b) => sum + (Number(b.totalFee) || 0), 0);

    const q = state.staffSearch.trim().toLowerCase();
    const filtered = all.filter((b) => {
      const matchStatus = state.staffFilterStatus === "all" || b.status === state.staffFilterStatus;
      const matchQ =
        !q ||
        b.ref.toLowerCase().includes(q) ||
        b.patientName.toLowerCase().includes(q) ||
        b.patientPhone.toLowerCase().includes(q) ||
        b.serviceTitle.toLowerCase().includes(q);
      return matchStatus && matchQ;
    });

    body.innerHTML = `
      <div class="staff-stats">
        <div class="staff-stat"><strong>${all.length}</strong><span>Total Bookings</span></div>
        <div class="staff-stat"><strong>${active.length}</strong><span>Active Visits</span></div>
        <div class="staff-stat"><strong>${homeCount}</strong><span>Home Visits</span></div>
        <div class="staff-stat"><strong>${formatNPR(revenue)}</strong><span>Estimated NPR</span></div>
      </div>
      <div class="staff-toolbar">
        <div style="display:flex;flex-wrap:wrap;gap:0.5rem;flex:1;">
          <input type="search" id="staffSearchInput" placeholder="Search name, ref, phone..." value="${esc(state.staffSearch)}" style="max-width:240px;">
          <select id="staffStatusFilter" style="max-width:160px;">
            <option value="all" ${state.staffFilterStatus === "all" ? "selected" : ""}>All Statuses</option>
            <option value="confirmed" ${state.staffFilterStatus === "confirmed" ? "selected" : ""}>Confirmed</option>
            <option value="pending" ${state.staffFilterStatus === "pending" ? "selected" : ""}>Pending</option>
            <option value="completed" ${state.staffFilterStatus === "completed" ? "selected" : ""}>Completed</option>
            <option value="cancelled" ${state.staffFilterStatus === "cancelled" ? "selected" : ""}>Cancelled</option>
          </select>
        </div>
        <div style="display:flex;gap:0.5rem;">
          <button type="button" class="btn btn-secondary btn-sm" id="staffExportBtn">Export CSV</button>
          <button type="button" class="btn btn-ghost btn-sm" id="staffLockBtn">Lock</button>
        </div>
      </div>
      <div style="display:grid;gap:0.75rem;">
        ${
          filtered.length
            ? filtered
                .map(
                  (b) => `
          <div class="booking-item">
            <div class="booking-item-top">
              <div><span class="ref-code">${esc(b.ref)}</span> · <strong>${esc(b.patientName)}</strong> (${esc(b.patientPhone)})</div>
              <select data-staff-status="${esc(b.ref)}" style="width:auto;padding:0.32rem 0.6rem;font-size:0.8rem;">
                ${["confirmed", "pending", "completed", "cancelled"]
                  .map((st) => `<option value="${st}" ${b.status === st ? "selected" : ""}>${st}</option>`)
                  .join("")}
              </select>
            </div>
            <div class="booking-item-meta">
              <span>${esc(b.serviceTitle)} · ${b.mode === "home" ? "Home Visit" : "Clinic"} · ${formatNPR(b.totalFee)}</span>
              <span>${esc(formatReadableDate(b.date))} at ${esc(b.time)} · ${esc(b.practitionerName)}</span>
              ${b.mode === "home" ? `<span>Address: ${esc(b.address)} — ${esc(b.zoneName)}</span>` : ""}
              ${b.notes ? `<span>Notes: ${esc(b.notes)}</span>` : ""}
            </div>
          </div>`
                )
                .join("")
            : `<p style="text-align:center;color:var(--ink-subtle);padding:1rem;">No bookings match your filter.</p>`
        }
      </div>
      ${
        inquiries.length
          ? `<div style="border-top:1px solid var(--border);padding-top:1rem;">
              <strong style="font-size:0.85rem;text-transform:uppercase;letter-spacing:0.08em;color:var(--clay);">Recent Contact Inquiries (${inquiries.length})</strong>
              <div style="display:grid;gap:0.55rem;margin-top:0.65rem;">
                ${inquiries
                  .slice(0, 5)
                  .map(
                    (inq) => `
                  <div class="booking-item" style="padding:0.8rem 1rem;">
                    <strong>${esc(inq.name)}</strong> <span style="font-size:0.82rem;color:var(--ink-subtle);">· ${esc(inq.contact)}</span>
                    <p style="font-size:0.86rem;color:var(--ink-muted);margin-top:0.2rem;">${esc(inq.message)}</p>
                  </div>`
                  )
                  .join("")}
              </div>
            </div>`
          : ""
      }`;

    $("#staffSearchInput").addEventListener("input", (e) => {
      state.staffSearch = e.target.value;
      renderStaffPortal();
      const input = $("#staffSearchInput");
      if (input) {
        input.focus();
        input.setSelectionRange(input.value.length, input.value.length);
      }
    });
    $("#staffStatusFilter").addEventListener("change", (e) => {
      state.staffFilterStatus = e.target.value;
      renderStaffPortal();
    });
    $("#staffExportBtn").addEventListener("click", exportBookingsCSV);
    $("#staffLockBtn").addEventListener("click", () => {
      state.staffUnlocked = false;
      renderStaffPortal();
    });
    $$("[data-staff-status]", body).forEach((sel) => {
      sel.addEventListener("change", () => {
        const allList = getBookings();
        const item = allList.find((x) => x.ref === sel.dataset.staffStatus);
        if (item) {
          item.status = sel.value;
          saveBookings(allList);
          renderTimeSlots();
          showToast(`Updated ${item.ref} → ${sel.value}`);
          renderStaffPortal();
        }
      });
    });
  }

  function initStaffPortal() {
    $("#openStaffBtn").addEventListener("click", () => {
      renderStaffPortal();
      openModal("staffModal");
    });
  }

  // ---------- Boot ----------
  document.addEventListener("DOMContentLoaded", () => {
    bindModals();
    initHeader();
    initHero();
    initTreatments();
    initFinder();
    initCoverageChecker();
    initBooking();
    initGuides();
    initTeamAndStories();
    initFaqs();
    initContact();
    initStaffPortal();
    updateBookingsBadge();
  });
})();
