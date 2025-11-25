import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { useOperationPerformance } from '../utils/PerformanceMonitor';
import './ChatPanel.css';

export default function ChatPanel({ isOpen, onClose, embedded = false }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showMentions, setShowMentions] = useState(false);
  const [contextMenuView, setContextMenuView] = useState('main'); // 'main' | 'folders' | 'files'
  const [files, setFiles] = useState([]);
  const [currentPath, setCurrentPath] = useState('');
  const [selectedModel, setSelectedModel] = useState('high');
  const [showModelSelector, setShowModelSelector] = useState(false);
  
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  const chatPerf = useOperationPerformance('ai-chat-request');

  const AVAILABLE_MODELS = [
    { id: 'high', name: 'Gemini 3 Pro (High)' },
    { id: 'fast', name: 'Gemini 3 Flash (Fast)' },
    { id: 'gpt4', name: 'GPT-4o' }
  ];

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Load files when switching to folders view or path changes
  useEffect(() => {
    if (showMentions && contextMenuView === 'folders') {
      console.log(`[DEBUG] Fetching files for path: '${currentPath}'`);
      fetch(`/api/fs/list?path=${encodeURIComponent(currentPath)}`)
        .then(res => res.json())
        .then(data => {
          setFiles(data);
        })
        .catch(err => console.error("Failed to load files", err));
    }
  }, [showMentions, contextMenuView, currentPath]);

  // Reset view when closing
  useEffect(() => {
    if (!showMentions) {
      setContextMenuView('main');
      setCurrentPath('');
    }
  }, [showMentions]);

  const handleAddContext = () => {
    console.log('[DEBUG] handleAddContext called');
    setShowMentions(true);
    setTimeout(() => inputRef.current?.focus(), 0);
  };

  const handleMentionSelect = (fileNode) => {
    console.log('[DEBUG] handleMentionSelect called', fileNode);
    
    if (fileNode.type === 'directory') {
      setCurrentPath(fileNode.path);
    } else {
      const newValue = input + (input && !input.endsWith(' ') ? ' ' : '') + '@' + fileNode.path + ' ';
      setInput(newValue);
      setShowMentions(false);
      setTimeout(() => inputRef.current?.focus(), 0);
    }
  };

  const handleInjectDirectory = (e, fileNode) => {
    e.stopPropagation();
    console.log('[DEBUG] Injecting directory', fileNode.path);
    const newValue = input + (input && !input.endsWith(' ') ? ' ' : '') + '@' + fileNode.path + '/ ';
    setInput(newValue);
    setShowMentions(false);
    setTimeout(() => inputRef.current?.focus(), 0);
  };

  const handleNavigateUp = () => {
    if (!currentPath) {
        setContextMenuView('main');
        return;
    }
    const parentPath = currentPath.split('/').slice(0, -1).join('/');
    setCurrentPath(parentPath);
  };

  const handleCategoryClick = (category) => {
      if (category === 'workspace') {
          const newValue = input + (input && !input.endsWith(' ') ? ' ' : '') + '@workspace ';
          setInput(newValue);
          setShowMentions(false);
      } else if (category === 'folders') {
          setContextMenuView('folders');
      } else if (category === 'files') {
          setContextMenuView('folders'); // Reusing folders view for now
      }
      // Other categories are placeholders
      setTimeout(() => inputRef.current?.focus(), 0);
  };

  const getModelName = (id) => {
    const model = AVAILABLE_MODELS.find(m => m.id === id);
    return model ? model.name : id;
  };

  const fetchDirectoryContent = async (dirPath) => {
    let content = "";
    try {
      const res = await fetch(`/api/fs/list?path=${encodeURIComponent(dirPath)}`);
      if (res.ok) {
        const items = await res.json();
        for (const item of items) {
          if (item.type === 'file') {
            const fileRes = await fetch(`/api/fs/content?path=${encodeURIComponent(item.path)}`);
            if (fileRes.ok) {
              const data = await fileRes.json();
              content += `\n--- File: ${item.path} ---\n${data.content}\n`;
            }
          } else if (item.type === 'directory') {
             content += await fetchDirectoryContent(item.path);
          }
        }
      }
    } catch (e) {
      console.error(`Failed to fetch directory content for ${dirPath}`, e);
    }
    return content;
  };

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;
    
    const userMessage = { role: 'user', content: input, timestamp: new Date() };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    const mentions = input.match(/@[\w./-]+/g) || [];
    const contextItems = mentions.map(m => m.substring(1));

    chatPerf.start();

    try {
      let contextContent = "";
      for (const item of contextItems) {
        if (item === 'workspace') {
            // TODO: Implement full workspace context
            contextContent += "\n[Workspace Context Placeholder]\n";
            continue;
        }

        const isDir = item.endsWith('/');
        const cleanPath = isDir ? item.slice(0, -1) : item;

        if (isDir) {
           contextContent += await fetchDirectoryContent(cleanPath);
        } else {
          try {
            const res = await fetch(`/api/fs/content?path=${encodeURIComponent(cleanPath)}`);
            if (res.ok) {
              const data = await res.json();
              contextContent += `\n--- File: ${cleanPath} ---\n${data.content}\n`;
            } else {
               const listRes = await fetch(`/api/fs/list?path=${encodeURIComponent(cleanPath)}`);
               if (listRes.ok) {
                 contextContent += await fetchDirectoryContent(cleanPath);
               }
            }
          } catch (e) {
            console.error(`Failed to fetch context for ${cleanPath}`, e);
          }
        }
      }

      const modelOrder = [selectedModel, ...AVAILABLE_MODELS.map(m => m.id).filter(id => id !== selectedModel)];
      let lastError = null;
      let success = false;

      for (const modelId of modelOrder) {
        try {
          const response = await fetch('/api/mcp/execute', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              tool_name: 'chat',
              parameters: { 
                message: input + (contextContent ? `\n\nContext:\n${contextContent}` : ""),
                model_preference: modelId
              },
              context: {
                current_file: null,
                selected_code: null
              }
            })
          });
          
          if (response.ok) {
            const data = await response.json();
            if (data.success) {
              if (modelId !== selectedModel) {
                setSelectedModel(modelId);
              }
              
              setMessages(prev => [...prev, {
                role: 'assistant',
                content: data.result,
                timestamp: new Date(),
                success: true,
                model: modelId
              }]);
              success = true;
              break;
            } else {
              lastError = data.error;
            }
          } else {
            lastError = `HTTP ${response.status}`;
          }
        } catch (error) {
          lastError = error.message;
        }
      }

      if (!success) {
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: `All models failed. Last error: ${lastError}`,
          timestamp: new Date(),
          success: false
        }]);
      }
    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Failed to get response: ${error.message}`,
        timestamp: new Date(),
        success: false
      }]);
    } finally {
      setIsLoading(false);
      
      const duration = chatPerf.end();
      if (duration && window.__logPerformanceOperation) {
        window.__logPerformanceOperation({
          name: 'AI Chat Request',
          duration,
        });
      }
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !showMentions && !showModelSelector) {
      e.preventDefault();
      sendMessage();
    }
  };

  if (!isOpen && !embedded) return null;

  return (
    <div className={`chat-panel ${embedded ? '' : 'floating'} ${isOpen ? 'open' : ''}`}>
      <div className="chat-header">
        <div className="chat-title">
          <span className="chat-icon">🤖</span>
          <h3>AI Assistant</h3>
        </div>
        {!embedded && (
          <button className="chat-close" onClick={onClose} aria-label="Close chat">
            ×
          </button>
        )}
      </div>
      
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-welcome">
            <p>👋 Hello! I'm your AI coding assistant.</p>
            <p>Ask me anything about your code!</p>
          </div>
        )}
        
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role} ${msg.success === false ? 'error' : ''}`}>
            <div className="message-header">
              <span className="message-role">{msg.role === 'user' ? 'You' : 'AI'}</span>
              <span className="message-time">
                {msg.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </span>
            </div>
            <div className="message-body">
              <ReactMarkdown
                children={msg.content}
                components={{
                  code({node, inline, className, children, ...props}) {
                    const match = /language-(\w+)/.exec(className || '')
                    return !inline && match ? (
                      <SyntaxHighlighter
                        children={String(children).replace(/\n$/, '')}
                        style={vscDarkPlus}
                        language={match[1]}
                        PreTag="div"
                        {...props}
                      />
                    ) : (
                      <code className={className} {...props}>
                        {children}
                      </code>
                    )
                  }
                }}
              />
            </div>
          </div>
        ))}
        
        {isLoading && (
          <div className="message assistant loading">
            <div className="message-body">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>
      
      <div className="chat-input-area">
        {console.log('[DEBUG] Render input area. showMentions:', showMentions, 'contextMenuView:', contextMenuView)}
        {showMentions && (
          <div className="mention-popup">
            {contextMenuView === 'main' && (
                <>
                    <div className="category-item" onMouseDown={(e) => { e.preventDefault(); handleCategoryClick('workspace'); }}>
                        <div className="category-left">
                            <span className="category-icon">⚡</span>
                            <span className="category-title">@workspace</span>
                        </div>
                        <span className="category-desc">...orkspace</span>
                    </div>
                    <div className="category-item" onMouseDown={(e) => { e.preventDefault(); handleCategoryClick('folders'); }}>
                        <div className="category-left">
                            <span className="category-icon">📂</span>
                            <span className="category-title">Folders</span>
                        </div>
                        <div className="category-right">
                            <span className="category-desc">... context</span>
                            <span className="category-arrow">›</span>
                        </div>
                    </div>
                    <div className="category-item" onMouseDown={(e) => { e.preventDefault(); handleCategoryClick('files'); }}>
                        <div className="category-left">
                            <span className="category-icon">📄</span>
                            <span className="category-title">Files</span>
                        </div>
                         <div className="category-right">
                            <span className="category-desc">... to context</span>
                            <span className="category-arrow">›</span>
                        </div>
                    </div>
                    <div className="category-item disabled">
                        <div className="category-left">
                            <span className="category-icon">{'</>'}</span>
                            <span className="category-title">Code</span>
                        </div>
                        <div className="category-right">
                            <span className="category-desc">... to context</span>
                            <span className="category-arrow">›</span>
                        </div>
                    </div>
                    <div className="category-item disabled">
                        <div className="category-left">
                            <span className="category-icon">✨</span>
                            <span className="category-title">Prompts</span>
                        </div>
                        <div className="category-right">
                            <span className="category-desc">...context</span>
                            <span className="category-arrow">›</span>
                        </div>
                    </div>
                    <div className="category-item disabled">
                        <div className="category-left">
                            <span className="category-icon">🖼️</span>
                            <span className="category-title">Image</span>
                        </div>
                        <div className="category-right">
                            <span className="category-desc">...e to context</span>
                        </div>
                    </div>
                </>
            )}

            {contextMenuView === 'folders' && (
                <>
                    <div 
                        className="mention-item back-button"
                        onMouseDown={(e) => {
                        e.preventDefault();
                        handleNavigateUp();
                        }}
                    >
                        <span className="mention-icon">↩</span>
                        <span className="mention-name">.. (Voltar)</span>
                    </div>
                    {files.map(fileNode => (
                        <div 
                        key={fileNode.path} 
                        className="mention-item"
                        onMouseDown={(e) => {
                            e.preventDefault();
                            handleMentionSelect(fileNode);
                        }}
                        >
                        <span className="mention-icon">{fileNode.type === 'directory' ? '📁' : '📄'}</span>
                        <span className="mention-name">{fileNode.name}</span>
                        {fileNode.type === 'directory' && (
                            <button 
                            className="inject-dir-btn"
                            title="Injetar todo o diretório"
                            onMouseDown={(e) => handleInjectDirectory(e, fileNode)}
                            >
                            📥
                            </button>
                        )}
                        </div>
                    ))}
                    {files.length === 0 && <div className="mention-item">Loading files...</div>}
                </>
            )}
          </div>
        )}

        {showModelSelector && (
          <div className="model-popup">
            {AVAILABLE_MODELS.map(model => (
              <div 
                key={model.id} 
                className={`model-item ${selectedModel === model.id ? 'active' : ''}`}
                onMouseDown={(e) => {
                  e.preventDefault();
                  setSelectedModel(model.id);
                  setShowModelSelector(false);
                }}
              >
                {model.name}
                {selectedModel === model.id && <span> ✓</span>}
              </div>
            ))}
          </div>
        )}
        
        <div className="chat-input-wrapper">
          <textarea
            ref={inputRef}
            className="chat-input"
            value={input}
            onChange={e => {
              setInput(e.target.value);
              // Auto-resize logic
              e.target.style.height = 'auto';
              e.target.style.height = Math.min(e.target.scrollHeight, 200) + 'px';
            }}
            onKeyDown={handleKeyPress}
            placeholder="Ask anything, @ to mention files"
            disabled={isLoading}
            rows={1}
            style={{ overflowY: input.length > 0 ? 'auto' : 'hidden' }}
          />
          <div className="chat-input-footer">
            <div className="chat-input-actions-left">
              <button 
                type="button"
                className="icon-button" 
                title="Add Context (@)"
                onMouseDown={(e) => {
                  e.preventDefault();
                  handleAddContext();
                }}
              >
                +
              </button>
              <button 
                type="button"
                className="model-selector-btn active"
                onMouseDown={(e) => {
                  e.preventDefault();
                  setShowModelSelector(!showModelSelector);
                }}
              >
                {getModelName(selectedModel)} ▾
              </button>
            </div>
            <button 
              className="chat-send-button" 
              onClick={sendMessage} 
              disabled={isLoading || !input.trim()}
              aria-label="Send message"
            >
              ➔
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
