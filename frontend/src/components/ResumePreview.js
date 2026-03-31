import React from "react";
import { CircularProgressbar, buildStyles } from "react-circular-progressbar";
import "react-circular-progressbar/dist/styles.css";
import "../styles/ResumePreview.css";

const ResumePreview = ({ analysis }) => {
  if (!analysis) return null;

  const {
    name,
    email,
    skills = [],
    missing_skills = [],
    experience,
    score,
    suggestions = [],
  } = analysis;

  const getColor = (value) => {
    if (value < 40) return "#ff4d4d"; // red
    if (value < 70) return "#ffa500"; // orange
    return "#00c853"; // green
  };

  return (
    <div className="resume-preview-container">
      <h2 className="header">📊 Resume Analysis Result</h2>

      <div className="score-card">
        <div className="circle-meter">
          <CircularProgressbar
            value={score}
            text={`${score}%`}
            styles={buildStyles({
              textColor: "#333",
              pathColor: getColor(score),
              trailColor: "#eee",
              textSize: "20px",
            })}
          />
        </div>
        <h3>Resume Score</h3>
      </div>

      <div className="info-card">
        <p><strong>Name:</strong> {name}</p>
        <p><strong>Email:</strong> {email}</p>
        <p><strong>Experience:</strong> {experience}</p>
      </div>

      <div className="skills-section">
        <h3>✅ Skills Found</h3>
        <div className="skills-list">
          {skills.map((skill, i) => (
            <span key={i} className="skill-chip found">
              {skill}
            </span>
          ))}
        </div>

        {missing_skills.length > 0 && (
          <>
            <h3>❌ Missing Skills</h3>
            <div className="skills-list">
              {missing_skills.map((skill, i) => (
                <span key={i} className="skill-chip missing">
                  {skill}
                </span>
              ))}
            </div>
          </>
        )}
      </div>

      <div className="suggestions-section">
        <h3>💡 Suggestions</h3>
        {suggestions.length ? (
          <ul>
            {suggestions.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ul>
        ) : (
          <p>No major improvements suggested 🎯</p>
        )}
      </div>
    </div>
  );
};

export default ResumePreview;
