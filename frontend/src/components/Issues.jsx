function Issues() {
  return (
    <section className="issues-section">
      <h2>Issues</h2>

      <div className="issues-grid">

        <div className="issue-card">
          <span>🐛 Total Issues</span>
          <strong>20</strong>
        </div>

        <div className="issue-card">
          <span>🟢 Open Issues</span>
          <strong>12</strong>
        </div>

        <div className="issue-card">
          <span>⚪ Closed Issues</span>
          <strong>8</strong>
        </div>

      </div>
    </section>
  );
}

export default Issues;