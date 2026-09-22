function Activity() {
  return (
    <section className="activity-section">
      <h2>Activity</h2>

      <div className="activity-grid">

        <div className="activity-card">
          <span>📊 Total Commits</span>
          <strong>245</strong>
        </div>

        <div className="activity-card">
          <span>⚡ Latest Commit</span>
          <strong>Fix dashboard UI</strong>
        </div>

        <div className="activity-card">
          <span>📅 Latest Commit Date</span>
          <strong>Sep 22, 2026</strong>
        </div>

      </div>
    </section>
  );
}

export default Activity;