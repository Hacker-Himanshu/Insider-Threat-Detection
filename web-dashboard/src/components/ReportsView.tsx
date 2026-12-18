"use client";

import summary from "../../data/dashboard-summary.json";
import analytics from "../../data/user-analytics.json";
import activity from "../../data/activity-monitoring.json";
import riskData from "../../data/risk-analysis.json";

function downloadTextFile(filename: string, content: string, mimeType: string) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export default function ReportsView() {
  const handleDownloadExecutiveJson = () => {
    const report = {
      generatedFrom: "CERT Insider Threat Dataset - R1 (Static Safe Summary)",
      status: summary.status,
      statistics: summary.statistics,
      models: summary.models,
      indicators: summary.indicators,
      riskSummary: {
        anomalyCount: riskData.anomalyCount,
        anomalyRatePercent: riskData.anomalyRate,
        avgRiskScore: riskData.avgRiskScore,
        riskCategories: riskData.riskCategories,
        clusters: riskData.clusters,
      },
      activityTotals: activity.channels,
      roleCount: analytics.roleCount,
      privacyNote: "Contains only aggregated metrics and HMAC-SHA256 pseudonymized identifiers.",
    };
    downloadTextFile(
      "insider-threat-executive-summary.json",
      JSON.stringify(report, null, 2),
      "application/json"
    );
  };

  const handleDownloadFlaggedCsv = () => {
    const headers = [
      "anonymous_user_id",
      "risk_score",
      "risk_category",
      "isolation_anomaly",
      "anomaly_percentile",
      "cluster",
      "total_logins",
      "after_hours_logins",
      "after_hours_login_ratio",
      "http_requests",
      "unique_urls",
      "device_events",
    ];
    const rows = riskData.flaggedProfiles.map((u) =>
      [
        u.id,
        u.riskScore,
        u.riskCategory,
        u.anomaly ? 1 : 0,
        u.anomalyPercentile,
        u.cluster,
        u.totalLogins,
        u.afterHoursLogins,
        u.afterHoursLoginRatio,
        u.httpRequests,
        u.uniqueUrls,
        u.deviceEvents,
      ].join(",")
    );
    downloadTextFile(
      "flagged-pseudonymized-profiles.csv",
      [headers.join(","), ...rows].join("\n"),
      "text/csv;charset=utf-8;"
    );
  };

  const handleDownloadRolesCsv = () => {
    const rows = analytics.roles.map((r) => `"${r.role}",${r.users}`);
    downloadTextFile(
      "ldap-role-distribution.csv",
      ["role,users", ...rows].join("\n"),
      "text/csv;charset=utf-8;"
    );
  };

  const handleDownloadIndicatorsCsv = () => {
    const rows = summary.indicators.map((i) => `"${i.name}",${i.count}`);
    downloadTextFile(
      "activity-indicators-summary.csv",
      ["indicator,users_flagged", ...rows].join("\n"),
      "text/csv;charset=utf-8;"
    );
  };

  return (
    <div className="p-5 md:p-8 space-y-7">
      <div className="flex flex-wrap justify-between items-end gap-4">
        <div>
          <div className="text-cyan-400 text-sm font-medium">ANALYTICAL REPORTING</div>
          <h2 className="text-2xl md:text-3xl font-bold text-white mt-2">
            Reports &amp; Safe Data Exports
          </h2>
          <p className="text-slate-400 text-sm mt-2">
            Consolidated findings, dataset scope notes, and privacy-safe downloads for review.
          </p>
        </div>
        <div className="date-chip">EXPERIMENTAL REPORT</div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="metric-card">
          <div className="text-sm text-slate-400">Cohort Analyzed</div>
          <div className="text-3xl font-bold mt-4 text-white">
            {summary.statistics.totalUsers.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-2">
            {summary.statistics.referenceUsers} reference baseline users
          </div>
        </div>

        <div className="metric-card">
          <div className="text-sm text-slate-400">Indicator Flagged</div>
          <div className="text-3xl font-bold mt-4 text-amber-300">
            {summary.statistics.flaggedUsers}
          </div>
          <div className="text-xs text-slate-500 mt-2">
            Across {summary.statistics.activityIndicators} behavioural checks
          </div>
        </div>

        <div className="metric-card">
          <div className="text-sm text-slate-400">ML Anomalies</div>
          <div className="text-3xl font-bold mt-4 text-rose-400">{riskData.anomalyCount}</div>
          <div className="text-xs text-slate-500 mt-2">
            Isolation Forest ({riskData.anomalyRate.toFixed(1)}% contamination)
          </div>
        </div>

        <div className="metric-card">
          <div className="text-sm text-slate-400">Engineered Features</div>
          <div className="text-3xl font-bold mt-4 text-cyan-400">
            {summary.statistics.behavioralFeatures}
          </div>
          <div className="text-xs text-slate-500 mt-2">
            {summary.models.join(" · ")}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <div className="panel">
          <h3 className="font-semibold text-white mb-4">Project methodology &amp; scope</h3>
          <div className="space-y-4 text-sm text-slate-300">
            <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-4">
              <div className="text-xs font-semibold text-cyan-400 uppercase tracking-wider">
                Dataset &amp; Telemetry
              </div>
              <p className="text-xs text-slate-400 mt-2 leading-relaxed">
                Uses CERT Insider Threat Dataset Release 1 (R1) across authentication (logon/logoff),
                removable device (connect/disconnect), and HTTP web browsing logs, paired with 15 LDAP
                employee role categories. Separate file-access or application-event logs are not part of R1.
              </p>
            </div>

            <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-4">
              <div className="text-xs font-semibold text-emerald-400 uppercase tracking-wider">
                Privacy &amp; Pseudonymization
              </div>
              <p className="text-xs text-slate-400 mt-2 leading-relaxed">
                Original employee identifiers are hashed using HMAC-SHA256 into{" "}
                <span className="font-mono text-slate-200">USER_...</span> tokens. The privacy key and raw
                source datasets are kept outside the web dashboard exports.
              </p>
            </div>

            <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-4">
              <div className="text-xs font-semibold text-purple-400 uppercase tracking-wider">
                Analytical Pipeline
              </div>
              <p className="text-xs text-slate-400 mt-2 leading-relaxed">
                26 standardized behavioural features feed Isolation Forest (50 anomalies) and K-Means
                clustering (3 clusters: 193, 12, and 795 users). Experimental risk scores combine 70%
                anomaly percentile with 30% clipped after-hours login ratio (22 HIGH, 408 MEDIUM, 570 LOW).
              </p>
            </div>
          </div>
        </div>

        <div className="panel">
          <h3 className="font-semibold text-white">Export safe analytical reports</h3>
          <p className="text-xs text-slate-500 mt-1 mb-5">
            Generated locally in your browser using aggregated and pseudonymized dashboard data
          </p>

          <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-800 bg-slate-900/60 p-4">
              <div>
                <div className="text-sm font-medium text-white">Executive Summary Report</div>
                <div className="text-xs text-slate-500 mt-0.5">
                  Pipeline metrics, indicator counts, cluster summary, and channel totals (JSON)
                </div>
              </div>
              <button
                type="button"
                onClick={handleDownloadExecutiveJson}
                className="px-4 py-2 rounded-lg text-xs font-medium bg-cyan-950/70 border border-cyan-700 text-cyan-300 hover:bg-cyan-900/70 transition"
              >
                Download JSON
              </button>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-800 bg-slate-900/60 p-4">
              <div>
                <div className="text-sm font-medium text-white">Flagged Pseudonymized Profiles</div>
                <div className="text-xs text-slate-500 mt-0.5">
                  {riskData.flaggedProfiles.length} prioritized USER_... records with risk &amp; cluster info (CSV)
                </div>
              </div>
              <button
                type="button"
                onClick={handleDownloadFlaggedCsv}
                className="px-4 py-2 rounded-lg text-xs font-medium bg-cyan-950/70 border border-cyan-700 text-cyan-300 hover:bg-cyan-900/70 transition"
              >
                Download CSV
              </button>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-800 bg-slate-900/60 p-4">
              <div>
                <div className="text-sm font-medium text-white">LDAP Role Distribution</div>
                <div className="text-xs text-slate-500 mt-0.5">
                  15 employee role categories and headcounts (CSV)
                </div>
              </div>
              <button
                type="button"
                onClick={handleDownloadRolesCsv}
                className="px-4 py-2 rounded-lg text-xs font-medium bg-slate-800 border border-slate-700 text-slate-200 hover:bg-slate-700 transition"
              >
                Download CSV
              </button>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-800 bg-slate-900/60 p-4">
              <div>
                <div className="text-sm font-medium text-white">Activity Indicators Summary</div>
                <div className="text-xs text-slate-500 mt-0.5">
                  5 behavioural check rules and flagged counts (CSV)
                </div>
              </div>
              <button
                type="button"
                onClick={handleDownloadIndicatorsCsv}
                className="px-4 py-2 rounded-lg text-xs font-medium bg-slate-800 border border-slate-700 text-slate-200 hover:bg-slate-700 transition"
              >
                Download CSV
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="notice">
        <span className="text-amber-400 text-lg">ⓘ</span>
        <p className="text-xs text-slate-400">
          Disclaimer: All exports contain experimental analytical summaries on pseudonymized data. Do not
          treat anomaly flags or risk scores as confirmed malicious insider evidence or validated accuracy.
        </p>
      </div>
    </div>
  );
}
