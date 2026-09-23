function Recommendations({ recommendations }) {
  if (!recommendations) {
    return null;
  }

  const sections = [
    {
      title: "Strengths",
      items: recommendations.strengths,
      emptyText: "No strengths detected.",
    },
    {
      title: "Weak Areas",
      items: recommendations.weak_areas,
      emptyText: "No major weak areas detected.",
    },
    {
      title: "Recommendations",
      items: recommendations.recommendations,
      emptyText: "No recommendations available.",
    },
  ];

  return (
    <section className="recommendations-section">
      <div className="section-header">
        <div>
          <p className="section-label">INSIGHTS</p>
          <h2>Repository Recommendations</h2>
        </div>
      </div>

      <div className="recommendations-grid">
        {sections.map((section) => (
          <div className="recommendation-card" key={section.title}>
            <h3>{section.title}</h3>

            {section.items?.length > 0 ? (
              <ul>
                {section.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
            ) : (
              <p>{section.emptyText}</p>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}

export default Recommendations;