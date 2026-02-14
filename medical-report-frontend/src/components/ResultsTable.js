import React from 'react';

const ResultsTable = ({ results, onShowDetails }) => {
  const getStatusClass = (category) => {
    switch (category) {
      case 'Normal': return 'status-normal';
      case 'Low': return 'status-low';
      case 'High': return 'status-high';
      default: return 'status-normal';
    }
  };

  return (
    <div className="table-container">
      <table>
        <thead>
          <tr>
            <th>Test Name</th>
            <th>Value</th>
            <th>Normal Range</th>
            <th>Status</th>
            <th>Details</th>
          </tr>
        </thead>
        <tbody>
          {results.map((result, index) => (
            <tr key={index}>
              <td><strong>{result.test_name}</strong></td>
              <td>{result.value} {result.unit}</td>
              <td>{result.normal_range}</td>
              <td>
                <span className={`status-badge ${getStatusClass(result.category)}`}>
                  {result.category}
                </span>
              </td>
              <td>
                <button 
                  className="details-btn" 
                  onClick={() => onShowDetails(result)}
                >
                  View Details
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default ResultsTable;