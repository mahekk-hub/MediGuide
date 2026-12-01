/* ======================================================================
   main.js — shared across every page: API client, auth/session helpers,
   the navbar, and the "How to use MediGuide" help modal.
   ====================================================================== */

const API_BASE = window.API_BASE || 'http://localhost:5000/api';

/* ---------------- Session ---------------- */
const Session = {
  getToken(){ return localStorage.getItem('mg_token'); },
  getUser(){
    try { return JSON.parse(localStorage.getItem('mg_user') || 'null'); }
    catch(e){ return null; }
  },
  save(token, user){
    localStorage.setItem('mg_token', token);
    localStorage.setItem('mg_user', JSON.stringify(user));
  },
  clear(){
    localStorage.removeItem('mg_token');
    localStorage.removeItem('mg_user');
  },
  isLoggedIn(){ return !!this.getToken(); },
  requireAuth(){
    if (!this.isLoggedIn()){
      window.location.href = 'login.html';
    }
  }
};

/* ---------------- API client ---------------- */
async function apiFetch(path, { method = 'GET', body, auth = true } = {}){
  const headers = { 'Content-Type': 'application/json' };
  if (auth && Session.getToken()){
    headers['Authorization'] = `Bearer ${Session.getToken()}`;
  }
  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401 && auth){
    Session.clear();
    window.location.href = 'login.html';
    return Promise.reject(new Error('Session expired'));
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok){
    throw new Error(data.error || `Request failed (${res.status})`);
  }
  return data;
}

/* ---------------- Navbar ---------------- */
function renderNavbar(activePage){
  const user = Session.getUser();
  const header = document.getElementById('siteHeader');
  if (!header) return;

  const links = user ? `
    <a class="nav-link ${activePage==='index' ? 'active' : ''}" href="index.html">Check symptoms</a>
    <a class="nav-link ${activePage==='history' ? 'active' : ''}" href="history.html">History</a>
    <span class="role-badge">${user.role}</span>
    <button class="logout-btn" id="logoutBtn" type="button">Log out</button>
  ` : `
    <a class="nav-link" href="login.html">Log in</a>
  `;

  header.innerHTML = `
    <div class="brand">
      <div class="brand-mark"></div>
      <div>
        <span class="brand-name">MediGuide</span>
        <span class="brand-tag">AI Symptom Checker</span>
      </div>
    </div>
    <div class="nav-right">${links}</div>
  `;

  const logoutBtn = document.getElementById('logoutBtn');
  if (logoutBtn){
    logoutBtn.addEventListener('click', () => {
      Session.clear();
      window.location.href = 'login.html';
    });
  }
}

/* ---------------- Help modal ---------------- */
const HELP_STEPS = [
  { title: 'Create an account', text: 'Sign up as a Patient or a Doctor — it only takes your name, email and a password.' },
  { title: 'Describe your symptoms', text: 'Type or pick symptoms from the suggestions, with as much detail as you can.' },
  { title: 'Review your results', text: 'See possible conditions, how urgent your case is, and which specialist to see.' },
  { title: 'Find nearby care', text: 'Browse nearby hospitals matched to your recommended specialist, with directions and a call button.' },
  { title: 'Check your history', text: 'Every check you run is saved to your account — revisit it anytime from the History tab.' },
];

function injectHelpModal(){
  if (document.getElementById('helpModalOverlay')) return;

  const fab = document.createElement('button');
  fab.className = 'help-fab';
  fab.id = 'helpFab';
  fab.type = 'button';
  fab.setAttribute('aria-label', 'How to use MediGuide');
  fab.textContent = '?';
  document.body.appendChild(fab);

  const overlay = document.createElement('div');
  overlay.className = 'modal-overlay';
  overlay.id = 'helpModalOverlay';
  overlay.innerHTML = `
    <div class="modal-card">
      <h2>How MediGuide works</h2>
      <p class="modal-sub">Five steps from symptoms to the right care.</p>
      <ul class="modal-steps">
        ${HELP_STEPS.map((s, i) => `
          <li>
            <span class="step-num">${i + 1}</span>
            <span class="step-text"><strong>${s.title}</strong><span>${s.text}</span></span>
          </li>
        `).join('')}
      </ul>
      <button class="modal-close" id="helpModalClose" type="button">Got it</button>
    </div>
  `;
  document.body.appendChild(overlay);

  const open = () => overlay.classList.add('show');
  const close = () => overlay.classList.remove('show');

  fab.addEventListener('click', open);
  document.getElementById('helpModalClose').addEventListener('click', close);
  overlay.addEventListener('click', (e) => { if (e.target === overlay) close(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
}

document.addEventListener('DOMContentLoaded', injectHelpModal);
