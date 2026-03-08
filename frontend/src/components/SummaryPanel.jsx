/**
 * Summary Panel Component
 *
 * Displays comparison summary statistics.
 */

import React from "react";
import "./SummaryPanel.css";

export default function SummaryPanel({ summary }) {
  if (!summary) {
    return null;
  }

  return (
    <div className="summary-panel">
      <h3 className="summary-title">Comparison Summary</h3>

      <div className="summary-grid">
        <div className="summary-stat added">
          <div className="stat-icon">
            <svg viewBox="0 0 24 24">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm5 11h-4v4h-2v-4H7v-2h4V7h2v4h4v2z" />
            </svg>
          </div>
          <div className="stat-content">
            <div className="stat-label">Added</div>
            <div className="stat-value">{summary.added}</div>
          </div>
        </div>

        <div className="summary-stat removed">
          <div className="stat-icon">
            <svg viewBox="0 0 24 24">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm5 11H7v-2h10v2z" />
            </svg>
          </div>
          <div className="stat-content">
            <div className="stat-label">Removed</div>
            <div className="stat-value">{summary.removed}</div>
          </div>
        </div>

        <div className="summary-stat modified">
          <div className="stat-icon">
            <svg viewBox="0 0 24 24">
              <path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25z" />
            </svg>
          </div>
          <div className="stat-content">
            <div className="stat-label">Modified</div>
            <div className="stat-value">{summary.modified}</div>
          </div>
        </div>
      </div>

      <div className="summary-footer">
        <div className="stat-total">
          <span>Total Changes:</span>
          <strong>{summary.added + summary.removed + summary.modified}</strong>
        </div>
      </div>
    </div>
  );
}
