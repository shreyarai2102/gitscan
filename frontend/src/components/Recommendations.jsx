function Recommendations({ recommendations }) {
  if (!recommendations) {
    return null;
  }

  return (
    <section className="recommendations-section">
      <h2>Repository Recommendations</h2>

      <div className="recommendations-grid">
        <div className="recommendation-card">
          <h3>Strengths</h3>

          {recommendations.strengths?.length > 0 ? (
            <ul>
              {recommendations.strengths.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          ) : (
            <p>No strengths detected.</p>
          )}
        </div>

        <div className="recommendation-card">
          <h3>Weak Areas</h3>

          {recommendations.weak_areas?.length > 0 ? (
            <ul>
              {recommendations.weak_areas.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          ) : (
            <p>No major weak areas detected.</p>
          )}
        </div>

        <div className="recommendation-card">
          <h3>Recommendations</h3>

          {recommendations.recommendations?.length > 0 ? (
            <ul>
              {recommendations.recommendations.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          ) : (
            <p>No recommendations available.</p>
          )}
        </div>
      </div>
    </section>
  );
}

export default Recommendations;