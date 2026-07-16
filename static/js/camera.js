// Camera.js - Live camera detection script

document.addEventListener('DOMContentLoaded', function () {
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const captureBtn = document.getElementById('captureBtn');
    const cameraPlaceholder = document.getElementById('cameraPlaceholder');
    const analysisResult = document.getElementById('analysisResult');
    const analysisPlaceholder = document.getElementById('analysisPlaceholder');
    const statusIndicator = document.querySelector('.status-dot');
    const statusText = document.querySelector('.status-text');
    
    let stream = null;
    let analysisInterval = null;
    
    // Start camera
    startBtn.addEventListener('click', async () => {
        try {
            stream = await navigator.mediaDevices.getUserMedia({
                video: { width: { ideal: 640 }, height: { ideal: 480 } },
                audio: false
            });
            
            video.srcObject = stream;
            video.style.display = 'block';
            cameraPlaceholder.style.display = 'none';
            
            startBtn.disabled = true;
            stopBtn.disabled = false;
            captureBtn.disabled = false;
            
            statusIndicator.style.backgroundColor = '#10b981';
            statusText.textContent = 'Camera is active';
            
            // Start continuous analysis
            startContinuousAnalysis();
            
        } catch (error) {
            alert('Error: ' + error.message);
            statusText.textContent = 'Camera access denied';
        }
    });
    
    // Stop camera
    stopBtn.addEventListener('click', () => {
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
        }
        
        video.style.display = 'none';
        video.srcObject = null;
        cameraPlaceholder.style.display = 'flex';
        
        startBtn.disabled = false;
        stopBtn.disabled = true;
        captureBtn.disabled = true;
        
        clearInterval(analysisInterval);
        
        statusIndicator.style.backgroundColor = 'var(--text-muted)';
        statusText.textContent = 'Camera stopped';
    });
    
    // Capture frame
    captureBtn.addEventListener('click', () => {
        const ctx = canvas.getContext('2d');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        ctx.drawImage(video, 0, 0);
        
        canvas.toBlob(blob => {
            analyzeFrame(blob);
        }, 'image/jpeg', 0.9);
    });
    
    // Continuous analysis
    function startContinuousAnalysis() {
        analysisInterval = setInterval(() => {
            const ctx = canvas.getContext('2d');
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            ctx.drawImage(video, 0, 0);
            
            canvas.toBlob(blob => {
                analyzeFrame(blob);
            }, 'image/jpeg', 0.7);
        }, 2000); // Analyze every 2 seconds
    }
    
    // Analyze frame
    async function analyzeFrame(blob) {
        try {
            const formData = new FormData();
            formData.append('frame', blob, 'frame.jpg');
            
            const response = await fetch('/analyze-frame', {
                method: 'POST',
                body: formData
            });
            
            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }
            
            const result = await response.json();
            
            // Update UI
            displayAnalysisResult(result);
            
        } catch (error) {
            console.error('Frame analysis error:', error);
        }
    }
    
    // Display analysis result
    function displayAnalysisResult(data) {
        analysisPlaceholder.style.display = 'none';
        analysisResult.style.display = 'block';
        
        const resultBadge = document.getElementById('resultBadge');
        const resultIcon = document.getElementById('resultIcon');
        const resultText = document.getElementById('resultText');
        const confidenceValue = document.getElementById('confidenceValue');
        const confidenceFill = document.getElementById('confidenceFill');
        const indicatorsList = document.getElementById('indicatorsList');
        
        // Update status indicator
        statusIndicator.style.backgroundColor = '#10b981';
        statusText.textContent = 'Analysis complete';
        
        // Update result badge
        resultBadge.className = 'result-badge';
        if (data.result === 'REAL') {
            resultBadge.classList.add('real');
            resultIcon.textContent = '✅';
        } else if (data.result === 'AI GENERATED') {
            resultBadge.classList.add('ai-generated');
            resultIcon.textContent = '⚠️';
        } else {
            resultBadge.classList.add('unknown');
            resultIcon.textContent = '❓';
        }
        resultText.textContent = data.result;
        
        // Update confidence
        confidenceValue.textContent = data.confidence + '%';
        confidenceFill.style.width = data.confidence + '%';
        
        // Update indicators
        indicatorsList.innerHTML = '';
        data.reasons.forEach(reason => {
            const li = document.createElement('li');
            li.className = 'indicator-item';
            li.textContent = reason;
            indicatorsList.appendChild(li);
        });
    }
});
