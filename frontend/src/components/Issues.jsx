function Issues({ issues }) {
  return (
    <section className="issues-section">
      <h2>Issues</h2>

      <div className="issues-grid">
        <div className="issue-card">
          <span>🐛 Total Issues</span>
          <strong>{issues?.total_issues ?? 0}</strong>
        </div>

        <div className="issue-card">
          <span>🟢 Open Issues</span>
          <strong>{issues?.open_issues ?? 0}</strong>
        </div>

        <div className="issue-card">
          <span>⚪ Closed Issues</span>
          <strong>{issues?.closed_issues ?? 0}</strong>
        </div>
      </div>
    </section>
  );
}

export default Issues;