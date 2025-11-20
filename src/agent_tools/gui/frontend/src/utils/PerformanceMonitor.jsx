import { useState, useEffect, useRef, useCallback } from 'react';

/**
 * Hook para monitorar performance da UI em tempo real
 * 
 * Métricas coletadas:
 * - FPS (Frames Per Second)
 * - Latência de eventos de UI
 * - Uso de memória (quando disponível)
 * - Detecção de jank (frames perdidos)
 * 
 * @param {Object} options - Opções de configuração
 * @param {boolean} options.enabled - Se o monitoramento está ativo (padrão: true)
 * @param {number} options.sampleInterval - Intervalo de amostragem em ms (padrão: 1000)
 * @param {number} options.jankThreshold - Threshold para detectar jank em ms (padrão: 50)
 * @returns {Object} Métricas de performance
 */
export const usePerformanceMonitor = (options = {}) => {
  const {
    enabled = true,
    sampleInterval = 1000,
    jankThreshold = 50,
  } = options;

  const [metrics, setMetrics] = useState({
    fps: 0,
    avgLatency: 0,
    memoryUsage: null,
    isJanky: false,
    frameDrops: 0,
    samples: [],
  });

  const frameCountRef = useRef(0);
  const lastTimeRef = useRef(performance.now());
  const rafIdRef = useRef(null);
  const latencySamplesRef = useRef([]);
  const frameTimesRef = useRef([]);

  // Medição de FPS usando requestAnimationFrame
  const measureFPS = useCallback(() => {
    if (!enabled) return;

    const now = performance.now();
    const delta = now - lastTimeRef.current;
    
    frameCountRef.current++;
    frameTimesRef.current.push(delta);

    // Detectar jank (frame muito longo)
    if (delta > jankThreshold) {
      setMetrics(prev => ({
        ...prev,
        isJanky: true,
        frameDrops: prev.frameDrops + 1,
      }));
    }

    rafIdRef.current = requestAnimationFrame(measureFPS);
    lastTimeRef.current = now;
  }, [enabled, jankThreshold]);

  // Calcular métricas a cada intervalo
  useEffect(() => {
    if (!enabled) return;

    const intervalId = setInterval(() => {
      const frameCount = frameCountRef.current;
      const fps = frameCount; // frames no último segundo
      
      // Calcular latência média
      const avgLatency = latencySamplesRef.current.length > 0
        ? latencySamplesRef.current.reduce((a, b) => a + b, 0) / latencySamplesRef.current.length
        : 0;

      // Obter uso de memória (se disponível)
      let memoryUsage = null;
      if (performance.memory) {
        memoryUsage = {
          usedJSHeapSize: Math.round(performance.memory.usedJSHeapSize / 1048576), // MB
          totalJSHeapSize: Math.round(performance.memory.totalJSHeapSize / 1048576), // MB
          limit: Math.round(performance.memory.jsHeapSizeLimit / 1048576), // MB
        };
      }

      // Calcular se está janky (FPS baixo ou muitos frames longos)
      const avgFrameTime = frameTimesRef.current.length > 0
        ? frameTimesRef.current.reduce((a, b) => a + b, 0) / frameTimesRef.current.length
        : 0;
      const isJanky = fps < 24 || avgFrameTime > jankThreshold;

      setMetrics(prev => ({
        fps,
        avgLatency: Math.round(avgLatency * 100) / 100,
        memoryUsage,
        isJanky,
        frameDrops: prev.frameDrops,
        samples: [
          ...prev.samples.slice(-59), // Manter últimos 60 samples (1 minuto)
          { timestamp: Date.now(), fps, latency: avgLatency, memory: memoryUsage?.usedJSHeapSize },
        ],
      }));

      // Reset contadores
      frameCountRef.current = 0;
      latencySamplesRef.current = [];
      frameTimesRef.current = [];
    }, sampleInterval);

    return () => clearInterval(intervalId);
  }, [enabled, sampleInterval, jankThreshold]);

  // Iniciar medição de FPS
  useEffect(() => {
    if (!enabled) return;

    rafIdRef.current = requestAnimationFrame(measureFPS);

    return () => {
      if (rafIdRef.current) {
        cancelAnimationFrame(rafIdRef.current);
      }
    };
  }, [enabled, measureFPS]);

  // Função para medir latência de eventos
  const measureLatency = useCallback((startTime) => {
    if (!enabled) return;
    
    const latency = performance.now() - startTime;
    latencySamplesRef.current.push(latency);
  }, [enabled]);

  // Função para marcar início de operação
  const markOperationStart = useCallback((operationName) => {
    if (!enabled) return null;
    
    const mark = `${operationName}-start`;
    performance.mark(mark);
    return mark;
  }, [enabled]);

  // Função para marcar fim de operação e medir
  const markOperationEnd = useCallback((operationName, startMark) => {
    if (!enabled || !startMark) return null;
    
    const endMark = `${operationName}-end`;
    performance.mark(endMark);
    
    try {
      performance.measure(operationName, startMark, endMark);
      const measure = performance.getEntriesByName(operationName)[0];
      
      // Adicionar à latência
      latencySamplesRef.current.push(measure.duration);
      
      // Limpar marks
      performance.clearMarks(startMark);
      performance.clearMarks(endMark);
      performance.clearMeasures(operationName);
      
      return measure.duration;
    } catch (error) {
      console.warn('Error measuring performance:', error);
      return null;
    }
  }, [enabled]);

  // Função para resetar métricas
  const reset = useCallback(() => {
    setMetrics({
      fps: 0,
      avgLatency: 0,
      memoryUsage: null,
      isJanky: false,
      frameDrops: 0,
      samples: [],
    });
    frameCountRef.current = 0;
    latencySamplesRef.current = [];
    frameTimesRef.current = [];
  }, []);

  return {
    ...metrics,
    measureLatency,
    markOperationStart,
    markOperationEnd,
    reset,
  };
};

/**
 * Hook simplificado para medir performance de uma operação específica
 * 
 * @param {string} operationName - Nome da operação
 * @returns {Object} Funções para iniciar e finalizar medição
 */
export const useOperationPerformance = (operationName) => {
  const startMarkRef = useRef(null);
  const [duration, setDuration] = useState(null);

  const start = useCallback(() => {
    const mark = `${operationName}-${Date.now()}-start`;
    performance.mark(mark);
    startMarkRef.current = mark;
  }, [operationName]);

  const end = useCallback(() => {
    if (!startMarkRef.current) return;

    const endMark = `${operationName}-${Date.now()}-end`;
    performance.mark(endMark);

    try {
      const measureName = `${operationName}-measure`;
      performance.measure(measureName, startMarkRef.current, endMark);
      const measure = performance.getEntriesByName(measureName)[0];
      
      setDuration(measure.duration);

      // Limpar
      performance.clearMarks(startMarkRef.current);
      performance.clearMarks(endMark);
      performance.clearMeasures(measureName);
      
      startMarkRef.current = null;
      
      return measure.duration;
    } catch (error) {
      console.warn('Error measuring operation:', error);
      return null;
    }
  }, [operationName]);

  return { start, end, duration };
};

export default usePerformanceMonitor;
