import React, { useState, useEffect, useRef } from 'react';
import ActivityBar from './ActivityBar';
import SidePanel from './SidePanel';
import Editor from './Editor';
import StatusBar from './StatusBar';
import ChatPanel from './ChatPanel';
import ErrorBoundary from './ErrorBoundary';
import AIResultPanel from './AIResultPanel';
import './Layout.css';

import Terminal from './Terminal';

const Layout = () => {
  // Load initial state from localStorage
  const [activeView, setActiveView] = useState(() => localStorage.getItem('ide_activeView') || 'explorer');
  const [showTerminal, setShowTerminal] = useState(() => {
    const saved = localStorage.getItem('ide_showTerminal');
    return saved !== null ? JSON.parse(saved) : true;
  });
  
  // Layout Dimensions State
  const [sidebarWidth, setSidebarWidth] = useState(() => parseInt(localStorage.getItem('ide_sidebarWidth')) || 250);
  const [terminalHeight, setTerminalHeight] = useState(() => parseInt(localStorage.getItem('ide_terminalHeight')) || 200);
  
  // Tab System State
  const [openEditors, setOpenEditors] = useState(() => {
    const saved = localStorage.getItem('ide_openEditors');
    return saved ? JSON.parse(saved) : [];
  });
  const [activeEditorId, setActiveEditorId] = useState(() => localStorage.getItem('ide_activeEditorId'));
  const [isChatOpen, setIsChatOpen] = useState(() => {
    const saved = localStorage.getItem('ide_chatOpen');
    return saved !== null ? JSON.parse(saved) : false;
  });
  const [aiResult, setAiResult] = useState(null);
  const [showAiResult, setShowAiResult] = useState(false);

  // Refs for resizing
  const sidebarRef = useRef(null);
  const terminalRef = useRef(null);
  const isResizingSidebar = useRef(false);
  const isResizingTerminal = useRef(false);

  // Persistence Effects
  useEffect(() => localStorage.setItem('ide_activeView', activeView), [activeView]);
  useEffect(() => localStorage.setItem('ide_showTerminal', JSON.stringify(showTerminal)), [showTerminal]);
  useEffect(() => localStorage.setItem('ide_openEditors', JSON.stringify(openEditors)), [openEditors]);
  useEffect(() => {
    if (activeEditorId) localStorage.setItem('ide_activeEditorId', activeEditorId);
    else localStorage.removeItem('ide_activeEditorId');
  }, [activeEditorId]);
  
  // Save dimensions on change (debounced ideally, but simple effect works for now)
  useEffect(() => localStorage.setItem('ide_sidebarWidth', sidebarWidth), [sidebarWidth]);
  useEffect(() => localStorage.setItem('ide_terminalHeight', terminalHeight), [terminalHeight]);
  useEffect(() => localStorage.setItem('ide_chatOpen', JSON.stringify(isChatOpen)), [isChatOpen]);

  const handleSelectTool = (tool) => {
    const existingTab = openEditors.find(tab => tab.type === 'tool' && tab.id === tool.id);
    if (existingTab) {
      setActiveEditorId(existingTab.id);
    } else {
      const newTab = { ...tool, type: 'tool', tabId: `tool-${tool.id}` };
      setOpenEditors([...openEditors, newTab]);
      setActiveEditorId(newTab.tabId);
    }
  };

  const handleSelectFile = (file) => {
    const existingTab = openEditors.find(tab => tab.type === 'file' && tab.path === file.path);
    if (existingTab) {
      setActiveEditorId(existingTab.tabId);
    } else {
      const newTab = { ...file, type: 'file', tabId: `file-${file.path}` };
      setOpenEditors([...openEditors, newTab]);
      setActiveEditorId(newTab.tabId);
    }
  };

  const handleCloseTab = (tabId) => {
    const newEditors = openEditors.filter(tab => tab.tabId !== tabId);
    setOpenEditors(newEditors);
    
    if (activeEditorId === tabId) {
      if (newEditors.length > 0) {
        setActiveEditorId(newEditors[newEditors.length - 1].tabId);
      } else {
        setActiveEditorId(null);
      }
    }
  };

  const handleSelectTab = (tabId) => {
    setActiveEditorId(tabId);
  };

  // Resizing Logic
  useEffect(() => {
    const handleMouseMove = (e) => {
      if (isResizingSidebar.current) {
        const newWidth = e.clientX - 48; // Subtract ActivityBar width
        if (newWidth > 150 && newWidth < 600) {
          setSidebarWidth(newWidth);
        }
      }
      if (isResizingTerminal.current) {
        const newHeight = window.innerHeight - e.clientY - 22; // Subtract StatusBar height
        if (newHeight > 100 && newHeight < window.innerHeight - 100) {
          setTerminalHeight(newHeight);
        }
      }
    };

    const handleMouseUp = () => {
      isResizingSidebar.current = false;
      isResizingTerminal.current = false;
      document.body.style.cursor = 'default';
    };

    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);

    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };
  }, []);

  const startResizingSidebar = (e) => {
    e.preventDefault();
    isResizingSidebar.current = true;
    document.body.style.cursor = 'col-resize';
  };

  const startResizingTerminal = (e) => {
    e.preventDefault();
    isResizingTerminal.current = true;
    document.body.style.cursor = 'row-resize';
  };

  return (
    <div className="layout-container">
      <div className="main-area">
        <ActivityBar 
          activeView={activeView} 
          onViewSelect={setActiveView}
          onChatToggle={() => setIsChatOpen(!isChatOpen)}
          isChatOpen={isChatOpen}
        />
        
        <div style={{ width: sidebarWidth, display: 'flex', flexDirection: 'column' }}>
          <ErrorBoundary componentName="SidePanel">
            <SidePanel 
              activeView={activeView} 
              onSelectTool={handleSelectTool} 
              onFileSelect={handleSelectFile}
            />
          </ErrorBoundary>
        </div>
        
        <div className="resizer-vertical" onMouseDown={startResizingSidebar} />

        <div className="content-area">
          <ErrorBoundary componentName="Editor">
            <Editor 
              openEditors={openEditors}
              activeEditorId={activeEditorId}
              onSelectTab={handleSelectTab}
              onCloseTab={handleCloseTab}
              onAiResult={(result) => {
                setAiResult(result);
                setShowAiResult(true);
              }}
            />
          </ErrorBoundary>
          {showTerminal && (
            <>
              <div className="resizer-horizontal" onMouseDown={startResizingTerminal} />
              <div className="bottom-panel" style={{ height: terminalHeight }}>
                <div className="panel-header">
                  <span>TERMINAL</span>
                  <span className="close-icon" onClick={() => setShowTerminal(false)}>×</span>
                </div>
                <div className="panel-content">
                  <ErrorBoundary componentName="Terminal">
                    <Terminal />
                  </ErrorBoundary>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
      <StatusBar onToggleTerminal={() => setShowTerminal(!showTerminal)} />
      <ErrorBoundary componentName="ChatPanel">
        <ChatPanel 
          isOpen={isChatOpen} 
          onClose={() => setIsChatOpen(false)}
          onAiResult={(result) => {
            setAiResult(result);
            setShowAiResult(true);
          }}
        />
      </ErrorBoundary>
      <AIResultPanel 
        isOpen={showAiResult}
        onClose={() => setShowAiResult(false)}
        result={aiResult}
      />
    </div>
  );
};

export default Layout;
