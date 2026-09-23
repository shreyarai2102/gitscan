function RepositoryOverview() {
  return (
    <section className="repository-overview">
      <h2>Repository Overview</h2>

      <div className="overview-grid">

        <div className="info-card">
          <span>📦 Repository Name</span>
          <strong>GitScan</strong>
        </div>

        <div className="info-card">
          <span>👤 Owner</span>
          <strong>Shreya Rai</strong>
        </div>

        <div className="info-card">
          <span>📝 Description</span>
          <strong>GitHub Repository Analysis Platform</strong>
        </div>

        <div className="info-card">
          <span>⭐ Stars</span>
          <strong>128</strong>
        </div>

        <div className="info-card">
          <span>🍴 Forks</span>
          <strong>24</strong>
        </div>

        <div className="info-card">
          <span>🐛 Open Issues</span>
          <strong>12</strong>
        </div>

        <div className="info-card">
          <span>💻 Language</span>
          <strong>JavaScript</strong>
        </div>

        <div className="info-card">
          <span>📜 License</span>
          <strong>MIT</strong>
        </div>

        <div className="info-card">
          <span>🌿 Default Branch</span>
          <strong>main</strong>
        </div>

        <div className="info-card">
          <span>📅 Created Date</span>
          <strong>Jan 10, 2026</strong>
        </div>

        <div className="info-card">
          <span>🔄 Updated Date</span>
          <strong>Sep 22, 2026</strong>
        </div>

      </div>
    </section>
  );
}

export default RepositoryOverview;