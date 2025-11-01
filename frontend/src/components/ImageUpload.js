import React, { useState } from 'react';

const ImageUpload = ({ onImageSelect, selectedFile, previewUrl }) => {
  const [error, setError] = useState('');

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      // Check if file is an image
      if (!file.type.startsWith('image/')) {
        setError('Please select an image file (JPG, PNG, etc.)');
        return;
      }

      // Check file size (max 16MB)
      if (file.size > 16 * 1024 * 1024) {
        setError('File size must be less than 16MB');
        return;
      }

      setError('');
      onImageSelect(file);

      // Create preview
      const reader = new FileReader();
      reader.onload = (e) => {
        // This will be handled by parent component
      };
      reader.readAsDataURL(file);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) {
      handleFileSelect({ target: { files: [file] } });
    }
  };

  return (
    <div className="upload-section">
      {error && <div className="alert alert-error">{error}</div>}

      {!previewUrl ? (
        <div
          className="upload-area"
          onDragOver={handleDragOver}
          onDrop={handleDrop}
        >
          <input
            type="file"
            id="file-upload"
            accept="image/*"
            onChange={handleFileSelect}
            style={{ display: 'none' }}
          />
          <label htmlFor="file-upload" className="upload-label">
            <div className="upload-content">
              <div className="upload-icon">📁</div>
              <h3>Upload Eye Image</h3>
              <p>Click to select or drag and drop</p>
              <p className="upload-hint">Supports: JPG, PNG, JPEG • Max: 16MB</p>
            </div>
          </label>
        </div>
      ) : (
        <div className="image-preview">
          <img src={previewUrl} alt="Preview" className="preview-image" />
          <button
            onClick={() => onImageSelect(null)}
            className="btn btn-secondary"
          >
            Change Image
          </button>
        </div>
      )}
    </div>
  );
};

export default ImageUpload;