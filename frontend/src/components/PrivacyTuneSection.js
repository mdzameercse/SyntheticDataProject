import React, { useState } from 'react';
import { autoTunePrivacy } from '../services/api';

const PrivacyTuneSection = ({ uploadedFile, onTuneSuccess }) => {
  const [modelType, setModelType] = useState('tabular');
  const [targetColumn, setTargetColumn] = useState('');
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState(null);
  const [results, setResults] = useState(null);

  const handleTune = async () => {
    if (!uploadedFile) {
      setStatus({ type: 'error', message: 'Please upload a file first' });
      return;
    }

    setLoading(true);
    setStatus({ type: 'info', message: 'Auto-tuning privacy parameters... This may take several minutes.' });

    try {
      const result = await autoTunePrivacy(
        uploadedFile.fileId,
        uploadedFile.dataType,
        modelType,
        targetColumn || null
      );

      setStatus({ type: 'success', message: 'Privacy tuning completed!' });
      setResults(result);
      onTuneSuccess(result);
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Privacy tuning failed',
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2>Auto-Tune Privacy Parameters</h2>

      {!uploadedFile && (
        <div className="status info">
          Please upload a file in the Upload Data tab first.
        </div>
      )}

      <div className="input-group">
        <label>Model Type</label>
        <select value={modelType} onChange={(e) => setModelType(e.target.value)}>
          <option value="tabular">Tabular</option>
          <option value="time-series">Time-Series</option>
        </select>
      </div>

      <div className="input-group">
        <label>Target Column (optional - will auto-detect if not provided)</label>
        <input
          type="text"
          value={targetColumn}
          onChange={(e) => setTargetColumn(e.target.value)}
          placeholder="e.g., target, label, y"
        />
      </div>

      {status && (
        <div className={`status ${status.type}`}>
          {status.message}
        </div>
      )}

      {results && (
        <div className="status success">
          <h3>Best Configuration</h3>
          <p><strong>Best Epsilon:</strong> {results.best_epsilon}</p>
          <p><strong>Accuracy:</strong> {(results.best_accuracy * 100).toFixed(2)}%</p>
          <p><strong>Privacy Score:</strong> {results.best_privacy_score_display || (results.best_privacy_score * 100).toFixed(2) + '%'}</p>
          <p><strong>Statistical Similarity:</strong> {(results.best_statistical_similarity * 100).toFixed(2)}%</p>
        </div>
      )}

      <button
        className="button"
        onClick={handleTune}
        disabled={loading || !uploadedFile}
      >
        {loading ? 'Tuning...' : 'Auto-Tune Privacy'}
      </button>
    </div>
  );
};

export default PrivacyTuneSection;



