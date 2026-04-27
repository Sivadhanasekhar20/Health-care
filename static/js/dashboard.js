/**
 * Dashboard module
 */

async function loadDashboard() {
  try {
    // Load wound history count
    const woundHistory = await API.get('/api/wound/history');
    const cardiacHistory = await API.get('/api/cardiac/history');

    const woundCount = woundHistory.length;
    const cardiacCount = cardiacHistory.length;
    const optimizations = woundHistory.filter(w => w.is_optimized).length;
    const total = woundCount + cardiacCount;

    animateCounter('stat-wound-count', woundCount);
    animateCounter('stat-cardiac-count', cardiacCount);
    animateCounter('stat-optimizations', optimizations);
    animateCounter('stat-total', total);
  } catch (err) {
    // If no history yet, just keep zeros
    console.log('Dashboard stats:', err.message);
  }
}

function animateCounter(elementId, target) {
  const el = document.getElementById(elementId);
  if (!el) return;
  let current = 0;
  const duration = 600;
  const step = Math.ceil(target / (duration / 16));
  if (target === 0) { el.textContent = '0'; return; }

  const timer = setInterval(() => {
    current += step;
    if (current >= target) {
      current = target;
      clearInterval(timer);
    }
    el.textContent = current;
  }, 16);
}
