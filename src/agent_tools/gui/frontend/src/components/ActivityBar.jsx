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
        <div className="codicon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M13 2H6C4.89543 2 4 2.89543 4 4V20C4 21.1046 4.89543 22 6 22H18C19.1046 22 20 21.1046 20 20V9L13 2Z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M13 2V9H20" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
      </div>
      <div 
        className={`activity-item ${activeView === 'search' ? 'active' : ''}`}
        onClick={() => onViewSelect('search')}
        title="Search"
      >
        <div className="codicon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M11 19C15.4183 19 19 15.4183 19 11C19 6.58172 15.4183 3 11 3C6.58172 3 3 6.58172 3 11C3 15.4183 6.58172 19 11 19Z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M21 21L16.65 16.65" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
      </div>
      <div 
        className={`activity-item ${activeView === 'tools' ? 'active' : ''}`}
        onClick={() => onViewSelect('tools')}
        title="Tools"
      >
        <div className="codicon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M14.7 6.3L17.7 3.3C18.1 2.9 18.7 2.9 19.1 3.3L20.7 4.9C21.1 5.3 21.1 5.9 20.7 6.3L17.7 9.3C17.3 9.7 16.7 9.7 16.3 9.3L14.7 7.7C14.3 7.3 14.3 6.7 14.7 6.3Z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M14 8L16 10" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M3 21L9 15" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M12.5 11.5L10 14L11.5 15.5L14 13L12.5 11.5Z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M9 15L7 17" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
      </div>
      <div 
        className={`activity-item ${activeView === 'performance' ? 'active' : ''}`}
        onClick={() => onViewSelect('performance')}
        title="Performance"
      >
        <div className="codicon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2V22" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M2 12H22" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M18 6L6 18" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M6 6L18 18" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
      </div>
      <div className="spacer" />
      <div 
        className={`activity-item ${activeView === 'chat' ? 'active' : ''}`}
        onClick={() => onViewSelect('chat')}
        title="AI Chat"
      >
        <div className="codicon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2ZM12 20C7.59 20 4 16.41 4 12C4 7.59 7.59 4 12 4C16.41 4 20 7.59 20 12C20 16.41 16.41 20 12 20Z" fill="currentColor" fillOpacity="0.2"/>
            <path d="M12 6C9 6 7 8 7 10V14C7 16 9 18 12 18C15 18 17 16 17 14V10C17 8 15 6 12 6ZM15 14C15 15.1 13.66 16 12 16C10.34 16 9 15.1 9 14V10C9 8.9 10.34 8 12 8C13.66 8 15 8.9 15 10V14Z" fill="currentColor"/>
          </svg>
        </div>
      </div>
      <div 
        className={`activity-item ${activeView === 'settings' ? 'active' : ''}`}
        onClick={() => onViewSelect('settings')}
        title="Settings"
      >
        <div className="codicon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 15C13.6569 15 15 13.6569 15 12C15 10.3431 13.6569 9 12 9C10.3431 9 9 10.3431 9 12C9 13.6569 10.3431 15 12 15Z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M19.4 15C19.4 14.8 19.5 14.7 19.6 14.5L21.4 13.2C21.5 13.1 21.5 12.9 21.4 12.7L19.7 9.7C19.6 9.6 19.4 9.5 19.3 9.6L17.2 10.4C16.8 10.1 16.3 9.8 15.8 9.6L15.5 7.3C15.5 7.1 15.3 7 15.1 7H11.8C11.6 7 11.4 7.1 11.4 7.3L11.1 9.6C10.6 9.8 10.1 10.1 9.7 10.4L7.6 9.6C7.4 9.5 7.3 9.6 7.2 9.7L5.5 12.7C5.4 12.9 5.4 13.1 5.6 13.2L7.4 14.5C7.4 14.7 7.4 14.8 7.4 15C7.4 15.2 7.4 15.3 7.4 15.5L5.6 16.8C5.4 16.9 5.4 17.1 5.5 17.3L7.2 20.3C7.3 20.4 7.4 20.5 7.6 20.4L9.7 19.6C10.1 19.9 10.6 20.2 11.1 20.4L11.4 22.7C11.4 22.9 11.6 23 11.8 23H15.1C15.3 23 15.5 22.9 15.5 22.7L15.8 20.4C16.3 20.2 16.8 19.9 17.2 19.6L19.3 20.4C19.4 20.5 19.6 20.4 19.7 20.3L21.4 17.3C21.5 17.1 21.5 16.9 21.4 16.8L19.6 15.5C19.5 15.3 19.5 15.2 19.5 15H19.4Z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
      </div>
    </div>
  );
};

export default ActivityBar;
