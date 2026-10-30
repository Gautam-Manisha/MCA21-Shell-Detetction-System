/**
 * API Service for MCA-21 Risk Intelligence System
 * Handles communication with the FastAPI backend.
 */

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

/**
 * Screen and analyze a company by its CIN.
 * @param {string} cin - Corporate Identification Number
 * @returns {Promise<object>} Screening report
 */
export async function analyzeCompany(cin) {
  const normalizedCin = String(cin || "").trim().toUpperCase();

  if (!normalizedCin) {
    throw new Error("Please enter a valid CIN.");
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ cin: normalizedCin }),
    });
  } catch (err) {
    throw new Error(
      `Cannot connect to backend server at ${API_BASE_URL}. Ensure FastAPI is running. (${err.message})`
    );
  }

  let data;
  try {
    data = await response.json();
  } catch {
    throw new Error("Server returned an invalid JSON response.");
  }

  if (!response.ok) {
    const errorMsg =
      typeof data?.detail === "string"
        ? data.detail
        : "Company analysis failed. Please try again.";
    throw new Error(errorMsg);
  }

  return data;
}

/**
 * Fetch corporate network graph for a given company CIN.
 * @param {string} cin - Corporate Identification Number
 * @returns {Promise<object>} Network graph data { cin, data_mode, nodes, edges, summary, errors, disclaimer }
 */
export async function getCompanyNetwork(cin) {
  const normalizedCin = String(cin || "").trim().toUpperCase();

  if (!normalizedCin) {
    throw new Error("A valid CIN is required to fetch the network graph.");
  }

  const encodedCin = encodeURIComponent(normalizedCin);
  let response;

  try {
    response = await fetch(`${API_BASE_URL}/api/companies/${encodedCin}/network`, {
      method: "GET",
      headers: {
        Accept: "application/json",
      },
    });
  } catch (err) {
    throw new Error(
      `Network service unavailable. Could not connect to ${API_BASE_URL}. (${err.message})`
    );
  }

  let data;
  try {
    data = await response.json();
  } catch {
    throw new Error("Network service returned an unparseable response.");
  }

  if (!response.ok) {
    if (response.status === 404) {
      throw new Error(
        data?.detail || `Company ${normalizedCin} was not found in the database.`
      );
    }
    throw new Error(
      data?.detail || `Failed to fetch network graph (HTTP ${response.status}).`
    );
  }

  return data;
}

export { API_BASE_URL };
