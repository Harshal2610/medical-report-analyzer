import React from 'react';

const LoadingIndicator = () => {
  return (
    <div className="loading-indicator">
      <div className="spinner"></div>
      <p>Analyzing your report...</p>
      <small>This may take a few seconds</small>
    </div>
  );
};

export default LoadingIndicator;