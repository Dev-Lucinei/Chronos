import React from 'react';
import './Header.css';

const Header = ({ onAction, onToggleSidebar }) => {
  return (
    <header className="ide-header">
      <div className="header-left">
        <div className="menu-icon" onClick={onToggleSidebar}>
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M2 4H14M2 8H14M2 12H14" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
          </svg>
        </div>
        <span className="app-title">Agent Tools IDE</span>
      </div>
      
      <div className="header-center">
        {/* Placeholder for future breadcrumbs or command palette trigger */}
      </div>

      <div className="header-right">
        <div className="header-action-icon" title="Search" onClick={() => onAction && onAction('search')}>
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M7.33333 12.6667C10.2789 12.6667 12.6667 10.2789 12.6667 7.33333C12.6667 4.38781 10.2789 2 7.33333 2C4.38781 2 2 4.38781 2 7.33333C2 10.2789 4.38781 12.6667 7.33333 12.6667Z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M14 14L11.1 11.1" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
        <div className="header-action-icon" title="Settings" onClick={() => onAction && onAction('settings')}>
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M8 10C9.10457 10 10 9.10457 10 8C10 6.89543 9.10457 6 8 6C6.89543 6 6 6.89543 6 8C6 9.10457 6.89543 10 8 10Z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M13.2 8C13.2 7.9 13.2 7.8 13.2 7.7L14.4 6.8C14.5 6.7 14.5 6.6 14.4 6.4L13.3 4.5C13.2 4.4 13.1 4.3 13 4.4L11.5 5C11.2 4.8 10.9 4.6 10.6 4.5L10.3 2.9C10.3 2.8 10.2 2.7 10.1 2.7H7.9C7.8 2.7 7.7 2.8 7.7 2.9L7.4 4.5C7.1 4.6 6.8 4.8 6.5 5L5 4.4C4.9 4.3 4.8 4.4 4.7 4.5L3.6 6.4C3.5 6.6 3.5 6.7 3.6 6.8L4.8 7.7C4.8 7.8 4.8 7.9 4.8 8C4.8 8.1 4.8 8.2 4.8 8.3L3.6 9.2C3.5 9.3 3.5 9.4 3.6 9.6L4.7 11.5C4.8 11.6 4.9 11.7 5 11.6L6.5 11C6.8 11.2 7.1 11.4 7.4 11.5L7.7 13.1C7.7 13.2 7.8 13.3 7.9 13.3H10.1C10.2 13.3 10.3 13.2 10.3 13.1L10.6 11.5C10.9 11.4 11.2 11.2 11.5 11L13 11.6C13.1 11.7 13.2 11.6 13.3 11.5L14.4 9.6C14.5 9.4 14.5 9.3 14.4 9.2L13.2 8.3C13.2 8.2 13.2 8.1 13.2 8Z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
        <div className="header-action-icon" title="User">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M8 8C10.21 8 12 6.21 12 4C12 1.79 10.21 0 8 0C5.79 0 4 1.79 4 4C4 6.21 5.79 8 8 8ZM8 10C5.33 10 0 11.34 0 14V16H16V14C16 11.34 10.67 10 8 10Z" fill="currentColor"/>
          </svg>
        </div>
      </div>
    </header>
  );
};

export default Header;
