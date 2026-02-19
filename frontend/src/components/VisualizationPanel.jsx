import React, { useState, useEffect } from 'react';
import Plot from 'react-plotly.js';
import { chatAPI } from '../api/client';

const VisualizationPanel = ({ question, trace, config }) => {
  const [activeTab, setActiveTab] = useState('chart');
  const [vizData, setVizData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (question && trace) {
      loadVisualization();
    }
  }, [question, trace]);

  const loadVisualization = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await chatAPI.getVisualization(question, trace);
      
      if (response.error) {
        setError(response.error);
      } else {
        setVizData(response);
      }
    } catch (err) {
      console.error('Visualization error:', err);
      setError('Failed to generate visualization');
    } finally {
      setIsLoading(false);
    }
  };

  const renderChart = () => {
    if (!vizData?.figure) {
      return (
        <div style={{ 
          textAlign: 'center', 
          padding: '2rem', 
          color: '#718096' 
        }}>
          No chart data available
        </div>
      );
    }

    return (
      <Plot
        data={vizData.figure.data}
        layout={{
          ...vizData.figure.layout,
          autosize: true,
          margin: { l: 50, r: 50, t: 50, b: 50 }
        }}
        style={{ width: '100%', height: '400px' }}
        useResizeHandler={true}
      />
    );
  };

  const renderTable = (data, title) => {
    if (!data || data.length === 0) {
      return (
        <div style={{ 
          textAlign: 'center', 
          padding: '2rem', 
          color: '#718096' 
        }}>
          No data available
        </div>
      );
    }

    const columns = Object.keys(data[0]);

    return (
      <div>
        <h3 style={{ marginBottom: '1rem', fontSize: '1rem', color: '#4a5568' }}>
          {title} ({data.length} rows)
        </h3>
        <div style={{ overflowX: 'auto', maxHeight: '400px', overflowY: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                {columns.map((col) => (
                  <th key={col}>{col}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {data.slice(0, 100).map((row, index) => (
                <tr key={index}>
                  {columns.map((col) => (
                    <td key={col}>
                      {row[col] !== null && row[col] !== undefined 
                        ? String(row[col]) 
                        : '-'
                      }
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          {data.length > 100 && (
            <p style={{ 
              textAlign: 'center', 
              padding: '1rem', 
              color: '#718096',
              fontSize: '0.85rem'
            }}>
              Showing first 100 rows of {data.length} total rows
            </p>
          )}
        </div>
      </div>
    );
  };

  const renderSQL = () => {
    if (!vizData?.sql) {
      return (
        <div style={{ 
          textAlign: 'center', 
          padding: '2rem', 
          color: '#718096' 
        }}>
          No SQL query available
        </div>
      );
    }

    return (
      <div>
        <h3 style={{ marginBottom: '1rem', fontSize: '1rem', color: '#4a5568' }}>
          Executed SQL Query
        </h3>
        <div className="sql-code">
          {vizData.sql}
        </div>
      </div>
    );
  };

  const renderConfig = () => {
    if (!config) {
      return (
        <div style={{ 
          textAlign: 'center', 
          padding: '2rem', 
          color: '#718096' 
        }}>
          Configuration not loaded
        </div>
      );
    }

    return (
      <div>
        <h3 style={{ marginBottom: '1rem', fontSize: '1rem', color: '#4a5568' }}>
          System Configuration
        </h3>
        <div style={{ fontSize: '0.85rem', lineHeight: '1.6' }}>
          <p><strong>Model:</strong> {config.model_name}</p>
          <p><strong>Temperature:</strong> {config.temperature}</p>
          <p><strong>Status:</strong> {config.status}</p>
          <div style={{ marginTop: '1rem' }}>
            <strong>Data Directories:</strong>
            <ul style={{ marginTop: '0.5rem', paddingLeft: '1.5rem' }}>
              {Object.entries(config.directories).map(([key, value]) => (
                <li key={key}>
                  <code style={{ fontSize: '0.8rem', background: '#f7fafc', padding: '0.2rem 0.4rem', borderRadius: '0.25rem' }}>
                    {key}: {value}
                  </code>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="visualization-panel">
      <div className="viz-header">
        <h2>📊 Data Visualization & Analysis</h2>
        <p style={{ fontSize: '0.85rem', color: '#718096', marginTop: '0.25rem' }}>
          Interactive charts and data tables from your queries
        </p>
      </div>

      <div className="viz-content">
        <div className="viz-tabs">
          <button
            className={`viz-tab ${activeTab === 'chart' ? 'active' : ''}`}
            onClick={() => setActiveTab('chart')}
          >
            Chart
          </button>
          <button
            className={`viz-tab ${activeTab === 'data' ? 'active' : ''}`}
            onClick={() => setActiveTab('data')}
          >
            Chart Data
          </button>
          <button
            className={`viz-tab ${activeTab === 'results' ? 'active' : ''}`}
            onClick={() => setActiveTab('results')}
          >
            Full Results
          </button>
          <button
            className={`viz-tab ${activeTab === 'sql' ? 'active' : ''}`}
            onClick={() => setActiveTab('sql')}
          >
            SQL Query
          </button>
          <button
            className={`viz-tab ${activeTab === 'config' ? 'active' : ''}`}
            onClick={() => setActiveTab('config')}
          >
            Config
          </button>
        </div>

        {isLoading && (
          <div className="loading">
            Loading visualization...
          </div>
        )}

        {error && (
          <div className="error">
            {error}
          </div>
        )}

        {!isLoading && !error && (
          <>
            {activeTab === 'chart' && renderChart()}
            {activeTab === 'data' && renderTable(vizData?.chart_data, 'Chart Data')}
            {activeTab === 'results' && renderTable(vizData?.full_results, 'Full Results')}
            {activeTab === 'sql' && renderSQL()}
            {activeTab === 'config' && renderConfig()}
          </>
        )}

        {!question && !isLoading && (
          <div style={{ 
            textAlign: 'center', 
            padding: '3rem 2rem', 
            color: '#718096' 
          }}>
            <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📊</div>
            <h3 style={{ marginBottom: '0.5rem', color: '#4a5568' }}>
              Ready for Data Analysis
            </h3>
            <p style={{ fontSize: '0.9rem' }}>
              Ask a question about your data to see interactive visualizations and detailed results here.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default VisualizationPanel;
