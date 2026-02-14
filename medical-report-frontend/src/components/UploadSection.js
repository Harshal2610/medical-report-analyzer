import React, { useRef } from 'react';

const UploadSection = ({ selectedFile, previewUrl, onFileSelect, onAnalyze }) => {
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      onFileSelect(file);
    }
  };

  const handleUploadClick = () => {
    fileInputRef.current.click();
  };

  return (
    <section className="upload-section">
      <div className="upload-card">
        <div className="upload-icon">
          <svg width="80" height="80" viewBox="0 0 80 80">
            <circle cx="40" cy="40" r="35" fill="none" stroke="#667eea" strokeWidth="3" strokeDasharray="5,5"/>
            <path d="M 40 25 L 40 50 M 30 35 L 40 25 L 50 35" stroke="#667eea" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" fill="none"/>
            <rect x="25" y="52" width="30" height="3" fill="#667eea" rx="1.5"/>
          </svg>
        </div>
        <h2>Upload Your Blood Report</h2>
        <p>Supported formats: PNG, JPG, JPEG (Max 16MB)</p>
        
        <input
          type="file"
          ref={fileInputRef}
          accept="image/png, image/jpeg, image/jpg"
          onChange={handleFileChange}
          style={{ display: 'none' }}
        />
        <button className="upload-btn" onClick={handleUploadClick}>
          Choose File
        </button>
        
        {selectedFile && previewUrl && (
          <div className="file-preview">
            <img src={previewUrl} alt="Preview" />
            <p>{selectedFile.name}</p>
            <button className="analyze-btn" onClick={onAnalyze}>
              Analyze Report
            </button>
          </div>
        )}
      </div>
    </section>
  );
};

export default UploadSection;