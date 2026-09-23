function Score({ score }) {
  return (
    <section className="score-section">
      <h2>Repository Score</h2>

      <div className="score-card">
        <div className="overall-score">
          <span>Overall Score</span>

          <strong>
            {score?.overall_score ?? 0}/{score?.max_score ?? 100}
          </strong>

          <span>{score?.grade ?? "N/A"}</span>
        </div>

        <div className="score-grid">
          <div>
            <span>Activity</span>
            <strong>{score?.activity_score ?? 0}</strong>
          </div>

          <div>
            <span>Maintenance</span>
            <strong>{score?.maintenance_score ?? 0}</strong>
          </div>

          <div>
            <span>Documentation</span>
            <strong>{score?.documentation_score ?? 0}</strong>
          </div>

          <div>
            <span>Community</span>
            <strong>{score?.community_score ?? 0}</strong>
          </div>

          <div>
            <span>Collaboration</span>
            <strong>{score?.collaboration_score ?? 0}</strong>
          </div>

          <div>
            <span>Testing</span>
            <strong>{score?.testing_score ?? 0}</strong>
          </div>

          <div>
            <span>Security</span>
            <strong>{score?.security_score ?? 0}</strong>
          </div>
        </div>
      </div>
    </section>
  );
}

export default Score;