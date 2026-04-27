/**
 * Authentication module
 */

function showLogin() {
  document.getElementById('login-form').classList.remove('hidden');
  document.getElementById('register-form').classList.add('hidden');
}

function showRegister() {
  document.getElementById('login-form').classList.add('hidden');
  document.getElementById('register-form').classList.remove('hidden');
}

// Login handler
document.getElementById('login-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const email = document.getElementById('login-email').value.trim();
  const password = document.getElementById('login-password').value;

  if (!email || !password) {
    showToast('Please fill in all fields', 'error');
    return;
  }

  const btn = document.getElementById('login-btn');
  btn.disabled = true;
  btn.innerHTML = '<span class="inline-spinner"></span> Signing in...';

  try {
    const data = await API.post('/api/auth/login', { email, password });
    API.setToken(data.access_token);
    localStorage.setItem('user_name', data.user_name);
    localStorage.setItem('user_email', data.user_email);
    showToast('Welcome back, ' + data.user_name + '!', 'success');
    enterApp();
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Sign In';
  }
});

// Register handler
document.getElementById('register-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const name = document.getElementById('reg-name').value.trim();
  const email = document.getElementById('reg-email').value.trim();
  const password = document.getElementById('reg-password').value;

  if (!name || !email || !password) {
    showToast('Please fill in all fields', 'error');
    return;
  }

  const btn = document.getElementById('register-btn');
  btn.disabled = true;
  btn.innerHTML = '<span class="inline-spinner"></span> Creating account...';

  try {
    const data = await API.post('/api/auth/register', { name, email, password });
    API.setToken(data.access_token);
    localStorage.setItem('user_name', data.user_name);
    localStorage.setItem('user_email', data.user_email);
    showToast('Account created! Welcome, ' + data.user_name + '!', 'success');
    enterApp();
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Create Account';
  }
});

function logout() {
  API.logout();
  document.getElementById('app-layout').classList.add('hidden');
  document.getElementById('auth-page').classList.remove('hidden');
  showToast('Signed out successfully', 'info');
}

function enterApp() {
  document.getElementById('auth-page').classList.add('hidden');
  document.getElementById('app-layout').classList.remove('hidden');

  // Update sidebar user info
  const name = localStorage.getItem('user_name') || 'User';
  const email = localStorage.getItem('user_email') || '';
  document.getElementById('sidebar-user-name').textContent = name;
  document.getElementById('sidebar-user-email').textContent = email;
  document.getElementById('user-avatar').textContent = name.charAt(0).toUpperCase();

  // Load dashboard data
  loadDashboard();
}
