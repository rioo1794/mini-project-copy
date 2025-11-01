import React from 'react';

const DoctorCard = ({ name, specialization, experience, rating, image }) => {
  return (
    <div className="doctor-card">
      <div className="doctor-image">
        <img src={image || '/default-doctor.png'} alt={name} />
      </div>

      <div className="doctor-info">
        <h3 className="doctor-name">{name}</h3>
        <p className="doctor-specialization">{specialization}</p>
        <p className="doctor-experience">{experience} years experience</p>

        <div className="doctor-rating">
          <span className="rating-stars">{"⭐".repeat(Math.floor(rating))}</span>
          <span className="rating-value">{rating}/5</span>
        </div>

        <button className="btn btn-secondary" style={{ width: '100%', marginTop: '10px' }}>
          Consult Now
        </button>
      </div>
    </div>
  );
};

export default DoctorCard;