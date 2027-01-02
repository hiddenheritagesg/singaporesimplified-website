// Singapore Simplified: Interactive OneMap Explorer, Live Daily Events, Interest Personalisation & Meet-in-the-Middle

(function () {
  const DATA = window.EXPLORE_DATA || { mrt: [], places: [], events: [], updatedAt: '', today: '' };
  const MRT = DATA.mrt || [];
  const TODAY_STR = DATA.today || new Date().toISOString().slice(0, 10);

  // Compute weekend window (next upcoming Sat/Sun or current Sat/Sun)
  const todayDate = new Date(TODAY_STR + 'T00:00:00+08:00');
  const dayOfWeek = todayDate.getDay(); // 0 Sun .. 6 Sat
  const satOffset = dayOfWeek === 0 ? -1 : (6 - dayOfWeek);
  const satDate = new Date(todayDate.getTime() + satOffset * 86400000);
  const sunDate = new Date(satDate.getTime() + 86400000);
  const SAT_STR = satDate.toISOString().slice(0, 10);
  const SUN_STR = sunDate.toISOString().slice(0, 10);
  const IN_5_DAYS = new Date(todayDate.getTime() + 5 * 86400000).toISOString().slice(0, 10);

  function annotateEvent(ev) {
    const start = ev.startDate || TODAY_STR;
    const end = ev.endDate || start;
    const onToday = Boolean(ev.recurring) || (start <= TODAY_STR && end >= TODAY_STR);
    const thisWeekend = Boolean(ev.recurring) || (start <= SUN_STR && end >= SAT_STR);
    const endingSoon = !ev.recurring && end >= TODAY_STR && end <= IN_5_DAYS;
    return {
      ...ev,
      isEvent: true,
      eventCat: ev.cat || 'community',
      cat: 'events',
      area: ev.venue || ev.mrt || 'Singapore',
      onToday,
      thisWeekend,
      endingSoon
    };
  }

  const EVENTS = (DATA.events || []).map(annotateEvent);
  const PLACES = (DATA.places || []).map(p => ({ ...p, isEvent: false }));
  const ALL_ITEMS = [...EVENTS, ...PLACES];

  const CAT_LABELS = {
    events: 'Live Event',
    food: 'Food & Hawkers',
    cafes: 'Independent Cafe',
    arts: 'Arts & Music',
    heritage: 'Heritage & Monuments',
    parks: 'Parks & Outdoors',
    sports: 'Sports & Active',
    hobbies: 'Hobbies & Craft',
    community: 'Social Impact',
    attractions: 'Landmark',
    learning: 'Museum & Library'
  };

  const INTEREST_OPTIONS = [
    { id: 'events', label: 'Live Events' },
    { id: 'food', label: 'Hawkers & Food' },
    { id: 'cafes', label: 'Independent Cafes' },
    { id: 'arts', label: 'Arts & Music' },
    { id: 'heritage', label: 'Heritage & History' },
    { id: 'parks', label: 'Parks & Nature' },
    { id: 'sports', label: 'Sports & Climbing' },
    { id: 'hobbies', label: 'Hobbies & Bookshops' },
    { id: 'community', label: 'Social Enterprises' },
    { id: 'learning', label: 'Museums & Libraries' }
  ];

  const TOUR_MAP = {
    'SS-T008': {
      title: 'Chinatown, Little India & Kampong Gelam Walk',
      meta: '3.5 hrs · S$78/pax · MRT hops & audio headsets included',
      blurb: 'Want the living cultural stories behind these three heritage districts? Walk them with a local guide in one well-paced morning.'
    },
    'SS-T009': {
      title: 'Hawker Culture Decoded: Street Food Walk',
      meta: '3 hrs · S$118/pax · 7 local tastings included',
      blurb: 'Taste 7 iconic hawker dishes, learn tissue-packet chope rules, and master local kopi lingo on foot.'
    },
    'SS-F001': {
      title: 'Singapore 101: Colonial Core to Marina Bay',
      meta: '2.5 hrs · S$68/pax · Ideal first-day orientation',
      blurb: 'Walk from the Singapore River and colonial landmarks to Marina Bay while unpacking how modern Singapore works.'
    },
    'SS-T010': {
      title: 'Singapore After Dark: Skyline, Stories & Satay',
      meta: '2.5 hrs · S$85/pax · Sunset walk + light show + Satay Street',
      blurb: 'Explore the Marina Bay waterfront in cooler evening breezes, hear the skyline stories, and finish near Satay Street.'
    },
    'SS-T001': {
      title: 'How 80% Live: Public Housing (HDB) Explained',
      meta: '2.5 hrs · S$75/pax · Tourist walk & School Learning Journey',
      blurb: 'Step inside a real Singapore public housing estate to decode town planning, void decks, and ethnic integration.'
    },
    'SS-T002': {
      title: 'From Kampong to Metropolis: Singapore’s Last Village',
      meta: '2.5 hrs · S$75/pax · Tourist walk & School Learning Journey',
      blurb: 'Visit mainland Singapore’s last surviving traditional kampong with respectful local storytelling and wet-weather planning.'
    }
  };

  function loadJsonStorage(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (_) {
      return fallback;
    }
  }

  function loadSavedIds() {
    const params = new URLSearchParams(window.location.search);
    const shared = params.get('plan');
    if (shared) {
      const validSet = new Set(ALL_ITEMS.map(p => p.id));
      const ids = shared.split(',').filter(id => validSet.has(id));
      if (ids.length) {
        try { localStorage.setItem('ss_sg_plan_v1', JSON.stringify(ids)); } catch (_) {}
        return ids;
      }
    }
    return loadJsonStorage('ss_sg_plan_v1', []);
  }

  const state = {
    cat: 'all',
    search: '',
    toggles: { onToday: false, thisWeekend: false, free: false, hiddenGem: false, rainyDay: false, nearMrt: false },
    interests: loadJsonStorage('ss_sg_interests_v1', []),
    meetupStations: [],
    midpoint: null,
    savedIds: loadSavedIds(),
    pageSize: 36,
    visibleCount: 36,
    mapStyle: 'Default',
    planOnlyOnMap: false
  };

  function persistSavedIds() {
    try { localStorage.setItem('ss_sg_plan_v1', JSON.stringify(state.savedIds)); } catch (_) {}
    document.getElementById('plan-count').textContent = state.savedIds.length;
  }

  function persistInterests() {
    try { localStorage.setItem('ss_sg_interests_v1', JSON.stringify(state.interests)); } catch (_) {}
  }

  function haversineM(lat1, lng1, lat2, lng2) {
    const R = 6371000;
    const toRad = d => (d * Math.PI) / 180;
    const dLat = toRad(lat2 - lat1);
    const dLng = toRad(lng2 - lng1);
    const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) ** 2;
    return Math.round(2 * R * Math.asin(Math.sqrt(a)));
  }

  function formatDist(m) {
    if (m < 1000) return `${m}m`;
    return `${(m / 1000).toFixed(1)} km`;
  }

  function formatShortDate(iso) {
    if (!iso || iso.length < 10) return '';
    const d = new Date(iso + 'T00:00:00+08:00');
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleDateString('en-SG', { weekday: 'short', day: 'numeric', month: 'short' });
  }

  function formatEventWindow(ev) {
    if (ev.timeNote) return ev.timeNote;
    if (ev.startDate === ev.endDate) return formatShortDate(ev.startDate);
    return `${formatShortDate(ev.startDate)} to ${formatShortDate(ev.endDate)}`;
  }

  function escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  // Initialize Leaflet + Official Free OneMap Singapore Tiles
  const map = L.map('sg-map', {
    center: [1.318, 103.845],
    zoom: 12,
    minZoom: 11,
    maxZoom: 18,
    maxBounds: [[1.14, 103.56], [1.49, 104.10]],
    preferCanvas: true
  });

  const TILE_URLS = {
    Default: 'https://www.onemap.gov.sg/maps/tiles/Default/{z}/{x}/{y}.png',
    Grey: 'https://www.onemap.gov.sg/maps/tiles/Grey/{z}/{x}/{y}.png'
  };

  let tileLayer = L.tileLayer(TILE_URLS.Default, {
    attribution: 'Map data © Singapore Land Authority (OneMap)',
    detectRetina: true
  }).addTo(map);

  const placesLayer = L.layerGroup().addTo(map);
  const meetupLayer = L.layerGroup().addTo(map);
  const markersById = new Map();

  function markerColor(item) {
    if (item.isEvent || item.editorial) return '#C83E37';
    if (item.cat === 'food' || item.cat === 'cafes' || item.cat === 'hobbies') return '#B5892E';
    if (item.cat === 'parks' || item.cat === 'sports' || item.cat === 'community') return '#1E7F74';
    return '#172A45';
  }

  function recalcMidpoint() {
    if (state.meetupStations.length < 2) {
      state.midpoint = null;
      return;
    }
    const pts = state.meetupStations.map(name => MRT.find(s => s.name === name)).filter(Boolean);
    if (pts.length < 2) {
      state.midpoint = null;
      return;
    }
    const lat = pts.reduce((acc, s) => acc + s.lat, 0) / pts.length;
    const lng = pts.reduce((acc, s) => acc + s.lng, 0) / pts.length;
    let bestSt = MRT[0];
    let bestD = Infinity;
    for (const st of MRT) {
      const d = haversineM(lat, lng, st.lat, st.lng);
      if (d < bestD) {
        bestD = d;
        bestSt = st;
      }
    }
    state.midpoint = { lat, lng, nearestMrt: bestSt.name, mrtDist: bestD, points: pts };
  }

  function matchesInterests(item) {
    if (!state.interests.length) return false;
    if (state.interests.includes(item.cat)) return true;
    if (item.isEvent && state.interests.includes(item.eventCat)) return true;
    return false;
  }

  function getFilteredItems() {
    const q = state.search.trim().toLowerCase();
    let list = ALL_ITEMS.filter(item => {
      if (state.planOnlyOnMap && !state.savedIds.includes(item.id)) return false;
      if (state.cat === 'editorial' && !item.editorial) return false;
      if (state.cat === 'events' && !item.isEvent) return false;
      if (state.cat !== 'all' && state.cat !== 'editorial' && state.cat !== 'events') {
        if (item.isEvent) {
          if (item.eventCat !== state.cat) return false;
        } else if (item.cat !== state.cat) {
          return false;
        }
      }
      if (state.toggles.onToday && !item.onToday) return false;
      if (state.toggles.thisWeekend && !item.thisWeekend) return false;
      if (state.toggles.free && !item.free) return false;
      if (state.toggles.hiddenGem && !item.hiddenGem) return false;
      if (state.toggles.rainyDay && !item.rainyDay) return false;
      if (state.toggles.nearMrt && (item.mrtDist || 9999) > 600) return false;
      if (q) {
        const hay = `${item.name} ${item.venue || ''} ${item.area || ''} ${item.mrt || ''} ${item.summary || ''} ${item.address || ''} ${item.source || ''} ${CAT_LABELS[item.cat] || ''}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    if (state.midpoint) {
      list = list
        .map(p => ({ ...p, _midDist: haversineM(p.lat, p.lng, state.midpoint.lat, state.midpoint.lng) }))
        .sort((a, b) => a._midDist - b._midDist);
    } else {
      list = list.slice().sort((a, b) => {
        // Personalised interests boost first
        const aInt = matchesInterests(a) ? 1 : 0;
        const bInt = matchesInterests(b) ? 1 : 0;
        if (aInt !== bInt) return bInt - aInt;

        // If viewing Events tab, sort On Today / Soonest first
        if (state.cat === 'events' || state.toggles.onToday || state.toggles.thisWeekend) {
          const aToday = a.onToday ? 1 : 0;
          const bToday = b.onToday ? 1 : 0;
          if (aToday !== bToday) return bToday - aToday;
          return String(a.startDate || '9999').localeCompare(String(b.startDate || '9999'));
        }

        // Otherwise Editorial Picks -> On Today Live Events -> Nearest MRT
        const aScore = (a.editorial ? 4 : 0) + (a.onToday ? 3 : 0) + (a.thisWeekend ? 2 : 0) + (a.isEvent ? 1 : 0);
        const bScore = (b.editorial ? 4 : 0) + (b.onToday ? 3 : 0) + (b.thisWeekend ? 2 : 0) + (b.isEvent ? 1 : 0);
        if (aScore !== bScore) return bScore - aScore;
        return (a.mrtDist || 9999) - (b.mrtDist || 9999);
      });
    }
    return list;
  }

  function renderInterestsBar() {
    const bar = document.getElementById('interests-bar');
    const clearBtn = document.getElementById('btn-clear-interests');
    const hint = document.getElementById('interests-hint');

    bar.innerHTML = INTEREST_OPTIONS.map(opt => {
      const active = state.interests.includes(opt.id);
      return `<button type="button" class="interest-pill ${active ? 'is-selected' : ''}" data-interest="${opt.id}">${escapeHtml(opt.label)}</button>`;
    }).join('');

    clearBtn.hidden = state.interests.length === 0;
    hint.textContent = state.interests.length
      ? `Boosting ${state.interests.length} selected interest${state.interests.length > 1 ? 's' : ''} to the top of your feed`
      : 'Pick 1 or more to personalise your feed (saved locally, no sign-up needed)';

    bar.querySelectorAll('[data-interest]').forEach(btn => {
      btn.addEventListener('click', () => {
        const id = btn.dataset.interest;
        const idx = state.interests.indexOf(id);
        if (idx === -1) state.interests.push(id);
        else state.interests.splice(idx, 1);
        persistInterests();
        renderInterestsBar();
        renderEventsSpotlight();
        renderAll(false);
      });
    });
  }

  function renderEventsSpotlight() {
    const section = document.getElementById('events-spotlight');
    const strip = document.getElementById('events-strip');
    if (!EVENTS.length) {
      section.hidden = true;
      return;
    }

    // Hide spotlight when already viewing Events tab or active search to save vertical space
    section.hidden = state.cat === 'events' || state.search.trim().length > 0;
    if (section.hidden) return;

    const picked = EVENTS.slice().sort((a, b) => {
      const aInt = matchesInterests(a) ? 2 : 0;
      const bInt = matchesInterests(b) ? 2 : 0;
      const aLive = (a.onToday && !a.recurring ? 3 : 0) + (a.thisWeekend && !a.recurring ? 2 : 0) + (a.free ? 1 : 0);
      const bLive = (b.onToday && !b.recurring ? 3 : 0) + (b.thisWeekend && !b.recurring ? 2 : 0) + (b.free ? 1 : 0);
      return (bInt + bLive) - (aInt + aLive);
    }).slice(0, 4);

    strip.innerHTML = picked.map(ev => {
      const tags = [];
      if (ev.onToday) tags.push('<span class="badge badge--live">On Today</span>');
      else if (ev.thisWeekend) tags.push('<span class="badge badge--weekend">This Weekend</span>');
      else if (ev.endingSoon) tags.push('<span class="badge badge--ending">Ending Soon</span>');
      if (ev.free) tags.push('<span class="badge">Free</span>');
      return `
        <article class="event-card" data-spotlight-id="${escapeHtml(ev.id)}">
          <div>
            <div class="event-card__tags">${tags.join('')}</div>
            <h3 class="event-card__title">${escapeHtml(ev.name)}</h3>
            <div class="event-card__meta">${escapeHtml(formatEventWindow(ev))} · ${escapeHtml(ev.mrt)} MRT</div>
            <p class="event-card__desc">${escapeHtml(ev.summary)}</p>
          </div>
          <span class="text-link">Event details →</span>
        </article>
      `;
    }).join('');

    strip.querySelectorAll('[data-spotlight-id]').forEach(card => {
      card.addEventListener('click', () => {
        const id = card.dataset.spotlightId;
        focusPlaceOnMap(id);
        openPlaceModal(id);
      });
    });
  }

  function renderMap(list) {
    placesLayer.clearLayers();
    meetupLayer.clearLayers();
    markersById.clear();

    const ordered = list.slice().sort((a, b) => ((a.editorial || a.isEvent) ? 1 : 0) - ((b.editorial || b.isEvent) ? 1 : 0));
    ordered.forEach(item => {
      const color = markerColor(item);
      const highlight = item.editorial || item.onToday;
      const marker = L.circleMarker([item.lat, item.lng], {
        radius: highlight ? 7 : 4.5,
        color: '#F4EFE6',
        weight: highlight ? 1.8 : 0.9,
        fillColor: color,
        fillOpacity: highlight ? 0.95 : 0.72
      });

      const sub = item.isEvent
        ? `Live Event · ${formatEventWindow(item)}`
        : `${CAT_LABELS[item.cat] || item.cat} · ${item.mrt} MRT (${formatDist(item.mrtDist || 0)})`;

      marker.bindPopup(`
        <div class="map-popup">
          <h4>${escapeHtml(item.name)}</h4>
          <p>${escapeHtml(sub)}</p>
          <button type="button" class="text-link" data-open-place="${escapeHtml(item.id)}">Inspect details →</button>
        </div>
      `);
      marker.on('popupopen', () => {
        setTimeout(() => {
          const btn = document.querySelector(`[data-open-place="${item.id}"]`);
          if (btn) btn.addEventListener('click', () => openPlaceModal(item.id));
        }, 0);
      });
      marker.addTo(placesLayer);
      markersById.set(item.id, marker);
    });

    if (state.meetupStations.length) {
      const pts = state.meetupStations.map(n => MRT.find(s => s.name === n)).filter(Boolean);
      pts.forEach((st, idx) => {
        L.circleMarker([st.lat, st.lng], {
          radius: 9,
          color: '#FFFFFF',
          weight: 2.5,
          fillColor: '#172A45',
          fillOpacity: 1
        }).bindTooltip(`Person ${idx + 1}: ${st.name} MRT`, { permanent: false, direction: 'top' }).addTo(meetupLayer);
      });

      if (state.midpoint) {
        L.circle([state.midpoint.lat, state.midpoint.lng], {
          radius: 1800,
          color: '#C83E37',
          weight: 1.5,
          dashArray: '6, 6',
          fillColor: '#C83E37',
          fillOpacity: 0.08
        }).addTo(meetupLayer);

        L.circleMarker([state.midpoint.lat, state.midpoint.lng], {
          radius: 9,
          color: '#FFFFFF',
          weight: 2.5,
          fillColor: '#C83E37',
          fillOpacity: 1
        }).bindTooltip(`Midpoint · Near ${state.midpoint.nearestMrt} MRT`, { permanent: true, direction: 'top' }).addTo(meetupLayer);

        pts.forEach(st => {
          L.polyline([[st.lat, st.lng], [state.midpoint.lat, state.midpoint.lng]], {
            color: '#172A45',
            weight: 1.2,
            dashArray: '4, 6',
            opacity: 0.55
          }).addTo(meetupLayer);
        });
      }
    }
  }

  function renderList(list) {
    const container = document.getElementById('places-list');
    const loadMoreBtn = document.getElementById('btn-load-more');
    const statusEl = document.getElementById('results-status');

    statusEl.textContent = state.planOnlyOnMap
      ? `Showing ${list.length} saved item${list.length === 1 ? '' : 's'} (My SG Plan)`
      : `Showing ${list.length} of ${ALL_ITEMS.length} places & events`;

    if (!list.length) {
      container.innerHTML = `
        <div class="empty-state">
          <h3>No matching places or events found</h3>
          <p>Try clearing a quick filter toggle or searching another neighbourhood like Bugis, Chinatown, Tiong Bahru, or Bishan.</p>
        </div>
      `;
      loadMoreBtn.hidden = true;
      return;
    }

    const slice = list.slice(0, state.visibleCount);
    container.innerHTML = slice.map(item => {
      const isSaved = state.savedIds.includes(item.id);
      const badges = [];
      if (item.onToday) badges.push('<span class="badge badge--live">On Today</span>');
      else if (item.thisWeekend) badges.push('<span class="badge badge--weekend">This Weekend</span>');
      if (item.endingSoon) badges.push('<span class="badge badge--ending">Ending Soon</span>');
      if (item.editorial) badges.push('<span class="badge badge--editorial">Editorial Pick</span>');
      if (typeof item._midDist === 'number') badges.push(`<span class="badge badge--midpoint">${formatDist(item._midDist)} from midpoint</span>`);
      if (item.free) badges.push('<span class="badge">Free</span>');
      if (item.hiddenGem) badges.push('<span class="badge">Hidden Gem</span>');
      if (item.rainyDay) badges.push('<span class="badge">Rainy-Day</span>');

      const thumbHtml = item.photo
        ? `<div class="place-row__thumb"><img src="${escapeHtml(item.photo)}" alt="${escapeHtml(item.name)}" loading="lazy" /></div>`
        : '';

      const kickerLeft = item.isEvent
        ? `Live Event · ${formatEventWindow(item)}`
        : (CAT_LABELS[item.cat] || item.cat);

      return `
        <article class="place-row ${item.photo ? 'has-photo' : ''}" data-place-id="${escapeHtml(item.id)}">
          ${thumbHtml}
          <div class="place-row__body">
            <div class="place-row__kicker">
              <span class="place-cat place-cat--${escapeHtml(item.cat)}">${escapeHtml(kickerLeft)}</span>
              <span class="place-mrt">${escapeHtml(item.mrt || 'Singapore')} MRT · ${formatDist(item.mrtDist || 0)}</span>
            </div>
            <h3 class="place-row__title">${escapeHtml(item.name)}</h3>
            <p class="place-row__desc">${escapeHtml(item.summary)}</p>
            <div class="place-row__foot">
              <div class="place-badges">${badges.join('')}</div>
              <div class="place-row__actions">
                <button type="button" class="save-btn ${isSaved ? 'is-saved' : ''}" data-save-id="${escapeHtml(item.id)}">${isSaved ? 'Saved' : '+ Save'}</button>
                <span class="text-link">Details →</span>
              </div>
            </div>
          </div>
        </article>
      `;
    }).join('');

    if (list.length > state.visibleCount) {
      loadMoreBtn.hidden = false;
      loadMoreBtn.textContent = `Load more (${list.length - state.visibleCount} remaining)`;
    } else {
      loadMoreBtn.hidden = true;
    }

    container.querySelectorAll('.place-row').forEach(row => {
      row.addEventListener('click', e => {
        const saveBtn = e.target.closest('[data-save-id]');
        if (saveBtn) {
          e.stopPropagation();
          toggleSave(saveBtn.dataset.saveId);
          return;
        }
        const id = row.dataset.placeId;
        focusPlaceOnMap(id);
        openPlaceModal(id);
      });
    });
  }

  function focusPlaceOnMap(id) {
    const p = ALL_ITEMS.find(x => x.id === id);
    if (!p) return;
    map.setView([p.lat, p.lng], Math.max(map.getZoom(), 15), { animate: true });
    const marker = markersById.get(id);
    if (marker) marker.openPopup();
  }

  function toggleSave(id) {
    const idx = state.savedIds.indexOf(id);
    if (idx === -1) state.savedIds.push(id);
    else state.savedIds.splice(idx, 1);
    persistSavedIds();
    renderAll(false);
    const modalBtn = document.querySelector('#place-modal [data-modal-save]');
    if (modalBtn && modalBtn.dataset.modalSave === id) {
      const saved = state.savedIds.includes(id);
      modalBtn.textContent = saved ? 'Saved in My SG Plan' : '+ Save to My SG Plan';
      modalBtn.classList.toggle('btn--primary', saved);
      modalBtn.classList.toggle('btn--outline', !saved);
    }
  }

  function openPlaceModal(id) {
    const p = ALL_ITEMS.find(x => x.id === id);
    if (!p) return;
    const isSaved = state.savedIds.includes(p.id);
    const tourInfo = p.tour ? TOUR_MAP[p.tour] : null;
    const gmapsUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent((p.venue || p.name) + ' Singapore')}`;

    const body = document.getElementById('place-modal-body');
    body.innerHTML = `
      <div class="tour-entry__meta" style="margin-bottom:6px;padding-right:36px;">
        <span class="tour-entry__track">${escapeHtml(p.isEvent ? 'Live Event' : (CAT_LABELS[p.cat] || p.cat))}${p.editorial ? ' · Editorial Pick' : ''}</span>
        <span class="tour-entry__code">${escapeHtml(p.source || 'Singapore Open Data')}</span>
      </div>
      <h3>${escapeHtml(p.name)}</h3>
      ${p.photo ? `<img class="modal-photo" src="${escapeHtml(p.photo)}" alt="${escapeHtml(p.name)}" />` : ''}
      <p style="color:var(--slate);margin:8px 0 14px;">${escapeHtml(p.summary)}</p>

      <div class="modal__meta-grid">
        ${p.isEvent ? `<div><strong>When</strong><br><span style="color:var(--slate)">${escapeHtml(formatEventWindow(p))}</span></div>` : ''}
        ${p.venue ? `<div><strong>Venue</strong><br><span style="color:var(--slate)">${escapeHtml(p.venue)}</span></div>` : ''}
        <div><strong>Nearest MRT</strong><br><span style="color:var(--slate)">${escapeHtml(p.mrt)} MRT (${formatDist(p.mrtDist || 0)})${p.mrtExit ? ' · ' + escapeHtml(p.mrtExit) : ''}</span></div>
        ${p.busCode ? `<div><strong>Nearest Bus Stop</strong><br><span style="color:var(--slate)">${escapeHtml(p.busName)} (${escapeHtml(p.busCode)}) · ${formatDist(p.busDist || 0)}</span></div>` : ''}
        <div><strong>Entry</strong><br><span style="color:var(--slate)">${p.free ? 'Free entry' : 'Ticketed / paid'}${p.rainyDay ? ' · Rainy-day friendly' : ''}</span></div>
        ${p.bestTime ? `<div><strong>Best Time to Go</strong><br><span style="color:var(--slate)">${escapeHtml(p.bestTime)}</span></div>` : ''}
        ${p.address ? `<div><strong>Address</strong><br><span style="color:var(--slate)">${escapeHtml(p.address)}</span></div>` : ''}
      </div>

      ${p.tip ? `<div class="modal-tip-box"><strong>Local Guide Tip:</strong> ${escapeHtml(p.tip)}</div>` : ''}

      ${tourInfo ? `
        <div class="modal-tour-card">
          <span class="modal-tour-card__label">Explore This Area on Foot · ${escapeHtml(p.tour)}</span>
          <h4>${escapeHtml(tourInfo.title)}</h4>
          <p>${escapeHtml(tourInfo.blurb)} <br><strong>${escapeHtml(tourInfo.meta)}</strong></p>
          <a href="../#enquire" class="btn btn--primary btn--sm">Enquire About This Walk →</a>
        </div>
      ` : ''}

      <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:16px;">
        <button type="button" class="btn ${isSaved ? 'btn--primary' : 'btn--outline'} btn--sm" data-modal-save="${escapeHtml(p.id)}">${isSaved ? 'Saved in My SG Plan' : '+ Save to My SG Plan'}</button>
        ${p.url ? `<a href="${escapeHtml(p.url)}" target="_blank" rel="noopener" class="btn btn--primary btn--sm">${p.isEvent ? 'Event Details / Tickets ↗' : 'Official Info ↗'}</a>` : ''}
        <a href="${gmapsUrl}" target="_blank" rel="noopener" class="btn btn--outline btn--sm">Open in Google Maps →</a>
      </div>
    `;

    body.querySelector('[data-modal-save]').addEventListener('click', () => toggleSave(p.id));
    document.getElementById('place-modal').classList.add('is-open');
    document.body.style.overflow = 'hidden';
  }

  function closeModal(id) {
    document.getElementById(id).classList.remove('is-open');
    document.body.style.overflow = '';
  }

  function renderMeetupUI() {
    const peopleEl = document.getElementById('meetup-people');
    const summaryEl = document.getElementById('meetup-summary');

    peopleEl.innerHTML = state.meetupStations.map((st, idx) => `
      <span class="person-tag">
        Person ${idx + 1}: ${escapeHtml(st)} MRT
        <button type="button" data-remove-person="${idx}" aria-label="Remove ${escapeHtml(st)}">×</button>
      </span>
    `).join('');

    peopleEl.querySelectorAll('[data-remove-person]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.meetupStations.splice(Number(btn.dataset.removePerson), 1);
        recalcMidpoint();
        renderMeetupUI();
        renderAll(true);
      });
    });

    if (state.midpoint) {
      summaryEl.hidden = false;
      summaryEl.innerHTML = `Central meeting zone calculated near <strong>${escapeHtml(state.midpoint.nearestMrt)} MRT</strong>. All places and live events below are sorted by shortest distance to your group's midpoint.`;
    } else if (state.meetupStations.length === 1) {
      summaryEl.hidden = false;
      summaryEl.textContent = 'Add at least 1 more starting MRT station to calculate the midpoint.';
    } else {
      summaryEl.hidden = true;
    }
  }

  function renderPlanModal() {
    const listEl = document.getElementById('plan-list');
    const saved = state.savedIds.map(id => ALL_ITEMS.find(p => p.id === id)).filter(Boolean);
    if (!saved.length) {
      listEl.innerHTML = '<p style="color:var(--slate);padding:16px 0;margin:0;">No places or events saved yet. Tap "+ Save" on any listing to build your Singapore plan.</p>';
      return;
    }
    listEl.innerHTML = saved.map(p => `
      <div class="plan-item">
        <div>
          <strong>${escapeHtml(p.name)}</strong>
          <span>${escapeHtml(p.isEvent ? 'Live Event · ' + formatEventWindow(p) : (CAT_LABELS[p.cat] || p.cat))} · ${escapeHtml(p.mrt)} MRT</span>
        </div>
        <button type="button" class="save-btn" data-remove-saved="${escapeHtml(p.id)}">Remove</button>
      </div>
    `).join('');

    listEl.querySelectorAll('[data-remove-saved]').forEach(btn => {
      btn.addEventListener('click', () => {
        toggleSave(btn.dataset.removeSaved);
        renderPlanModal();
      });
    });
  }

  function renderAll(fitMap = false) {
    const filtered = getFilteredItems();
    renderList(filtered);
    renderMap(filtered);

    if (fitMap && state.midpoint) {
      const bounds = L.latLngBounds(state.midpoint.points.map(s => [s.lat, s.lng]));
      map.fitBounds(bounds.pad(0.28));
    } else if (fitMap && state.planOnlyOnMap && filtered.length) {
      const bounds = L.latLngBounds(filtered.map(p => [p.lat, p.lng]));
      map.fitBounds(bounds.pad(0.25));
    }
  }

  // Populate MRT dropdown
  const mrtSelect = document.getElementById('meetup-station-select');
  MRT.slice().sort((a, b) => a.name.localeCompare(b.name)).forEach(st => {
    const opt = document.createElement('option');
    opt.value = st.name;
    opt.textContent = `${st.name} MRT (${st.lines})`;
    mrtSelect.appendChild(opt);
  });

  // Initial counts & stamp
  document.getElementById('total-count').textContent = ALL_ITEMS.length.toLocaleString();
  document.getElementById('events-tab-count').textContent = EVENTS.length;
  if (DATA.updatedAt) {
    document.getElementById('updated-stamp').textContent = `Live Events Updated ${DATA.updatedAt}`;
  }
  persistSavedIds();

  // Event bindings
  document.getElementById('place-search').addEventListener('input', e => {
    state.search = e.target.value;
    state.planOnlyOnMap = false;
    state.visibleCount = state.pageSize;
    renderEventsSpotlight();
    renderAll(false);
  });

  document.querySelectorAll('.explore-tabs .filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.explore-tabs .filter-btn').forEach(b => b.classList.remove('is-active'));
      btn.classList.add('is-active');
      state.cat = btn.dataset.cat;
      state.planOnlyOnMap = false;
      state.visibleCount = state.pageSize;
      renderEventsSpotlight();
      renderAll(false);
    });
  });

  document.getElementById('btn-see-all-events').addEventListener('click', () => {
    const evBtn = document.querySelector('.explore-tabs .filter-btn[data-cat="events"]');
    if (evBtn) evBtn.click();
  });

  document.getElementById('btn-clear-interests').addEventListener('click', () => {
    state.interests = [];
    persistInterests();
    renderInterestsBar();
    renderEventsSpotlight();
    renderAll(false);
  });

  document.querySelectorAll('.toggle-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      const key = chip.dataset.toggle;
      state.toggles[key] = !state.toggles[key];
      chip.classList.toggle('is-active', state.toggles[key]);
      state.planOnlyOnMap = false;
      state.visibleCount = state.pageSize;
      renderAll(false);
    });
  });

  document.getElementById('btn-load-more').addEventListener('click', () => {
    state.visibleCount += state.pageSize;
    renderList(getFilteredItems());
  });

  document.getElementById('btn-surprise').addEventListener('click', () => {
    const pool = getFilteredItems();
    const preferred = pool.filter(p => p.editorial || p.hiddenGem || p.onToday);
    const list = preferred.length ? preferred : pool;
    if (!list.length) return;
    const pick = list[Math.floor(Math.random() * list.length)];
    focusPlaceOnMap(pick.id);
    openPlaceModal(pick.id);
  });

  const meetupPanel = document.getElementById('meetup-panel');
  document.getElementById('btn-toggle-meetup').addEventListener('click', () => {
    meetupPanel.hidden = !meetupPanel.hidden;
  });

  document.getElementById('btn-add-person').addEventListener('click', () => {
    const val = mrtSelect.value;
    if (!val || state.meetupStations.length >= 5) return;
    state.meetupStations.push(val);
    mrtSelect.value = '';
    recalcMidpoint();
    renderMeetupUI();
    renderAll(true);
  });

  document.getElementById('btn-clear-meetup').addEventListener('click', () => {
    state.meetupStations = [];
    state.midpoint = null;
    renderMeetupUI();
    renderAll(false);
    map.setView([1.318, 103.845], 12);
  });

  document.querySelectorAll('[data-preset]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.meetupStations = btn.dataset.preset.split(',');
      recalcMidpoint();
      renderMeetupUI();
      renderAll(true);
    });
  });

  document.getElementById('btn-map-style').addEventListener('click', e => {
    state.mapStyle = state.mapStyle === 'Default' ? 'Grey' : 'Default';
    map.removeLayer(tileLayer);
    tileLayer = L.tileLayer(TILE_URLS[state.mapStyle], {
      attribution: 'Map data © Singapore Land Authority (OneMap)',
      detectRetina: true
    }).addTo(map);
    e.target.textContent = `Style: ${state.mapStyle}`;
  });

  document.getElementById('btn-map-reset').addEventListener('click', () => {
    state.planOnlyOnMap = false;
    map.setView([1.318, 103.845], 12);
    renderAll(false);
  });

  const workspaceGrid = document.getElementById('workspace-grid');
  document.querySelectorAll('.view-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('is-active'));
      btn.classList.add('is-active');
      workspaceGrid.dataset.mobileView = btn.dataset.view;
      if (btn.dataset.view === 'map') {
        setTimeout(() => map.invalidateSize(), 60);
      }
    });
  });

  document.getElementById('btn-open-plan').addEventListener('click', () => {
    document.getElementById('plan-toast').textContent = '';
    renderPlanModal();
    document.getElementById('plan-modal').classList.add('is-open');
    document.body.style.overflow = 'hidden';
  });

  document.getElementById('btn-copy-plan').addEventListener('click', async () => {
    const toast = document.getElementById('plan-toast');
    if (!state.savedIds.length) {
      toast.textContent = 'Save at least one place or event first.';
      return;
    }
    const shareUrl = `${window.location.origin}${window.location.pathname}?plan=${state.savedIds.join(',')}`;
    try {
      await navigator.clipboard.writeText(shareUrl);
      toast.textContent = 'Shareable plan link copied to clipboard.';
    } catch (_) {
      toast.textContent = `Copy link: ${shareUrl}`;
    }
  });

  document.getElementById('btn-show-plan-map').addEventListener('click', () => {
    if (!state.savedIds.length) return;
    state.planOnlyOnMap = true;
    closeModal('plan-modal');
    renderAll(true);
  });

  document.getElementById('btn-clear-plan').addEventListener('click', () => {
    state.savedIds = [];
    state.planOnlyOnMap = false;
    persistSavedIds();
    renderPlanModal();
    renderAll(false);
  });

  document.getElementById('close-place-modal').addEventListener('click', () => closeModal('place-modal'));
  document.getElementById('close-plan-modal').addEventListener('click', () => closeModal('plan-modal'));
  ['place-modal', 'plan-modal'].forEach(mid => {
    document.getElementById(mid).addEventListener('click', e => {
      if (e.target.id === mid) closeModal(mid);
    });
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      closeModal('place-modal');
      closeModal('plan-modal');
    }
  });

  const navbar = document.querySelector('.navbar');
  document.getElementById('menu-toggle').addEventListener('click', () => {
    navbar.classList.toggle('is-mobile-open');
  });

  renderInterestsBar();
  renderEventsSpotlight();
  renderAll(false);
})();
