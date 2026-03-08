/**
 * Main App Component
 *
 * Orchestrates the application flow between upload and result pages.
 */

import React, { useState, useEffect } from "react";
import { checkHealth } from "./api/api";
import UploadPage from "./components/UploadPage";
import ResultPage from "./components/ResultPage";
import "./App.css";

function App() {
  const [currentPage, setCurrentPage] = useState("upload");
  const [comparisonData, setComparisonData] = useState(null);
  const [healthStatus, setHealthStatus] = useState("checking");

  // Check backend health on mount
  useEffect(() => {
    checkBackendHealth();
  }, []);

  const checkBackendHealth = async () => {
    try {
      await checkHealth();
      setHealthStatus("healthy");
    } catch (error) {
      console.error("Backend health check failed:", error);
      setHealthStatus("error");
    }
  };

  const handleComparisonComplete = (data) => {
    setComparisonData(data);
    setCurrentPage("result");
  };

  const handleBackToUpload = () => {
    setCurrentPage("upload");
    setComparisonData(null);
  };

  return (
    <div className="app">
      {healthStatus === "error" && (
        <div className="health-warning">
          <strong>⚠ Warning:</strong> Could not connect to backend server. Make
          sure the Flask backend is running on{" "}
          <code>http://localhost:5000</code>
          <button
            onClick={checkBackendHealth}
            className="btn btn-sm btn-outline-warning ms-2"
          >
            Retry
          </button>
        </div>
      )}

      {currentPage === "upload" && (
        <UploadPage onComparisonComplete={handleComparisonComplete} />
      )}

      {currentPage === "result" && comparisonData && (
        <ResultPage
          comparisonData={comparisonData}
          onBack={handleBackToUpload}
        />
      )}

      <footer className="app-footer">
        <p>
          XML Comparison Tool v1.0.0 |
          <a href="#" target="_blank" rel="noopener noreferrer">
            {" "}
            GitHub
          </a>
        </p>
      </footer>
    </div>
  );
}

export default App;
