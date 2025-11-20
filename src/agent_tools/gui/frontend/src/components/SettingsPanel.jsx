import React from 'react';
import './SettingsPanel.css';

const SettingsPanel = () => {
  const currentTheme = localStorage.getItem('ide_theme') || 'dark';

  const handleThemeChange = (theme) => {
    localStorage.setItem('ide_theme', theme);
    window.location.reload(); // Simple reload to apply theme for now
  };

  return (
    <div className="settings-panel">
      <div className="settings-header">SETTINGS</div>
      <div className="settings-content">
        <div className="setting-group">
          <h3>Appearance</h3>
          <div className="setting-item">
            <label>Theme</label>
            <select 
              value={currentTheme} 
              onChange={(e) => handleThemeChange(e.target.value)}
            >
              <option value="dark">Dark (Default)</option>
              <option value="light">Light</option>
              <option value="high-contrast">High Contrast</option>
            </select>
          </div>
        </div>
        <div className="setting-group">
          <h3>Editor</h3>
          <div className="setting-item">
            <label>Font Size</label>
            <input type="number" defaultValue={14} />
          </div>
          <div className="setting-item">
            <label>Word Wrap</label>
            <input type="checkbox" />
          </div>
        </div>
      </div>
    </div>
  );
};

export default SettingsPanel;
