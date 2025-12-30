// DeepFake Detector - Main Application JavaScript

// DOM Elements
const uploadZone = document.getElementById('uploadZone');
const fileInput = document.getElementById('fileInput');
const uploadContent = document.getElementById('uploadContent');
const uploadPreview = document.getElementById('uploadPreview');
const previewImage = document.getElementById('previewImage');
const analyzingOverlay = document.getElementById('analyzingOverlay');
const progressFill = document.getElementById('progressFill');
const resultsModal = document.getElementById('resultsModal');
const resultsContent = document.getElementById('resultsContent');

// Initialize event listeners
document.addEventListener('DOMContentLoaded', () => {
    initializeUploadZone();
    initializeDragAndDrop();
});

// Scroll to upload section
function scrollToUpload() {
    document.querySelector('.hero-visual').scrollIntoView({ 
        behavior: 'smooth' 
    });
}

// Initialize file upload
function initializeUploadZone() {
    fileInput.addEventListener('change', handleFileSelect);
}

// Initialize drag and drop
function initializeDragAndDrop() {
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadZone.addEventListener(eventName, preventDefaults, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        uploadZone.addEventListener(eventName, () => {
            uploadZone.classList.add('drag-over');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        uploadZone.addEventListener(eventName, () => {
            uploadZone.classList.remove('drag-over');
        }, false);
    });

    uploadZone.addEventListener('drop', handleDrop, false);
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

function handleDrop(e) {
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

function handleFile(file) {
    // Validate file type
    const validImageTypes = ['image/jpeg', 'image/png', 'image/bmp', 'image/webp'];
    const validVideoTypes = ['video/mp4', 'video/quicktime', 'video/x-msvideo'];
    
    if (!validImageTypes.includes(file.type) && !validVideoTypes.includes(file.type)) {
        showError('Please upload a valid image (JPEG, PNG, BMP, WebP) or video (MP4, AVI, MOV) file.');
        return;
    }

    // Show preview for images
    if (validImageTypes.includes(file.type)) {
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImage.src = e.target.result;
            uploadContent.style.display = 'none';
            uploadPreview.style.display = 'flex';
        };
        reader.readAsDataURL(file);
    } else {
        uploadContent.style.display = 'none';
        uploadPreview.innerHTML = `
            <div style="font-size: 48px;">🎬</div>
            <p>${file.name}</p>
            <button class="btn btn-outline btn-sm" onclick="resetUpload()">Remove</button>
        `;
        uploadPreview.style.display = 'flex';
    }

    // Analyze the file
    analyzeFile(file);
}

async function analyzeFile(file) {
    analyzingOverlay.style.display = 'flex';
    
    const formData = new FormData();
    formData.append('file', file);

    // Simulate progress
    simulateProgress();

    try {
        const response = await fetch('/api/analysis/analyze', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (result.success) {
            showResults(result);
        } else {
            showError(result.error || 'Analysis failed. Please try again.');
        }
    } catch (error) {
        console.error('Analysis error:', error);
        showError('An error occurred during analysis. Please try again.');
    } finally {
        analyzingOverlay.style.display = 'none';
    }
}

function simulateProgress() {
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 20;
        if (progress > 95) {
            progress = 95;
            clearInterval(interval);
        }
        progressFill.style.width = progress + '%';
    }, 200);
}

function resetUpload() {
    fileInput.value = '';
    uploadContent.style.display = 'block';
    uploadPreview.style.display = 'none';
    uploadPreview.innerHTML = `
        <img id="previewImage" src="" alt="Preview">
        <button class="btn btn-outline btn-sm" onclick="resetUpload()">Remove</button>
    `;
    analyzingOverlay.style.display = 'none';
    progressFill.style.width = '0%';
}

function showResults(result) {
    const resultClass = result.result === 'authentic' ? 'success' : 
                       result.result === 'synthetic' ? 'danger' : 
                       result.result === 'manipulated' ? 'warning' : 'warning';
    
    const resultIcon = result.result === 'authentic' ? '✓' : 
                      result.result === 'synthetic' ? '⚠' : 
                      result.result === 'manipulated' ? '⚠' : '?';

    const resultLabel = result.result === 'authentic' ? 'Appears Authentic' :
                       result.result === 'synthetic' ? 'AI-Generated Detected' :
                       result.result === 'manipulated' ? 'Signs of Manipulation' :
                       'Uncertain - Review Required';

    let artifactsHTML = '';
    if (result.artifactsDetected && result.artifactsDetected.length > 0) {
        artifactsHTML = `
            <div class="artifacts-section">
                <h4>Detected Artifacts</h4>
                ${result.artifactsDetected.map(artifact => `
                    <div class="artifact-item">
                        <span class="artifact-severity ${artifact.severity}">${artifact.severity}</span>
                        <span>${artifact.description}</span>
                    </div>
                `).join('')}
            </div>
        `;
    }

    let recommendationsHTML = '';
    if (result.recommendations && result.recommendations.length > 0) {
        recommendationsHTML = `
            <div class="recommendations">
                <h4>Recommendations</h4>
                <ul>
                    ${result.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                </ul>
            </div>
        `;
    }

    resultsContent.innerHTML = `
        <div class="result-header">
            <div class="result-icon ${resultClass}">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    ${result.result === 'authentic' 
                        ? '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>'
                        : '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'}
                </svg>
            </div>
            <div class="result-label">${resultLabel}</div>
            <div class="result-description">Confidence: ${result.confidenceScore}%</div>
        </div>
        
        <div class="scores-grid">
            <div class="score-card">
                <div class="score-value authentic">${result.authenticScore}%</div>
                <div class="score-label">Authentic Score</div>
            </div>
            <div class="score-card">
                <div class="score-value synthetic">${result.syntheticScore}%</div>
                <div class="score-label">Synthetic Score</div>
            </div>
            <div class="score-card">
                <div class="score-value manipulation">${result.manipulationScore}%</div>
                <div class="score-label">Manipulation Score</div>
            </div>
        </div>
        
        ${artifactsHTML}
        ${recommendationsHTML}
        
        <button class="btn btn-primary btn-block" onclick="closeModal(); resetUpload();">
            Analyze Another File
        </button>
    `;

    resultsModal.classList.add('active');
}

function showError(message) {
    resultsContent.innerHTML = `
        <div class="result-header">
            <div class="result-icon danger">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="10"/>
                    <line x1="15" y1="9" x2="9" y2="15"/>
                    <line x1="9" y1="9" x2="15" y2="15"/>
                </svg>
            </div>
            <div class="result-label">Error</div>
            <div class="result-description">${message}</div>
        </div>
        <button class="btn btn-primary btn-block" onclick="closeModal(); resetUpload();">
            Try Again
        </button>
    `;
    resultsModal.classList.add('active');
}

function closeModal() {
    resultsModal.classList.remove('active');
}

// Copy code to clipboard
function copyCode() {
    const codeBlock = document.getElementById('codeBlock');
    navigator.clipboard.writeText(codeBlock.textContent).then(() => {
        alert('Code copied to clipboard!');
    }).catch(err => {
        console.error('Failed to copy:', err);
    });
}
