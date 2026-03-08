/**
 * Upload Page Component
 *
 * Allows users to upload two XML files and initiate comparison.
 */

import React, { useState } from "react";
import { compareXMLFiles } from "../api/api";
import "./UploadPage.css";

export default function UploadPage({ onComparisonComplete }) {
  const [file1, setFile1] = useState(null);
  const [file2, setFile2] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [fileName1, setFileName1] = useState("");
  const [fileName2, setFileName2] = useState("");

  const handleFileChange = (e, setFile, setFileName) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      if (selectedFile.name.endsWith(".xml")) {
        setFile(selectedFile);
        setFileName(selectedFile.name);
        setError("");
      } else {
        setError("Please select valid XML files only");
        setFile(null);
        setFileName("");
      }
    }
  };

  const handleCompare = async () => {
    if (!file1 || !file2) {
      setError("Please select both XML files");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const result = await compareXMLFiles(file1, file2);
      onComparisonComplete(result);
    } catch (err) {
      setError(err.message || "Failed to compare XML files");
      setLoading(false);
    }
  };

  return (
    <div className="upload-container">
      <div className="upload-card">
        <h1 className="upload-title">XML Comparison Tool</h1>
        <p className="upload-subtitle">
          Upload two XML files to compare their structure and content
        </p>

        <div className="upload-form">
          <div className="upload-section">
            <label htmlFor="file1-input" className="upload-label">
              <span className="file-number">1</span> Original XML File
            </label>
            <div className="file-input-wrapper">
              <input
                id="file1-input"
                type="file"
                accept=".xml"
                onChange={(e) => handleFileChange(e, setFile1, setFileName1)}
                className="file-input"
                disabled={loading}
              />
              <div
                className="file-input-label"
                onClick={() =>
                  !loading &&
                  document.getElementById("file1-input") &&
                  document.getElementById("file1-input").click()
                }
              >
                <svg className="upload-icon" viewBox="0 0 24 24">
                  <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z" />
                </svg>
                <span>{fileName1 || "Click to upload or drag file"}</span>
              </div>
            </div>
          </div>

          <div className="upload-section">
            <label htmlFor="file2-input" className="upload-label">
              <span className="file-number">2</span> Modified XML File
            </label>
            <div className="file-input-wrapper">
              <input
                id="file2-input"
                type="file"
                accept=".xml"
                onChange={(e) => handleFileChange(e, setFile2, setFileName2)}
                className="file-input"
                disabled={loading}
              />
              <div
                className="file-input-label"
                onClick={() =>
                  !loading &&
                  document.getElementById("file2-input") &&
                  document.getElementById("file2-input").click()
                }
              >
                <svg className="upload-icon" viewBox="0 0 24 24">
                  <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z" />
                </svg>
                <span>{fileName2 || "Click to upload or drag file"}</span>
              </div>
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

          <button
            onClick={handleCompare}
            disabled={!file1 || !file2 || loading}
            className="btn btn-primary btn-lg btn-compare"
          >
            {loading ? (
              <>
                <span
                  className="spinner-border spinner-border-sm me-2"
                  role="status"
                >
                  <span className="visually-hidden">Loading...</span>
                </span>
                Comparing...
              </>
            ) : (
              "Compare Files"
            )}
          </button>
        </div>

        <div className="features">
          <h5>Features</h5>
          <ul>
            <li>✓ Supports large XML files (100,000+ lines)</li>
            <li>✓ Deep structural comparison</li>
            <li>✓ Fast streaming parsing</li>
            <li>✓ Side-by-side diff view</li>
            <li>✓ Download comparison reports</li>
          </ul>
        </div>
      </div>
    </div>
  );
}
