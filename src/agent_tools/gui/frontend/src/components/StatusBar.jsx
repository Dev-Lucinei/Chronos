import React from 'react';
import './StatusBar.css';

const StatusBar = () => {
  return (
    <div className="status-bar">
      <div className="status-item">
        <span>⚡ Connected</span>
      </div>
      <div className="spacer" />
      <div className="status-item">
        <span>Python 3.9</span>
      </div>
      <div className="status-item">
        <span>Agent Tools</span>
      </div>
    </div>
  );
};

export default StatusBar;
