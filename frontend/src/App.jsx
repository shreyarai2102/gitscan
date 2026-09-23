import { useState } from "react";
import { analyzeRepository } from "./services/api";

import RepositoryOverview from "./components/RepositoryOverview";
import Activity from "./components/Activity";
import Issues from "./components/Issues";
import IssueChart from "./charts/IssueChart";
import PullRequests from "./components/PullRequests";
import PullRequestChart from "./charts/PullRequestChart";

import "./App.css";

function App() {
  const [repoUrl, setRepoUrl] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAnalyze = async () => {
    if (!repoUrl.trim()) {
      return;
    }

    setLoading(true);

    try {
      const data = await analyzeRepository(repoUrl);
      console.log("Analysis Result:", data);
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
        <label htmlFor="repo-url">Analyze GitHub Repository URL</label>

        <div className="search-box">
          <input
            id="repo-url"
            type="text"
            placeholder="https://github.com/owner/repository"
            value={repoUrl}
            onChange={(e) => setRepoUrl(e.target.value)}
          />

          <button type="button" onClick={handleAnalyze} disabled={loading}>
            {loading ? "Analyzing..." : "Analyze Repository"}
          </button>
        </div>

        {loading && <p className="loading-message">Analyzing repository...</p>}
      </section>

      <RepositoryOverview />

      <Activity />

      <Issues />

      <IssueChart />

      <PullRequests />

      <PullRequestChart />
      <footer className="app-footer">
        <div className="footer-line"></div>

        <p>GitScan • GitHub Repository Intelligence Dashboard</p>

        <span>Built with React & Recharts</span>
      </footer>
    </main>
  );
}

export default App;
