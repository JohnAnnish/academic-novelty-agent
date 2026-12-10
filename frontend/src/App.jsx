import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import './index.css';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');

function App() {
  const [abstract, setAbstract] = useState('');
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState(null);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    if (!abstract.trim()) return;
    
    setLoading(true);
    setError(null);
    setReport(null);

    try {
      // Connect to the FastAPI backend
      const response = await fetch(`${API_BASE_URL}/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ abstract }),
      });

      const data = await response.json().catch(() => null);
      if (!response.ok || data?.status !== 'success') {
        const message = typeof data?.message === 'string' ? data.message : null;
        setError(message || (response.status === 422
          ? 'Enter a research abstract of at most 20,000 characters.'
          : 'Analysis failed. Please try again.'));
        return;
      }

      const rawReport = typeof data.report === 'string' ? data.report
        : Array.isArray(data.report)
          ? data.report.map(block => typeof block === 'string' ? block : block?.text)
            .filter(text => typeof text === 'string').join('\n\n')
          : '';
      if (!rawReport.trim()) {
        setError('No readable report was returned. Please try again.');
        return;
      }
      setReport(rawReport);
    } catch (err) {
      setError('Failed to connect to the server. Make sure the FastAPI backend is running!');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <div className="glass-panel">
        <h1>AI Novelty Checker</h1>
        <p className="subtitle">Automated Literature Review & Novelty Assessment</p>

        <div className="input-group">
          <textarea
            placeholder="Paste your proposed research abstract, pipeline, or methodology here..."
            value={abstract}
            onChange={(e) => setAbstract(e.target.value)}
            disabled={loading}
          />
          <button onClick={handleAnalyze} disabled={loading || !abstract.trim()}>
            {loading ? (
              <>
                <div className="spinner"></div>
                Agent is thinking...
              </>
            ) : (
              'Analyze Novelty'
            )}
          </button>
        </div>

        {error && (
          <div className="error-message">
            ⚠️ {error}
          </div>
        )}

        {report && (
          <div className="report-container">
            <div className="report-content">
              <ReactMarkdown>{report}</ReactMarkdown>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
