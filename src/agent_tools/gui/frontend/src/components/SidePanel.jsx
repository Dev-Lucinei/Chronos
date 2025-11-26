import React, { useState, useEffect } from 'react';
import FileExplorer from './FileExplorer';
import SearchPanel from './SearchPanel';
import SettingsPanel from './SettingsPanel';
import PerformanceDashboard from './PerformanceDashboard';
import ChatPanel from './ChatPanel';
import './SidePanel.css';

const SidePanel = ({ activeView, onSelectTool, onFileSelect }) => {
  const [expanded, setExpanded] = useState(true);
  const [tools, setTools] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (activeView === 'tools') {
      setLoading(true);
      fetch('/api/tools')
        .then(res => res.json())
        .then(data => {
          setTools(data.tools || []);
          setLoading(false);
        })
        .catch(err => {
          console.error('Error fetching tools:', err);
          setLoading(false);
        });
    }
  }, [activeView]);

  return (
    <div className="side-panel">
      <div className="side-panel-header">
        <span>
          {activeView === 'explorer' ? 'EXPLORER' : 
           activeView === 'search' ? 'SEARCH' : 
           activeView === 'performance' ? 'PERFORMANCE' :
           activeView === 'chat' ? 'AI CHAT' :
           activeView === 'settings' ? 'SETTINGS' : 'TOOLS'}
        </span>
        <div className="actions">
          <span>...</span>
        </div>
      </div>
      <div className="side-panel-content">
        {activeView === 'explorer' && (
          <FileExplorer onFileSelect={onFileSelect} />
        )}
        
        {activeView === 'search' && (
          <SearchPanel onFileSelect={onFileSelect} />
        )}

        {activeView === 'performance' && (
          <PerformanceDashboard enabled={true} compact={false} />
        )}

        {activeView === 'chat' && (
          <ChatPanel isOpen={true} embedded={true} />
        )}

        {activeView === 'settings' && (
          <SettingsPanel />
        )}

        {activeView === 'tools' && (
          <>
            <div className="section-header" onClick={() => setExpanded(!expanded)}>
              <span className={`arrow ${expanded ? 'expanded' : ''}`}>▶</span>
              <span>AGENT TOOLS</span>
            </div>
            {expanded && (
              <div className="tool-list">
                {loading ? (
                  <div className="loading">Loading...</div>
                ) : (
                  tools.map(tool => (
                    <div 
                      key={tool.name} 
                      className="tool-item"
                      onClick={() => onSelectTool({ ...tool, id: tool.name })}
                    >
                      <span className="tool-icon">{tool.icon || '🔧'}</span>
                      <span className="tool-name">{tool.name}</span>
                    </div>
                  ))
                )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

export default SidePanel;
