import React, { useState } from 'react';
import { getEvaluationMetrics } from '../services/api';

const EvaluationSection = ({ uploadedFile, syntheticFile, onEvaluateSuccess }) => {
  const [targetColumn, setTargetColumn] = useState('');
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState(null);
  const [metrics, setMetrics] = useState(null);

  const handleEvaluate = async () => {
    if (!uploadedFile || !syntheticFile) {
      setStatus({ type: 'error', message: 'Please upload a file and generate synthetic data first' });
      return;
    }

    setLoading(true);
    setStatus({ type: 'info', message: 'Calculating evaluation metrics...' });

    try {
      const result = await getEvaluationMetrics(
        uploadedFile.fileId,
        syntheticFile.fileId,
        targetColumn || null
      );

      setStatus({ type: 'success', message: 'Evaluation completed!' });
      setMetrics(result);
      onEvaluateSuccess(result);
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Evaluation failed',
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2>Evaluation Metrics</h2>

      {(!uploadedFile || !syntheticFile) && (
        <div className="status info">
          Please upload a file and generate synthetic data first.
        </div>
      )}

      <div className="input-group">
        <label>Target Column (optional - for accuracy calculation)</label>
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

      {metrics && (
        <div className="metrics-grid">
          {metrics.accuracy !== null && (
            <div className="metric-card">
              <h3>Accuracy</h3>
              <div className="value">{(metrics.accuracy * 100).toFixed(2)}%</div>
            </div>
          )}
          <div className="metric-card">
            <h3>Statistical Similarity</h3>
            <div className="value">{(metrics.statistical_similarity * 100).toFixed(2)}%</div>
          </div>
          <div className="metric-card">
            <h3>Privacy Score</h3>
            <div className="value">{metrics.privacy_score_display || (metrics.privacy_score * 100).toFixed(2) + '%'}</div>
          </div>
        </div>
      )}

      <button
        className="button"
        onClick={handleEvaluate}
        disabled={loading || !uploadedFile || !syntheticFile}
      >
        {loading ? 'Evaluating...' : 'Evaluate Synthetic Data'}
      </button>
    </div>
  );
};

export default EvaluationSection;



