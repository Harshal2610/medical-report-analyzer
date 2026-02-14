import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5001/api';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds timeout for OCR processing
  headers: {
    'Content-Type': 'multipart/form-data',
  },
});

// Check API health
export const checkHealth = async () => {
  try {
    const response = await apiClient.get('/health');
    return response.data;
  } catch (error) {
    console.error('Health check failed:', error);
    throw new Error('Cannot connect to server');
  }
};

// Analyze medical report
export const analyzeReport = async (file) => {
  try {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post('/analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        console.log(`Upload progress: ${percentCompleted}%`);
      },
    });

    if (response.data.success) {
      return response.data;
    } else {
      throw new Error(response.data.error || 'Analysis failed');
    }
  } catch (error) {
    console.error('Analysis error:', error);
    
    if (error.response) {
      // Server responded with error
      throw new Error(error.response.data.error || 'Server error occurred');
    } else if (error.request) {
      // No response received
      throw new Error('No response from server. Please check if backend is running.');
    } else {
      // Other errors
      throw new Error(error.message || 'Failed to analyze report');
    }
  }
};

export default {
  checkHealth,
  analyzeReport,
};