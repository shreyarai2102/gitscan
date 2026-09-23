function RepositoryDetails({
  contributors,
  documentation,
  testing,
  security,
}) {
  return (
    <section className="repository-details">
      <h2>Repository Analysis</h2>

      <div className="details-grid">
        <div className="detail-card">
          <h3>Contributors</h3>
          <p>
            Total Contributors:{" "}
            <strong>{contributors?.total_contributors ?? 0}</strong>
          </p>
        </div>

        <div className="detail-card">
          <h3>Documentation</h3>
          <p>
            README:{" "}
            <strong>
              {documentation?.readme_present ? "Present" : "Missing"}
            </strong>
          </p>
          <p>
            Documentation Score:{" "}
            <strong>{documentation?.documentation_score ?? 0}</strong>
          </p>
        </div>

        <div className="detail-card">
          <h3>Testing</h3>
          <p>
            Testing:{" "}
            <strong>
              {testing?.testing_present ? "Present" : "Not Detected"}
            </strong>
          </p>
          <p>
            Testing Score:{" "}
            <strong>{testing?.testing_score ?? 0}</strong>
          </p>
        </div>

        <div className="detail-card">
          <h3>Security</h3>
          <p>
            License:{" "}
            <strong>
              {security?.license_present ? "Present" : "Not Detected"}
            </strong>
          </p>
          <p>
            Security Score:{" "}
            <strong>{security?.security_score ?? 0}</strong>
          </p>
        </div>
      </div>
    </section>
  );
}

export default RepositoryDetails;