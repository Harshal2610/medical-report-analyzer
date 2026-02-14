import React from 'react';

const Header = () => {
  return (
    <header className="header">
      <div className="logo">
        <svg width="50" height="50" viewBox="0 0 50 50">
          <rect x="10" y="5" width="8" height="40" fill="#fff" rx="2"/>
          <rect x="5" y="18" width="18" height="8" fill="#fff" rx="2"/>
          <circle cx="35" cy="25" r="12" fill="none" stroke="#fff" strokeWidth="3"/>
          <path d="M 35 18 L 35 32 M 28 25 L 42 25" stroke="#fff" strokeWidth="3" strokeLinecap="round"/>
        </svg>
        <h1>Medical Report Analyzer</h1>
      </div>
      <p className="subtitle">AI-Powered Blood Report Analysis</p>
    </header>
  );
};

export default Header;