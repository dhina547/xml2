/**
 * API Client
 *
 * Handles all communication with the Flask backend.
 */

import axios from "axios";

const API_BASE_URL =
  process.env.REACT_APP_API_URL || "http://localhost:5000/api";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5 minutes
});

/**
 * Health check endpoint
 */
export const checkHealth = async () => {
  try {
    const response = await api.get("/health");
    return response.data;
  } catch (error) {
    throw new Error(`Health check failed: ${error.message}`);
  }
};

/**
 * Upload and compare two XML files
 *
 * @param {File} file1 - First XML file
 * @param {File} file2 - Second XML file
 * @returns {Promise<Object>} Comparison results
 */
export const compareXMLFiles = async (file1, file2) => {
  try {
    const formData = new FormData();
    formData.append("file1", file1);
    formData.append("file2", file2);

    const response = await api.post("/compare", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });

    if (!response.data.success) {
      throw new Error(response.data.error);
    }

    return response.data.data;
  } catch (error) {
    if (error.response) {
      throw new Error(error.response.data.error || "Comparison failed");
    }
    throw new Error(`Comparison failed: ${error.message}`);
  }
};

/**
 * Retrieve previously computed comparison
 *
 * @param {string} resultId - ID of comparison result
 * @returns {Promise<Object>} Comparison results
 */
export const getComparison = async (resultId) => {
  try {
    const response = await api.get(`/comparison/${resultId}`);

    if (!response.data.success) {
      throw new Error(response.data.error);
    }

    return response.data.data;
  } catch (error) {
    if (error.response) {
      throw new Error(
        error.response.data.error || "Failed to retrieve comparison",
      );
    }
    throw new Error(`Failed to retrieve comparison: ${error.message}`);
  }
};

/**
 * Download comparison report
 *
 * @param {string} resultId - ID of comparison result
 * @param {string} format - 'json' or 'txt'
 */
export const downloadReport = async (resultId, format = "json") => {
  try {
    const response = await api.get(`/report/${resultId}`, {
      params: { format },
      responseType: "blob",
    });

    // Create blob link to download
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute(
      "download",
      `diff_report.${format === "json" ? "json" : "txt"}`,
    );
    document.body.appendChild(link);
    link.click();
    link.parentNode.removeChild(link);
  } catch (error) {
    if (error.response) {
      throw new Error(error.response.data.error || "Download failed");
    }
    throw new Error(`Download failed: ${error.message}`);
  }
};

/**
 * Clear comparison result from server
 *
 * @param {string} resultId - ID of comparison result
 */
export const clearResult = async (resultId) => {
  try {
    const response = await api.delete(`/clear/${resultId}`);
    return response.data;
  } catch (error) {
    throw new Error(`Failed to clear result: ${error.message}`);
  }
};

export default api;
