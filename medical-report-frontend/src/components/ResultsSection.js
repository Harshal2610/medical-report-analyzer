import React from 'react';
import StatsCard from './StatsCard';
import ResultsTable from './ResultsTable';

const ResultsSection = ({ results, onReset, onShowDetails }) => {
  const handleDownload = () => {
    const htmlContent = `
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
    </style>
</head>
<body>
    <h1>Medical Report Analysis</h1>
    <p><strong>Date:</strong> ${new Date().toLocaleDateString()}</p>
    
    <h2>Statistics</h2>
    <p>Total Tests: ${results.statistics.total_tests}</p>
    <p>Normal: ${results.statistics.normal}</p>
    <p>Abnormal: ${results.statistics.abnormal}</p>
    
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
            ${results.results.map(r => `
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

    const blob = new Blob([htmlContent], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `medical_report_${new Date().getTime()}.html`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const statsIcons = {
    total: (
      <svg width="30" height="30" viewBox="0 0 30 30">
        <rect x="5" y="10" width="20" height="15" fill="none" stroke="currentColor" strokeWidth="2" rx="2"/>
        <path d="M 10 5 L 10 10 M 20 5 L 20 10" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
      </svg>
    ),
    normal: (
      <svg width="30" height="30" viewBox="0 0 30 30">
        <circle cx="15" cy="15" r="12" fill="none" stroke="currentColor" strokeWidth="2"/>
        <path d="M 10 15 L 13 18 L 20 11" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" fill="none"/>
      </svg>
    ),
    abnormal: (
      <svg width="30" height="30" viewBox="0 0 30 30">
        <circle cx="15" cy="15" r="12" fill="none" stroke="currentColor" strokeWidth="2"/>
        <path d="M 15 9 L 15 16 M 15 19 L 15 21" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round"/>
      </svg>
    ),
  };

  return (
    <section className="results-section">
      <div className="stats-grid">
        <StatsCard
          icon={statsIcons.total}
          value={results.statistics.total_tests}
          label="Total Tests"
          color="blue"
        />
        <StatsCard
          icon={statsIcons.normal}
          value={results.statistics.normal}
          label="Normal"
          color="green"
        />
        <StatsCard
          icon={statsIcons.abnormal}
          value={results.statistics.abnormal}
          label="Abnormal"
          color="red"
        />
      </div>

      <div className="results-card">
        <h2>Detailed Analysis</h2>
        <ResultsTable results={results.results} onShowDetails={onShowDetails} />
      </div>

      <div className="action-buttons">
        <button className="secondary-btn" onClick={onReset}>
          Analyze Another Report
        </button>
        <button className="primary-btn" onClick={handleDownload}>
          Download Report
        </button>
      </div>
    </section>
  );
};

export default ResultsSection;