function autoGrow(el) {
  el.style.height = 'auto';
  const max = parseInt(el.style.maxHeight) || 90;
  el.style.height = Math.min(el.scrollHeight, max) + 'px';
}
function toggleExpand(btn) {
  const field = btn.closest('.field');
  const t = field.querySelector('textarea');
  const big = t.dataset.big === '1';
  t.dataset.big = big ? '0' : '1';
  t.style.maxHeight = big ? '90px' : '260px';
  autoGrow(t);
}

/* ---- Landing page: tap-to-flip for touch devices ---- */

function initFlipTiles() {
  document.querySelectorAll('.flip').forEach(tile => {
    tile.addEventListener('click', () => tile.classList.toggle('flipped'));
  });
}

/* ---- Analysis screen: access gate + real backend wiring ---- */

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str == null ? '' : String(str);
  return div.innerHTML;
}

const RING_R = 70;
const RING_C = 2 * Math.PI * RING_R;
const RING_GAP = 22; // matches the fixed spacing baked into the mockup's ring segments

function ringSegment(arc, cumulativeOffset) {
  return {
    dash: `${arc.toFixed(1)} ${Math.max(RING_C - arc, 0).toFixed(1)}`,
    offset: (-cumulativeOffset).toFixed(1),
  };
}

function buildScoreRingSVG(matched, gaps, unclear, size, stroke) {
  const total = matched + gaps + unclear;
  const usable = Math.max(RING_C - 3 * RING_GAP, 0);
  const mArc = total ? usable * (matched / total) : 0;
  const gArc = total ? usable * (gaps / total) : 0;
  const uArc = total ? usable * (unclear / total) : 0;
  const s1 = ringSegment(mArc, 0);
  const s2 = ringSegment(gArc, mArc + RING_GAP);
  const s3 = ringSegment(uArc, mArc + RING_GAP + gArc + RING_GAP);
  return `<svg viewBox="0 0 200 200" width="${size}" height="${size}" role="img" aria-label="Score ring showing ${matched} matches, ${gaps} gaps, ${unclear} needing detail out of ${total}">
    <g transform="rotate(-90 100 100)">
      <circle cx="100" cy="100" r="${RING_R}" fill="none" stroke="#97C459" stroke-width="${stroke}" stroke-linecap="round" stroke-dasharray="${s1.dash}" stroke-dashoffset="${s1.offset}"></circle>
      <circle cx="100" cy="100" r="${RING_R}" fill="none" stroke="#EF9F27" stroke-width="${stroke}" stroke-linecap="round" stroke-dasharray="${s2.dash}" stroke-dashoffset="${s2.offset}"></circle>
      <circle cx="100" cy="100" r="${RING_R}" fill="none" stroke="#5F5E5A" stroke-width="${stroke}" stroke-linecap="round" stroke-dasharray="${s3.dash}" stroke-dashoffset="${s3.offset}"></circle>
    </g>
    <text x="100" y="100" text-anchor="middle" dominant-baseline="middle" font-size="30" font-weight="500" fill="#1B1B1B">${matched}/${total}</text>
  </svg>`;
}

const FIT_LABELS = [
  { test: s => s.includes('career change') || s.includes('different domain'), label: 'Career change', sub: 'A different direction' },
  { test: s => s.includes('significant stretch') || s.includes('adjacent field'), label: 'Significant stretch', sub: 'Notable gaps to close' },
  { test: s => s.includes('partial fit'), label: 'Partial fit', sub: 'Solid foundation' },
  { test: s => s.includes('strong fit'), label: 'Strong fit', sub: 'Well positioned' },
];

function fitLabelFor(overallFit) {
  const lower = (overallFit || '').toLowerCase();
  for (const entry of FIT_LABELS) {
    if (entry.test(lower)) return entry;
  }
  return { label: 'Result', sub: '' };
}

function matchStatusClass(tier) {
  if (tier === 'Strong') return 'strong';
  if (tier === 'Partial') return 'partial';
  return 'weak';
}

function renderMatchItem(entry) {
  const tier = entry.match_tier || 'Partial';
  return `<div class="item"><span>${escapeHtml(entry.canonical_requirement)}</span><span class="status ${matchStatusClass(tier)}">${escapeHtml(tier)}</span></div>`;
}

function gapStatusClass(tier) {
  if (tier === 'Critical') return 'critical';
  if (tier === 'Important') return 'important';
  return 'nice'; // Nice-to-have
}

function renderGapItem(entry) {
  const tier = entry.gap_tier || 'Important';
  return `<div class="item"><span>${escapeHtml(entry.canonical_requirement)}</span><span class="status ${gapStatusClass(tier)}">${escapeHtml(tier)}</span></div>`;
}

function buildNeedsDetailEntries(data) {
  const out = [];
  (data.mixed || []).forEach(entry => out.push({ entry, label: 'Mixed' }));
  (data.low_confidence || []).forEach(entry => out.push({ entry, label: 'Low confidence' }));
  (data.flagged || []).forEach(entry => out.push({ entry, label: 'Flagged' }));
  return out;
}

function renderNeedsDetailItem({ entry, label }) {
  return `<div class="item"><span>${escapeHtml(entry.canonical_requirement)}</span><span class="status needs-detail">${escapeHtml(label)}</span></div>`;
}

function setGateVisible(visible, errorMsg) {
  const overlay = document.getElementById('gate-overlay');
  if (!overlay) return;
  overlay.classList.toggle('hidden', !visible);
  const err = document.getElementById('gate-error');
  if (err) err.textContent = errorMsg || '';
}

function initGate() {
  const overlay = document.getElementById('gate-overlay');
  if (!overlay) return;
  const input = document.getElementById('gate-input');
  const submit = document.getElementById('gate-submit');
  const err = document.getElementById('gate-error');

  if (sessionStorage.getItem('skillfit_code')) {
    setGateVisible(false);
  }

  function submitCode() {
    const code = input.value.trim();
    if (!code) { err.textContent = 'Enter a code to continue.'; return; }
    sessionStorage.setItem('skillfit_code', code);
    setGateVisible(false);
  }
  submit.addEventListener('click', submitCode);
  input.addEventListener('keydown', e => { if (e.key === 'Enter') submitCode(); });
}

const LOADING_CAPTIONS = [
  'Reading your skills...',
  'Comparing to the role...',
  'Weighing your strengths...',
  'Checking for gaps...',
  'Reconciling results...',
];
const CAPTION_INTERVAL_MS = 8000;
let captionTimer = null;

function startLoadingCaptions(el) {
  let i = 0;
  el.textContent = LOADING_CAPTIONS[0];
  captionTimer = setInterval(() => {
    if (i >= LOADING_CAPTIONS.length - 1) return; // hold on the final caption
    i += 1;
    el.textContent = LOADING_CAPTIONS[i];
  }, CAPTION_INTERVAL_MS);
}

function stopLoadingCaptions() {
  if (captionTimer) {
    clearInterval(captionTimer);
    captionTimer = null;
  }
}

function setLogoSpinning(spinning) {
  const wrap = document.getElementById('loading-logo-ring-wrap');
  const ring = document.getElementById('loading-logo-ring');
  if (wrap) wrap.classList.toggle('visible', spinning);
  if (ring) ring.classList.toggle('spin', spinning);
}

const TAB_PANEL_IDS = {
  matches: 'panel-matches',
  gaps: 'panel-gaps',
  'needs-detail': 'panel-needs-detail',
};

function switchTab(tabName) {
  document.querySelectorAll('.tabs [data-tab]').forEach(tabEl => {
    tabEl.classList.toggle('active', tabEl.dataset.tab === tabName);
  });
  Object.entries(TAB_PANEL_IDS).forEach(([name, panelId]) => {
    document.getElementById(panelId).classList.toggle('hidden', name !== tabName);
  });
}

function initTabs() {
  document.querySelectorAll('.tabs [data-tab]').forEach(tabEl => {
    tabEl.addEventListener('click', () => switchTab(tabEl.dataset.tab));
  });
}

let lastAnalysisResult = null;

function renderResults(data) {
  const needsDetailCount = data.mixed.length + data.low_confidence.length + data.flagged.length;
  const matched = data.matches.length;
  const gaps = data.gaps.length;

  document.getElementById('score-ring').innerHTML = buildScoreRingSVG(matched, gaps, needsDetailCount, 90, 12);

  const fit = fitLabelFor(data.overall_fit);
  document.getElementById('fit-label').textContent = fit.label;
  document.getElementById('fit-sub').textContent = fit.sub;

  const matchesPanel = document.getElementById('panel-matches');
  matchesPanel.innerHTML = matched
    ? data.matches.map(renderMatchItem).join('')
    : '<p class="empty-note">No strong matches found.</p>';

  const gapsPanel = document.getElementById('panel-gaps');
  gapsPanel.innerHTML = gaps
    ? data.gaps.map(renderGapItem).join('')
    : '<p class="empty-note">No gaps found.</p>';

  const needsDetailEntries = buildNeedsDetailEntries(data);
  const needsDetailPanel = document.getElementById('panel-needs-detail');
  needsDetailPanel.innerHTML = needsDetailEntries.length
    ? needsDetailEntries.map(renderNeedsDetailItem).join('')
    : '<p class="empty-note">Nothing needs a closer look.</p>';

  const priorityGrid = document.getElementById('priority-grid');
  const priorities = data.learning_priorities || [];
  priorityGrid.innerHTML = priorities.length
    ? priorities.map(p => `<div class="priority-item"><span class="priority-badge">${p.order}</span><span class="label">${escapeHtml(p.skill)}</span></div>`).join('')
    : '<p class="empty-note">No specific learning priorities identified.</p>';
  // grid-auto-flow: column fills the left column top-to-bottom before wrapping to the
  // right; the row count has to match the item count or trailing items overflow into
  // extra columns instead of finishing out the right column.
  const rows = Math.ceil(priorities.length / 2) || 1;
  priorityGrid.style.gridTemplateRows = `repeat(${rows}, auto)`;

  document.querySelector('.results-row').classList.remove('hidden');
  document.querySelector('.priorities-card').classList.remove('hidden');
  switchTab('matches');

  document.getElementById('status-line').textContent =
    data.remaining_today !== undefined ? `${data.remaining_today} analyses remaining today` : '';
}

function initAnalyze() {
  const runBtn = document.getElementById('run-btn');
  if (!runBtn) return;
  const skillsEl = document.getElementById('skills');
  const jobEl = document.getElementById('jobdesc');
  const errorContainer = document.getElementById('error-container');
  const statusLine = document.getElementById('status-line');

  runBtn.addEventListener('click', async () => {
    const skills = skillsEl.value.trim();
    const job = jobEl.value.trim();
    const code = sessionStorage.getItem('skillfit_code') || '';

    errorContainer.innerHTML = '';
    runBtn.disabled = true;
    setLogoSpinning(true);
    startLoadingCaptions(statusLine);

    try {
      const res = await fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ access_code: code, skills, job_description: job }),
      });
      const data = await res.json();

      if (res.status === 401) {
        sessionStorage.removeItem('skillfit_code');
        statusLine.textContent = '';
        setGateVisible(true, 'Incorrect access code — try again.');
        return;
      }

      if (data.status !== 'ok') {
        statusLine.textContent = '';
        errorContainer.innerHTML = `<div class="error-box">${escapeHtml(data.message || 'Something went wrong.')}</div>`;
        return;
      }

      lastAnalysisResult = data;
      renderResults(data);
    } catch (err) {
      statusLine.textContent = '';
      errorContainer.innerHTML = '<div class="error-box">Network error — is the server running?</div>';
    } finally {
      runBtn.disabled = false;
      setLogoSpinning(false);
      stopLoadingCaptions();
    }
  });
}

document.addEventListener('DOMContentLoaded', () => {
  initGate();
  initAnalyze();
  initTabs();
  initFlipTiles();
});
