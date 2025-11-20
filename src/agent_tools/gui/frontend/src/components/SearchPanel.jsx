import React, { useState } from 'react';
import './SearchPanel.css';

const SearchPanel = ({ onFileSelect }) => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState(null);

  const handleSearch = async (e) => {
    if (e) e.preventDefault();
    if (!query.trim()) return;

    setSearching(true);
    setError(null);
    try {
      // Ensure trailing slash is present
      const url = `/api/search/?q=${encodeURIComponent(query)}`;
      console.log(`[SearchPanel] Requesting: ${url}`);
      const response = await fetch(url);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      console.log(`[SearchPanel] Results:`, data);
      setResults(data || []);
    } catch (error) {
      console.error('Search failed:', error);
      setError(error.message);
      setResults([]);
    } finally {
      setSearching(false);
    }
  };

  return (
    <div className="search-panel">
      <div className="search-header">
        <span>SEARCH</span>
      </div>
      <form onSubmit={handleSearch} className="search-form">
        <div className="search-input-wrapper">
            <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search"
            className="search-input"
            autoFocus
            />
            <button type="submit" className="search-button" disabled={searching}>
                {searching ? '...' : '🔍'}
            </button>
        </div>
      </form>
      <div className="search-results">
        {searching && <div className="search-loading">Searching...</div>}
        {error && <div className="search-error">Error: {error}</div>}
        {!searching && !error && results.length === 0 && query && (
          <div className="no-results">No results found.</div>
        )}
        {results.map((result, index) => (
          <div 
            key={index} 
            className="search-result-item"
            onClick={() => onFileSelect({ 
              name: result.file, 
              path: result.path,
              line: result.line 
            })}
          >
            <div className="result-file">{result.relativePath}</div>
            <div className="result-preview">
              <span className="line-number">{result.line}:</span> 
              <span className="line-content">{result.content}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default SearchPanel;
