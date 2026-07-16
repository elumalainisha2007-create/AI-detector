// script.js

// Upload functionality
document.addEventListener('DOMContentLoaded', function() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const browseBtn = document.getElementById('browseBtn');
    const previewContainer = document.getElementById('previewContainer');
    const previewContent = document.getElementById('previewContent');
    const fileInfo = document.getElementById('fileInfo');
    const removeBtn = document.getElementById('removeBtn');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const progressFill = document.getElementById('progressFill');

    let selectedFile = null;

    // Browse button click
    browseBtn.addEventListener('click', () => {
        fileInput.click();
    });

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });

    // Click on upload area
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    function handleFileSelect(e) {
        const file = e.target.files[0];
        if (file) {
            handleFile(file);
        }
    }

    function handleFile(file) {
        selectedFile = file;
        showPreview(file);
        analyzeBtn.disabled = false;
    }

    function showPreview(file) {
        previewContainer.style.display = 'block';
        fileInfo.textContent = `File: ${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)`;

        if (file.type.startsWith('image/')) {
            const img = document.createElement('img');
            img.src = URL.createObjectURL(file);
            img.onload = () => URL.revokeObjectURL(img.src);
            previewContent.innerHTML = '';
            previewContent.appendChild(img);
        } else if (file.type.startsWith('video/')) {
            const video = document.createElement('video');
            video.src = URL.createObjectURL(file);
            video.controls = true;
            video.preload = 'metadata';
            previewContent.innerHTML = '';
            previewContent.appendChild(video);
        } else if (file.type.startsWith('audio/')) {
            const audio = document.createElement('audio');
            audio.src = URL.createObjectURL(file);
            audio.controls = true;
            previewContent.innerHTML = '';
            previewContent.appendChild(audio);
        } else {
            previewContent.innerHTML = '<p>Preview not available for this file type</p>';
        }
    }

    // Remove file
    removeBtn.addEventListener('click', () => {
        selectedFile = null;
        previewContainer.style.display = 'none';
        fileInput.value = '';
        analyzeBtn.disabled = true;
    });

    // Analyze button
    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile) {
            alert('Please select a file first');
            return;
        }

        // Show loading
        loadingOverlay.style.display = 'flex';
        progressFill.style.width = '0%';

        // Simulate progress
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 90) progress = 90;
            progressFill.style.width = progress + '%';
        }, 200);

        try {
            const formData = new FormData();
            formData.append('file', selectedFile);

            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });

            clearInterval(progressInterval);
            progressFill.style.width = '100%';

            if (!response.ok) {
                const data = await response.json();
                throw new Error(data.error || `Server error: ${response.status}`);
            }

            const result = await response.json();

            if (result.success) {
                // Short delay before redirect
                setTimeout(() => {
                    window.location.href = '/result';
                }, 800);
            } else {
                throw new Error(result.error || 'Analysis failed');
            }
        } catch (error) {
            clearInterval(progressInterval);
            loadingOverlay.style.display = 'none';
            alert('Error: ' + error.message);
            console.error('Analysis error:', error);
        }
    });

    // Smooth scrolling for Learn More button
    function scrollToFeatures() {
        const featuresSection = document.getElementById('features');
        if (featuresSection) {
            featuresSection.scrollIntoView({ behavior: 'smooth' });
        }
    }

    // Make scrollToFeatures global
    window.scrollToFeatures = scrollToFeatures;

    // URL loading handler (for Analyze via URL)
    const loadUrlBtn = document.getElementById('loadUrlBtn');
    const urlInput = document.getElementById('urlInput');
    const urlMessage = document.getElementById('urlMessage');
    if (loadUrlBtn && urlInput && urlMessage) {
        loadUrlBtn.addEventListener('click', async () => {
            const url = urlInput.value.trim();
            if (!url) {
                urlMessage.textContent = '⚠ Please enter a URL';
                urlMessage.style.background = 'rgba(239, 68, 68, 0.2)';
                urlMessage.style.color = '#EF4444';
                urlMessage.style.display = 'block';
                return;
            }
            const formData = new FormData();
            formData.append('url', url);
            document.getElementById('loadingOverlay').style.display = 'flex';
            try {
                const response = await fetch('/analyze', {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();
                if (response.ok && data.success) {
                    urlMessage.textContent = `✅ Result: ${data.result} (confidence: ${data.confidence}%)`;
                    urlMessage.style.background = 'rgba(52, 211, 153, 0.2)';
                    urlMessage.style.color = '#10B981';
                    urlMessage.style.display = 'block';
                } else {
                    urlMessage.textContent = '❌ ' + (data.error || 'Analysis failed');
                    urlMessage.style.background = 'rgba(239, 68, 68, 0.2)';
                    urlMessage.style.color = '#EF4444';
                    urlMessage.style.display = 'block';
                }
            } catch (err) {
                urlMessage.textContent = '❌ Error: ' + err.message;
                urlMessage.style.background = 'rgba(239, 68, 68, 0.2)';
                urlMessage.style.color = '#EF4444';
                urlMessage.style.display = 'block';
            } finally {
                document.getElementById('loadingOverlay').style.display = 'none';
            }
        });
        urlInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') loadUrlBtn.click();
        });
    }

    // Profile image preview
    const profilePicInput = document.getElementById('profilePicInput');
    const profilePicPreview = document.getElementById('profilePicPreview');
    if (profilePicInput && profilePicPreview) {
        profilePicInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file && file.type.startsWith('image/')) {
                const url = URL.createObjectURL(file);
                profilePicPreview.src = url;
                profilePicPreview.onload = () => URL.revokeObjectURL(url);
            }
        });
    }
});