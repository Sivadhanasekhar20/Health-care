/**
 * API Client — Fetch wrapper with JWT authentication
 */
const API = {
  baseUrl: '',
  token: null,

  init() {
    this.token = localStorage.getItem('auth_token');
  },

  headers(isJson = true) {
    const h = {};
    if (isJson) h['Content-Type'] = 'application/json';
    if (this.token) h['Authorization'] = `Bearer ${this.token}`;
    return h;
  },

  async request(method, path, body = null, isFormData = false) {
    const opts = {
      method,
      headers: isFormData ? { Authorization: `Bearer ${this.token}` } : this.headers(),
    };
    if (body) {
      opts.body = isFormData ? body : JSON.stringify(body);
    }
    const res = await fetch(`${this.baseUrl}${path}`, opts);
    if (res.status === 401) {
      this.logout();
      throw new Error('Session expired. Please sign in again.');
    }
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(err.detail || 'Request failed');
    }
    const ct = res.headers.get('content-type');
    if (ct && ct.includes('application/pdf')) {
      return res.blob();
    }
    return res.json();
  },

  get(path) { return this.request('GET', path); },
  post(path, body) { return this.request('POST', path, body); },
  postForm(path, formData) { return this.request('POST', path, formData, true); },

  setToken(token) {
    this.token = token;
    localStorage.setItem('auth_token', token);
  },

  logout() {
    this.token = null;
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_name');
    localStorage.removeItem('user_email');
  }
};

API.init();

/**
 * Toast notifications
 */
function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');
  const icons = { success: '✅', error: '❌', info: 'ℹ️' };
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `<span>${icons[type] || ''}</span><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(40px)';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

/**
 * Loading overlay
 */
function showLoading(text = 'Processing...') {
  document.getElementById('loading-text').textContent = text;
  document.getElementById('loading-overlay').classList.remove('hidden');
}

function hideLoading() {
  document.getElementById('loading-overlay').classList.add('hidden');
}
