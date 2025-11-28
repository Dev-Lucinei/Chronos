import React, { useState, useEffect, useRef } from "react";
import ReactMarkdown from "react-markdown";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { vscDarkPlus } from "react-syntax-highlighter/dist/esm/styles/prism";
import { useOperationPerformance } from "../utils/PerformanceMonitor";
import "./ChatPanel.css";

export default function ChatPanel({ isOpen, onClose, embedded = false }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [showMentions, setShowMentions] = useState(false);
  const [mentionQuery, setMentionQuery] = useState("");
  const [fileItems, setFileItems] = useState([]);
  const [currentPath, setCurrentPath] = useState("");
  const [cursorPosition, setCursorPosition] = useState(0);

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  const chatPerf = useOperationPerformance("ai-chat-request");

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    if (showMentions) {
      const url = `/api/fs/list?path=${encodeURIComponent(currentPath)}`;
      fetch(url)
        .then((res) => res.json())
        .then((data) => {
          setFileItems(Array.isArray(data) ? data : []);
        })
        .catch(() => {});
    }
  }, [showMentions, currentPath]);

  const adjustTextareaHeight = () => {
    const textarea = inputRef.current;
    if (textarea) {
      textarea.style.height = "auto";
      textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`;
    }
  };

  const handleInputChange = (e) => {
    const value = e.target.value;
    const pos = e.target.selectionStart;
    setInput(value);
    setCursorPosition(pos);
    adjustTextareaHeight();

    // Check for @ mention trigger
    const lastAtPos = value.lastIndexOf("@", pos - 1);
    if (lastAtPos !== -1) {
      const query = value.substring(lastAtPos + 1, pos);
      if (!query.includes(" ")) {
        setShowMentions(true);
        setMentionQuery(query);
        return;
      }
    }
    setShowMentions(false);
  };

  const [selectedModel, setSelectedModel] = useState("high");
  const [showModelSelector, setShowModelSelector] = useState(false);

  const AVAILABLE_MODELS = [
    { id: "high", name: "Gemini 3 Pro (High)" },
    { id: "fast", name: "Gemini 3 Flash (Fast)" },
    { id: "gpt4", name: "GPT-4o" },
  ];

  const handleMentionSelect = (file) => {
    // Insert @file at the end of current input
    const newValue =
      input + (input && !input.endsWith(" ") ? " " : "") + "@" + file + " ";
    setInput(newValue);
    setShowMentions(false);
    inputRef.current?.focus();
  };

  const handleMentionSelectFolder = (folderPath) => {
    const newValue =
      input +
      (input && !input.endsWith(" ") ? " " : "") +
      "@" +
      folderPath +
      " ";
    setInput(newValue);
    setShowMentions(false);
    inputRef.current?.focus();
  };

  const handleAddContext = () => {
    if (!showMentions) {
      setCurrentPath("");
    }
    setShowMentions(true);
    setTimeout(() => {
      inputRef.current?.focus();
    }, 0);
  };

  const enterFolder = (path) => {
    setCurrentPath(path);
  };

  const goUp = () => {
    if (!currentPath) return;
    const parts = currentPath.split(/[\\/]+/);
    const up = parts.slice(0, -1).join(parts.includes("\\") ? "\\" : "/");
    setCurrentPath(up);
  };

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = { role: "user", content: input, timestamp: new Date() };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    // Extract context from mentions
    const mentions = input.match(/@[\w./\\:-]+/g) || [];
    const contextFiles = mentions.map((m) => m.substring(1));

    // Iniciar medição de performance
    chatPerf.start();

    try {
      let contextContent = "";

      const collectFilesInDirectory = async (basePath) => {
        const files = [];
        const stack = [basePath];
        const seen = new Set();
        while (stack.length) {
          const dir = stack.pop();
          if (!dir || seen.has(dir)) continue;
          seen.add(dir);
          try {
            const listRes = await fetch(
              `/api/fs/list?path=${encodeURIComponent(dir)}`
            );
            if (listRes.ok) {
              const items = await listRes.json();
              for (const it of items) {
                const name = it.name || it.path || "";
                const p = it.path || name;
                const isDir = it.is_directory ?? it.type === "directory";
                if (isDir) {
                  stack.push(p);
                } else {
                  files.push(p);
                }
              }
            }
          } catch (_) {}
        }
        return files;
      };

      for (const ref of contextFiles) {
        let treatedAsFile = false;
        try {
          const fileRes = await fetch(
            `/api/fs/content?path=${encodeURIComponent(ref)}`
          );
          if (fileRes.ok) {
            const data = await fileRes.json();
            contextContent += `\n--- File: ${ref} ---\n${data.content}\n`;
            treatedAsFile = true;
          }
        } catch (_) {}

        if (!treatedAsFile) {
          try {
            const listed = await collectFilesInDirectory(ref);
            for (const f of listed) {
              try {
                const res = await fetch(
                  `/api/fs/content?path=${encodeURIComponent(f)}`
                );
                if (res.ok) {
                  const data = await res.json();
                  contextContent += `\n--- File: ${f} ---\n${data.content}\n`;
                }
              } catch (_) {}
            }
          } catch (_) {}
        }
      }

      // Try models in order with fallback
      const modelOrder = [
        selectedModel,
        ...AVAILABLE_MODELS.map((m) => m.id).filter(
          (id) => id !== selectedModel
        ),
      ];
      let lastError = null;
      let response = null;

      for (const modelId of modelOrder) {
        try {
          console.log(`[DEBUG] Trying model: ${modelId}`);
          response = await fetch("/api/mcp/execute", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              tool_name: "chat",
              parameters: {
                message:
                  input +
                  (contextContent ? `\n\nContext:\n${contextContent}` : ""),
                model_preference: modelId,
              },
              context: {
                current_file: null,
                selected_code: null,
              },
            }),
          });

          if (response.ok) {
            const data = await response.json();
            if (data.success) {
              // Success! Update selected model if we used a fallback
              if (modelId !== selectedModel) {
                console.log(`[INFO] Switched to fallback model: ${modelId}`);
                setSelectedModel(modelId);
              }

              const assistantMessage = {
                role: "assistant",
                content: data.result,
                timestamp: new Date(),
                success: true,
                model: modelId,
              };

              setMessages((prev) => [...prev, assistantMessage]);
              break; // Success, exit loop
            } else {
              lastError = data.error;
              console.warn(
                `[WARN] Model ${modelId} returned error: ${data.error}`
              );
            }
          } else {
            lastError = `HTTP ${response.status}: ${response.statusText}`;
            console.warn(`[WARN] Model ${modelId} failed: ${lastError}`);
          }
        } catch (error) {
          lastError = error.message;
          console.warn(`[WARN] Model ${modelId} threw error: ${lastError}`);
        }
      }

      // If all models failed, show error
      if (lastError) {
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: `All models failed. Last error: ${lastError}`,
            timestamp: new Date(),
            success: false,
          },
        ]);
      }
    } catch (error) {
      console.error("Chat error:", error);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Failed to get response: ${error.message}`,
          timestamp: new Date(),
          success: false,
        },
      ]);
    } finally {
      setIsLoading(false);

      // Finalizar medição e logar
      const duration = chatPerf.end();
      if (duration && window.__logPerformanceOperation) {
        window.__logPerformanceOperation({
          name: "AI Chat Request",
          duration,
        });
      }
    }
  };

  // Reset height on send
  const handleSendMessage = async () => {
    await sendMessage();
    if (inputRef.current) {
      inputRef.current.style.height = "auto";
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey && !showMentions) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  if (!isOpen && !embedded) return null;

  const filteredItems = fileItems
    .map((f) => ({
      name: f.name || f.path || "",
      path: f.path || f.name || "",
      is_directory: f.is_directory ?? f.type === "directory",
    }))
    .filter((f) =>
      (f.name || "").toLowerCase().includes(mentionQuery.toLowerCase())
    );

  const getModelName = (id) => {
    const model = AVAILABLE_MODELS.find((m) => m.id === id);
    return model ? model.name : id;
  };

  return (
    <div
      className={`chat-panel ${embedded ? "" : "floating"} ${
        isOpen ? "open" : ""
      }`}
    >
      <div className="chat-header">
        <div className="chat-title">
          <span className="chat-icon">🤖</span>
          <h3>AI Assistant</h3>
        </div>
        {!embedded && (
          <button
            className="chat-close"
            onClick={onClose}
            aria-label="Close chat"
          >
            ×
          </button>
        )}
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-welcome">
            <p>👋 Hello! I'm your AI coding assistant.</p>
            <p>Ask me anything about your code!</p>
            <p className="tip">
              Tip: Use <code>@filename</code> to add context.
            </p>
          </div>
        )}

        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`message ${msg.role} ${
              msg.success === false ? "error" : ""
            }`}
          >
            <div className="message-header">
              <span className="message-author">
                {msg.role === "user" ? "You" : "Antigravity AI"}
              </span>
              <span className="message-time">
                {msg.timestamp.toLocaleTimeString([], {
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </span>
            </div>
            <div className="message-body">
              <ReactMarkdown
                children={msg.content}
                components={{
                  code({ node, inline, className, children, ...props }) {
                    const match = /language-(\w+)/.exec(className || "");
                    return !inline && match ? (
                      <SyntaxHighlighter
                        children={String(children).replace(/\n$/, "")}
                        style={vscDarkPlus}
                        language={match[1]}
                        PreTag="div"
                        {...props}
                      />
                    ) : (
                      <code className={className} {...props}>
                        {children}
                      </code>
                    );
                  },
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
        {showMentions && (
          <div className="mention-popup">
            {currentPath && (
              <div
                className="mention-item"
                onMouseDown={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  goUp();
                }}
                style={{ cursor: "pointer" }}
              >
                ⬆️ ..
              </div>
            )}
            {filteredItems.map((item) => (
              <div
                key={item.path}
                className="mention-item"
                onMouseDown={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  if (item.is_directory) {
                    enterFolder(item.path);
                  } else {
                    handleMentionSelect(item.path);
                  }
                }}
                style={{ cursor: "pointer" }}
              >
                <span style={{ marginRight: 8 }}>
                  {item.is_directory ? "📁" : "📄"}
                </span>
                <span className="mention-name">{item.name}</span>
                {item.is_directory && (
                  <button
                    className="inject-dir-btn"
                    onMouseDown={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      handleMentionSelectFolder(item.path);
                    }}
                    title="Adicionar pasta ao contexto"
                  >
                    +
                  </button>
                )}
              </div>
            ))}
            {filteredItems.length === 0 && (
              <div className="mention-item">No files found</div>
            )}
          </div>
        )}

        {showModelSelector && (
          <div className="model-popup">
            {AVAILABLE_MODELS.map((model) => (
              <div
                key={model.id}
                className={`model-item ${
                  selectedModel === model.id ? "active" : ""
                }`}
                onMouseDown={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  setSelectedModel(model.id);
                  setShowModelSelector(false);
                }}
                style={{ cursor: "pointer" }}
              >
                {model.name}
                {selectedModel === model.id && <span>✓</span>}
              </div>
            ))}
          </div>
        )}

        <div className="chat-input-wrapper">
          <textarea
            ref={inputRef}
            className="chat-input"
            value={input}
            onChange={handleInputChange}
            onKeyDown={handleKeyPress}
            placeholder="Ask anything (Ctrl+L), @ to mention, / for workflows"
            disabled={isLoading}
            rows={1}
          />
          <div className="chat-input-footer">
            <div className="chat-input-actions-left">
              <button
                type="button"
                className="icon-button"
                title="Add Context (@)"
                onMouseDown={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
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
                  e.stopPropagation();
                  setShowModelSelector(!showModelSelector);
                }}
              >
                {getModelName(selectedModel)} ▾
              </button>
            </div>
            <button
              className="chat-send-button"
              onClick={handleSendMessage}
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
