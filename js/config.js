/**
 * Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping — Site Configuration
 * -------------------------------------------------------------------------------
 * Update clinic details, phone numbers, WhatsApp, email, address, hours, NPR
 * pricing, home-visit zones, and optional free Web3Forms email delivery here.
 */

window.NIRVANA_CONFIG = {
  clinicName: "Nirvana Physiotherapy, Acupuncture, Naturopathy & Cupping",
  shortName: "Nirvana",
  tagline: "Physiotherapy · Acupuncture · Naturopathy · Cupping",
  currency: "NPR",
  currencySymbol: "Rs.",
  baseUrl: "https://nirvanahomephysio.com",
  basePath: "",

  // Optional privacy-conscious Google Analytics 4 Measurement ID (replace with your real ID, e.g. "G-AB12CD34EF").
  // Blank "" or placeholder "G-XXXXXXXXXX" keeps analytics disabled (zero cookies, zero external requests).
  ga4MeasurementId: "",

  // Real contact details
  phoneDisplay: "9810393907 / 9763992967",
  phoneRaw: "+9779810393907",
  phones: [
    { label: "Dr. Bimal Poudel", number: "9810393907", raw: "+9779810393907", whatsapp: true },
    { label: "Dr. Bimal Poudel (Alt)", number: "9763992967", raw: "+9779763992967", whatsapp: false },
    { label: "Dr. Binod Poudel", number: "9844462725", raw: "+9779844462725", whatsapp: false }
  ],
  whatsappNumber: "9779810393907", // Digits only with Nepal country code
  email: "bimalmultiverse2@gmail.com",
  addressShort: "Gangabu, near Chiya Tantra",
  addressLine: "Gangabu, near Chiya Tantra, Kathmandu, Nepal",
  landmark: "Near Chiya Tantra, Gangabu",

  // Free OpenStreetMap embed coordinates (Gangabu / Gongabu, Kathmandu)
  mapLat: 27.7356,
  mapLon: 85.3168,

  // Operating schedule (0 = Sun, 1 = Mon, ... 6 = Sat)
  hoursLabel: "Sun – Fri: 7:00 AM – 7:00 PM · Sat: Emergency Home Visits",
  clinicOpenDays: [0, 1, 2, 3, 4, 5],
  homeOpenDays: [0, 1, 2, 3, 4, 5, 6],
  timeSlots: [
    { group: "Morning", slots: ["07:00 AM", "08:00 AM", "09:15 AM", "10:30 AM", "11:45 AM"] },
    { group: "Afternoon", slots: ["01:00 PM", "02:15 PM", "03:30 PM", "04:45 PM"] },
    { group: "Evening", slots: ["05:45 PM", "06:30 PM"] }
  ],

  // Payment methods accepted at clinic or during home visit (no online fees)
  paymentNote: "Pay after your session via Cash, eSewa, Khalti, or Bank QR.",

  // Optional 100% free background email delivery via Web3Forms (https://web3forms.com).
  // Leave blank "" to use WhatsApp & Email app handoff directly (works with zero setup).
  web3formsKey: "",

  // Demo PIN for the local browser Staff Portal (change before sharing publicly)
  staffPin: "1234",

  // Home Visit Service Zones & Travel Charges (NPR)
  homeZones: [
    {
      id: "gangabu-core",
      name: "Gangabu, Samakhusi, Tokha, Balaju & Maharajgunj",
      fee: 300,
      eta: "30 – 45 mins",
      sameDay: true
    },
    {
      id: "inside-ring",
      name: "Inside Ring Road (Lazimpat, Baluwatar, Thamel, Baneshwor, Kalanki)",
      fee: 450,
      eta: "45 – 75 mins",
      sameDay: true
    },
    {
      id: "lalitpur-core",
      name: "Lalitpur (Sanepa, Jawalakhel, Kupondole, Jhamsikhel, Pulchowk)",
      fee: 550,
      eta: "55 – 85 mins",
      sameDay: true
    },
    {
      id: "outer-valley",
      name: "Outside Ring Road / Bhaktapur / Budhanilkantha / Kirtipur",
      fee: 750,
      eta: "70 – 100 mins",
      sameDay: false
    }
  ],

  // Practitioners
  practitioners: [
    {
      id: "dr-bimal",
      initials: "BP",
      name: "Dr. Bimal Poudel",
      role: "Physiotherapy, Acupuncture, Naturopathy & Cupping",
      specialties: ["Physiotherapy", "Acupuncture", "Naturopathy", "Cupping Therapy", "Home Visits"],
      phones: [
        { number: "9763992967", raw: "+9779763992967" },
        { number: "9810393907", raw: "+9779810393907", whatsapp: true }
      ],
      languages: "Nepali, English, Hindi",
      availability: "Clinic (Gangabu) & Home Visits",
      bio: "Provides integrated clinic-based and doorstep care combining orthopedic physiotherapy, sterile acupuncture, natural holistic therapy (naturopathy), and cupping therapy."
    },
    {
      id: "dr-binod",
      initials: "BP",
      name: "Dr. Binod Poudel",
      role: "Physiotherapy, Acupuncture & Home Care Specialist",
      specialties: ["Physiotherapy", "Acupuncture", "Cupping Therapy", "Post-Op Rehab", "Home Visits"],
      phones: [
        { number: "9844462725", raw: "+9779844462725" }
      ],
      languages: "Nepali, English, Hindi",
      availability: "Clinic (Gangabu) & Home Visits",
      bio: "Focused on hands-on joint and spine pain relief, post-surgical and senior mobility rehabilitation, and patient-paced recovery sessions at our clinic or your home."
    }
  ],

  // Social links (add your verified clinic profile URLs only)
  social: {
    facebook: "",
    instagram: "",
    tiktok: ""
  }
};
