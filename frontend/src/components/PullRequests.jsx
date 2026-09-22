function PullRequests() {
  return (
    <section className="pull-requests-section">
      <h2>Pull Requests</h2>

      <div className="pull-requests-grid">

        <div className="pr-card">
          <span>🔀 Total Pull Requests</span>
          <strong>15</strong>
        </div>

        <div className="pr-card">
          <span>🟢 Open Pull Requests</span>
          <strong>6</strong>
        </div>

        <div className="pr-card">
          <span>⚪ Closed Pull Requests</span>
          <strong>9</strong>
        </div>

      </div>
    </section>
  );
}

export default PullRequests;