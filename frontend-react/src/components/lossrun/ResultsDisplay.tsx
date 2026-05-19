import React, { useState } from 'react';
import { FileText, CheckCircle, Code, Layout, RefreshCw } from 'lucide-react';
import type { HistoricalTerm, LossRunData } from '../../types';

interface Props {
  data: LossRunData;
  onReset: () => void;
}

const ResultsDisplay: React.FC<Props> = ({ data, onReset }) => {
  const [view, setView] = useState<'page' | 'json'>('page');

  const renderTable = (lobName: string, terms: HistoricalTerm[]) => {
    if (!terms || terms.length === 0) return null;

    return (
      <div key={lobName} style={{ marginBottom: '2.5rem' }}>
        <div className="lob-header">
          <FileText size={20} style={{ color: 'var(--primary)' }} />
          <span className="lob-title">{lobName}</span>
        </div>
        <div className="data-table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Term Eff Dt</th>
                <th>Term Exp Dt</th>
                <th>Paid Loss</th>
                <th>Case Reserves</th>
                <th>Total Incurred</th>
              </tr>
            </thead>
            <tbody>
              {terms.map((term, i) => (
                <tr key={i}>
                  <td>{term["Term Eff Dt"]}</td>
                  <td>{term["Term Exp Dt"]}</td>
                  <td>{term["Paid Loss"]}</td>
                  <td>{term["Case Reserves"]}</td>
                  <td>{term["Total Incurred w/ Paid ALAE"]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    );
  };

  return (
    <div className="animate-fade-in">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '2rem' }}>
        <div>
          <div className="status-badge status-ready" style={{ marginBottom: '0.75rem' }}>
            <CheckCircle size={14} /> Analysis Complete
          </div>
          <h2 style={{ margin: 0, fontSize: '1.75rem', fontWeight: 800 }}>{data["Carrier Name"]}</h2>
          <p style={{ color: 'var(--text-muted)', margin: '0.25rem 0 0 0' }}>Valuation Date: {data["Valuation Date"]}</p>
        </div>
        
        <div className="view-toggle">
          <button 
            className={`toggle-btn ${view === 'page' ? 'active' : ''}`}
            onClick={() => setView('page')}
          >
            <Layout size={14} style={{ marginRight: '6px', verticalAlign: 'middle' }} />
            Dashboard
          </button>
          <button 
            className={`toggle-btn ${view === 'json' ? 'active' : ''}`}
            onClick={() => setView('json')}
          >
            <Code size={14} style={{ marginRight: '6px', verticalAlign: 'middle' }} />
            Raw JSON
          </button>
        </div>
      </div>

      <div className="card">
        {view === 'page' ? (
          <div>
            {Object.entries(data.LOB_Data).map(([lob, details]) => 
              renderTable(lob, details.Historical_Terms)
            )}
          </div>
        ) : (
          <div className="json-view">
            <pre>{JSON.stringify(data, null, 2)}</pre>
          </div>
        )}
      </div>

      <div style={{ marginTop: '2rem', textAlign: 'center' }}>
        <button className="nav-btn" onClick={onReset} style={{ border: '1px solid var(--border)' }}>
          <RefreshCw size={14} style={{ marginRight: '8px' }} />
          Analyze Another Document
        </button>
      </div>
    </div>
  );
};

export default ResultsDisplay;
