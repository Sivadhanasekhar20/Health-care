/**
 * Cardiac fibrosis module
 */

let lastCardiacResult = null;
let selectedCardiacImage = null;

// Image upload handling
const uploadZone = document.getElementById('cardiac-upload-zone');
const imageInput = document.getElementById('cardiac-image');
const imagePreview = document.getElementById('cardiac-image-preview');

uploadZone.addEventListener('click', () => imageInput.click());

uploadZone.addEventListener('dragover', (e) => {
  e.preventDefault();
  uploadZone.classList.add('dragover');
});

uploadZone.addEventListener('dragleave', () => {
  uploadZone.classList.remove('dragover');
});

uploadZone.addEventListener('drop', (e) => {
  e.preventDefault();
  uploadZone.classList.remove('dragover');
  if (e.dataTransfer.files.length > 0) {
    handleImageFile(e.dataTransfer.files[0]);
  }
});

imageInput.addEventListener('change', (e) => {
  if (e.target.files.length > 0) {
    handleImageFile(e.target.files[0]);
  }
});

function handleImageFile(file) {
  if (!file.type.startsWith('image/')) {
    showToast('Please select an image file', 'error');
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    showToast('Image too large (max 10 MB)', 'error');
    return;
  }
  selectedCardiacImage = file;
  const reader = new FileReader();
  reader.onload = (e) => {
    imagePreview.src = e.target.result;
    imagePreview.style.display = 'block';
  };
  reader.readAsDataURL(file);
  showToast('Image loaded successfully', 'info');
}

// Form submission
document.getElementById('cardiac-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  showLoading('Running cardiac fibrosis assessment...');

  const params = {
    collagen_volume_fraction: parseFloat(document.getElementById('cardiac-collagen').value),
    tgf_beta: parseFloat(document.getElementById('cardiac-tgf').value),
    mmp2_level: parseFloat(document.getElementById('cardiac-mmp2').value),
    timp1_level: parseFloat(document.getElementById('cardiac-timp1').value),
    arsenic_exposure_years: parseFloat(document.getElementById('cardiac-arsenic').value),
    ejection_fraction: parseFloat(document.getElementById('cardiac-ef').value),
    lv_mass_index: parseFloat(document.getElementById('cardiac-lv').value),
    e_a_ratio: parseFloat(document.getElementById('cardiac-ea').value),
  };

  try {
    let result;
    if (selectedCardiacImage) {
      // Send with image
      const formData = new FormData();
      for (const [key, val] of Object.entries(params)) {
        formData.append(key, val);
      }
      formData.append('image', selectedCardiacImage);
      result = await API.postForm('/api/cardiac/predict-with-image', formData);
    } else {
      result = await API.post('/api/cardiac/predict', params);
    }
    lastCardiacResult = result;
    displayCardiacResults(result);
    showToast('Assessment complete!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    hideLoading();
  }
});

function displayCardiacResults(result) {
  const card = document.getElementById('cardiac-results-card');
  card.style.display = 'block';

  // Risk Level
  const riskEl = document.getElementById('cardiac-risk-level');
  riskEl.textContent = result.risk_level;
  riskEl.className = 'risk-level risk-' + result.risk_level.toLowerCase();

  // Confidence
  document.getElementById('cardiac-confidence').textContent = result.confidence_score + '%';
  const confBar = document.getElementById('cardiac-confidence-bar');
  confBar.style.width = result.confidence_score + '%';
  confBar.className = 'confidence-fill ' + result.risk_level.toLowerCase();

  // Feature importances
  const featuresEl = document.getElementById('cardiac-features');
  const featureLabels = {
    collagen_volume_fraction: 'Collagen Vol. Fraction',
    tgf_beta: 'TGF-β Level',
    mmp2_level: 'MMP-2 Level',
    timp1_level: 'TIMP-1 Level',
    arsenic_exposure_years: 'Arsenic Exposure',
    ejection_fraction: 'Ejection Fraction',
    lv_mass_index: 'LV Mass Index',
    e_a_ratio: 'E/A Ratio',
  };

  if (result.feature_importances) {
    const maxImp = Math.max(...Object.values(result.feature_importances));
    let html = '<h4 style="color:var(--text-secondary); margin-bottom:12px; font-size:13px;">Key Contributing Factors</h4>';
    for (const [feat, imp] of Object.entries(result.feature_importances)) {
      const pct = maxImp > 0 ? (imp / maxImp * 100) : 0;
      html += `
        <div class="feature-bar-container">
          <div class="feature-bar-header">
            <span class="feature-bar-name">${featureLabels[feat] || feat}</span>
            <span class="feature-bar-value">${(imp * 100).toFixed(1)}%</span>
          </div>
          <div class="feature-bar">
            <div class="feature-bar-fill" style="width:${pct}%"></div>
          </div>
        </div>
      `;
    }
    featuresEl.innerHTML = html;
  }

  // Explanation
  if (result.explanation) {
    document.getElementById('cardiac-explanation').style.display = 'block';
    // Replace markdown bold (** **) with <strong> tags
    const cleanText = result.explanation.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    document.getElementById('cardiac-explanation-text').innerHTML = cleanText;
  }

  card.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

async function downloadCardiacReport() {
  if (!lastCardiacResult) {
    showToast('No assessment to download', 'error');
    return;
  }
  showLoading('Generating PDF...');
  try {
    const blob = await API.post('/api/reports/cardiac', lastCardiacResult);
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'cardiac_fibrosis_report.pdf';
    a.click();
    URL.revokeObjectURL(url);
    showToast('Report downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    hideLoading();
  }
}
