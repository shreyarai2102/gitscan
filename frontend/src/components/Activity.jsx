function Activity({ activity }) {
  return (
    <section className="activity-section">
      <h2>Activity</h2>

      <div className="activity-grid">
        <div className="activity-card">
          <span>📊 Total Commits</span>
          <strong>{activity?.total_commits ?? 0}</strong>
        </div>

        <div className="activity-card">
          <span>⚡ Latest Commit</span>
          <strong>{activity?.latest_commit || "No commit data"}</strong>
        </div>

        <div className="activity-card">
          <span>📅 Latest Commit Date</span>
          <strong>
            {activity?.latest_commit_date
              ? new Date(activity.latest_commit_date).toLocaleDateString()
              : "N/A"}
          </strong>
        </div>
      </div>
    </section>
  );
}

export default Activity;