function PullRequests({ pullRequests }) {
  return (
    <section className="pull-requests-section">
      <h2>Pull Requests</h2>

      <div className="pull-requests-grid">
        <div className="pr-card">
          <span>🔀 Total Pull Requests</span>
          <strong>{pullRequests?.total_pull_requests ?? 0}</strong>
        </div>

        <div className="pr-card">
          <span>🟢 Open Pull Requests</span>
          <strong>{pullRequests?.open_pull_requests ?? 0}</strong>
        </div>

        <div className="pr-card">
          <span>⚪ Closed Pull Requests</span>
          <strong>{pullRequests?.closed_pull_requests ?? 0}</strong>
        </div>
      </div>
    </section>
  );
}

export default PullRequests;