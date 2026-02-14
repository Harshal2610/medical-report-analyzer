import React from 'react';

const DetailsModal = ({ test, onClose }) => {
  const getStatusClass = (category) => {
    switch (category) {
      case 'Normal': return 'status-normal';
      case 'Low': return 'status-low';
      case 'High': return 'status-high';
      default: return 'status-normal';
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <button className="close" onClick={onClose}>&times;</button>
        <h2>{test.test_name}</h2>
        <div className="modal-body">
          <div className="detail-row">
            <strong>Value:</strong>
            <span>{test.value} {test.unit}</span>
          </div>
          <div className="detail-row">
            <strong>Normal Range:</strong>
            <span>{test.normal_range}</span>
          </div>
          <div className="detail-row">
            <strong>Status:</strong>
            <span className={`status-badge ${getStatusClass(test.category)}`}>
              {test.category}
            </span>
          </div>
          <div className="detail-section">
            <strong>Explanation:</strong>
            <p>{test.explanation}</p>
          </div>
          <div className="detail-section">
            <strong>Recommendation:</strong>
            <p>{test.recommendation}</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DetailsModal;
