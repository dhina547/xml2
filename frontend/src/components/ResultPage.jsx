/**
 * Result Page Component
 *
 * Displays comparison results with side-by-side diff viewer.
 * Uses react-diff-viewer for visual comparison.
 */

import React, { useState } from "react";
import ReactDiffViewer from "react-diff-viewer";
import { downloadReport } from "../api/api";
import SummaryPanel from "./SummaryPanel";
import "./ResultPage.css";

export default function ResultPage({ comparisonData, onBack }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [showDetails, setShowDetails] = useState(false);

  const handleDownload = async (format) => {
    setLoading(true);
    setError("");

    try {
      // Generate a simple report from the data
      if (format === "json") {
        const reportData = {
          summary: comparisonData.summary,
          differences: comparisonData.differences,
        };

        const element = document.createElement("a");
        element.setAttribute(
          "href",
          "data:text/plain;charset=utf-8," +
            encodeURIComponent(JSON.stringify(reportData, null, 2)),
        );
        element.setAttribute("download", "diff_report.json");
        element.style.display = "none";
        document.body.appendChild(element);
        element.click();
        document.body.removeChild(element);
      } else if (format === "txt") {
        let reportText = "XML COMPARISON REPORT\n";
        reportText += "=".repeat(80) + "\n\n";
        reportText += "SUMMARY\n";
        reportText += "-".repeat(80) + "\n";
        reportText += `Added:    ${comparisonData.summary.added}\n`;
        reportText += `Removed:  ${comparisonData.summary.removed}\n`;
        reportText += `Modified: ${comparisonData.summary.modified}\n\n`;
        reportText += "DIFFERENCES\n";
        reportText += "-".repeat(80) + "\n\n";

        if (comparisonData.differences.length > 0) {
          comparisonData.differences.forEach((diff, index) => {
            reportText += `${index + 1}. ${diff.type.toUpperCase()}\n`;
            reportText += `   Path: ${diff.path}\n`;
            if (diff.old_value) {
              reportText += `   Old:  ${diff.old_value}\n`;
            }
            if (diff.new_value) {
              reportText += `   New:  ${diff.new_value}\n`;
            }
            if (diff.change) {
              reportText += `   Note: ${diff.change}\n`;
            }
            reportText += "\n";
          });
        } else {
          reportText += "No differences found.\n";
        }

        const element = document.createElement("a");
        element.setAttribute(
          "href",
          "data:text/plain;charset=utf-8," + encodeURIComponent(reportText),
        );
        element.setAttribute("download", "diff_report.txt");
        element.style.display = "none";
        document.body.appendChild(element);
        element.click();
        document.body.removeChild(element);
      }
    } catch (err) {
      setError(`Download failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="result-container">
      <div className="result-header">
        <button onClick={onBack} className="btn btn-outline-primary btn-sm">
          ← Back to Upload
        </button>
        <h1>Comparison Results</h1>
        <div className="result-actions">
          <button
            onClick={() => handleDownload("json")}
            disabled={loading}
            className="btn btn-outline-secondary btn-sm"
            title="Download as JSON"
          >
            📥 JSON Report
          </button>
          <button
            onClick={() => handleDownload("txt")}
            disabled={loading}
            className="btn btn-outline-secondary btn-sm"
            title="Download as Text"
          >
            📥 TXT Report
          </button>
        </div>
      </div>

      {error && (
        <div className="alert alert-danger alert-dismissible" role="alert">
          {error}
          <button
            type="button"
            className="btn-close"
            onClick={() => setError("")}
            aria-label="Close"
          ></button>
        </div>
      )}

      <SummaryPanel summary={comparisonData.summary} />

      <div className="diff-container">
        <h3 className="diff-title">Side-by-Side Comparison</h3>
        <ReactDiffViewer
          oldValue={comparisonData.original_xml}
          newValue={comparisonData.modified_xml}
          splitView={true}
          leftTitle="Original XML"
          rightTitle="Modified XML"
          hideLineNumbers={false}
          showDiffOnly={false}
          /* Highlight changed text (modified/added/removed) in yellow
             on both sides while keeping line backgrounds green/red */
          styles={{
            variables: {
              light: {
                wordAddedBackground: "#fff8b3",
                wordRemovedBackground: "#fff8b3",
              },
            },
          }}
        />
      </div>

      <div className="details-container">
        <button
          onClick={() => setShowDetails(!showDetails)}
          className="btn btn-outline-info btn-sm"
        >
          {showDetails ? "▼" : "▶"} Detailed Differences (
          {comparisonData.differences.length})
        </button>

        {showDetails && comparisonData.differences.length > 0 && (
          <div className="differences-list">
            <table className="table">
              <thead>
                <tr>
                  <th>Type</th>
                  <th>Path</th>
                  <th>Details</th>
                </tr>
              </thead>
              <tbody>
                {comparisonData.differences.map((diff, index) => (
                  <tr key={index} className={`diff-row diff-${diff.type}`}>
                    <td>
                      <span
                        className={`badge bg-${getDiffBadgeClass(diff.type)}`}
                      >
                        {diff.type.toUpperCase()}
                      </span>
                    </td>
                    <td className="path-cell">{diff.path}</td>
                    <td className="details-cell">
                      {diff.old_value && (
                        <div>
                          <strong>Old:</strong> {String(diff.old_value)}
                        </div>
                      )}
                      {diff.new_value && (
                        <div>
                          <strong>New:</strong> {String(diff.new_value)}
                        </div>
                      )}
                      {diff.change && (
                        <div>
                          <em>{diff.change}</em>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {showDetails && comparisonData.differences.length === 0 && (
          <div className="alert alert-info">
            No differences found between the files.
          </div>
        )}
      </div>
    </div>
  );
}

function getDiffBadgeClass(type) {
  switch (type) {
    case "added":
      return "success";
    case "removed":
      return "danger";
    case "modified":
      return "warning";
    default:
      return "secondary";
  }
}
