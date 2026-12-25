/**
 * Nirvana Physiotherapy & Acupuncture — Treatments, Guides, Stories & FAQ Data
 */

window.NIRVANA_DATA = {
  services: [
    {
      id: "ortho-physio",
      pageUrl: "services/orthopedic-physiotherapy/",
      imageAlt: "Orthopedic and spine physiotherapy joint mobilization session at Nirvana clinic in Gangabu, Kathmandu",
      category: "physiotherapy",
      categoryLabel: "Physiotherapy",
      title: "Orthopedic & Spine Physiotherapy",
      subtitle: "Targeted relief for neck, lower back, shoulder, and knee pain",
      image: "assets/images/service-physio.jpg",
      duration: 50,
      clinicPrice: 1200,
      homePrice: 1800,
      homeAvailable: true,
      featured: true,
      practitionerId: "dr-bimal",
      summary: "One-on-one posture assessment, manual joint mobilization, myofascial release, and a progressive home exercise routine designed to resolve the root cause of pain.",
      benefits: [
        "Hands-on spinal and peripheral joint mobilization",
        "Pain-relief modalities (TENS/ultrasound when indicated)",
        "Personalized strengthening plan you keep after your visit",
        "Ideal for disc bulge, frozen shoulder, spondylosis & arthritis"
      ],
      flow: "10 min assessment · 30 min manual therapy & release · 10 min guided movement plan",
      caution: "Bring recent X-rays or MRI reports if available. Wear loose, comfortable clothing."
    },
    {
      id: "post-op-neuro",
      pageUrl: "services/stroke-rehabilitation/",
      imageAlt: "Physiotherapist providing post-surgical and stroke rehabilitation at home in Kathmandu",
      category: "physiotherapy",
      categoryLabel: "Physiotherapy",
      title: "Post-Surgical & Stroke Rehab",
      subtitle: "Patient-paced mobility restoration at clinic or beside your bed",
      image: "assets/images/service-home-visit.jpg",
      duration: 60,
      clinicPrice: 1500,
      homePrice: 2200,
      homeAvailable: true,
      featured: false,
      practitionerId: "dr-bimal",
      summary: "Gentle neuromuscular re-education, gait training, and caregiver guidance for knee/hip replacement recovery, fractures, and neurological conditions.",
      benefits: [
        "Safe transfer, balance, and walking practice",
        "Reduces stiffness, swelling, and fear of movement",
        "Includes clear family caregiver training",
        "Especially convenient as a recurring home visit"
      ],
      flow: "10 min vitals & mobility check · 40 min guided rehab · 10 min caregiver exercises",
      caution: "Please share discharge notes or surgeon precautions prior to your first session."
    },
    {
      id: "sports-physio",
      pageUrl: "services/sports-injury-rehabilitation/",
      imageAlt: "Sports injury physiotherapy and dry needling recovery session in Kathmandu",
      category: "physiotherapy",
      categoryLabel: "Physiotherapy",
      title: "Sports Injury & Dry Needling",
      subtitle: "Fast functional recovery for sprains, runners & active lifestyles",
      image: "assets/images/service-physio.jpg",
      duration: 45,
      clinicPrice: 1350,
      homePrice: 1950,
      homeAvailable: true,
      featured: false,
      practitionerId: "dr-bimal",
      summary: "Combines deep trigger-point release, kinesio taping, dry needling, and return-to-sport mobility drills for athletes, trekkers, and gym-goers.",
      benefits: [
        "Targeted muscle knot release via sterile dry needling",
        "Protective athletic taping included as needed",
        "Pre-trek and post-trek knee & ankle recovery",
        "Clear load-management timeline"
      ],
      flow: "10 min movement screen · 25 min release/needling · 10 min activation drills",
      caution: "Not recommended over open wounds, acute fractures, or active skin infection."
    },
    {
      id: "pain-acupuncture",
      pageUrl: "services/acupuncture-treatment/",
      imageAlt: "Sterile single-use acupuncture treatment for sciatica and nerve pain in Kathmandu",
      category: "acupuncture",
      categoryLabel: "Acupuncture",
      title: "Classic Pain & Nerve Acupuncture",
      subtitle: "Sterile single-use fine needles for sciatica, migraines & tension",
      image: "assets/images/service-acupuncture.jpg",
      duration: 45,
      clinicPrice: 1100,
      homePrice: 1700,
      homeAvailable: true,
      featured: true,
      practitionerId: "dr-binod",
      summary: "Ultra-fine sterile needles stimulate calm nerve signaling, boost local microcirculation, and trigger natural endorphin release without heavy medication.",
      benefits: [
        "100% single-use, sealed sterile stainless-steel needles",
        "Effective for sciatica, migraine, cervical pain & Bell's palsy",
        "Gentle, deeply relaxing 25-minute resting phase",
        "Safe complement to prescribed medical treatment"
      ],
      flow: "10 min pulse & symptom intake · 25 min resting acupuncture · 10 min calming tea & advice",
      caution: "Eat a light meal 1–2 hours before your session. Avoid heavy alcohol the same day."
    },
    {
      id: "electro-acupuncture",
      pageUrl: "services/acupuncture-treatment/",
      imageAlt: "Electro-acupuncture therapy for chronic nerve and lower back pain in Kathmandu",
      category: "acupuncture",
      categoryLabel: "Acupuncture",
      title: "Electro-Acupuncture Therapy",
      subtitle: "Low-frequency stimulation for stubborn nerve & chronic pain",
      image: "assets/images/service-acupuncture.jpg",
      duration: 50,
      clinicPrice: 1400,
      homePrice: 2000,
      homeAvailable: true,
      featured: false,
      practitionerId: "dr-binod",
      summary: "Pairs traditional acupuncture points with gentle, adjustable micro-pulses to awaken sluggish nerves and quiet chronic lower back or facial nerve discomfort.",
      benefits: [
        "Controlled gentle pulses adjusted to your exact comfort",
        "Widely used for Bell's palsy, neuropathy & chronic back pain",
        "Promotes stronger muscle fiber recovery",
        "Portable unit available for home visits"
      ],
      flow: "10 min nerve assessment · 30 min electro-acupuncture · 10 min gentle aftercare",
      caution: "Please inform us if you have a pacemaker, epilepsy, or are pregnant."
    },
    {
      id: "stress-sleep-acu",
      pageUrl: "services/naturopathy-services/",
      imageAlt: "Calm holistic acupuncture and naturopathy session for sleep and stress balance in Kathmandu",
      category: "acupuncture",
      categoryLabel: "Acupuncture",
      title: "Calm, Sleep & Digestive Balance",
      subtitle: "Restorative nervous-system reset for fatigue, insomnia & stress",
      image: "assets/images/service-acupuncture.jpg",
      duration: 50,
      clinicPrice: 1150,
      homePrice: 1750,
      homeAvailable: true,
      featured: false,
      practitionerId: "dr-binod",
      summary: "A quiet sanctuary session focused on soothing sympathetic over-activation, easing jaw/neck clenching, supporting restful sleep, and improving digestion.",
      benefits: [
        "Encourages deeper parasympathetic relaxation",
        "Eases tension headaches and shoulder tightness",
        "Paired with breathing cues for home sleep hygiene",
        "Warm linen setting in clinic or your quiet bedroom"
      ],
      flow: "10 min holistic check-in · 30 min calming meridian session · 10 min rest & breathwork",
      caution: "Plan a calm evening afterward so your body enjoys the restorative shift."
    },
    {
      id: "dry-fire-cupping",
      pageUrl: "services/cupping-therapy/",
      imageAlt: "Glass fire and vacuum cupping therapy for upper back and shoulder tension in Gangabu, Kathmandu",
      category: "cupping",
      categoryLabel: "Cupping Therapy",
      title: "Glass Fire & Vacuum Cupping",
      subtitle: "Myofascial decompression for deep knots and back stiffness",
      image: "assets/images/service-cupping.jpg",
      duration: 40,
      clinicPrice: 1000,
      homePrice: 1600,
      homeAvailable: true,
      featured: true,
      practitionerId: "dr-binod",
      summary: "Creates gentle negative pressure over tight muscles to lift restricted fascia, flush stagnant tension, and restore smooth circulation across the back and shoulders.",
      benefits: [
        "Rapid relief for stubborn upper-back & desk-posture knots",
        "Includes gliding oil cupping for smooth muscle release",
        "Sterilized glass or medical-grade silicone cups",
        "Zero downtime — light circular marks fade in 3–7 days"
      ],
      flow: "5 min tissue warm-up · 25 min stationary & gliding cupping · 10 min soothing oil massage",
      caution: "Keep cupped skin warm and covered for 24 hours; avoid cold showers or swimming right after."
    },
    {
      id: "wet-cupping",
      pageUrl: "services/cupping-therapy/",
      imageAlt: "Sterile single-use wet hijama cupping therapy protocol in Kathmandu",
      category: "cupping",
      categoryLabel: "Cupping Therapy",
      title: "Hygienic Wet (Hijama) Cupping",
      subtitle: "Clinical sterile protocol with strict single-use consumables",
      image: "assets/images/service-cupping.jpg",
      duration: 50,
      clinicPrice: 1600,
      homePrice: 2300,
      homeAvailable: true,
      featured: false,
      practitionerId: "dr-binod",
      summary: "Performed only after health screening under strict sterile hospital-grade hygiene with single-use disposable cups, blades, gloves, and antiseptic dressings.",
      benefits: [
        "Fresh sealed disposable kit opened in front of you",
        "Pre-session blood pressure & wellness screening",
        "Detailed written aftercare & wound dressing provided",
        "Popular for chronic congestion, heaviness & stiffness"
      ],
      flow: "10 min health screening · 30 min sterile wet cupping · 10 min dressing & aftercare",
      caution: "Not suitable during anemia, blood-thinning medication, pregnancy, or fever."
    },
    {
      id: "integrated-combo",
      pageUrl: "services/",
      imageAlt: "Combined physiotherapy, acupuncture and cupping therapy room at Nirvana clinic in Gangabu, Kathmandu",
      category: "combo",
      categoryLabel: "Integrated Package",
      title: "Nirvana Triad: Physio + Acu + Cupping",
      subtitle: "Complete 75-minute signature recovery session for stubborn pain",
      image: "assets/images/hero-sanctuary.jpg",
      duration: 75,
      clinicPrice: 2200,
      homePrice: 3000,
      homeAvailable: true,
      featured: false,
      practitionerId: "any",
      summary: "Our most loved comprehensive appointment blending joint mobilization, targeted pain-relief acupuncture, and soothing myofascial cupping in one calm visit.",
      benefits: [
        "Addresses joints, nerves, and tight fascia together",
        "Saves Rs. 1,100 compared to booking individually",
        "Includes customized take-home mobility checklist",
        "Available in our clinic or comfortably at your home"
      ],
      flow: "10 min exam · 25 min physiotherapy · 25 min acupuncture · 15 min cupping decompression",
      caution: "We tailor intensity gently if it is your very first time trying acupuncture or cupping."
    }
  ],

  guides: {
    clinic: {
      title: "Preparing for Your Clinic Visit",
      intro: "Our Gangabu clinic (near Chiya Tantra) is designed to feel calm and unhurried from the moment you arrive.",
      steps: [
        { label: "Arrive 10 mins early", detail: "Enjoy warm herbal tea and complete a brief one-page symptom intake before your session begins." },
        { label: "Comfortable attire", detail: "Wear loose clothing (or shorts/tank under a jacket) so the therapist can easily access your shoulder, back, or knee." },
        { label: "Bring past reports", detail: "X-rays, MRI summaries, surgery notes, or a list of current medications help us tailor care safely." },
        { label: "Light meal beforehand", detail: "Please avoid arriving on an empty stomach, especially before acupuncture or cupping sessions." }
      ]
    },
    home: {
      title: "Simple Home Visit Setup Checklist",
      intro: "Our therapist arrives with a sanitized portable kit — single-use needles, cups, oils, TENS unit, and bands. Here is all you need at home:",
      steps: [
        { label: "Clear a calm corner", detail: "A firm bed, sofa edge, or yoga mat with about 2 feet of walking room on one side works comfortably." },
        { label: "Two clean towels", detail: "Having 2 soft bath towels and a spare pillow handy helps ensure warm draping and support." },
        { label: "Quiet, warm room", detail: "Close drafts or turn down loud fans so muscles stay relaxed during acupuncture or cupping." },
        { label: "Access & landmark note", detail: "Share your gate color, floor number, or nearest landmark when booking so our therapist arrives smoothly." }
      ]
    },
    aftercare: {
      title: "Post-Session Care (Acupuncture & Cupping)",
      intro: "Healing continues for 24–48 hours after your visit. These gentle habits maximize relief:",
      steps: [
        { label: "Hydrate generously", detail: "Drink 2–3 extra glasses of warm water or herbal tea across the next 12 hours to support tissue recovery." },
        { label: "About cupping marks", detail: "Circular pink or plum marks are painless pigment from increased blood flow — not bruises — and naturally fade within 3–7 days." },
        { label: "Keep cupped skin warm", detail: "Wait 6–12 hours before showering with lukewarm water, and keep the area covered from cool wind or AC for 24 hours." },
        { label: "Rest & gentle movement", detail: "Avoid heavy gym lifting, alcohol, or intense heat/sauna on the same day. Light walking is ideal." }
      ]
    }
  },

  testimonials: [
    {
      name: "Sita Gurung",
      meta: "Home Visit · Lower Back & Sciatica · Baluwatar",
      quote: "After weeks of sciatica pain I could barely walk down the stairs. Dr. Bimal and Dr. Binod came straight to our home with sterile equipment. Within four sessions of physiotherapy and gentle acupuncture, I was sleeping through the night again.",
      therapy: "Physiotherapy + Acupuncture"
    },
    {
      name: "Rohan Shrestha",
      meta: "Clinic Visit · Trekker Recovery · Sanepa",
      quote: "I booked the Nirvana Triad right after returning from Annapurna Base Camp with locked calves and shoulder knots. The glass cupping and manual release felt unreal — calm room, zero rush, and honest guidance on stretching.",
      therapy: "Nirvana Triad Package"
    },
    {
      name: "Prakash Adhikari",
      meta: "Home Visit · Senior Mobility · Maharajgunj",
      quote: "We arranged recurring home physiotherapy for my father after his knee replacement. The punctuality, patience, and kindness shown to our whole family made recovery feel safe and reassuring.",
      therapy: "Post-Surgical Rehab"
    },
    {
      name: "Meena Tamang",
      meta: "Clinic Visit · Migraine & Neck Tension · Gangabu",
      quote: "I was nervous about acupuncture needles at first, but Dr. Binod walked me through every step. It was so gentle I actually fell asleep on the table, and my weekly tension headaches dropped dramatically.",
      therapy: "Acupuncture Therapy"
    }
  ],

  faqs: [
    {
      category: "Safety",
      q: "Are your acupuncture needles and cupping kits completely sterile?",
      a: "Yes. Every acupuncture and dry-needling session uses brand-new, sealed, single-use sterile stainless-steel needles opened in front of you and disposed of in a medical sharps container. Glass cups are sanitized between visits, and wet (Hijama) cupping exclusively uses fresh disposable single-use cups and blades."
    },
    {
      category: "Home Visits",
      q: "What equipment does the therapist bring for a home visit?",
      a: "Our therapist carries a compact sanitized kit containing single-use needles, alcohol prep, cupping sets, organic massage oil, resistance bands, kinesio tape, and a portable TENS/electro-acupuncture unit. You only need a firm bed or mat, two clean towels, and a quiet room."
    },
    {
      category: "Cupping",
      q: "Do cupping marks hurt, and how long do they last?",
      a: "Cupping feels like a warm, firm lifting stretch rather than pain. The circular pink or deeper purple marks are caused by stagnant blood rising to the surface as circulation improves — they are rarely sore and fade naturally within 3 to 7 days."
    },
    {
      category: "Booking",
      q: "How does online booking and payment work on this website?",
      a: "When you book here, you receive an immediate booking reference code, a downloadable calendar invite (.ics), and a printable receipt — plus one-click confirmation to our WhatsApp or email. There is zero upfront online fee: pay after your session by Cash, eSewa, Khalti, or Bank QR."
    },
    {
      category: "Treatment",
      q: "How many sessions will I typically need?",
      a: "Acute muscle stiffness often responds well in 2–4 sessions. Chronic lower back pain, sciatica, migraines, or frozen shoulder commonly benefit from 6–10 sessions, while post-surgical or stroke rehabilitation follows a weekly milestone plan tailored to your progress."
    },
    {
      category: "Booking",
      q: "Can I cancel or reschedule my appointment?",
      a: "Yes, open 'My Bookings' in the top navigation bar at any time to review or cancel your reservation (free of charge if done at least 4 hours before your visit), or message us directly on WhatsApp to move your slot."
    }
  ],

  finderOptions: {
    concerns: [
      { id: "back-neck", label: "Back, Neck or Shoulder Pain", recId: "ortho-physio", altId: "integrated-combo", sessions: "4 – 6 sessions", note: "Hands-on spinal mobilization paired with fascia release directly eases stiffness and restores comfortable posture." },
      { id: "sciatica-nerve", label: "Sciatica, Nerve Pain or Bell's Palsy", recId: "electro-acupuncture", altId: "pain-acupuncture", sessions: "6 – 10 sessions", note: "Gentle nerve-calming acupuncture reduces radiating tingling while physiotherapy supports spinal decompression." },
      { id: "sports-tight", label: "Tight Muscles, Sports or Trekking Recovery", recId: "dry-fire-cupping", altId: "sports-physio", sessions: "2 – 4 sessions", note: "Myofascial cupping lifts deep knots and flushes post-exertion soreness faster than stretching alone." },
      { id: "migraine-stress", label: "Migraines, Insomnia or High Stress", recId: "stress-sleep-acu", altId: "pain-acupuncture", sessions: "4 – 8 sessions", note: "Calming meridian acupuncture lowers nervous-system tension and supports steady, restorative sleep." },
      { id: "post-op-senior", label: "Post-Surgery, Stroke or Senior Mobility", recId: "post-op-neuro", altId: "ortho-physio", sessions: "8 – 12 sessions", note: "Structured, patient-paced balance and strength rehab — ideal in the comfort and safety of home." },
      { id: "stubborn-all", label: "Multiple Stubborn Issues (Full Reset)", recId: "integrated-combo", altId: "ortho-physio", sessions: "3 – 5 sessions", note: "Our signature 75-minute Nirvana Triad combines all three disciplines so joints, nerves, and fascia recover together." }
    ]
  }
};
