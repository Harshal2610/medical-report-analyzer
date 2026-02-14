import React, { useState, useEffect } from 'react';
import './App.css';
import Header from './components/Header';
import UploadSection from './components/UploadSection';
import LoadingIndicator from './components/LoadingIndicator';
import ResultsSection from './components/ResultsSection';
import ErrorMessage from './components/ErrorMessage';
import DetailsModal from './components/DetailsModal';
import { analyzeReport, checkHealth } from './services/api';

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [selectedTest, setSelectedTest] = useState(null);
  const [apiStatus, setApiStatus] = useState({ healthy: false, modelLoaded: false });

  // Check API health on mount
  useEffect(() => {
    const checkApiHealth = async () => {
      try {
        const health = await checkHealth();
        setApiStatus({
          healthy: health.status === 'healthy',
          modelLoaded: health.model_loaded
        });
        console.log('✅ API is running');
        if (!health.model_loaded) {
          console.warn('⚠️ ML model not loaded. Using rule-based classification.');
        }
      } catch (err) {
        console.error('❌ API is not reachable');
        setError('Cannot connect to server. Please ensure the backend is running on port 5000.');
      }
    };

    checkApiHealth();
  }, []);

  const handleFileSelect = (file) => {
    setSelectedFile(file);
    
    // Create preview URL
    const reader = new FileReader();
    reader.onloadend = () => {
      setPreviewUrl(reader.result);
    };
    reader.readAsDataURL(file);
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      setError('Please select a file first');
      return;
    }

    // Validate file type
    const validTypes = ['image/png', 'image/jpeg', 'image/jpg'];
    if (!validTypes.includes(selectedFile.type)) {
      setError('Invalid file type. Please upload PNG, JPG, or JPEG');
      return;
    }

    // Validate file size (16MB max)
    const maxSize = 16 * 1024 * 1024;
    if (selectedFile.size > maxSize) {
      setError('File size exceeds 16MB limit');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResults(null);

    try {
      const data = await analyzeReport(selectedFile);
      setResults(data);
      setIsLoading(false);
    } catch (err) {
      setError(err.message || 'Failed to analyze report. Please try again.');
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setSelectedFile(null);
    setPreviewUrl(null);
    setResults(null);
    setError(null);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleShowDetails = (test) => {
    setSelectedTest(test);
  };

  const handleCloseModal = () => {
    setSelectedTest(null);
  };

  const handleCloseError = () => {
    setError(null);
  };

  return (
    <div className="App">
      <div className="container">
        <Header />

        {!isLoading && !results && (
          <UploadSection
            selectedFile={selectedFile}
            previewUrl={previewUrl}
            onFileSelect={handleFileSelect}
            onAnalyze={handleAnalyze}
          />
        )}

        {isLoading && <LoadingIndicator />}

        {results && (
          <ResultsSection
            results={results}
            onReset={handleReset}
            onShowDetails={handleShowDetails}
          />
        )}

        {error && (
          <ErrorMessage
            message={error}
            onClose={handleCloseError}
          />
        )}

        {selectedTest && (
          <DetailsModal
            test={selectedTest}
            onClose={handleCloseModal}
          />
        )}
      </div>
    </div>
  );
}

export default App;