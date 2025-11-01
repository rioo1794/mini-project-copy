import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import ImageUpload from '../components/ImageUpload';
import ResultsDisplay from '../components/ResultsDisplay';
import DoctorCard from '../components/DoctorCard';
import { predictionAPI } from '../services/api';
import './Home.css';

const Home = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [prediction, setPrediction] = useState(null);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const user = JSON.parse(localStorage.getItem('user'));

  const handleImageSelect = (file) => {
    setSelectedFile(file);
    setPrediction(null);
    setError('');

    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        setPreviewUrl(e.target.result);
      };
      reader.readAsDataURL(file);
    } else {
      setPreviewUrl('');
    }
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      setError('Please select an image first');
      return;
    }

    if (!user) {
      navigate('/login');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('image', selectedFile);

      const response = await predictionAPI.predict(formData);
      setPrediction(response.data.prediction);
    } catch (err) {
      setError(err.response?.data?.error || 'Analysis failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Mock doctor data
  const recommendedDoctors = [
    {
      id: 1,
      name: "Dr. Sarah Chen",
      specialization: "Ophthalmologist",
      experience: 12,
      rating: 4.8,
      image: "/doctor1.jpg"
    },
    {
      id: 2,
      name: "Dr. Michael Rodriguez",
      specialization: "Retina Specialist",
      experience: 15,
      rating: 4.9,
      image: "/doctor2.jpg"
    },
    {
      id: 3,
      name: "Dr. Emily Watson",
      specialization: "Cornea Specialist",
      experience: 10,
      rating: 4.7,
      image: "/doctor3.jpg"
    }
  ];

  return (
    <div className="home-container">
      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-content">
          <h1 className="hero-title">AI-Powered Eye Disease Detection</h1>
          <p className="hero-subtitle">
            Get instant analysis of eye conditions using advanced machine learning.
            Upload an image and receive accurate predictions in seconds.
          </p>

          {!user && (
            <div className="hero-actions">
              <button
                onClick={() => navigate('/login')}
                className="btn btn-primary"
              >
                Get Started
              </button>
              <button
                onClick={() => navigate('/register')}
                className="btn btn-secondary"
              >
                Create Account
              </button>
            </div>
          )}
        </div>
      </section>

      {/* Main Content */}
      <div className="main-content">
        {user ? (
          <div className="analysis-section">
            <div className="card">
              <h2>Upload Eye Image for Analysis</h2>

              {error && <div className="alert alert-error">{error}</div>}

              <div className="analysis-grid">
                {/* Upload Section */}
                <div className="upload-column">
                  <ImageUpload
                    onImageSelect={handleImageSelect}
                    selectedFile={selectedFile}
                    previewUrl={previewUrl}
                  />

                  {previewUrl && !prediction && !loading && (
                    <button
                      onClick={handleAnalyze}
                      className="btn analyze-btn"
                    >
                      Analyze Image
                    </button>
                  )}
                </div>

                {/* Results Section */}
                <div className="results-column">
                  <ResultsDisplay
                    prediction={prediction}
                    loading={loading}
                  />
                </div>
              </div>
            </div>
          </div>
        ) : (
          <div className="guest-message">
            <div className="card">
              <h2>Welcome to EyeCare AI</h2>
              <p>Please login or create an account to start analyzing eye images.</p>
              <div className="auth-buttons">
                <button
                  onClick={() => navigate('/login')}
                  className="btn"
                >
                  Login
                </button>
                <button
                  onClick={() => navigate('/register')}
                  className="btn btn-secondary"
                >
                  Register
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Features Section */}
        <section className="features-section">
          <div className="card">
            <h2>How It Works</h2>
            <div className="features-grid">
              <div className="feature-card">
                <div className="feature-icon">📸</div>
                <h3>1. Upload Image</h3>
                <p>Take a clear photo of the eye or upload an existing image</p>
              </div>
              <div className="feature-card">
                <div className="feature-icon">🤖</div>
                <h3>2. AI Analysis</h3>
                <p>Our advanced AI analyzes the image for potential conditions</p>
              </div>
              <div className="feature-card">
                <div className="feature-icon">📊</div>
                <h3>3. Get Results</h3>
                <p>Receive instant results with confidence levels and recommendations</p>
              </div>
            </div>
          </div>
        </section>

        {/* Recommended Doctors */}
        {prediction && (
          <section className="doctors-section">
            <div className="card">
              <h2>Recommended Specialists</h2>
              <p>Based on your analysis, we recommend consulting with these specialists:</p>

              <div className="doctors-grid">
                {recommendedDoctors.map(doctor => (
                  <DoctorCard key={doctor.id} {...doctor} />
                ))}
              </div>
            </div>
          </section>
        )}
      </div>
    </div>
  );
};

export default Home;