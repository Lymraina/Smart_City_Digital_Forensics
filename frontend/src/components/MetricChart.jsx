import React from 'react';
import {
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
} from 'chart.js';
import { Line } from 'react-chartjs-2';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend);

function MetricChart({ title, rounds, datasets }) {
  const data = {
    labels: rounds,
    datasets,
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
      },
    },
  };

  return (
    <section className="card chart-card">
      <div className="card-header">
        <h3>{title}</h3>
      </div>
      <div className="chart-container">
        <Line data={data} options={options} />
      </div>
    </section>
  );
}

export default MetricChart;
