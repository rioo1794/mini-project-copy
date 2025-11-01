import React, { useState } from 'react';
import api from '../services/api';
import './Upload.css';

const Upload = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [symptoms, setSymptoms] = useState([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const symptomsList = [
    'Eye redness', 'Pain in eye', 'Blurred vision', 'Light sensitivity',
    'Floating spots', 'Itching', 'Tearing', 'Eye discharge',
    'Difficulty seeing at night', 'Sensitivity to glare'
  ];

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setPreview(URL.createObjectURL(file));
      setResult(null);
    }
  };

  const handleSymptomToggle = (symptom) => {
    setSymptoms(prev =>
      prev.includes(symptom)
        ? prev.filter(s => s !== symptom)
        : [...prev, symptom]
    );
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert('Please select an image first');
      return;
    }

    setLoading(true);

    const formData = new FormData();
    formData.append('image', selectedFile);
    formData.append('symptoms', JSON.stringify(symptoms));

    try {
      const response = await api.post('/predict/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setResult(response.data);
    } catch (error) {
      alert(error.response?.data?.error || 'Upload failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="upload-container">
      <h1>Upload Eye Image for Analysis</h1>

      <div className="upload-section">
        <div className="file-upload">
          <input
            type="file"
            accept="image/*"
            onChange={handleFileSelect}
            id="file-input"
            style={{ display: 'none' }}
          />
          <label htmlFor="file-input" className="file-label">
            {preview ? 'Change Image' : 'Choose Image'}
          </label>
        </div>

        {preview && (
          <div className="preview-section">
            <img src={preview} alt="Preview" className="image-preview" />
          </div>
        )}

        <div className="symptoms-section">
          <h3>Select Your Symptoms (Optional)</h3>
          <div className="symptoms-grid">
            {symptomsList.map(symptom => (
              <label key={symptom} className="symptom-item">
                <input
                  type="checkbox"
                  checked={symptoms.includes(symptom)}
                  onChange={() => handleSymptomToggle(symptom)}
                />
                <span>{symptom}</span>
              </label>
            ))}
          </div>
        </div>

        <button
          onClick={handleUpload}
          disabled={!selectedFile || loading}
          className="analyze-button"
        >
          {loading ? 'Analyzing...' : 'Analyze Image'}
        </button>
      </div>

      {result && (
        <div className="results-section">
          <h2>Analysis Results</h2>

          <div className={`urgency-badge urgency-${result.prediction.urgency.toLowerCase()}`}>
            {result.prediction.urgency} Urgency
          </div>

          <div className="result-card">
            <h3>Detected Condition</h3>
            <p className="disease-name">{result.prediction.disease}</p>
            <div className="confidence-bar">
              <div
                className="confidence-fill"
                style={{ width: `${result.prediction.confidence}%` }}
              />
            </div>
            <p className="confidence-text">
              Confidence: {result.prediction.confidence.toFixed(1)}%
            </p>
          </div>

          <div className="result-card">
            <h4>Description</h4>
            <p>{result.prediction.description}</p>
          </div>

          <div className="result-card">
            <h4>Associated Symptoms</h4>
            <ul>
              {result.prediction.symptoms.map((symptom, i) => (
                <li key={i}>{symptom}</li>
              ))}
            </ul>
          </div>

          <div className="result-card">
            <h4>Possible Causes</h4>
            <ul>
              {result.prediction.causes.map((cause, i) => (
                <li key={i}>{cause}</li>
              ))}
            </ul>
          </div>

          <div className="result-card">
            <h4>Recommended Specialists</h4>
            <div className="specialists-tags">
              {result.prediction.specialists.map((specialist, i) => (
                <span key={i} className="specialist-tag">{specialist}</span>
              ))}
            </div>
          </div>

          <div className="disclaimer">
            <strong>⚠️ Important Disclaimer:</strong>
            <p>{result.disclaimer}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default Upload;