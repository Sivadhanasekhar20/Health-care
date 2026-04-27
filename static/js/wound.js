/**
 * Wound dressing module
 */

let lastWoundResult = null;

document.getElementById('wound-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  showLoading('Running AI prediction...');

  const body = {
    polymer_type: document.getElementById('wound-polymer').value,
    polymer_ratio: parseFloat(document.getElementById('wound-ratio').value),
    plasticizer_content: parseFloat(document.getElementById('wound-plasticizer').value),
    film_thickness: parseFloat(document.getElementById('wound-thickness').value),
  };

  try {
    const result = await API.post('/api/wound/predict', body);
    lastWoundResult = result;
    displayWoundResults(result);
    showToast('Prediction complete!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    hideLoading();
  }
});

async function optimizeWound() {
  showLoading('Finding optimal formulation...');
  const polymerType = document.getElementById('wound-polymer').value;

  try {
    const result = await API.post('/api/wound/optimize', {
      polymer_type: polymerType,
      target: 'balanced',
    });
    lastWoundResult = result.best_formulation;
    displayWoundResults(result.best_formulation);

    // Show comparison chart
    if (result.all_results && result.all_results.length > 1) {
      ChartHelper.createComparisonBar('wound-chart', result.all_results);
    }

    // Update form with optimal values
    document.getElementById('wound-ratio').value = result.best_formulation.polymer_ratio;
    document.getElementById('wound-plasticizer').value = result.best_formulation.plasticizer_content;
    document.getElementById('wound-thickness').value = result.best_formulation.film_thickness;

    showToast('Optimal formulation found!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    hideLoading();
  }
}

function displayWoundResults(result) {
  const card = document.getElementById('wound-results-card');
  card.style.display = 'block';

  const html = `
    <div class="result-item">
      <span class="result-label">Mechanical Strength</span>
      <span class="result-value">${result.mechanical_strength} MPa</span>
    </div>
    <div class="result-item">
      <span class="result-label">Swelling Ratio</span>
      <span class="result-value">${result.swelling_ratio}%</span>
    </div>
    <div class="result-item">
      <span class="result-label">Degradation Rate</span>
      <span class="result-value">${result.degradation_rate} days</span>
    </div>
  `;
  document.getElementById('wound-results').innerHTML = html;

  // Chart
  ChartHelper.createRadarChart('wound-chart',
    ['Strength (MPa)', 'Swelling (%/10)', 'Degradation (days)'],
    [result.mechanical_strength, result.swelling_ratio / 10, result.degradation_rate],
    'Film Properties'
  );

  // Recommendation
  if (result.recommendation) {
    document.getElementById('wound-recommendation').style.display = 'block';
    document.getElementById('wound-recommendation-text').textContent = result.recommendation;
  }

  card.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

async function downloadWoundReport() {
  if (!lastWoundResult) {
    showToast('No prediction to download', 'error');
    return;
  }
  showLoading('Generating PDF...');
  try {
    const blob = await API.post('/api/reports/wound', lastWoundResult);
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'wound_dressing_report.pdf';
    a.click();
    URL.revokeObjectURL(url);
    showToast('Report downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    hideLoading();
  }
}
