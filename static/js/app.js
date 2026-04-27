/**
 * App — SPA Router & Initialization
 */

const PAGES = ['dashboard', 'wound', 'cardiac', 'profile'];

function navigate(page) {
  if (!PAGES.includes(page)) page = 'dashboard';

  // Update nav
  document.querySelectorAll('.nav-item').forEach(item => {
    item.classList.toggle('active', item.dataset.page === page);
  });

  // Update pages
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  const pageEl = document.getElementById('page-' + page);
  if (pageEl) pageEl.classList.add('active');

  // Close mobile sidebar
  document.getElementById('sidebar').classList.remove('open');

  // Page-specific actions
  if (page === 'dashboard') loadDashboard();
  if (page === 'profile') loadAllHistory();

  // Update hash
  window.location.hash = page;
}

function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
}

// Hash routing
window.addEventListener('hashchange', () => {
  const page = window.location.hash.replace('#', '') || 'dashboard';
  navigate(page);
});

// Auto-login check on page load
document.addEventListener('DOMContentLoaded', () => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    API.token = token;
    // Verify token is still valid
    API.get('/api/auth/me')
      .then(() => {
        enterApp();
        // Navigate to hash page if exists
        const hash = window.location.hash.replace('#', '');
        if (hash && PAGES.includes(hash)) navigate(hash);
      })
      .catch(() => {
        API.logout();
      });
  }
});
