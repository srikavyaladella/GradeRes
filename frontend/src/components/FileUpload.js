import React, { useState } from "react";
import axios from "axios";
import AnalysisResult from "./AnalysisResult";
import "../styles/App.css";

function FileUpload() {
  const [resume, setResume] = useState(null);
  const [jobDescription, setJobDescription] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async () => {
    if (!resume) {
      alert("Please upload a resume!");
      return;
    }

    const formData = new FormData();
    formData.append("file", resume);
    if (jobDescription) formData.append("jd", jobDescription);

    setLoading(true);
    try {
      const response = await axios.post("http://127.0.0.1:5000/upload", formData);
      setResult(response.data);
    } catch (error) {
      console.error("Upload failed:", error);
      alert("Error analyzing resume");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="upload-container">
      <h2>📄 Smart Resume Analyzer</h2>

      <div className="upload-inputs">
        <label>Resume (PDF/DOCX/TXT):</label>
        <input type="file" onChange={(e) => setResume(e.target.files[0])} />

        <label>Job Description (Optional):</label>
        <input type="file" onChange={(e) => setJobDescription(e.target.files[0])} />

        <button onClick={handleUpload} disabled={loading}>
          {loading ? "Analyzing..." : "Upload & Analyze"}
        </button>
      </div>

      {result && <AnalysisResult data={result} />}
    </div>
  );
}

export default FileUpload;
