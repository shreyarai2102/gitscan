
import { useState } from "react";

function RepositoryDetails({
  contributors,
  documentation,
  testing,
  security,
}) {
  const [showAllFindings, setShowAllFindings] = useState(false);

  const scannerStatuses = security?.scanner_statuses ?? [];
  const severityCounts = security?.severity_counts ?? {};
  const scopeCounts = security?.scope_counts ?? {};
  const findings = security?.findings ?? [];

  // Exclude test/fixture findings; retain unknown scope.
  const actionableFindings = findings.filter(
    (finding) => finding.scope !== "test_or_fixture"
  );

  const displayedFindings = showAllFindings
    ? actionableFindings
    : actionableFindings.slice(0, 5);

  const severityLevels = [
    "critical",
    "high",
    "medium",
    "low",
    "unknown",
  ];

  const getScopeLabel = (scope) => {
    if (scope === "production_or_other") {
      return "Application / Non-Test Code";
    }

    if (scope === "test_or_fixture") {
      return "Test Code & Fixtures";
    }

    return "Unknown Scope";
  };

  return (
    <section className="repository-details">
      <h2>Repository Analysis</h2>

      <div className="details-grid">
        {/* Contributors */}
        <div className="detail-card">
          <h3>Contributors</h3>
          <p>
            Total Contributors:{" "}
            <strong>{contributors?.total_contributors ?? 0}</strong>
          </p>
        </div>

        {/* Documentation */}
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
            <strong>
              {documentation?.documentation_score ?? 0}
            </strong>
          </p>
        </div>

        {/* Testing */}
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

        {/* Security Overview */}
        <div className="detail-card security-card">
          <h3>Security Overview</h3>

          <p>
            License:{" "}
            <strong>
              {security?.license_present ? "Present" : "Not Detected"}
            </strong>
          </p>

          <p>
            Scan Status:{" "}
            <strong>{security?.scan_status ?? "Unavailable"}</strong>
          </p>

          <p>
            Security Score:{" "}
            <strong>{security?.security_score ?? 0}/10</strong>
          </p>

          <p>
            Total Findings:{" "}
            <strong>{security?.total_findings ?? 0}</strong>
          </p>

          <p>
            Findings Considered for Scoring:{" "}
            <strong>{security?.scoring_findings ?? 0}</strong>
          </p>

          <p>
            Test/Fixture Findings Excluded from Scoring:{" "}
            <strong>
              {security?.excluded_test_fixture_findings ?? 0}
            </strong>
          </p>

          <p>
            Total Deduction:{" "}
            <strong>{security?.total_deduction ?? 0}</strong>
          </p>
        </div>
      </div>

      {/* Scanner Status */}
      <div className="detail-card security-section">
        <h3>Security Scanner Status</h3>

        {scannerStatuses.length === 0 ? (
          <p>Scanner status information unavailable.</p>
        ) : (
          <div className="scanner-grid">
            {scannerStatuses.map((scanner, index) => (
              <div
                className="scanner-item"
                key={scanner.scanner ?? index}
              >
                <strong>{scanner.scanner ?? "Unknown Scanner"}</strong>

                <span
                  className={
                    scanner.status === "completed"
                      ? "scanner-completed"
                      : "scanner-failed"
                  }
                >
                  {scanner.status ?? "Unknown"}
                </span>

                {scanner.message && <p>{scanner.message}</p>}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Severity Distribution */}
      <div className="detail-card security-section">
        <h3>Severity Distribution</h3>

        <div className="severity-grid">
          {severityLevels.map((severity) => (
            <div className="severity-item" key={severity}>
              <span>{severity.toUpperCase()}</span>
              <strong>{severityCounts[severity] ?? 0}</strong>
            </div>
          ))}
        </div>
      </div>

      {/* Finding Classification */}
      <div className="detail-card security-section">
        <h3>Finding Classification</h3>

        <div className="scope-grid">
          <div className="scope-item">
            <span>Application / Non-Test Code</span>
            <strong>{scopeCounts.production_or_other ?? 0}</strong>
          </div>

          <div className="scope-item">
            <span>Test Code &amp; Fixtures</span>
            <strong>{scopeCounts.test_or_fixture ?? 0}</strong>
          </div>

          <div className="scope-item">
            <span>Unknown Scope</span>
            <strong>{scopeCounts.unknown ?? 0}</strong>
          </div>
        </div>
      </div>

      {/* Compact Security Findings */}
      <div className="detail-card security-section">
        <div className="findings-header">
          <div>
            <h3>Findings Considered for Scoring</h3>
            <p>
              {actionableFindings.length} findings require review.
            </p>
          </div>

          <span className="findings-count">
            {actionableFindings.length}
          </span>
        </div>

        {actionableFindings.length === 0 ? (
          <p>No application or unknown-scope findings detected.</p>
        ) : (
          <>
            <div className="findings-list">
              {displayedFindings.map((finding, index) => (
                <div
                  className="finding-item"
                  key={`${finding.tool}-${finding.rule_id}-${finding.file}-${finding.line}-${index}`}
                >
                  <div className="finding-top">
                    <div className="finding-title">
                      <strong>{finding.tool ?? "Unknown Tool"}</strong>
                      <span>{finding.rule_id ?? "No rule ID"}</span>
                    </div>

                    <span
                      className={`finding-severity ${
                        (finding.severity ?? "unknown").toLowerCase()
                      }`}
                    >
                      {finding.severity ?? "Unknown"}
                    </span>
                  </div>

                  <div className="finding-location">
                    <span title={finding.file}>
                      {finding.file ?? "File not specified"}
                    </span>
                    <span>Line {finding.line ?? "N/A"}</span>
                  </div>

                  <p className="finding-description">
                    {finding.message ?? "No description available."}
                  </p>

                  <span className="finding-scope">
                    {getScopeLabel(finding.scope)}
                  </span>
                </div>
              ))}
            </div>

            {actionableFindings.length > 5 && (
              <button
                type="button"
                className="findings-toggle"
                onClick={() =>
                  setShowAllFindings((previous) => !previous)
                }
              >
                {showAllFindings
                  ? "Show Less"
                  : `Show All ${actionableFindings.length} Findings`}
              </button>
            )}
          </>
        )}
      </div>
    </section>
  );
}

export default RepositoryDetails;
