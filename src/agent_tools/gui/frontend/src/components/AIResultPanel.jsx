import React, { useState } from 'react';
import './AIResultPanel.css';

export default function AIResultPanel({ isOpen, onClose, result }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    if (result?.content) {
      navigator.clipboard.writeText(result.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleApply = () => {
    // TODO: Implementar aplicação do código ao editor
    console.log('Aplicar resultado:', result);
  };

  if (!isOpen || !result) return null;

  const getIcon = (type) => {
    const icons = {
      explain: '🤖',
      test: '🧪',
      refactor: '♻️',
      bug: '🐛',
      chat: '💬'
    };
    return icons[type] || '✨';
  };

  const getTitle = (type) => {
    const titles = {
      explain: 'Explicação do Código',
      test: 'Testes Gerados',
      refactor: 'Código Refatorado',
      bug: 'Análise de Bugs',
      chat: 'Resposta do Assistente'
    };
    return titles[type] || 'Resultado AI';
  };

  return (
    <div className={`ai-result-panel ${isOpen ? 'open' : ''}`}>
      <div className="ai-result-header">
        <div className="ai-result-title">
          <span className="ai-result-icon">{getIcon(result.type)}</span>
          <h3>{getTitle(result.type)}</h3>
        </div>
        <div className="ai-result-actions">
          <button 
            className="action-btn" 
            onClick={handleCopy}
            title="Copiar"
          >
            {copied ? '✓' : '📋'}
          </button>
          {(result.type === 'test' || result.type === 'refactor') && (
            <button 
              className="action-btn" 
              onClick={handleApply}
              title="Aplicar ao editor"
            >
              ✏️
            </button>
          )}
          <button 
            className="action-btn close-btn" 
            onClick={onClose}
            title="Fechar"
          >
            ×
          </button>
        </div>
      </div>

      <div className="ai-result-content">
        {result.loading ? (
          <div className="ai-result-loading">
            <div className="loading-spinner"></div>
            <p>Processando com IA...</p>
          </div>
        ) : result.error ? (
          <div className="ai-result-error">
            <span className="error-icon">⚠️</span>
            <p>{result.error}</p>
          </div>
        ) : (
          <div className="ai-result-text">
            <pre>{result.content}</pre>
          </div>
        )}
      </div>

      {result.metadata && (
        <div className="ai-result-footer">
          <span className="metadata-item">
            ⏱️ {result.metadata.duration}ms
          </span>
          {result.metadata.model && (
            <span className="metadata-item">
              🤖 {result.metadata.model}
            </span>
          )}
        </div>
      )}
    </div>
  );
}
