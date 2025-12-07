import React, { useState } from "react";
import { uploadCsv } from "./api";

function App() {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    const selected = e.target.files?.[0];
    setFile(selected || null);
    setStatus("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setStatus("Please choose a CSV file first.");
      return;
    }

    setLoading(true);
    setStatus("Uploading...");
    try {
      const result = await uploadCsv(file);
      setStatus(
        `Uploaded successfully. Inserted ${result.rows_inserted} users. n8n trigger: ${result.n8n_trigger_status}`
      );
    } catch (err) {
      setStatus(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: "#f3f4f6",
        fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
      }}
    >
      <div
        style={{
          background: "white",
          padding: "2rem",
          borderRadius: "1rem",
          boxShadow: "0 10px 25px rgba(15, 23, 42, 0.15)",
          width: "100%",
          maxWidth: "480px",
        }}
      >
        <h1 style={{ fontSize: "1.5rem", marginBottom: "0.5rem", fontWeight: 700 }}>
          Loan Eligibility Engine
        </h1>
        <p style={{ marginBottom: "1.5rem", color: "#4b5563", fontSize: "0.95rem" }}>
          Upload a CSV file with user data to start the eligibility pipeline.
        </p>
        <form onSubmit={handleSubmit}>
          <label
            htmlFor="csv"
            style={{
              display: "block",
              marginBottom: "0.5rem",
              fontWeight: 500,
              fontSize: "0.9rem",
            }}
          >
            User CSV file
          </label>
          <input
            id="csv"
            type="file"
            accept=".csv,text/csv"
            onChange={handleFileChange}
            style={{
              display: "block",
              width: "100%",
              marginBottom: "1rem",
            }}
          />
          <button
            type="submit"
            disabled={loading}
            style={{
              width: "100%",
              padding: "0.75rem 1rem",
              borderRadius: "9999px",
              border: "none",
              background: loading ? "#9ca3af" : "#2563eb",
              color: "white",
              fontWeight: 600,
              cursor: loading ? "default" : "pointer",
            }}
          >
            {loading ? "Uploading..." : "Upload & Process"}
          </button>
        </form>
        {status && (
          <p
            style={{
              marginTop: "1rem",
              fontSize: "0.9rem",
              color: status.startsWith("Uploaded") ? "#15803d" : "#b91c1c",
            }}
          >
            {status}
          </p>
        )}
        <div style={{ marginTop: "1.5rem", fontSize: "0.8rem", color: "#6b7280" }}>
          <p>Expected CSV columns:</p>
          <code>
            user_id, email, monthly_income, credit_score, employment_status, age
          </code>
        </div>
      </div>
    </div>
  );
}

export default App;
