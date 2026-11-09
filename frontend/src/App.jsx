
import { useState } from "react";
import { analyzeRepository } from "./services/api";

import Score from "./components/Score";
import RepositoryOverview from "./components/RepositoryOverview";
import Activity from "./components/Activity";
import Issues from "./components/Issues";
import IssueChart from "./charts/IssueChart";
import PullRequests from "./components/PullRequests";
import PullRequestChart from "./charts/PullRequestChart";
import RepositoryDetails from "./components/RepositoryDetails";
import Recommendations from "./components/Recommendations";

import "./App.css";

function App() {
  const [repoUrl, setRepoUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [analysisData, setAnalysisData] = useState(null);
  const [error, setError] = useState("");

  const handleAnalyze = async () => {
    if (!repoUrl.trim()) {
      setError("Please enter a GitHub repository URL.");
      return;
    }

    setLoading(true);
    setError("");
    setAnalysisData(null);

    try {
      const data = await analyzeRepository(repoUrl.trim());

      console.log("Analysis Result:", data);
      setAnalysisData(data);

    } catch (error) {
      console.error("Analysis Error:", error);

      if (error.response?.status === 400) {
        setError("Invalid GitHub repository URL.");
      } else if (error.response?.status === 404) {
        setError("Repository not found.");
      } else if (error.response?.status === 429) {
        setError(
          "GitHub API rate limit exceeded. Please try again later."
        );
      } else if (error.response?.status === 502) {
        setError(
          "GitHub or analysis service is temporarily unavailable."
        );
      } else if (error.response?.status === 500) {
        setError(
          "Database error occurred while saving analysis."
        );
      } else {
        setError(
          "Something went wrong while analyzing the repository."
        );
      }

    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="app">

      {/* Header */}
      <header className="app-header">
        <h1>GitScan</h1>
        <p>GitHub Repository Quality & Analytics Platform</p>
      </header>

      {/* Repository Search */}
      <section className="search-section">
        <label htmlFor="repo-url">
          Analyze GitHub Repository URL
        </label>

        <div className="search-box">
          <input
            id="repo-url"
            type="text"
            placeholder="https://github.com/owner/repository"
            value={repoUrl}
            onChange={(e) => setRepoUrl(e.target.value)}
            disabled={loading}
          />

          <button
            type="button"
            onClick={handleAnalyze}
            disabled={loading}
          >
            {loading ? "Analyzing..." : "Analyze Repository"}
          </button>
        </div>

        {loading && (
          <p className="loading-message">
            Analyzing repository. Please wait...
          </p>
        )}

        {error && (
          <p className="error-message">
            {error}
          </p>
        )}
      </section>

      {/* Analysis Dashboard */}
      {analysisData && (
        <>
          <RepositoryOverview
            repository={analysisData.repository}
          />

          <Score
            score={analysisData.analysis.score}
          />

          <Activity
            activity={analysisData.analysis.activity}
          />

          <RepositoryDetails
            contributors={analysisData.analysis.contributors}
            documentation={analysisData.analysis.documentation}
            testing={analysisData.analysis.testing}
            security={analysisData.analysis.security}
          />

          <Recommendations
            recommendations={analysisData.analysis.recommendations}
          />

          <Issues
            issues={analysisData.analysis.issues}
          />

          <IssueChart
            issues={analysisData.analysis.issues}
          />

          <PullRequests
            pullRequests={analysisData.analysis.pull_requests}
          />

          <PullRequestChart
            pullRequests={analysisData.analysis.pull_requests}
          />
        </>
      )}

      {/* Footer */}
      <footer className="app-footer">
        <div className="footer-line"></div>

        <h1>GITSCAN</h1>

        <p>
          GitHub Repository Quality & Analytics Platform
        </p>

        <span>Built with React & Recharts</span>

        <p className="team-title">Project Team</p>

        <div className="team-members">
          <span>Shreya Rai</span>
          <span>Karman Kaur Nayyar</span>
          <span>Anju</span>
          <span>Harleen Kaur</span>
        </div>
      </footer>

    </main>
  );
}

export default App;
