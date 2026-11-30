import { useEffect, useRef, useState } from "react";
import {
  checkApiHealth,
  getAnalysisJob,
  submitAnalysis,
} from "./services/api";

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


const POLL_INTERVAL_MS = 2500;
const MAX_POLLS = 300;
const HEALTH_CHECK_TIMEOUT_MS = 65000;
// ~60 seconds of retries while a free Render service wakes or restarts.
const MAX_TRANSIENT_POLL_FAILURES = 24;


function delay(milliseconds) {
  return new Promise((resolve) => setTimeout(resolve, milliseconds));
}


function App() {
  const [repoUrl, setRepoUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [analysisData, setAnalysisData] = useState(null);
  const [error, setError] = useState("");
  const [progress, setProgress] = useState("");
  const [backendOnline, setBackendOnline] = useState(null);

  const activePoll = useRef(null);

  useEffect(() => {
    let mounted = true;

    checkApiHealth(HEALTH_CHECK_TIMEOUT_MS)
      .then(() => {
        if (mounted) setBackendOnline(true);
      })
      .catch(() => {
        if (mounted) setBackendOnline(false);
      });

    return () => {
      mounted = false;
    };
  }, []);

  useEffect(() => {
    return () => {
      if (activePoll.current) activePoll.current.cancelled = true;
    };
  }, []);

  const handleAnalyze = async () => {
    const url = repoUrl.trim();

    if (!url) {
      setError("Please enter a GitHub repository URL.");
      return;
    }

    setLoading(true);
    setError("");
    setAnalysisData(null);
    setProgress("Submitting analysis...");

    const controller = { cancelled: false };
    activePoll.current = controller;

    let transientFailures = 0;

    try {
      const submission = await submitAnalysis(url);
      setBackendOnline(true);

      for (let attempt = 0; attempt < MAX_POLLS; attempt++) {
        if (controller.cancelled) return;

        await delay(POLL_INTERVAL_MS);

        if (controller.cancelled) return;

        let job;
        try {
          job = await getAnalysisJob(submission.job_id);
          transientFailures = 0;
        } catch (pollError) {
          const status = pollError.response?.status;
          const transient =
            !pollError.response || (status >= 500 && status < 600);

          if (!transient) throw pollError;

          transientFailures += 1;
          if (transientFailures >= MAX_TRANSIENT_POLL_FAILURES) {
            throw pollError;
          }

          setProgress("Backend is waking up...");
          continue;
        }

        setProgress(
          `${job.stage || "queued"} (${job.progress || 0}%)`
        );

        if (job.status === "completed") {
          setAnalysisData(job.result);
          return;
        }

        if (job.status === "failed") {
          setError(
            job.error || "Analysis failed. Please try again."
          );
          return;
        }
      }

      setError("Analysis timed out. Please try again.");

    } catch (err) {
      if (controller.cancelled) return;

      const detail = err.response?.data?.detail;
      const serverMessage =
        typeof detail === "string" && detail ? detail : null;

      if (!err.response || transientFailures >= MAX_TRANSIENT_POLL_FAILURES) {
        setBackendOnline(false);
        setError(
          "Backend is not reachable. It may be waking up; try again in a moment."
        );
      } else if (err.response.status === 400) {
        setError("Invalid GitHub repository URL.");
      } else if (err.response.status === 429) {
        // Show the real reason: rate limit vs full queue are different.
        setError(
          serverMessage || "Too many requests. Try again shortly."
        );
      } else if (err.response.status === 503) {
        setError(serverMessage || "Database is not ready. Try again shortly.");
      } else {
        setError(
          "Something went wrong while analyzing the repository."
        );
      }

    } finally {
      if (!controller.cancelled) {
        setLoading(false);
        setProgress("");
        activePoll.current = null;
      }
    }
  };

  return (
    <main className="app">

      {/* Header */}
      <header className="app-header">
        <h1>GitScan</h1>
        <p>GitHub Repository Quality & Analytics Platform</p>
      </header>

      {analysisData?.offline_demo && (
        <p className="offline-banner">
          Offline demo: showing bundled sample data instead of live GitHub results.
        </p>
      )}

      {backendOnline === false && (
        <p className="offline-banner">
          The analysis backend is offline or waking up. It can take about a minute after idle.
        </p>
      )}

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
            {progress || "Analyzing repository..."}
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
