import React from 'react';

const ResultsDisplay = ({ prediction, loading }) => {
  if (loading) {
    return (
      <div className="results-loading">
        <div className="loading-spinner"></div>
        <p>Analyzing image... This may take a few seconds.</p>
      </div>
    );
  }

  if (!prediction) {
    return (
      <div className="results-placeholder">
        <h3>Ready for Analysis</h3>
        <p>Upload an eye image and click "Analyze" to get started</p>
      </div>
    );
  }

  const confidencePercent = (prediction.confidence * 100).toFixed(1);
  const confidenceColor = confidencePercent > 80 ? '#28a745' :
                         confidencePercent > 60 ? '#ffc107' : '#dc3545';

  return (
    <div className="results-card">
      <h3 className="results-title">Analysis Results</h3>

      <div className="result-item">
        <span className="result-label">Condition Detected:</span>
        <span className="disease-name">{prediction.prediction_result}</span>
      </div>

      <div className="result-item">
        <span className="result-label">Confidence Level:</span>
        <span
          className="confidence-value"
          style={{ color: confidenceColor }}
        >
          {confidencePercent}%
        </span>
      </div>

      <div className="result-item">
        <span className="result-label">Analysis Date:</span>
        <span>{new Date(prediction.created_at).toLocaleString()}</span>
      </div>

      <div className="confidence-bar">
        <div
          className="confidence-fill"
          style={{
            width: `${confidencePercent}%`,
            backgroundColor: confidenceColor
          }}
        ></div>
      </div>

      <div className="results-actions">
        <button
          onClick={() => window.location.reload()}
          className="btn"
        >
          Analyze Another Image
        </button>
      </div>
    </div>
  );
};

export default ResultsDisplay;