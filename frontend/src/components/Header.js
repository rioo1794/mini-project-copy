import React from 'react';

const Header = ({ title, subtitle }) => {
  return (
    <div className="header">
      <h1 className="header-title">{title}</h1>
      {subtitle && <p className="header-subtitle">{subtitle}</p>}
    </div>
  );
};

export default Header;