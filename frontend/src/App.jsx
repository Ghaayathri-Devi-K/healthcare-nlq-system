import React, { useState, useEffect } from 'react';
import axios from 'axios';
import ChartRenderer from './components/ChartRenderer';
import './App.css';

// 🔥 Backend URL now comes from .env
const API_URL = import.meta.env.VITE_API_URL;

function App() {
  // State management
  const [query, setQuery] = useState('');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showSQL, setShowSQL] = useState(false);
  const [stats, setStats] = useState(null);
  const [queryHistory, setQueryHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(true);

  // Example queries
  const exampleQueries = {
    template: [
      "Show me all patients",
      "How many patients",
      "Show diabetic patients",
      "List patients with hypertension",
      "Top 10 conditions",
      "Show patient medications",
      "Recent patient visits",
      "Patient distribution by gender"
    ],
    llm: [
      "Find patients with cancer in Cleveland",
      "Show female patients over 50 with diabetes",
      "Which city has the most patients",
      "List patients taking more than 2 medications",
      "Compare diabetes and hypertension by city"
    ]
  };

  // Fetch stats on mount
  useEffect(() => {
    fetchStats();
    fetchQueryHistory();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/stats`);
      setStats(response.data);
    } catch (err) {
      console.error('Error fetching stats:', err);
    }
  };

  const fetchQueryHistory = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/query-history?limit=10`);
      setQueryHistory(response.data);
    } catch (err) {
      console.error('Error fetching query history:', err);
    }
  };

  const handleQuery = async () => {
    if (!query.trim()) {
      setError('Please enter a query');
      return;
    }

    setLoading(true);
    setError(null);
    setResults(null);
    setShowSQL(false);

    try {
      const response = await axios.post(`${API_URL}/api/query`, {
        query: query,
        user_id: 'demo-user'
      });

      setResults(response.data);

      // Refresh history
      fetchQueryHistory();

      // Scroll to results
      setTimeout(() => {
        document.getElementById('results-section')?.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        });
      }, 100);

    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleExampleClick = (exampleQuery) => {
    setQuery(exampleQuery);
  };

  const handleHistoryClick = (historyItem) => {
    setQuery(historyItem.query_text);
    setTimeout(() => handleQuery(), 100);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleQuery();
    }
  };

  const copySQL = () => {
    if (results?.sql) {
      navigator.clipboard.writeText(results.sql);
      alert('SQL copied to clipboard!');
    }
  };

  const downloadCSV = () => {
    if (!results?.data || results.data.length === 0) return;

    const headers = Object.keys(results.data[0]);
    const csv = [
      headers.join(','),
      ...results.data.map(row =>
        headers.map(header => JSON.stringify(row[header] || '')).join(',')
      )
    ].join('\n');

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'query_results.csv';
    a.click();
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <h1>🏥 Healthcare Insights Platform</h1>
          <p>Natural Language Database Queries</p>
        </div>
      </header>

      {/* Stats Bar */}
      {stats && (
        <div className="stats-bar">
          <div className="stat-card">
            <div className="stat-icon">👥</div>
            <div className="stat-value">{stats.patients?.toLocaleString()}</div>
            <div className="stat-label">Patients</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">🏥</div>
            <div className="stat-value">{stats.encounters?.toLocaleString()}</div>
            <div className="stat-label">Encounters</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">🩺</div>
            <div className="stat-value">{stats.active_conditions?.toLocaleString()}</div>
            <div className="stat-label">Active Conditions</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">💊</div>
            <div className="stat-value">{stats.active_medications?.toLocaleString()}</div>
            <div className="stat-label">Active Medications</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">🔬</div>
            <div className="stat-value">{stats.observations?.toLocaleString()}</div>
            <div className="stat-label">Observations</div>
          </div>
        </div>
      )}

      <div className="main-content">
        {/* Query Section */}
        <div className="query-section">
          <h2>💬 Ask a question about your healthcare data</h2>

          <div className="query-input-container">
            <textarea
              className="query-input"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="e.g., Show me all patients with diabetes in Cleveland..."
              rows={3}
            />
            <button
              className="search-button"
              onClick={handleQuery}
              disabled={loading}
            >
              {loading ? '🔄 Searching...' : '🔍 Search'}
            </button>
          </div>

          {/* Example Queries */}
          <div className="example-queries">
            <div className="example-section">
              <h3>⚡ Quick Examples (Template):</h3>
              <div className="example-buttons">
                {exampleQueries.template.map((example, idx) => (
                  <button
                    key={idx}
                    className="example-button template"
                    onClick={() => handleExampleClick(example)}
                  >
                    {example}
                  </button>
                ))}
              </div>
            </div>

            <div className="example-section">
              <h3>🤖 AI-Powered Queries:</h3>
              <div className="example-buttons">
                {exampleQueries.llm.map((example, idx) => (
                  <button
                    key={idx}
                    className="example-button llm"
                    onClick={() => handleExampleClick(example)}
                  >
                    {example}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Error */}
        {error && (
          <div className="error-box">
            <h3>❌ Error</h3>
            <p>{error}</p>
          </div>
        )}

        {/* Results */}
        {results && results.success && (
          <div className="results-section" id="results-section">
            <div className="result-header">
              <div className="result-title">
                <h3>{results.explanation}</h3>
                {results.pattern_name === 'llm_generated' && (
                  <span className="badge llm-badge">🤖 AI Generated</span>
                )}
                {results.pattern_name &&
                  results.pattern_name !== 'llm_generated' && (
                    <span className="badge template-badge">⚡ Template</span>
                  )}
              </div>
              <div className="result-meta">
                <span>📊 {results.row_count} rows</span>
                <span>⚡ {results.execution_time_ms}ms</span>
              </div>
            </div>

            {/* SQL Toggle */}
            {results.sql && (
              <div className="sql-section">
                <button
                  className="toggle-sql-button"
                  onClick={() => setShowSQL(!showSQL)}
                >
                  {showSQL ? '▼ Hide SQL' : '▶ Show SQL'}
                </button>

                {showSQL && (
                  <div className="sql-box">
                    <div className="sql-header">
                      <span>Generated SQL:</span>
                      <button className="copy-button" onClick={copySQL}>
                        📋 Copy
                      </button>
                    </div>
                    <pre>{results.sql}</pre>
                  </div>
                )}
              </div>
            )}

            {/* Chart */}
            {results.data &&
              results.data.length > 0 &&
              results.chart_type &&
              results.chart_type !== 'table' &&
              results.chart_type !== 'metric' && (
                <ChartRenderer
                  data={results.data}
                  chartType={results.chart_type}
                />
              )}

            {/* Metric */}
            {results.chart_type === 'metric' &&
              results.data &&
              results.data.length > 0 && (
                <div className="metric-display">
                  <div className="metric-value">
                    {Object.values(results.data[0])[0]?.toLocaleString()}
                  </div>
                  <div className="metric-label">
                    {Object.keys(results.data[0])[0]
                      .replace(/_/g, ' ')
                      .toUpperCase()}
                  </div>
                </div>
              )}

            {/* Table */}
            {results.data && results.data.length > 0 && (
              <div className="table-section">
                <div className="table-header">
                  <h3>📋 Data ({results.data.length} rows)</h3>
                  <button className="download-button" onClick={downloadCSV}>
                    ⬇️ Download CSV
                  </button>
                </div>

                <div className="table-container">
                  <table className="results-table">
                    <thead>
                      <tr>
                        {Object.keys(results.data[0]).map((key, idx) => (
                          <th key={idx}>
                            {key.replace(/_/g, ' ').toUpperCase()}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {results.data.slice(0, 50).map((row, rowIdx) => (
                        <tr key={rowIdx}>
                          {Object.values(row).map((value, colIdx) => (
                            <td key={colIdx}>
                              {value !== null && value !== undefined
                                ? String(value)
                                : 'N/A'}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {results.data.length > 50 && (
                  <div className="table-footer">
                    Showing first 50 of {results.data.length} rows
                  </div>
                )}
              </div>
            )}

            {/* No Data */}
            {(!results.data || results.data.length === 0) && (
              <div className="no-data">
                <p>No data found for this query.</p>
              </div>
            )}
          </div>
        )}

        {/* Failed Query */}
        {results && !results.success && (
          <div className="error-box">
            <h3>❌ Query Failed</h3>
            <p>{results.explanation}</p>
            {results.error && <p className="error-detail">{results.error}</p>}
          </div>
        )}
      </div>

      {/* Query History Sidebar */}
      <>
        {!showHistory && (
          <button
            className="history-open-button"
            onClick={() => setShowHistory(true)}
            title="Open Query History"
          >
            <span style={{ fontSize: '1.2em' }}>📝</span>
            <span>History</span>
          </button>
        )}

        <div className={`history-sidebar ${showHistory ? 'open' : 'closed'}`}>
          {showHistory && (
            <button
              className="history-toggle"
              onClick={() => setShowHistory(false)}
              title="Close History"
            >
              <span style={{ fontSize: '1.2em' }}>✕</span>
              <span>Close</span>
            </button>
          )}

          {showHistory && (
            <div className="history-content">
              <div className="history-header">
                <h3>📝 Recent Queries</h3>
                {queryHistory.length > 0 && (
                  <button
                    className="clear-history-button"
                    onClick={(e) => {
                      e.stopPropagation();
                      if (window.confirm('Clear all query history?')) {
                        setQueryHistory([]);
                      }
                    }}
                    title="Clear all history"
                  >
                    🗑️
                  </button>
                )}
              </div>

              {queryHistory.length === 0 ? (
                <p className="no-history">
                  No queries yet<br /><br />
                  Try asking a question above to get started!
                </p>
              ) : (
                <div className="history-list">
                  {queryHistory.map((item) => (
                    <div
                      key={item.history_id}
                      className="history-item"
                      onClick={() => handleHistoryClick(item)}
                      title="Click to re-run this query"
                    >
                      <div className="history-query">{item.query_text}</div>
                      <div className="history-meta">
                        <span>
                          🕐{' '}
                          {new Date(item.executed_at).toLocaleTimeString()}
                        </span>
                        {item.success && (
                          <>
                            <span>• 📊 {item.result_count} rows</span>
                            <span>• ⚡ {item.execution_time_ms}ms</span>
                          </>
                        )}
                      </div>
                      {item.success === false && (
                        <div className="history-error">❌ Query Failed</div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </>
    </div>
  );
}

export default App;
