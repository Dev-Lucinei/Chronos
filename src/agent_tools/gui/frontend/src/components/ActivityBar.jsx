import React from 'react';
import './ActivityBar.css';

const ActivityBar = ({ activeView, onViewSelect, onChatToggle, isChatOpen }) => {
  return (
    <div className="activity-bar">
      <div 
        className={`activity-item ${activeView === 'explorer' ? 'active' : ''}`}
        onClick={() => onViewSelect('explorer')}
        title="Explorer"
      >
        <span className="codicon">📄</span>
      </div>
      <div 
        className={`activity-item ${activeView === 'search' ? 'active' : ''}`}
        onClick={() => onViewSelect('search')}
        title="Search"
      >
        <span className="codicon">🔍</span>
      </div>
      <div 
        className={`activity-item ${activeView === 'tools' ? 'active' : ''}`}
        onClick={() => onViewSelect('tools')}
        title="Tools"
      >
        <span className="codicon">🛠️</span>
      </div>
      <div className="spacer" />
      <div 
        className={`activity-item ${isChatOpen ? 'active' : ''}`}
        onClick={onChatToggle}
        title="AI Chat"
      >
        <span className="codicon">🤖</span>
      </div>
      <div className="activity-item">
        <span className="codicon">⚙️</span>
      </div>
    </div>
  );
};

export default ActivityBar;
