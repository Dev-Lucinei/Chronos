import React, { useState, useEffect, useRef } from 'react';
import MonacoEditor from '@monaco-editor/react';
import './Editor.css';

const FileEditor = ({ file, isActive }) => {
  const [content, setContent] = useState('');
  const [loading, setLoading] = useState(false);
  const editorRef = useRef(null);

  useEffect(() => {
    if (!content && !loading) {
      setLoading(true);
      fetch(`/api/fs/content?path=${encodeURIComponent(file.path)}`)
        .then(res => res.json())
        .then(data => {
          setContent(data.content);
          setLoading(false);
        })
        .catch(err => {
          console.error('Error reading file:', err);
          setContent('Error reading file content');
          setLoading(false);
        });
    }
  }, [file.path]);

  const handleEditorDidMount = (editor, monaco) => {
    editorRef.current = editor;
    
    // Add Smart Actions to context menu
    editor.addAction({
      id: 'ai-explain-code',
      label: '🤖 AI: Explain Code',
      contextMenuGroupId: '9_ai_actions',
      contextMenuOrder: 1,
      run: async (ed) => {
        const selection = ed.getSelection();
        const selectedText = ed.getModel().getValueInRange(selection);
        
        if (!selectedText) {
          alert('Please select some code first');
          return;
        }
        
        try {
          const response = await fetch('/api/mcp/execute', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              tool_name: 'explain_code',
              parameters: { code: selectedText },
              context: { current_file: file.path }
            })
          });
          
          const data = await response.json();
          if (data.success) {
            // Show result in a modal or output panel
            alert(data.result);
          } else {
            alert(`Error: ${data.error}`);
          }
        } catch (error) {
          alert(`Failed to explain code: ${error.message}`);
        }
      }
    });
    
    editor.addAction({
      id: 'ai-generate-tests',
      label: '🧪 AI: Generate Tests',
      contextMenuGroupId: '9_ai_actions',
      contextMenuOrder: 2,
      run: async (ed) => {
        const selection = ed.getSelection();
        const selectedText = ed.getModel().getValueInRange(selection);
        
        if (!selectedText) {
          alert('Please select some code first');
          return;
        }
        
        try {
          const response = await fetch('/api/mcp/execute', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              tool_name: 'generate_tests',
              parameters: { code: selectedText },
              context: { current_file: file.path }
            })
          });
          
          const data = await response.json();
          if (data.success) {
            alert(data.result);
          } else {
            alert(`Error: ${data.error}`);
          }
        } catch (error) {
          alert(`Failed to generate tests: ${error.message}`);
        }
      }
    });
    
    editor.addAction({
      id: 'ai-refactor-code',
      label: '♻️ AI: Refactor Code',
      contextMenuGroupId: '9_ai_actions',
      contextMenuOrder: 3,
      run: async (ed) => {
        const selection = ed.getSelection();
        const selectedText = ed.getModel().getValueInRange(selection);
        
        if (!selectedText) {
          alert('Please select some code first');
          return;
        }
        
        try {
          const response = await fetch('/api/mcp/execute', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              tool_name: 'refactor_code',
              parameters: { code: selectedText },
              context: { current_file: file.path }
            })
          });
          
          const data = await response.json();
          if (data.success) {
            alert(data.result);
          } else {
            alert(`Error: ${data.error}`);
          }
        } catch (error) {
          alert(`Failed to refactor code: ${error.message}`);
        }
      }
    });
    
    editor.addAction({
      id: 'ai-find-bugs',
      label: '🐛 AI: Find Bugs',
      contextMenuGroupId: '9_ai_actions',
      contextMenuOrder: 4,
      run: async (ed) => {
        const selection = ed.getSelection();
        const selectedText = ed.getModel().getValueInRange(selection);
        
        if (!selectedText) {
          alert('Please select some code first');
          return;
        }
        
        try {
          const response = await fetch('/api/mcp/execute', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              tool_name: 'find_bugs',
              parameters: { code: selectedText },
              context: { current_file: file.path }
            })
          });
          
          const data = await response.json();
          if (data.success) {
            alert(data.result);
          } else {
            alert(`Error: ${data.error}`);
          }
        } catch (error) {
          alert(`Failed to find bugs: ${error.message}`);
        }
      }
    });
  };

  const getLanguage = (filename) => {
    if (!filename) return 'plaintext';
    const ext = filename.split('.').pop().toLowerCase();
    const map = {
      js: 'javascript', jsx: 'javascript',
      ts: 'typescript', tsx: 'typescript',
      py: 'python',
      html: 'html', css: 'css',
      json: 'json', md: 'markdown'
    };
    return map[ext] || 'plaintext';
  };

  return (
    <div className="editor-content" style={{ display: isActive ? 'block' : 'none', height: '100%' }}>
      {loading ? (
        <div className="loading">Loading file...</div>
      ) : (
        <MonacoEditor
          key={file.path} // Force re-mount on file change
          height="100%"
          language={getLanguage(file.name)}
          theme="vs-dark"
          value={content}
          onMount={handleEditorDidMount}
          options={{
            minimap: { enabled: true },
            fontSize: 14,
            scrollBeyondLastLine: false,
            automaticLayout: true,
            wordWrap: 'on',
          }}
        />
      )}
    </div>
  );
};

const ToolEditor = ({ tool, isActive }) => {
  const [params, setParams] = useState({});
  const [output, setOutput] = useState('');
  const [executing, setExecuting] = useState(false);

  const handleParamChange = (name, value) => {
    setParams(prev => ({ ...prev, [name]: value }));
  };

  const handleExecute = async () => {
    setExecuting(true);
    setOutput('Executing...');
    try {
      const response = await fetch(`/api/execute/${tool.id}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params),
      });
      const data = await response.json();
      if (data.status === 'success') {
        setOutput(JSON.stringify(data.result, null, 2));
      } else {
        setOutput(`Error: ${data.error}`);
      }
    } catch (err) {
      setOutput(`Error executing tool: ${err.message}`);
    } finally {
      setExecuting(false);
    }
  };

  return (
    <div className="editor-content split-view" style={{ display: isActive ? 'flex' : 'none' }}>
      <div className="tool-form">
        <h2>{tool.name}</h2>
        <p className="tool-description">{tool.description}</p>
        <div className="form-fields">
          {tool.params && tool.params.map(param => (
            <div key={param.name} className="form-group">
              <label>{param.label || param.name} {param.required && '*'}</label>
              {param.type === 'textarea' || param.type === 'code' ? (
                <textarea 
                  value={params[param.name] || ''}
                  onChange={e => handleParamChange(param.name, e.target.value)}
                  rows={5}
                />
              ) : (
                <input 
                  type="text"
                  value={params[param.name] || ''}
                  onChange={e => handleParamChange(param.name, e.target.value)}
                />
              )}
            </div>
          ))}
        </div>
        <button 
          className="execute-btn" 
          onClick={handleExecute}
          disabled={executing}
        >
          {executing ? 'Executing...' : 'Run Tool'}
        </button>
      </div>
      <div className="tool-output">
        <div className="output-header">TERMINAL</div>
        <pre className="output-content">{output}</pre>
      </div>
    </div>
  );
};

const Editor = ({ openEditors, activeEditorId, onSelectTab, onCloseTab }) => {
  if (!openEditors || openEditors.length === 0) {
    return (
      <div className="editor-container">
        <div className="editor-content">
          <div className="welcome-screen">
            <h1>Agent Tools IDE</h1>
            <p>Select a file to edit or a tool to execute.</p>
            <div className="shortcuts">
              <p><span>Ctrl+P</span> Search Files</p>
              <p><span>Ctrl+Shift+F</span> Global Search</p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="editor-container">
      <div className="editor-tabs">
        {openEditors.map(tab => (
          <div 
            key={tab.tabId} 
            className={`tab ${tab.tabId === activeEditorId ? 'active' : ''}`}
            onClick={() => onSelectTab(tab.tabId)}
          >
            <span className="tab-icon">{tab.type === 'tool' ? (tab.icon || '🔧') : '📄'}</span>
            <span className="tab-title">{tab.name}</span>
            <span className="tab-close" onClick={(e) => { e.stopPropagation(); onCloseTab(tab.tabId); }}>×</span>
          </div>
        ))}
      </div>
      
      {openEditors.map(tab => (
        <React.Fragment key={tab.tabId}>
          {tab.type === 'file' ? (
            <FileEditor file={tab} isActive={tab.tabId === activeEditorId} />
          ) : (
            <ToolEditor tool={tab} isActive={tab.tabId === activeEditorId} />
          )}
        </React.Fragment>
      ))}
    </div>
  );
};

export default Editor;
