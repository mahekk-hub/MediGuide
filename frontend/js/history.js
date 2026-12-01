/* ======================================================================
   history.js — history.html: lists every past symptom check for the
   logged-in user (patients and doctors both see their own history).
   ====================================================================== */

(function(){
  Session.requireAuth();
  renderNavbar('history');

  const listEl = document.getElementById('historyList');
  const emptyEl = document.getElementById('historyEmpty');
  const loadingNote = document.getElementById('loadingNote');

  function formatDate(isoLike){
    // SQLite datetime('now') -> "YYYY-MM-DD HH:MM:SS" (UTC)
    const d = new Date(isoLike.replace(' ', 'T') + 'Z');
    if (isNaN(d.getTime())) return isoLike;
    return d.toLocaleString(undefined, {
      year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit',
    });
  }

  function render(history){
    loadingNote.style.display = 'none';

    if (!history.length){
      emptyEl.style.display = 'block';
      return;
    }

    listEl.innerHTML = history.map(h => `
      <a class="history-row" href="result.html?id=${h.id}">
        <div class="history-top">
          <div>
            <div class="history-disease">${h.top_disease || 'No strong match found'}</div>
            <div class="history-date">${formatDate(h.created_at)} · ${h.specialist}</div>
          </div>
          <span class="urgency-badge ${h.urgency_level}">${h.urgency_level}</span>
        </div>
        <div class="history-symptoms">${h.symptoms.join(', ')}</div>
      </a>
    `).join('');
  }

  async function load(){
    try {
      const data = await apiFetch('/history');
      render(data.history || []);
    } catch (err){
      loadingNote.textContent = err.message || 'Could not load your history.';
    }
  }

  load();
})();
