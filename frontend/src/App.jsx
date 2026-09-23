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
import "./App.css";

function App() {
  const [repoUrl, setRepoUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [analysisData, setAnalysisData] = useState(null);

  const handleAnalyze = async () => {
    if (!repoUrl.trim()) {
      return;
    }

    setLoading(true);

    try {
      const data = await analyzeRepository(repoUrl);

      console.log("Analysis Result:", data);

      setAnalysisData(data);
    } catch (error) {
      console.error("Analysis Error:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="app">
      <header className="app-header">
        <h1>GitScan</h1>
        <p>GitHub Repository Intelligence Dashboard</p>
      </header>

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
            Analyzing repository...
          </p>
        )}
      </section>

      {analysisData && (
        <>
          <RepositoryOverview
            repository={analysisData.repository}
          />
          <Score score={analysisData.analysis.score} />
          <Activity
            activity={analysisData.analysis.activity}
          />
           <RepositoryDetails
              contributors={analysisData.analysis.contributors}
              documentation={analysisData.analysis.documentation}
              testing={analysisData.analysis.testing}
              security={analysisData.analysis.security}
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

      <footer className="app-footer">
        <div className="footer-line"></div>

        <p>
          GitScan • GitHub Repository Intelligence Dashboard
        </p>

        <span>Built with React & Recharts</span>
      </footer>
    </main>
  );
}

export default App;