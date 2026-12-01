/* ======================================================================
   login.js — login.html: tab switching, role selection, auth submission
   ====================================================================== */

(function(){
  if (Session.isLoggedIn()){
    window.location.href = 'index.html';
    return;
  }

  const tabLogin = document.getElementById('tabLogin');
  const tabRegister = document.getElementById('tabRegister');
  const loginForm = document.getElementById('loginForm');
  const registerForm = document.getElementById('registerForm');
  const alertBox = document.getElementById('authAlert');

  let selectedRole = 'patient';

  function showAlert(message){
    alertBox.textContent = message;
    alertBox.classList.add('show');
  }
  function hideAlert(){
    alertBox.classList.remove('show');
  }

  function switchTab(tab){
    hideAlert();
    const loginActive = tab === 'login';
    tabLogin.classList.toggle('active', loginActive);
    tabRegister.classList.toggle('active', !loginActive);
    loginForm.style.display = loginActive ? 'block' : 'none';
    registerForm.style.display = loginActive ? 'none' : 'block';
  }

  tabLogin.addEventListener('click', () => switchTab('login'));
  tabRegister.addEventListener('click', () => switchTab('register'));
  document.querySelectorAll('[data-switch]').forEach(btn => {
    btn.addEventListener('click', () => switchTab(btn.dataset.switch));
  });

  document.querySelectorAll('.role-tab').forEach(btn => {
    btn.addEventListener('click', () => {
      selectedRole = btn.dataset.role;
      document.querySelectorAll('.role-tab').forEach(b => b.classList.toggle('active', b === btn));
    });
  });

  loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    hideAlert();
    const email = document.getElementById('loginEmail').value.trim();
    const password = document.getElementById('loginPassword').value;

    try {
      const data = await apiFetch('/auth/login', { method: 'POST', auth: false, body: { email, password } });
      Session.save(data.token, data.user);
      window.location.href = 'index.html';
    } catch (err){
      showAlert(err.message);
    }
  });

  registerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    hideAlert();
    const name = document.getElementById('registerName').value.trim();
    const email = document.getElementById('registerEmail').value.trim();
    const password = document.getElementById('registerPassword').value;

    try {
      const data = await apiFetch('/auth/register', {
        method: 'POST',
        auth: false,
        body: { name, email, password, role: selectedRole },
      });
      Session.save(data.token, data.user);
      window.location.href = 'index.html';
    } catch (err){
      showAlert(err.message);
    }
  });
})();
