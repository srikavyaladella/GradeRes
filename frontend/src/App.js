import React, { useState } from "react";
import axios from "axios";
import "./styles/App.css";
import { CircularProgressbar, buildStyles } from "react-circular-progressbar";
import "react-circular-progressbar/dist/styles.css";
import { FaFileUpload, FaSearch } from "react-icons/fa"; // ✅ Icons

function App() {
  const [resumeFile, setResumeFile] = useState(null);
  const [jdFile, setJdFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async () => {
    if (!resumeFile) {
      alert("Please upload a resume file first");
      return;
    }

    const formData = new FormData();
    formData.append("resume", resumeFile);
    if (jdFile) formData.append("job_description", jdFile);

    setLoading(true);
    try {
      const res = await axios.post("http://127.0.0.1:5000/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(res.data);
    } catch (error) {
      console.error(error);
      alert("Error analyzing resume. Please check the backend logs.");
    } finally {
      setLoading(false);
    }
  };

  const getColor = (value) => {
    if (value < 50) return "#ff4d4d"; // red
    if (value < 75) return "#ffa500"; // orange
    return "#00cc66"; // green
  };

  const getBackgroundGradient = (value) => {
    if (value < 50) return "linear-gradient(135deg, #ffe6e6, #ffd6d6)";
    if (value < 75) return "linear-gradient(135deg, #fff3e0, #ffe0b2)";
    return "linear-gradient(135deg, #e0f7e9, #b2f0c0)";
  };

  const appStyle = {
    background: result
      ? getBackgroundGradient(result.score)
      : "linear-gradient(135deg, #dbeafe, #f3e8ff)",
    transition: "background 1s ease-in-out",
    minHeight: "100vh",
    padding: "40px 20px",
  };

  return (
    <div className="app-container" style={appStyle}>
      <h1 className="title"> Smart Resume Analyzer (AI + NLP)</h1>
      <p className="subtitle">
        Upload your resume and (optionally) a job description to get instant
        AI-powered insights and improvement tips.
      </p>

      {/* Upload Section */}
      <div className="upload-section">
        <div className="file-input">
          <label> Upload Resume (PDF, DOCX, TXT):</label>
          <div className="custom-upload">
            <FaFileUpload className="upload-icon" />
            <input
              type="file"
              accept=".pdf,.docx,.txt"
              onChange={(e) => setResumeFile(e.target.files[0])}
            />
          </div>
        </div>

        <div className="file-input">
          <label> Job Description (optional):</label>
          <div className="custom-upload">
            <FaFileUpload className="upload-icon" />
            <input
              type="file"
              accept=".pdf,.docx,.txt"
              onChange={(e) => setJdFile(e.target.files[0])}
            />
          </div>
        </div>

        <button className="analyze-btn" onClick={handleUpload} disabled={loading}>
          {loading ? (
            <>
              <FaSearch className="spin" /> Analyzing...
            </>
          ) : (
            <>
              <FaSearch /> Analyze Resume
            </>
          )}
        </button>
      </div>

      {/* Results */}
      {result && (
        <div className="result-card fadeIn">
          <h2> AI Analysis Results</h2>

          {/* Circular Score Meter */}
          <div className="score-circle">
            <CircularProgressbar
              value={result.score}
              text={`${result.score}%`}
              styles={buildStyles({
                textColor: "#222",
                pathColor: getColor(result.score),
                trailColor: "#ddd",
                textSize: "18px",
              })}
            />
          </div>

          <div className="info">
            <p><strong>Name:</strong> {result.name || "Not detected"}</p>
            <p><strong>Email:</strong> {result.email || "Not found"}</p>
            <p><strong>Experience:</strong> {result.experience || "Not found"}</p>
          </div>

          {/* Skills */}
          <div className="skills-section">
            <h3> Matched Skills</h3>
            <div className="skills-list">
              {result.skills?.length > 0 ? (
                result.skills.map((skill, idx) => (
                  <span key={idx} className="skill-tag matched">{skill}</span>
                ))
              ) : (
                <p>No skills detected</p>
              )}
            </div>

            {result.missing_skills?.length > 0 && (
              <>
                <h3> Missing Skills</h3>
                <div className="skills-list">
                  {result.missing_skills.map((skill, idx) => (
                    <span key={idx} className="skill-tag missing">{skill}</span>
                  ))}
                </div>
              </>
            )}
          </div>

          {/* Suggestions */}
          {result.suggestions && (
            <div className="suggestions">
              <h3> Suggestions</h3>
              <ul>
                {result.suggestions.map((tip, idx) => (
                  <li key={idx}>{tip}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default App;
