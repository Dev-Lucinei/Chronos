import React from 'react';
import './ErrorBoundary.css';

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
      errorInfo: null,
      errorCount: 0
    };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true };
  }

  componentDidCatch(error, errorInfo) {
    // Log erro para monitoramento
    console.error('ErrorBoundary capturou erro:', error, errorInfo);
    
    // Atualizar estado com detalhes do erro
    this.setState(prevState => ({
      error,
      errorInfo,
      errorCount: prevState.errorCount + 1
    }));

    // Enviar para serviço de logging (futuro)
    if (window.__logError) {
      window.__logError({
        error: error.toString(),
        componentStack: errorInfo.componentStack,
        timestamp: new Date().toISOString()
      });
    }
  }

  handleReset = () => {
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null
    });
  };

  handleReload = () => {
    window.location.reload();
  };

  render() {
    if (this.state.hasError) {
      const { componentName = 'Componente' } = this.props;
      const { error, errorCount } = this.state;

      return (
        <div className="error-boundary">
          <div className="error-boundary-content">
            <div className="error-icon">⚠️</div>
            <h2>Ops! Algo deu errado</h2>
            <p className="error-message">
              {componentName} encontrou um erro inesperado.
            </p>
            
            {error && (
              <details className="error-details">
                <summary>Detalhes técnicos</summary>
                <pre className="error-stack">
                  {error.toString()}
                  {this.state.errorInfo && this.state.errorInfo.componentStack}
                </pre>
              </details>
            )}

            <div className="error-actions">
              <button 
                className="btn-primary" 
                onClick={this.handleReset}
              >
                🔄 Tentar Novamente
              </button>
              
              {errorCount > 2 && (
                <button 
                  className="btn-secondary" 
                  onClick={this.handleReload}
                >
                  ↻ Recarregar Página
                </button>
              )}
            </div>

            <p className="error-help">
              Se o problema persistir, tente recarregar a página ou entre em contato com o suporte.
            </p>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
