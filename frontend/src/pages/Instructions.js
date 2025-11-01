import React from 'react';
import './Instructions.css';

const Instructions = () => {
  return (
    <div className="instructions-container">
      <div className="card">
        <h1>How to Get the Best Results</h1>

        <div className="instructions-grid">
          <div className="instruction-card">
            <div className="instruction-icon">📸</div>
            <h3>Image Quality</h3>
            <ul>
              <li>Use good lighting</li>
              <li>Ensure the image is in focus</li>
              <li>Avoid shadows and glare</li>
              <li>Capture the entire eye area</li>
            </ul>
          </div>

          <div className="instruction-card">
            <div className="instruction-icon">👁️</div>
            <h3>Eye Positioning</h3>
            <ul>
              <li>Keep eyes open and looking forward</li>
              <li>Avoid red-eye effect</li>
              <li>Capture both eyes if possible</li>
              <li>Maintain consistent distance</li>
            </ul>
          </div>

          <div className="instruction-card">
            <div className="instruction-icon">⚡</div>
            <h3>Technical Tips</h3>
            <ul>
              <li>Use high-resolution images</li>
              <li>Supported formats: JPG, PNG, JPEG</li>
              <li>Max file size: 16MB</li>
              <li>Avoid filters or edits</li>
            </ul>
          </div>
        </div>

        <div className="important-notes">
          <h3>Important Notes</h3>
          <div className="notes-grid">
            <div className="note-item warning">
              <strong>⚠️ Disclaimer</strong>
              <p>This AI analysis is for informational purposes only and should not replace professional medical advice.</p>
            </div>
            <div className="note-item info">
              <strong>💡 Recommendation</strong>
              <p>Always consult with a qualified healthcare professional for accurate diagnosis and treatment.</p>
            </div>
            <div className="note-item success">
              <strong>✅ Best Practices</strong>
              <p>For consistent results, maintain the same lighting and distance across all images.</p>
            </div>
          </div>
        </div>

        <div className="supported-conditions">
          <h3>Supported Eye Conditions</h3>
          <div className="conditions-list">
            <div className="condition-item">
              <span className="condition-name">Cataract</span>
              <span className="condition-desc">Clouding of the eye's natural lens</span>
            </div>
            <div className="condition-item">
              <span className="condition-name">Conjunctivitis</span>
              <span className="condition-desc">Inflammation of the conjunctiva</span>
            </div>
            <div className="condition-item">
              <span className="condition-name">Glaucoma</span>
              <span className="condition-desc">Damage to the optic nerve</span>
            </div>
            <div className="condition-item">
              <span className="condition-name">Diabetic Retinopathy</span>
              <span className="condition-desc">Diabetes-related eye damage</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Instructions;;  // ← MAKE SURE THIS IS HERE