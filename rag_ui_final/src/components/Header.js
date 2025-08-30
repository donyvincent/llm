import React from 'react';

function Header() {
  return (
    <header className="header">
      <div className="header-container">
        <div className="header-title">
          <h1>Welcome, Admin</h1>
          <p>Dashboard Overview</p>
        </div>
        <div className="header-actions">
          <span className="user-info">Admin User</span>
          <button className="logout-button" onClick={() => window.location.href = '/login'}>Sign Out</button>
        </div>
      </div>
    </header>
  );
}

export default Header;