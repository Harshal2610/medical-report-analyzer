import React, { useEffect } from 'react';

const ErrorMessage = ({ message, onClose }) => {
  useEffect(() => {
    const timer = setTimeout(() => {
      onClose();
    }, 5000);

    return () => clearTimeout(timer);
  }, [onClose]);

  return (
    <div className="error-message">
      <span>{message}</span>
      <button onClick={onClose}>×</button>
    </div>
  );
};

export default ErrorMessage;