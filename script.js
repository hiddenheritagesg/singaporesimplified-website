// Singapore Simplified: 6 Proven Bestseller Tours, Interactive Guides, Kopi Decoder & Enquiry Form

const TOURS = [
  {
    code: 'SS-T008',
    title: 'Chinatown, Little India & Kampong Gelam Walk',
    category: 'tourist',
    trackLabel: 'Bestseller · Tourist Walk',
    trackClass: '',
    price: 'S$78 / pax',
    photo: 'images/tour-101.jpg',
    duration: '3.5 hours · Includes MRT hops',
    audience: 'First-time Visitors, Families & Curious Travellers',
    question: 'How do Singapore’s Chinese, Indian, and Malay heritage districts live side by side on one small island?',
    tags: 'Chinatown · Little India · Kampong Gelam',
    highlights: [
      'Explore all three iconic cultural enclaves in one well-paced morning, riding the MRT between stops like a local.',
      'Step past shophouses, temples, spice alleys, and Sultan Mosque with plain-English cultural context.',
      'Wireless audio headsets included so you hear every story clearly without crowding.',
      'Includes a practical neighbourhood food and shopping cheat-sheet for the rest of your stay.'
    ],
    meetingPoint: 'Chinatown MRT (Exit A), Pagoda Street sheltered entrance',
    groupSize: 'Small group (max 15 pax) or private booking'
  },
  {
    code: 'SS-T009',
    title: 'Hawker Culture Decoded: Street Food Walk',
    category: 'tourist',
    trackLabel: 'Food & Culture · Tourist Walk',
    trackClass: '',
    price: 'S$118 / pax',
    photo: 'images/tour-food.jpg',
    duration: '3 hours · 7 local tastings included',
    audience: 'Food Lovers, First-Timers & Evening Explorers',
    question: 'Why did UNESCO recognise Singapore’s hawker centres, and how do you order like a local without guessing?',
    tags: '7 Tastings Included · Michelin & Local Stalls · Kopi Crash Course',
    highlights: [
      'Taste 7 curated local dishes and drinks across iconic hawker stalls (chicken rice, satay, traditional pastries, kopi/teh, and more).',
      'Learn how street food moved indoors, how tissue-packet chope culture works, and how to order coffee in local lingo.',
      'Late-afternoon / evening start to beat the midday heat.',
      'Wireless audio guides included so every story lands clearly in bustling food centres.'
    ],
    meetingPoint: 'Maxwell MRT (Exit 1), sheltered plaza',
    groupSize: 'Small group (max 12 pax) or private food walk'
  },
  {
    code: 'SS-F001',
    title: 'Singapore 101: Colonial Core to Marina Bay',
    category: 'tourist',
    trackLabel: 'Day-1 Orientation',
    trackClass: 'tour-entry__track--teal',
    price: 'S$68 / pax',
    photo: 'images/hero-singapore.jpg',
    duration: '2.5 hours · Easy pace',
    audience: 'Stopover Guests, Cruise Visitors & New Expats',
    question: 'How did a swampy 1819 trading post turn into one of the world’s most orderly city-states?',
    tags: 'Civic District · Singapore River · Marina Bay',
    highlights: [
      'Walk from the historic Singapore River and colonial civic landmarks to the modern Marina Bay skyline.',
      'Understand Singapore’s governance, housing, water security, and economic story in plain English.',
      'Ideal first-day walk that orients you for the rest of your trip.',
      'Wireless audio headsets included for clear commentary.'
    ],
    meetingPoint: 'Raffles Place MRT (Exit H), sheltered riverfront plaza',
    groupSize: 'Small group (max 15 pax) or private booking'
  },
  {
    code: 'SS-T010',
    title: 'Singapore After Dark: Skyline, Stories & Satay',
    category: 'tourist',
    trackLabel: 'Evening Walk',
    trackClass: 'tour-entry__track--teal',
    price: 'S$85 / pax',
    photo: 'images/tour-sustainability.jpg',
    duration: '2.5 hours · Sunset to light show',
    audience: 'Evening Travellers, Couples & Photography Fans',
    question: 'What does Singapore look and feel like once the tropical sun drops and the city lights up?',
    tags: 'Marina Bay · Supertree Light Show · Lau Pa Sat',
    highlights: [
      'Walk in cooler evening breezes along the Singapore River and Marina Bay waterfront.',
      'Hear the urban planning stories behind the skyline, land reclamation, and Marina Barrage.',
      'Catch the illuminated Gardens by the Bay Supertrees and finish near famous Satay Street.',
      'Wireless audio guides included.'
    ],
    meetingPoint: 'Raffles Place MRT (Exit H), 6:00 PM start',
    groupSize: 'Small group (max 15 pax) or private evening walk'
  },
  {
    code: 'SS-T001',
    title: 'How 80% Live: Public Housing (HDB) Explained',
    category: 'both',
    trackLabel: 'Tourists & School LJ',
    trackClass: 'tour-entry__track--brass',
    price: 'S$75 / pax',
    photo: 'images/tour-hdb.jpg',
    duration: '2.5 hours · Easy pace',
    audience: 'Curious Tourists, Urban Delegations, Sec / JC Geog & SS',
    question: 'Why do 8 in 10 Singaporeans live in public housing, and how does ethnic integration actually work?',
    tags: 'HDB Heartland · Urban Planning · MOE Social Studies',
    highlights: [
      'Go inside a real Singapore public housing estate far from the tourist bubble.',
      'Decode town planning, void decks, hawker centres, and the Ethnic Integration Policy.',
      'Structured reflection questions available for Secondary, JC, and International School cohorts.',
      'Wireless audio headsets provided for every guest or student.'
    ],
    meetingPoint: 'Heartland MRT station (confirmed upon booking)',
    groupSize: 'Up to 15 pax (public) or 20 to 25 students per guide (schools)'
  },
  {
    code: 'SS-T002',
    title: 'From Kampong to Metropolis: Singapore’s Last Village',
    category: 'both',
    trackLabel: 'Tourists & School LJ',
    trackClass: 'tour-entry__track--brass',
    price: 'S$75 / pax',
    photo: 'images/tour-kampong.jpg',
    duration: '2.5 hours · Easy pace',
    audience: 'Families, Tourists, Primary / Sec NE & History',
    question: 'What did Singapore look like before high-rises, and what was gained and lost in rapid modernization?',
    tags: 'Kampong Buangkok · National Education · Heritage',
    highlights: [
      'Step into mainland Singapore’s last surviving traditional kampong surrounded by modern HDB towers.',
      'Hear human stories of community life, zinc roofs, monsoon drains, and urban redevelopment.',
      'Directly aligned with MOE Primary and Secondary History and National Education themes.',
      'Includes wet-weather contingency stops and wireless audio guides.'
    ],
    meetingPoint: 'Buangkok / Gerald Drive drop-off point',
    groupSize: 'Small group (max 15 pax) or school cohorts up to 120 pax'
  }
];

const GUIDES = [
  {
    tag: 'Transit',
    title: 'Taking the MRT & Bus in Singapore (Zero-Stress Guide)',
    summary: 'Just tap any contactless Visa or Mastercard on the gantry and bus reader. No tourist pass needed for most visitors.',
    bullets: [
      'Use Apple Pay, Google Pay, or any contactless Visa/Mastercard on every MRT train and public bus.',
      'Always tap in and tap out on buses so you are charged the exact distance fare.',
      'Avoid 8:00 to 9:15 AM and 5:45 to 7:00 PM on weekdays if you have large luggage.'
    ]
  },
  {
    tag: 'Apps',
    title: 'The 5 Apps to Install Before You Land',
    summary: 'Skip the bloat. These five free apps cover immigration, transport, maps, and rides across the island.',
    bullets: [
      'MyICA Mobile: Submit your free SG Arrival Card within 3 days before landing.',
      'Grab / Gojek: Southeast Asia’s main ride-hailing apps (fixed upfront fares).',
      'Google Maps or Citymapper: Live MRT platform transfers and walking exits.'
    ]
  },
  {
    tag: 'Food',
    title: 'Hawker Centres & Tissue-Packet Rules Explained',
    summary: 'Cheap, spotless, and world-famous. Here is how to find a seat, order, and return your tray like a local.',
    bullets: [
      'A packet of tissues on a table means the seat is reserved ("choped"). Find an empty table first.',
      'Bring small cash notes (S$2, S$5, S$10) as some older stalls do not take foreign cards.',
      'Always return your tray and bowls to the tray return station after eating (mandatory in Singapore).'
    ]
  },
  {
    tag: 'Arrival',
    title: 'Changi Airport to City: MRT vs Grab vs Taxi',
    summary: 'Compare cost and travel time from Changi to downtown hotels in 30 seconds.',
    bullets: [
      'MRT (~45 min, ~S$2.20): Best for solo travellers and light bags; transfer at Tanah Merah.',
      'Grab / Taxi (~25 min, S$22 to S$35): Best for 2+ travellers or heavy suitcases.',
      'Allow 2 extra hours if you want to see the Jewel Rain Vortex before heading into town.'
    ]
  }
];

// Render Tours
const toursGrid = document.getElementById('tours-grid');
const filterBtns = document.querySelectorAll('.filter-btn');

function renderTours(filter = 'all') {
  const filtered = TOURS.filter(t => {
    if (filter === 'all') return true;
    if (filter === 'tourist') return t.category === 'tourist' || t.category === 'both';
    if (filter === 'school') return t.category === 'school' || t.category === 'both';
    return true;
  });

  toursGrid.innerHTML = filtered.map(t => `
    <article class="tour-entry">
      <div>
        <div class="tour-entry__photo">
          <img src="${t.photo}" alt="${t.title}" loading="lazy" />
        </div>
        <div class="tour-entry__meta">
          <span class="tour-entry__track ${t.trackClass}">${t.trackLabel}</span>
          <span class="tour-entry__code">${t.price}</span>
        </div>
        <h3>${t.title}</h3>
        <p class="tour-entry__question">${t.question}</p>
        <div class="tour-entry__tags">${t.tags}</div>
      </div>
      <div class="tour-entry__footer">
        <span>${t.duration}</span>
        <button class="text-link" onclick="openTourModal('${t.code}')">View details →</button>
      </div>
    </article>
  `).join('');
}

filterBtns.forEach(btn => {
  btn.addEventListener('click', () => {
    filterBtns.forEach(b => b.classList.remove('is-active'));
    btn.classList.add('is-active');
    renderTours(btn.dataset.filter);
  });
});

// Render Free Guides
const guidesGrid = document.getElementById('guides-grid');
if (guidesGrid) {
  guidesGrid.innerHTML = GUIDES.map((g, idx) => `
    <article class="guide-col">
      <div class="guide-col__head">
        <span class="guide-col__tag">${g.tag}</span>
        <span class="guide-col__num">0${idx + 1}</span>
      </div>
      <h3>${g.title}</h3>
      <p class="guide-col__summary">${g.summary}</p>
      <ul class="guide-col__list">
        ${g.bullets.map(b => `<li>${b}</li>`).join('')}
      </ul>
    </article>
  `).join('');
}

// Interactive Kopi & Teh Order Builder (Live Mini Tool)
const kopiBase = document.getElementById('kopi-base');
const kopiMilk = document.getElementById('kopi-milk');
const kopiSugar = document.getElementById('kopi-sugar');
const kopiTemp = document.getElementById('kopi-temp');
const kopiResult = document.getElementById('kopi-result');
const kopiExplain = document.getElementById('kopi-explain');

function updateKopiOrder() {
  if (!kopiBase || !kopiResult) return;
  const base = kopiBase.value; // Kopi or Teh
  const milk = kopiMilk.value; // condensed, evap, none
  const sugar = kopiSugar.value; // regular, less, none
  const temp = kopiTemp.value; // hot, iced

  let parts = [base];
  let desc = [base === 'Kopi' ? 'Local roasted coffee' : 'Strong pulled black tea'];

  if (milk === 'none') {
    parts.push('O');
    desc.push('no milk');
  } else if (milk === 'evap') {
    parts.push('C');
    desc.push('with evaporated milk');
  } else {
    desc.push('with sweet condensed milk');
  }

  if (sugar === 'none') {
    parts.push('Kosong');
    desc.push('zero sugar');
  } else if (sugar === 'less') {
    parts.push('Siu Dai');
    desc.push('less sweet');
  }

  if (temp === 'iced') {
    parts.push('Peng');
    desc.push('over ice');
  } else {
    desc.push('served hot');
  }

  kopiResult.textContent = `"${parts.join(' ')}"`;
  kopiExplain.textContent = desc.join(', ') + '.';
}

[kopiBase, kopiMilk, kopiSugar, kopiTemp].forEach(el => {
  if (el) el.addEventListener('change', updateKopiOrder);
});
updateKopiOrder();

// Modal logic
const modalBackdrop = document.getElementById('tour-modal');
const modalBody = document.getElementById('modal-body');

window.openTourModal = function(code) {
  const t = TOURS.find(item => item.code === code);
  if (!t) return;

  modalBody.innerHTML = `
    <div class="tour-entry__meta" style="margin-bottom:6px;padding-right:36px;">
      <span class="tour-entry__track ${t.trackClass}">${t.trackLabel}</span>
      <span class="tour-entry__code">${t.code} · ${t.price}</span>
    </div>
    <h3>${t.title}</h3>
    <p style="color:var(--slate);margin:0;">${t.question}</p>

    <div class="modal__meta-grid">
      <div><strong>Duration</strong><br><span style="color:var(--slate)">${t.duration}</span></div>
      <div><strong>Price</strong><br><span style="color:var(--slate)">${t.price} (private rates available)</span></div>
      <div><strong>Meeting Point</strong><br><span style="color:var(--slate)">${t.meetingPoint}</span></div>
      <div><strong>Group Size</strong><br><span style="color:var(--slate)">${t.groupSize}</span></div>
    </div>

    <strong style="font-size:0.9rem;">What You’ll Experience</strong>
    <ul class="modal__list">
      ${t.highlights.map(h => `<li>${h}</li>`).join('')}
    </ul>

    <div style="display:flex;flex-wrap:wrap;gap:12px;">
      <button class="btn btn--primary" onclick="enquireForTour('${t.code}', '${t.category}')">Book / Enquire About This Tour →</button>
      <button class="btn btn--outline" onclick="closeTourModal()">Close</button>
    </div>
  `;

  modalBackdrop.classList.add('is-open');
  document.body.style.overflow = 'hidden';
};

window.closeTourModal = function() {
  modalBackdrop.classList.remove('is-open');
  document.body.style.overflow = '';
};

modalBackdrop.addEventListener('click', (e) => {
  if (e.target === modalBackdrop) closeTourModal();
});

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeTourModal();
});

window.enquireForTour = function(code, category) {
  const t = TOURS.find(item => item.code === code);
  closeTourModal();
  setEnquiryMode(category === 'school' ? 'school' : 'tourist');
  const select = document.getElementById('enquiry-programme');
  if (t && select) {
    select.value = t.code;
  }
  document.getElementById('enquire').scrollIntoView({ behavior: 'smooth' });
};

// Enquiry Form Tabs
const tabTourist = document.getElementById('tab-tourist');
const tabSchool = document.getElementById('tab-school');
const schoolFields = document.getElementById('school-only-fields');
const enquiryModeInput = document.getElementById('enquiry-mode');

function setEnquiryMode(mode) {
  enquiryModeInput.value = mode;
  if (mode === 'school') {
    tabSchool.classList.add('is-active');
    tabTourist.classList.remove('is-active');
    schoolFields.style.display = 'grid';
  } else {
    tabTourist.classList.add('is-active');
    tabSchool.classList.remove('is-active');
    schoolFields.style.display = 'none';
  }
}

tabTourist.addEventListener('click', () => setEnquiryMode('tourist'));
tabSchool.addEventListener('click', () => setEnquiryMode('school'));

document.querySelectorAll('[data-jump-filter]').forEach(el => {
  el.addEventListener('click', () => {
    const f = el.dataset.jumpFilter;
    filterBtns.forEach(b => b.classList.toggle('is-active', b.dataset.filter === f));
    renderTours(f);
  });
});

// Mobile menu
const navbar = document.querySelector('.navbar');
const menuToggle = document.getElementById('menu-toggle');
menuToggle.addEventListener('click', () => {
  navbar.classList.toggle('is-mobile-open');
});
document.querySelectorAll('.nav-links a').forEach(link => {
  link.addEventListener('click', () => navbar.classList.remove('is-mobile-open'));
});

// Form submission (wired for Google Apps Script Web App; falls back gracefully to email if endpoint not yet configured)
const ENQUIRY_ENDPOINT = ''; // Paste deployed Google Apps Script Web App URL here
const form = document.getElementById('enquiry-form');
const successBox = document.getElementById('form-success');

form.addEventListener('submit', async (e) => {
  e.preventDefault();

  const honeypot = document.getElementById('enquiry-website');
  if (honeypot && honeypot.value.trim() !== '') {
    return;
  }

  const currentMode = enquiryModeInput.value;
  const payload = {
    mode: currentMode === 'school' ? 'School Learning Journey' : 'Tourist / Private Walk',
    name: document.getElementById('enquiry-name').value.trim(),
    email: document.getElementById('enquiry-email').value.trim(),
    school: document.getElementById('enquiry-school').value.trim(),
    level: document.getElementById('enquiry-level').value.trim(),
    programme: document.getElementById('enquiry-programme').value,
    preferredDate: document.getElementById('enquiry-date').value,
    pax: document.getElementById('enquiry-pax').value,
    notes: document.getElementById('enquiry-notes').value.trim(),
    sourceUrl: window.location.href,
    submittedAt: new Date().toISOString()
  };

  const submitBtn = form.querySelector('button[type="submit"]');
  const originalBtnText = submitBtn.textContent;
  submitBtn.disabled = true;
  submitBtn.textContent = 'Sending enquiry...';

  try {
    if (ENQUIRY_ENDPOINT) {
      await fetch(ENQUIRY_ENDPOINT, {
        method: 'POST',
        mode: 'no-cors',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify(payload)
      });

      successBox.innerHTML = `<strong>Thank you, ${payload.name || 'there'}.</strong> We have received your ${payload.mode} enquiry and will reply to ${payload.email} within 1 business day.`;
      successBox.classList.add('is-visible');
      form.reset();
      setEnquiryMode(currentMode);
    } else {
      const subject = encodeURIComponent(`[Singapore Simplified] ${payload.mode} Enquiry: ${payload.programme || 'General'}`);
      const bodyLines = [
        `Name: ${payload.name}`,
        `Email: ${payload.email}`,
        `Track: ${payload.mode}`,
        payload.school ? `School / Institution: ${payload.school}` : '',
        payload.level ? `Level & Subject: ${payload.level}` : '',
        `Programme: ${payload.programme || 'Recommend one for us'}`,
        `Preferred Date: ${payload.preferredDate || 'Flexible'}`,
        `Estimated Group Size: ${payload.pax || 'TBC'}`,
        '',
        `Notes: ${payload.notes || 'None'}`
      ].filter(Boolean).join('\n');

      const mailtoHref = `mailto:hello@singaporesimplified.com?subject=${subject}&body=${encodeURIComponent(bodyLines)}`;
      successBox.innerHTML = `<strong>Thank you, ${payload.name || 'there'}.</strong> Your enquiry details are ready. <a href="${mailtoHref}" style="color:inherit;text-decoration:underline;font-weight:600;">Click here to send via email</a> or write directly to <a href="mailto:hello@singaporesimplified.com" style="color:inherit;text-decoration:underline;">hello@singaporesimplified.com</a>.`;
      successBox.classList.add('is-visible');
    }
  } catch (err) {
    successBox.innerHTML = `<strong>Could not send automatically.</strong> Please email us directly at <a href="mailto:hello@singaporesimplified.com" style="color:inherit;text-decoration:underline;">hello@singaporesimplified.com</a> and we will reply within 1 business day.`;
    successBox.classList.add('is-visible');
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = originalBtnText;
  }
});

renderTours('all');
setEnquiryMode('tourist');
