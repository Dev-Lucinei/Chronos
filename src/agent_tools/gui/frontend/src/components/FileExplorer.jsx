import React, { useState, useEffect, useCallback } from 'react';
import './FileExplorer.css';

const FileNode = ({ node, level, onSelect, fetchFiles }) => {
  const [expanded, setExpanded] = useState(false);
  const [children, setChildren] = useState(node.children);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const isDir = node.type === 'directory';
  const paddingLeft = `${level * 12 + 10}px`;

  const handleClick = async (e) => {
    e.stopPropagation();
    if (isDir) {
      if (!expanded) {
        setExpanded(true);
        // ALWAYS fetch on first expand since backend doesn't return children
        if (!loading) {
          setLoading(true);
          setError(null);
          try {
            console.log(`[FileNode] Fetching children for ${node.path}`);
            const data = await fetchFiles(node.path);
            console.log(`[FileNode] Received children for ${node.path}:`, data);
            setChildren(data || []);
          } catch (error) {
            console.error("Error loading children:", error);
            setError("Failed to load");
          } finally {
            setLoading(false);
          }
        }
      } else {
        setExpanded(false);
      }
    } else {
      onSelect(node);
    }
  };

  return (
    <div className="file-node-container">
      <div 
        className={`file-node ${isDir ? 'directory' : 'file'}`}
        style={{ paddingLeft }}
        onClick={handleClick}
      >
        <span className="icon">
          {isDir ? (expanded ? '📂' : '📁') : '📄'}
        </span>
        <span className="name">{node.name}</span>
      </div>
      {isDir && expanded && (
        <div className="children">
          {loading && (
             <div className="loading" style={{ paddingLeft: `${(level + 1) * 12 + 10}px` }}>
               Loading...
             </div>
          )}
          {error && (
             <div className="error" style={{ paddingLeft: `${(level + 1) * 12 + 10}px`, color: 'red' }}>
               {error}
             </div>
          )}
          {!loading && !error && children && children.length === 0 && (
             <div className="empty" style={{ paddingLeft: `${(level + 1) * 12 + 10}px`, color: '#888', fontStyle: 'italic' }}>
               (Empty)
             </div>
          )}
          {!loading && !error && children && children.map((child) => (
            <FileNode 
              key={child.path} 
              node={child} 
              level={level + 1} 
              onSelect={onSelect}
              fetchFiles={fetchFiles}
            />
          ))}
        </div>
      )}
    </div>
  );
};

const FileExplorer = ({ onFileSelect }) => {
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchFiles = useCallback(async (path = "") => {
    try {
      const url = `/api/fs/list?path=${encodeURIComponent(path)}`;
      const response = await fetch(url);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      return data;
    } catch (error) {
      console.error("Error fetching files:", error);
      throw error; // Re-throw to let FileNode handle it
    }
  }, []);

  useEffect(() => {
    fetchFiles().then(data => {
      setFiles(data || []);
      setLoading(false);
    }).catch(err => {
        console.error("Initial load failed", err);
        setLoading(false);
    });
  }, [fetchFiles]);

  return (
    <div className="file-explorer">
      <div className="explorer-header">EXPLORER</div>
      <div className="explorer-content">
        {loading ? (
          <div className="loading">Loading files...</div>
        ) : (
          files.map(node => (
            <FileNode 
              key={node.path} 
              node={node} 
              level={0} 
              onSelect={onFileSelect}
              fetchFiles={fetchFiles}
            />
          ))
        )}
      </div>
    </div>
  );
};

export default FileExplorer;
