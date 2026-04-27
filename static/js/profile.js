/**
 * Profile & History module
 */

async function loadProfile() {
  try {
    const profile = await API.get('/api/auth/me');
    document.getElementById('profile-name').textContent = profile.name;
    document.getElementById('profile-email').textContent = profile.email;
    document.getElementById('profile-joined').textContent = profile.created_at
      ? new Date(profile.created_at).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })
      : '—';
  } catch (err) {
    console.log('Profile load error:', err.message);
  }
}

async function loadWoundHistory() {
  try {
    const history = await API.get('/api/wound/history');
    const tbody = document.getElementById('wound-history-body');

    if (history.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="text-center" style="padding:30px; color:var(--text-muted)">No predictions yet — try the Wound Dressing module!</td></tr>';
      return;
    }

    tbody.innerHTML = history.map(h => `
      <tr>
        <td>${new Date(h.created_at).toLocaleDateString()}</td>
        <td>${h.polymer_type}</td>
        <td>${h.mechanical_strength} MPa</td>
        <td>${h.swelling_ratio}%</td>
        <td>${h.degradation_rate} days</td>
        <td><span class="badge ${h.is_optimized ? 'badge-low' : 'badge-moderate'}">${h.is_optimized ? 'Optimized' : 'Predicted'}</span></td>
      </tr>
    `).join('');
  } catch (err) {
    console.log('Wound history error:', err.message);
  }
}

async function loadCardiacHistory() {
  try {
    const history = await API.get('/api/cardiac/history');
    const tbody = document.getElementById('cardiac-history-body');

    if (history.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="text-center" style="padding:30px; color:var(--text-muted)">No assessments yet — try the Cardiac Fibrosis module!</td></tr>';
      return;
    }

    tbody.innerHTML = history.map(h => {
      const badgeClass = h.risk_level === 'Low' ? 'badge-low' : h.risk_level === 'Moderate' ? 'badge-moderate' : 'badge-high';
      return `
        <tr>
          <td>${new Date(h.created_at).toLocaleDateString()}</td>
          <td><span class="badge ${badgeClass}">${h.risk_level}</span></td>
          <td>${h.confidence_score}%</td>
          <td>${h.arsenic_exposure_years || '—'} yrs</td>
          <td>${h.ejection_fraction || '—'}%</td>
          <td>${h.image_used ? '📷 Yes' : '—'}</td>
        </tr>
      `;
    }).join('');
  } catch (err) {
    console.log('Cardiac history error:', err.message);
  }
}

function loadAllHistory() {
  loadProfile();
  loadWoundHistory();
  loadCardiacHistory();
}
