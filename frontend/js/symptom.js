/* ======================================================================
   symptom.js — index.html: symptom entry UI + "Check symptoms" submission
   ====================================================================== */

(function(){
  Session.requireAuth();
  renderNavbar('index');

  const user = Session.getUser();
  document.getElementById('heroGreeting').textContent = user ? `Hi ${user.name.split(' ')[0]}, what's going on?` : "What's going on?";

  let symptoms = [];
  let allSuggestions = [];

  const chipsEl = document.getElementById('chips');
  const inputEl = document.getElementById('symptomInput');
  const addBtn = document.getElementById('addBtn');
  const autocompleteEl = document.getElementById('autocompleteList');
  const submitBtn = document.getElementById('submitBtn');
  const submitHint = document.getElementById('submitHint');
  const suggestPills = document.getElementById('suggestPills');
  const locationInput = document.getElementById('locationInput');
  const errorBox = document.getElementById('checkError');

  async function loadSuggestions(){
    try {
      const data = await apiFetch('/symptoms/suggestions', { auth: false });
      allSuggestions = data.suggestions || [];
      renderCommonPills(allSuggestions.slice(0, 10));
    } catch (err){
      allSuggestions = [];
    }
  }

  function renderCommonPills(list){
    suggestPills.innerHTML = '';
    list.forEach(s => {
      const b = document.createElement('button');
      b.className = 'suggest-pill';
      b.type = 'button';
      b.textContent = s;
      b.onclick = () => addSymptom(s);
      suggestPills.appendChild(b);
    });
  }

  function renderChips(){
    chipsEl.innerHTML = '';
    symptoms.forEach((s, i) => {
      const c = document.createElement('div');
      c.className = 'chip';
      c.innerHTML = `<span>${s}</span>`;
      const x = document.createElement('button');
      x.type = 'button';
      x.textContent = '\u00d7';
      x.onclick = () => { symptoms.splice(i, 1); renderChips(); updateSubmit(); };
      c.appendChild(x);
      chipsEl.appendChild(c);
    });
  }

  function addSymptom(raw){
    const s = (raw || '').trim().toLowerCase();
    if (!s) return;
    if (symptoms.includes(s)){ inputEl.value = ''; hideAutocomplete(); return; }
    if (symptoms.length >= 10){ submitHint.textContent = 'Maximum 10 symptoms per check'; return; }
    symptoms.push(s);
    inputEl.value = '';
    hideAutocomplete();
    renderChips();
    updateSubmit();
  }

  function updateSubmit(){
    if (symptoms.length > 0){
      submitBtn.classList.add('active');
      submitHint.textContent = symptoms.length + ' symptom' + (symptoms.length > 1 ? 's' : '') + ' added';
    } else {
      submitBtn.classList.remove('active');
      submitHint.textContent = 'Add at least one symptom';
    }
  }

  function hideAutocomplete(){
    autocompleteEl.classList.remove('show');
    autocompleteEl.innerHTML = '';
  }

  function showAutocomplete(query){
    const matches = allSuggestions
      .filter(s => s.includes(query) && !symptoms.includes(s))
      .slice(0, 6);
    if (!matches.length){ hideAutocomplete(); return; }
    autocompleteEl.innerHTML = matches.map(m => `<div class="autocomplete-item">${m}</div>`).join('');
    autocompleteEl.classList.add('show');
    autocompleteEl.querySelectorAll('.autocomplete-item').forEach((el, i) => {
      el.addEventListener('click', () => addSymptom(matches[i]));
    });
  }

  inputEl.addEventListener('input', () => {
    const q = inputEl.value.trim().toLowerCase();
    if (q.length >= 2) showAutocomplete(q); else hideAutocomplete();
  });
  inputEl.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ','){
      e.preventDefault();
      addSymptom(inputEl.value);
    }
  });
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.type-row')) hideAutocomplete();
  });
  addBtn.addEventListener('click', () => addSymptom(inputEl.value));

  submitBtn.addEventListener('click', async () => {
    if (symptoms.length === 0) return;
    errorBox.classList.remove('show');
    submitBtn.disabled = true;
    submitBtn.textContent = 'Analyzing…';

    try {
      const result = await apiFetch('/symptoms/check', {
        method: 'POST',
        body: { symptoms, location: locationInput.value.trim() },
      });
      sessionStorage.setItem('mg_last_result', JSON.stringify(result));
      window.location.href = `result.html?id=${result.check_id}`;
    } catch (err){
      errorBox.textContent = err.message;
      errorBox.classList.add('show');
      submitBtn.disabled = false;
      submitBtn.textContent = 'Check symptoms';
    }
  });

  loadSuggestions();
  renderChips();
  updateSubmit();
})();
