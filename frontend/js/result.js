/* ======================================================================
   result.js — result.html: renders the outcome of one symptom check,
   either freshly submitted (sessionStorage) or reopened from History
   (fetched from GET /api/history/<id>).
   ====================================================================== */

const URGENCY_TITLES = {
  emergency: 'Emergency — seek care immediately',
  urgent: 'Urgent — see a doctor soon',
  nonurgent: 'Non-urgent — routine care',
};

const SPECIALIST_DESCRIPTIONS = {
  'General Physician': 'First point of contact for most everyday illnesses.',
  'Cardiologist': 'Heart and cardiovascular system specialist.',
  'Neurologist': 'Brain, spine and nervous system specialist.',
  'General Surgeon': 'Performs surgical procedures for acute conditions.',
  'Gastroenterologist': 'Digestive system and gut health specialist.',
  'Pulmonologist': 'Lungs and respiratory system specialist.',
  'ENT Specialist': 'Ear, nose and throat specialist.',
  'Urologist': 'Urinary tract and male reproductive system specialist.',
  'Dermatologist': 'Skin, hair and nail specialist.',
  'Psychiatrist': 'Mental health and emotional wellbeing specialist.',
};

(function(){
  Session.requireAuth();
  renderNavbar('index');

  const params = new URLSearchParams(window.location.search);
  const checkId = params.get('id');
  const content = document.getElementById('resultContent');
  const loadingNote = document.getElementById('loadingNote');

  function normalize(raw, fromHistory){
    if (!fromHistory){
      return raw; // already in the right shape (check_id, symptoms, predictions, specialist, urgency, hospitals)
    }
    return {
      check_id: raw.id,
      symptoms: raw.symptoms,
      predictions: raw.predictions,
      specialist: raw.specialist,
      urgency: {
        level: raw.urgency_level,
        title: URGENCY_TITLES[raw.urgency_level] || 'Assessment',
        text: raw.urgency_text,
      },
      hospitals: raw.hospitals,
      created_at: raw.created_at,
    };
  }

  function render(result){
    loadingNote.style.display = 'none';
    content.style.display = 'block';

    const u = result.urgency;
    const banner = document.getElementById('urgencyBanner');
    banner.className = 'urgency-banner urgency-' + u.level;
    document.getElementById('urgencyTitle').textContent = u.title;
    document.getElementById('urgencyText').textContent = u.text;

    const diseaseList = document.getElementById('diseaseList');
    diseaseList.innerHTML = '';
    (result.predictions || []).forEach(d => {
      const row = document.createElement('div');
      row.className = 'disease-row';
      row.innerHTML = `
        <div class="disease-name">${d.disease}</div>
        <div class="bar-track"><div class="bar-fill" style="width:0%" data-w="${d.confidence}"></div></div>
        <div class="disease-pct">${d.confidence}%</div>
      `;
      diseaseList.appendChild(row);
    });
    requestAnimationFrame(() => {
      diseaseList.querySelectorAll('.bar-fill').forEach(b => { b.style.width = b.dataset.w + '%'; });
    });

    document.getElementById('specialistName').textContent = result.specialist;
    document.getElementById('specialistDesc').textContent = SPECIALIST_DESCRIPTIONS[result.specialist] || '';

    renderHospitals(result.hospitals, result.specialist);

    document.getElementById('resultMeta').textContent =
      (result.symptoms || []).length + ' symptom' + ((result.symptoms || []).length > 1 ? 's' : '') + ' analyzed';
  }

  function renderHospitals(hospitals, specialist){
    const list = document.getElementById('hospitalList');
    list.innerHTML = '';
    (hospitals || []).forEach(h => {
      const card = document.createElement('div');
      card.className = 'hospital-card';
      card.innerHTML = `
        <div class="hospital-top">
          <div>
            <div class="hospital-name">${h.name}</div>
            <div class="hospital-addr">${h.address}${h.er ? ' · <span class="er-badge">24/7 ER</span>' : ''}</div>
          </div>
          <div class="hospital-dist">${Number(h.distance_km).toFixed(1)} km</div>
        </div>
        <div class="hospital-tags">
          ${h.specialties.map(s => `<span class="htag ${s === specialist ? 'match' : ''}">${s}</span>`).join('')}
        </div>
        <div class="hospital-actions">
          <a class="act-call" href="tel:${h.phone}">Call</a>
          <a class="act-dir" href="https://www.google.com/maps/search/${encodeURIComponent(h.name + ' ' + h.address)}" target="_blank" rel="noopener">Directions</a>
        </div>
      `;
      list.appendChild(card);
    });
  }

  async function load(){
    const cached = sessionStorage.getItem('mg_last_result');
    if (cached){
      const parsed = JSON.parse(cached);
      sessionStorage.removeItem('mg_last_result');
      if (!checkId || String(parsed.check_id) === checkId){
        render(normalize(parsed, false));
        return;
      }
    }

    if (!checkId){
      loadingNote.textContent = 'No result to show — start a new symptom check.';
      return;
    }

    try {
      const detail = await apiFetch(`/history/${checkId}`);
      render(normalize(detail, true));
    } catch (err){
      loadingNote.textContent = err.message || 'Could not load this result.';
    }
  }

  document.getElementById('newCheckBtn').addEventListener('click', () => {
    window.location.href = 'index.html';
  });

  load();
})();
