import React from 'react';
import MetricChart from '../components/MetricChart';

function ModelMetrics({ metrics }) {
  const rounds = metrics.round_history ?? [];

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <p className="eyebrow">Evaluation</p>
          <h2>Model Metrics</h2>
        </div>
      </div>

      <div className="chart-grid">
        <MetricChart
          title="Accuracy vs Communication Round"
          rounds={rounds}
          datasets={[
            {
              label: 'Accuracy',
              data: metrics.accuracy_history ?? [],
              borderColor: '#2563eb',
              backgroundColor: 'rgba(37, 99, 235, 0.2)',
            },
          ]}
        />
        <MetricChart
          title="Precision, Recall and F1"
          rounds={rounds}
          datasets={[
            {
              label: 'Precision',
              data: metrics.precision_history ?? [],
              borderColor: '#10b981',
              backgroundColor: 'rgba(16, 185, 129, 0.2)',
            },
            {
              label: 'Recall',
              data: metrics.recall_history ?? [],
              borderColor: '#f59e0b',
              backgroundColor: 'rgba(245, 158, 11, 0.2)',
            },
            {
              label: 'F1 Score',
              data: metrics.f1_history ?? [],
              borderColor: '#ef4444',
              backgroundColor: 'rgba(239, 68, 68, 0.2)',
            },
          ]}
        />
      </div>

      <section className="card summary-card">
        <h3>Final Metrics</h3>
        <div className="metric-strip">
          <span>Accuracy: {metrics.accuracy}%</span>
          <span>Precision: {metrics.precision}%</span>
          <span>Recall: {metrics.recall}%</span>
          <span>F1 Score: {metrics.f1_score}%</span>
        </div>
      </section>
    </div>
  );
}

export default ModelMetrics;
