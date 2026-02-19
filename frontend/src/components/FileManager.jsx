import React, { useState, useEffect } from 'react';
import { chatAPI } from '../api/client';

const FileManager = ({ onTableDeleted }) => {
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [deleting, setDeleting] = useState(null);

  useEffect(() => {
    loadTables();
  }, []);

  const loadTables = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await chatAPI.listTables();
      setTables(response.tables || []);
    } catch (err) {
      setError('Failed to load tables: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteTable = async (tableName) => {
    if (!window.confirm(`Are you sure you want to delete the table "${tableName}"? This action cannot be undone.`)) {
      return;
    }

    try {
      setDeleting(tableName);
      await chatAPI.deleteTable(tableName);
      
      // Remove from local state
      setTables(tables.filter(table => table.name !== tableName));
      
      // Notify parent component
      if (onTableDeleted) {
        onTableDeleted(tableName);
      }
      
      // Show success message
      alert(`Table "${tableName}" deleted successfully`);
    } catch (err) {
      alert('Failed to delete table: ' + (err.response?.data?.detail || err.message));
    } finally {
      setDeleting(null);
    }
  };

  const formatRowNumber = (num) => {
    return num.toLocaleString();
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return (
      <div className="file-manager">
        <h3>Uploaded Files</h3>
        <div className="loading">Loading tables...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="file-manager">
        <h3>Uploaded Files</h3>
        <div className="error">
          <p>{error}</p>
          <button onClick={loadTables} className="retry-btn">Retry</button>
        </div>
      </div>
    );
  }

  if (tables.length === 0) {
    return (
      <div className="file-manager">
        <h3>Uploaded Files</h3>
        <div className="empty-state">
          <p>No files uploaded yet.</p>
          <p>Upload a CSV or XLSX file to get started.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="file-manager">
      <div className="file-manager-header">
        <h3>Uploaded Files</h3>
        <button onClick={loadTables} className="refresh-btn" title="Refresh list">
          🔄
        </button>
      </div>
      
      <div className="tables-list">
        {tables.map((table) => (
          <div key={table.name} className="table-item">
            <div className="table-info">
              <div className="table-name">{table.name}</div>
              <div className="table-details">
                <span className="row-count">{formatRowNumber(table.row_count)} rows</span>
                <span className="column-count">{table.columns.length} columns</span>
              </div>
              <div className="table-columns">
                {table.columns.slice(0, 3).map((col, index) => (
                  <span key={index} className="column-tag">{col}</span>
                ))}
                {table.columns.length > 3 && (
                  <span className="column-tag more">+{table.columns.length - 3} more</span>
                )}
              </div>
            </div>
            
            <div className="table-actions">
              <button
                onClick={() => handleDeleteTable(table.name)}
                disabled={deleting === table.name}
                className="delete-btn"
                title={`Delete table "${table.name}"`}
              >
                {deleting === table.name ? '⏳' : '🗑️'}
              </button>
            </div>
          </div>
        ))}
      </div>
      
      <div className="file-manager-footer">
        <p>Total: {tables.length} {tables.length === 1 ? 'table' : 'tables'}</p>
      </div>
      
      <style jsx>{`
        .file-manager {
          background: #f8f9fa;
          border: 1px solid #dee2e6;
          border-radius: 8px;
          padding: 16px;
          margin-top: 16px;
        }

        .file-manager-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 16px;
        }

        .file-manager-header h3 {
          margin: 0;
          color: #495057;
          font-size: 16px;
          font-weight: 600;
        }

        .refresh-btn {
          background: none;
          border: 1px solid #dee2e6;
          border-radius: 4px;
          padding: 4px 8px;
          cursor: pointer;
          font-size: 14px;
          transition: background-color 0.2s;
        }

        .refresh-btn:hover {
          background-color: #e9ecef;
        }

        .loading, .error, .empty-state {
          text-align: center;
          padding: 20px;
          color: #6c757d;
        }

        .error {
          color: #dc3545;
        }

        .retry-btn {
          background: #007bff;
          color: white;
          border: none;
          border-radius: 4px;
          padding: 6px 12px;
          cursor: pointer;
          margin-top: 8px;
        }

        .retry-btn:hover {
          background: #0056b3;
        }

        .tables-list {
          display: flex;
          flex-direction: column;
          gap: 8px;
        }

        .table-item {
          background: white;
          border: 1px solid #dee2e6;
          border-radius: 6px;
          padding: 12px;
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          transition: box-shadow 0.2s;
        }

        .table-item:hover {
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        .table-info {
          flex: 1;
          min-width: 0;
        }

        .table-name {
          font-weight: 600;
          color: #495057;
          margin-bottom: 4px;
          word-break: break-all;
        }

        .table-details {
          display: flex;
          gap: 12px;
          margin-bottom: 8px;
          font-size: 12px;
          color: #6c757d;
        }

        .table-columns {
          display: flex;
          flex-wrap: wrap;
          gap: 4px;
        }

        .column-tag {
          background: #e9ecef;
          color: #495057;
          padding: 2px 6px;
          border-radius: 3px;
          font-size: 11px;
          font-weight: 500;
        }

        .column-tag.more {
          background: #ced4da;
          color: #495057;
        }

        .table-actions {
          margin-left: 12px;
        }

        .delete-btn {
          background: none;
          border: 1px solid #dc3545;
          color: #dc3545;
          border-radius: 4px;
          padding: 6px 8px;
          cursor: pointer;
          font-size: 14px;
          transition: all 0.2s;
        }

        .delete-btn:hover:not(:disabled) {
          background-color: #dc3545;
          color: white;
        }

        .delete-btn:disabled {
          opacity: 0.6;
          cursor: not-allowed;
        }

        .file-manager-footer {
          margin-top: 16px;
          padding-top: 12px;
          border-top: 1px solid #dee2e6;
          font-size: 12px;
          color: #6c757d;
        }
      `}</style>
    </div>
  );
};

export default FileManager;
