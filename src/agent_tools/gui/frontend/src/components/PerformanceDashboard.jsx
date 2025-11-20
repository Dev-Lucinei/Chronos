import { useState, useEffect } from 'react';
import { usePerformanceMonitor } from '../utils/PerformanceMonitor';
import './PerformanceDashboard.css';

/**
 * Dashboard visual para exibir métricas de performance em tempo real
 * 
 * Exibe:
 * - FPS atual e gráfico histórico
 * - Latência média
 * - Uso de memória
 * - Alertas de performance
 * - Histórico de operações
 */
const PerformanceDashboard = ({ enabled = true, compact = false }) => {
  const [isVisible, setIsVisible] = useState(false);
  const [operationLog, setOperationLog] = useState([]);
  
  const metrics = usePerformanceMonitor({ 
    enabled: enabled && isVisible,
    sampleInterval: 1000,
    jankThreshold: 50,
  });

  // Atalho de teclado para toggle (Ctrl+Shift+P)
  useEffect(() => {
    const handleKeyPress = (e) => {
      if (e.ctrlKey && e.shiftKey && e.key === 'P') {
        e.preventDefault();
        setIsVisible(prev => !prev);
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, []);

  // Adicionar operação ao log
  const logOperation = (operation) => {
    setOperationLog(prev => [
      { ...operation, timestamp: Date.now() },
      ...prev.slice(0, 19), // Manter últimas 20 operações
    ]);
  };

  // Expor função globalmente para outros componentes
  useEffect(() => {
    window.__logPerformanceOperation = logOperation;
    return () => {
      delete window.__logPerformanceOperation;
    };
  }, []);

  if (!isVisible) {
    return (
      <button 
        className="perf-dashboard-toggle"
        onClick={() => setIsVisible(true)}
        title="Abrir Dashboard de Performance (Ctrl+Shift+P)"
      >
        📊
      </button>
    );
  }

  const { fps, avgLatency, memoryUsage, isJanky, frameDrops, samples } = metrics;

  // Determinar status de performance
  const getPerformanceStatus = () => {
    if (fps >= 50) return { label: 'Excelente', color: '#4caf50' };
    if (fps >= 30) return { label: 'Bom', color: '#8bc34a' };
    if (fps >= 24) return { label: 'Aceitável', color: '#ffc107' };
    if (fps >= 15) return { label: 'Ruim', color: '#ff9800' };
    return { label: 'Crítico', color: '#f44336' };
  };

  const status = getPerformanceStatus();

  // Renderizar mini gráfico de FPS
  const renderFPSChart = () => {
    if (samples.length === 0) return null;

    const maxFPS = 60;
    const width = compact ? 100 : 200;
    const height = compact ? 30 : 60;
    const points = samples.slice(-30).map((sample, i) => {
      const x = (i / 29) * width;
      const y = height - (sample.fps / maxFPS) * height;
      return `${x},${y}`;
    }).join(' ');

    return (
      <svg width={width} height={height} className="perf-chart">
        <polyline
          points={points}
          fill="none"
          stroke={status.color}
          strokeWidth="2"
        />
        <line x1="0" y1={height * 0.6} x2={width} y2={height * 0.6} 
              stroke="#666" strokeWidth="1" strokeDasharray="2,2" />
      </svg>
    );
  };

  if (compact) {
    return (
      <div className="perf-dashboard compact">
        <div className="perf-compact-header">
          <span className="perf-fps" style={{ color: status.color }}>
            {fps} FPS
          </span>
          <span className="perf-latency">
            {avgLatency.toFixed(0)}ms
          </span>
          {isJanky && <span className="perf-warning">⚠️</span>}
          <button 
            className="perf-close"
            onClick={() => setIsVisible(false)}
          >
            ×
          </button>
        </div>
        {renderFPSChart()}
      </div>
    );
  }

  return (
    <div className="perf-dashboard">
      <div className="perf-header">
        <h3>Performance Monitor</h3>
        <button 
          className="perf-close"
          onClick={() => setIsVisible(false)}
          title="Fechar (Ctrl+Shift+P)"
        >
          ×
        </button>
      </div>

      <div className="perf-metrics">
        {/* FPS */}
        <div className="perf-metric">
          <div className="perf-metric-header">
            <span className="perf-metric-label">FPS</span>
            <span 
              className="perf-metric-value"
              style={{ color: status.color }}
            >
              {fps}
            </span>
          </div>
          <div className="perf-metric-status" style={{ color: status.color }}>
            {status.label}
          </div>
          {renderFPSChart()}
          <div className="perf-metric-info">
            Target: &gt;24 FPS | Drops: {frameDrops}
          </div>
        </div>

        {/* Latência */}
        <div className="perf-metric">
          <div className="perf-metric-header">
            <span className="perf-metric-label">Latência</span>
            <span 
              className="perf-metric-value"
              style={{ color: avgLatency < 200 ? '#4caf50' : avgLatency < 500 ? '#ffc107' : '#f44336' }}
            >
              {avgLatency.toFixed(1)}ms
            </span>
          </div>
          <div className="perf-metric-info">
            Target: &lt;200ms
          </div>
        </div>

        {/* Memória */}
        {memoryUsage && (
          <div className="perf-metric">
            <div className="perf-metric-header">
              <span className="perf-metric-label">Memória</span>
              <span className="perf-metric-value">
                {memoryUsage.usedJSHeapSize}MB
              </span>
            </div>
            <div className="perf-metric-bar">
              <div 
                className="perf-metric-bar-fill"
                style={{ 
                  width: `${(memoryUsage.usedJSHeapSize / memoryUsage.limit) * 100}%`,
                  backgroundColor: memoryUsage.usedJSHeapSize / memoryUsage.limit > 0.8 ? '#f44336' : '#4caf50'
                }}
              />
            </div>
            <div className="perf-metric-info">
              {memoryUsage.usedJSHeapSize} / {memoryUsage.limit}MB
            </div>
          </div>
        )}
      </div>

      {/* Alertas */}
      {isJanky && (
        <div className="perf-alert warning">
          ⚠️ Performance degradada detectada
        </div>
      )}

      {/* Log de operações */}
      {operationLog.length > 0 && (
        <div className="perf-operations">
          <h4>Operações Recentes</h4>
          <div className="perf-operations-list">
            {operationLog.map((op, i) => (
              <div key={i} className="perf-operation">
                <span className="perf-operation-name">{op.name}</span>
                <span 
                  className="perf-operation-duration"
                  style={{ color: op.duration > 500 ? '#f44336' : op.duration > 200 ? '#ffc107' : '#4caf50' }}
                >
                  {op.duration?.toFixed(0)}ms
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="perf-footer">
        <button onClick={metrics.reset} className="perf-reset-btn">
          Resetar Métricas
        </button>
        <span className="perf-hint">
          Ctrl+Shift+P para toggle
        </span>
      </div>
    </div>
  );
};

export default PerformanceDashboard;
