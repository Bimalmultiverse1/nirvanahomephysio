/**
 * Nirvana Physiotherapy & Acupuncture — Central Site Configuration
 * ------------------------------------------------------------------
 * Edit values below to customize phone, WhatsApp, email, clinic
 * address, hours, NPR pricing, home-visit zones, and optional free
 * Web3Forms email delivery (https://web3forms.com — free tier).
 */

window.NIRVANA_CONFIG = {
  clinicName: "Nirvana Physiotherapy & Acupuncture",
  shortName: "Nirvana",
  tagline: "Physiotherapy · Acupuncture · Cupping",
  currency: "NPR",
  currencySymbol: "Rs.",

  // Contact details (replace with your live clinic details)
  phoneDisplay: "+977 980-000-0000",
  phoneRaw: "+9779800000000",
  whatsappNumber: "9779800000000", // Digits only, with country code (no + or spaces)
  email: "care@nirvanaphysio.com.np",
  addressLine: "Lazimpat, Ward 2, Kathmandu 44600, Nepal",
  landmark: "Near Uttar Dhoka, quiet courtyard ground floor",

  // Free OpenStreetMap embed coordinates (Kathmandu / Lazimpat)
  mapLat: 27.7215,
  mapLon: 85.3204,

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
      id: "ring-road-core",
      name: "Central Kathmandu (Lazimpat, Maharajgunj, Baluwatar, Durbar Marg)",
      fee: 300,
      eta: "35 – 50 mins",
      sameDay: true
    },
    {
      id: "inside-ring",
      name: "Inside Ring Road (Baneshwor, Thamel, Kalanki, Chabahil, Putalisadak)",
      fee: 450,
      eta: "45 – 75 mins",
      sameDay: true
    },
    {
      id: "lalitpur-core",
      name: "Lalitpur (Sanepa, Jawalakhel, Kupondole, Jhamsikhel, Pulchowk)",
      fee: 500,
      eta: "50 – 80 mins",
      sameDay: true
    },
    {
      id: "bhaktapur-outer",
      name: "Outside Ring Road / Bhaktapur / Budhanilkantha / Kirtipur",
      fee: 750,
      eta: "70 – 100 mins",
      sameDay: false
    }
  ],

  // Practitioners
  practitioners: [
    {
      id: "dr-aarav",
      name: "Dr. Aarav Sharma, BPT, MPT",
      role: "Senior Orthopedic & Neuro Physiotherapist",
      specialties: ["Physiotherapy", "Post-Op Rehab", "Dry Needling", "Home Visits"],
      experience: "9+ years clinical & home rehabilitation",
      languages: "Nepali, English, Hindi",
      availability: "Sun – Fri · Clinic & Home Visits",
      photo: "assets/images/team-physio.jpg",
      bio: "Specializes in spine and joint mobilization, stroke rehabilitation, and gentle functional mobility plans tailored for both working professionals and seniors at home."
    },
    {
      id: "dr-ananya",
      name: "Dr. Ananya Rai, BNYS, Cert. Acu.",
      role: "Certified Acupuncturist & Cupping Specialist",
      specialties: ["Acupuncture", "Cupping Therapy", "Migraine & Nerve Care", "Home Visits"],
      experience: "7+ years holistic pain & meridian therapy",
      languages: "Nepali, English",
      availability: "Sun – Sat · Clinic & Home Visits",
      photo: "assets/images/team-acupuncturist.jpg",
      bio: "Combines evidence-informed acupuncture and sterile glass cupping with calm patient education to address chronic tension, sciatica, migraines, stress, and athletic recovery."
    }
  ],

  // Social links (update with your own URLs)
  social: {
    facebook: "https://facebook.com",
    instagram: "https://instagram.com",
    tiktok: "https://tiktok.com"
  }
};
