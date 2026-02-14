// API Configuration
const API_URL = 'http://localhost:5000/api';

let currentResults = null;

// File Input Handler
document.getElementById('fileInput').addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        displayFilePreview(file);
    }
});

// Display File Preview
function displayFilePreview(file) {
    const reader = new FileReader();
    
    reader.onload = function(e) {
        const previewSection = document.getElementById('filePreview');
        const previewImage = document.getElementById('previewImage');
        const fileName = document.getElementById('fileName');
        
        previewImage.src = e.target.result;
        fileName.textContent = file.name;
        previewSection.style.display = 'block';
    };
    
    reader.readAsDataURL(file);
}

// Analyze Report
document.getElementById('analyzeBtn').addEventListener('click', function() {
    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];
    
    if (!file) {
        showError('Please select a file first');
        return;
    }
    
    // Validate file type
    const validTypes = ['image/png', 'image/jpeg', 'image/jpg'];
    if (!validTypes.includes(file.type)) {
        showError('Invalid file type. Please upload PNG, JPG, or JPEG');
        return;
    }
    
    // Validate file size (16MB max)
    const maxSize = 16 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('File size exceeds 16MB limit');
        return;
    }
    
    analyzeReport(file);
});

// Main Analysis Function
async function analyzeReport(file) {
    // Show loading indicator
    document.getElementById('uploadSection').style.display = 'none';
    document.getElementById('loadingIndicator').style.display = 'block';
    document.getElementById('resultsSection').style.display = 'none';
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch(`${API_URL}/analyze`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            currentResults = data;
            displayResults(data);
        } else {
            throw new Error(data.error || 'Analysis failed');
        }
        
    } catch (error) {
        console.error('Error:', error);
        showError(error.message || 'Failed to analyze report. Please try again.');
        document.getElementById('loadingIndicator').style.display = 'none';
        document.getElementById('uploadSection').style.display = 'block';
    }
}

// Display Results
function displayResults(data) {
    document.getElementById('loadingIndicator').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'block';
    
    // Update statistics
    document.getElementById('totalTests').textContent = data.statistics.total_tests;
    document.getElementById('normalTests').textContent = data.statistics.normal;
    document.getElementById('abnormalTests').textContent = data.statistics.abnormal;
    
    // Populate results table
    const tbody = document.getElementById('resultsBody');
    tbody.innerHTML = '';
    
    data.results.forEach(result => {
        const row = document.createElement('tr');
        
        // Determine status class
        let statusClass = 'status-normal';
        if (result.category === 'Low') statusClass = 'status-low';
        if (result.category === 'High') statusClass = 'status-high';
        
        row.innerHTML = `
            <td><strong>${result.test_name}</strong></td>
            <td>${result.value} ${result.unit}</td>
            <td>${result.normal_range}</td>
            <td><span class="status-badge ${statusClass}">${result.category}</span></td>
            <td><button class="details-btn" onclick="showDetails(${JSON.stringify(result).replace(/"/g, '&quot;')})">View Details</button></td>
        `;
        
        tbody.appendChild(row);
    });
    
    // Scroll to results
    document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth' });
}

// Show Test Details Modal
function showDetails(result) {
    document.getElementById('modalTestName').textContent = result.test_name;
    document.getElementById('modalValue').textContent = `${result.value} ${result.unit}`;
    document.getElementById('modalRange').textContent = result.normal_range;
    
    // Set status with color
    const statusSpan = document.getElementById('modalStatus');
    let statusClass = 'status-normal';
    if (result.category === 'Low') statusClass = 'status-low';
    if (result.category === 'High') statusClass = 'status-high';
    statusSpan.innerHTML = `<span class="status-badge ${statusClass}">${result.category}</span>`;
    
    document.getElementById('modalExplanation').textContent = result.explanation;
    document.getElementById('modalRecommendation').textContent = result.recommendation;
    
    document.getElementById('detailsModal').style.display = 'flex';
}

// Close Modal
function closeModal() {
    document.getElementById('detailsModal').style.display = 'none';
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('detailsModal');
    if (event.target === modal) {
        modal.style.display = 'none';
    }
}

// Reset Analysis
function resetAnalysis() {
    document.getElementById('uploadSection').style.display = 'block';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('fileInput').value = '';
    document.getElementById('filePreview').style.display = 'none';
    currentResults = null;
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Download Report as PDF/HTML
function downloadReport() {
    if (!currentResults) return;
    
    // Create HTML content for download
    let htmlContent = `
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Medical Report Analysis</title>
    <style>
        body { font-family: Arial, sans-serif; padding: 20px; }
        h1 { color: #667eea; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        th { background: #667eea; color: white; }
        .normal { background: #d4edda; }
        .low { background: #fff3cd; }
        .high { background: #f8d7da; }
        .stats { display: flex; gap: 20px; margin: 20px 0; }
        .stat-box { border: 2px solid #667eea; padding: 15px; border-radius: 8px; }
    </style>
</head>
<body>
    <h1>Medical Report Analysis</h1>
    <p><strong>Date:</strong> ${new Date().toLocaleDateString()}</p>
    
    <div class="stats">
        <div class="stat-box">
            <h3>${currentResults.statistics.total_tests}</h3>
            <p>Total Tests</p>
        </div>
        <div class="stat-box">
            <h3>${currentResults.statistics.normal}</h3>
            <p>Normal</p>
        </div>
        <div class="stat-box">
            <h3>${currentResults.statistics.abnormal}</h3>
            <p>Abnormal</p>
        </div>
    </div>
    
    <h2>Test Results</h2>
    <table>
        <thead>
            <tr>
                <th>Test Name</th>
                <th>Value</th>
                <th>Normal Range</th>
                <th>Status</th>
                <th>Explanation</th>
                <th>Recommendation</th>
            </tr>
        </thead>
        <tbody>
            ${currentResults.results.map(r => `
                <tr class="${r.category.toLowerCase()}">
                    <td><strong>${r.test_name}</strong></td>
                    <td>${r.value} ${r.unit}</td>
                    <td>${r.normal_range}</td>
                    <td>${r.category}</td>
                    <td>${r.explanation}</td>
                    <td>${r.recommendation}</td>
                </tr>
            `).join('')}
        </tbody>
    </table>
    
    <p style="margin-top: 30px; font-size: 0.9em; color: #666;">
        <strong>Disclaimer:</strong> This analysis is for informational purposes only. 
        Please consult with a healthcare professional for medical advice.
    </p>
</body>
</html>
    `;
    
    // Create blob and download
    const blob = new Blob([htmlContent], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `medical_report_${new Date().getTime()}.html`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Show Error Message
function showError(message) {
    const errorDiv = document.getElementById('errorMessage');
    const errorText = document.getElementById('errorText');
    
    errorText.textContent = message;
    errorDiv.style.display = 'flex';
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        errorDiv.style.display = 'none';
    }, 5000);
}

// Close Error Message
function closeError() {
    document.getElementById('errorMessage').style.display = 'none';
}

// Check API Health on Load
window.addEventListener('load', async function() {
    try {
        const response = await fetch(`${API_URL}/health`);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            console.log('✅ API is running');
            if (!data.model_loaded) {
                console.warn('⚠️ ML model not loaded. Using rule-based classification.');
            }
        }
    } catch (error) {
        console.error('❌ API is not reachable. Make sure Flask server is running on port 5000');
        showError('Cannot connect to server. Please ensure the backend is running.');
    }
});