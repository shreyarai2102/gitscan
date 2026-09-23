function RepositoryOverview({ repository }) {
  return (
    <section className="repository-overview">
      <h2>Repository Overview</h2>

      <div className="overview-grid">
        <div className="info-card">
          <span>📦 Repository Name</span>
          <strong>{repository?.name || "N/A"}</strong>
        </div>

        <div className="info-card">
          <span>👤 Owner</span>
          <strong>{repository?.owner || "N/A"}</strong>
        </div>

        <div className="info-card">
          <span>📝 Description</span>
          <strong>{repository?.description || "No description"}</strong>
        </div>

        <div className="info-card">
          <span>⭐ Stars</span>
          <strong>{repository?.stars ?? 0}</strong>
        </div>

        <div className="info-card">
          <span>🍴 Forks</span>
          <strong>{repository?.forks ?? 0}</strong>
        </div>

        <div className="info-card">
          <span>🐛 Open Issues</span>
          <strong>{repository?.open_issues ?? 0}</strong>
        </div>

        <div className="info-card">
          <span>💻 Language</span>
          <strong>{repository?.language || "N/A"}</strong>
        </div>

        <div className="info-card">
          <span>📜 License</span>
          <strong>{repository?.license || "No license detected"}</strong>
        </div>

        <div className="info-card">
          <span>🌿 Default Branch</span>
          <strong>{repository?.default_branch || "N/A"}</strong>
        </div>

        <div className="info-card">
          <span>📅 Created Date</span>
          <strong>
            {repository?.created_at
              ? new Date(repository.created_at).toLocaleDateString()
              : "N/A"}
          </strong>
        </div>

        <div className="info-card">
          <span>🔄 Updated Date</span>
          <strong>
            {repository?.updated_at
              ? new Date(repository.updated_at).toLocaleDateString()
              : "N/A"}
          </strong>
        </div>
      </div>
    </section>
  );
}

export default RepositoryOverview;