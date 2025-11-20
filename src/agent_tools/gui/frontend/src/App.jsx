import React, { useEffect } from 'react';
import Layout from './components/Layout';
import PerformanceDashboard from './components/PerformanceDashboard';

function App() {
  useEffect(() => {
    const theme = localStorage.getItem('ide_theme') || 'dark';
    document.body.className = theme;
  }, []);

  return (
    <div className="app-container">
      <Layout />
      <PerformanceDashboard enabled={true} compact={false} />
    </div>
  );
}

export default App;
