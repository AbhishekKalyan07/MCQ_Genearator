/**
 * MCQforge — Frontend Application Script
 * =======================================
 * Handles: form submission, tab switching, file upload,
 *          MCQ rendering, export actions, and UI interactions.
 */

/* ─── State ────────────────────────────────────────────────── */
let generatedMCQs    = [];  // Stores the last batch of generated MCQs
let showAnswersState = true; // Toggle answer visibility

/* ─── On Page Load ─────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  // Sync difficulty radio styling
  document.querySelectorAll('.diff-btn input[type="radio"]').forEach(radio => {
    radio.addEventListener('change', () => {
      document.querySelectorAll('.diff-btn').forEach(b => b.classList.remove('active'));
      radio.closest('.diff-btn').classList.add('active');
    });
  });

  // Word count on textarea
  const textInput = document.getElementById('textInput');
  textInput.addEventListener('input', () => {
    const words = textInput.value.trim().split(/\s+/).filter(w => w).length;
    document.getElementById('wordCount').textContent = words;
  });

  // Form submission
  document.getElementById('mcqForm').addEventListener('submit', handleSubmit);
});

/* ─── Tab Switching ────────────────────────────────────────── */
function switchTab(tab, btn) {
  // Update button states
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');

  // Show/hide content
  document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
  document.getElementById('tab-' + tab).classList.add('active');
}

/* ─── Count Adjuster ───────────────────────────────────────── */
function adjustCount(delta) {
  const input = document.getElementById('numQuestions');
  const newVal = Math.max(1, Math.min(20, parseInt(input.value || 5) + delta));
  input.value = newVal;
}

/* ─── File Handling ────────────────────────────────────────── */
function handleFileSelect(input) {
  if (input.files && input.files[0]) {
    showFileInfo(input.files[0]);
  }
}

function handleDrop(event) {
  event.preventDefault();
  document.getElementById('dropZone').classList.remove('drag-active');
  const file = event.dataTransfer.files[0];
  if (file && file.type === 'application/pdf') {
    const fileInput = document.getElementById('fileInput');
    // Create a DataTransfer to set files on the input
    const dt = new DataTransfer();
    dt.items.add(file);
    fileInput.files = dt.files;
    showFileInfo(file);
  } else {
    showError('Please drop a valid PDF file.');
  }
}

function showFileInfo(file) {
  const info = document.getElementById('fileInfo');
  const size = (file.size / (1024 * 1024)).toFixed(2);
  info.textContent = `✓ ${file.name} (${size} MB)`;
  info.style.display = 'block';
}

/* ─── Form Submission ──────────────────────────────────────── */
async function handleSubmit(e) {
  e.preventDefault();

  const btn       = document.getElementById('generateBtn');
  const label     = btn.querySelector('.btn-label');
  const icon      = btn.querySelector('.btn-icon');
  const spinner   = btn.querySelector('.btn-spinner');

  // Show loading state
  btn.disabled  = true;
  label.textContent = 'Generating...';
  icon.style.display  = 'none';
  spinner.style.display = 'inline';
  hideError();
  hideOutput();

  try {
    const formData = new FormData(document.getElementById('mcqForm'));

    const response = await fetch('/generate', {
      method: 'POST',
      body: formData
    });

    const data = await response.json();

    if (!response.ok || data.error) {
      throw new Error(data.error || 'Unknown server error');
    }

    // Store and display results
    generatedMCQs = data.mcqs;
    renderMCQs(data);

  } catch (err) {
    showError(err.message || 'Failed to generate MCQs. Please try again.');
  } finally {
    // Reset button
    btn.disabled  = false;
    label.textContent = 'Generate MCQs';
    icon.style.display  = 'inline';
    spinner.style.display = 'none';
  }
}

/* ─── MCQ Rendering ────────────────────────────────────────── */
function renderMCQs(data) {
  const listEl = document.getElementById('mcqList');
  listEl.innerHTML = '';

  const meta = document.getElementById('outputMeta');
  meta.textContent = `${data.count} questions · ${data.difficulty} difficulty`;

  data.mcqs.forEach((mcq, idx) => {
    const card = buildMCQCard(mcq, idx + 1);
    listEl.appendChild(card);
  });

  document.getElementById('outputPanel').style.display = 'block';
  document.getElementById('outputPanel').scrollIntoView({ behavior: 'smooth' });
}

function buildMCQCard(mcq, num) {
  const card = document.createElement('div');
  card.className = 'mcq-card';
  card.style.animationDelay = `${num * 80}ms`;

  const optionsHTML = ['a', 'b', 'c', 'd'].map(key => {
    const isCorrect = key === mcq.correct_answer;
    return `
      <div class="option ${isCorrect ? 'correct' : ''}" data-key="${key}">
        <span class="option-key">${key}</span>
        <span>${escapeHtml(mcq.options[key] || '')}</span>
        ${isCorrect ? '<span style="margin-left:auto;font-size:0.8rem;color:var(--success)">✓</span>' : ''}
      </div>
    `;
  }).join('');

  card.innerHTML = `
    <div class="mcq-header">
      <span class="mcq-number">Q${num}</span>
      <p class="mcq-question">${escapeHtml(mcq.question)}</p>
    </div>
    <div class="mcq-options">${optionsHTML}</div>
    <div class="mcq-answer answer-section">
      <div class="answer-tag">
        ✓ Correct Answer: (${mcq.correct_answer.toUpperCase()}) ${escapeHtml(mcq.options[mcq.correct_answer] || '')}
      </div>
      <p class="explanation">${escapeHtml(mcq.explanation || '')}</p>
    </div>
  `;

  // Apply current show/hide state
  const answerSection = card.querySelector('.answer-section');
  if (!showAnswersState) {
    answerSection.style.display = 'none';
    card.querySelectorAll('.option.correct').forEach(o => {
      o.classList.remove('correct');
    });
  }

  return card;
}

/* ─── Answer Toggle ────────────────────────────────────────── */
function toggleAnswers() {
  showAnswersState = document.getElementById('showAnswers').checked;

  document.querySelectorAll('.mcq-card').forEach((card, idx) => {
    const mcq  = generatedMCQs[idx];
    const ansSection = card.querySelector('.answer-section');

    if (showAnswersState) {
      ansSection.style.display = 'block';
      // Re-highlight correct option
      card.querySelectorAll('.option').forEach(opt => {
        if (opt.dataset.key === mcq.correct_answer) {
          opt.classList.add('correct');
        }
      });
    } else {
      ansSection.style.display = 'none';
      card.querySelectorAll('.option').forEach(opt => {
        opt.classList.remove('correct');
      });
    }
  });
}

/* ─── Export Functions ─────────────────────────────────────── */
async function exportAs(format) {
  if (!generatedMCQs.length) return;

  try {
    const response = await fetch(`/export/${format}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        mcqs: generatedMCQs,
        title: 'Intelligent MCQ Assessment'
      })
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.error || 'Export failed');
    }

    // Trigger download
    const blob = await response.blob();
    const ext  = format === 'pdf' ? 'pdf' : 'docx';
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href     = url;
    a.download = `mcqs_${Date.now()}.${ext}`;
    a.click();
    URL.revokeObjectURL(url);

  } catch (err) {
    showError(`Export failed: ${err.message}`);
  }
}

function exportJSON() {
  if (!generatedMCQs.length) return;

  const json = JSON.stringify(generatedMCQs, null, 2);
  const blob = new Blob([json], { type: 'application/json' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href     = url;
  a.download = `mcqs_${Date.now()}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

/* ─── UI Helpers ───────────────────────────────────────────── */
function showError(msg) {
  const panel = document.getElementById('errorPanel');
  document.getElementById('errorMsg').textContent = msg;
  panel.style.display = 'flex';
}

function hideError() {
  document.getElementById('errorPanel').style.display = 'none';
}

function hideOutput() {
  document.getElementById('outputPanel').style.display = 'none';
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}
