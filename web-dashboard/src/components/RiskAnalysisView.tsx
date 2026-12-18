"use client";

import { useState } from "react";
import riskData from "../../data/risk-analysis.json";

type ProfileFilter = "ALL" | "HIGH" | "ANOMALY" | "C0" | "C1" | "C2";

const clusterDescriptions: Record<number, string> = {
  0: "Higher USB/device usage and moderate multi-PC activity",
  1: "High login volume and elevated after-hours activity",
  2: "Baseline cohort with minimal removable device events",
};

const categoryColors: Record<string, string> = {
  HIGH: "#fb7185",
  MEDIUM: "#fbbf24",
  LOW: "#34d399",
};

export default function RiskAnalysisView() {
  const [profileSearch, setProfileSearch] = useState("");
  const [filter, setFilter] = useState<ProfileFilter>("ALL");

  const highCount = riskData.riskCategories.find((c) => c.category === "HIGH")?.users ?? 0;
  const mediumCount = riskData.riskCategories.find((c) => c.category === "MEDIUM")?.users ?? 0;

  const filteredProfiles = riskData.flaggedProfiles.filter((user) => {
    const matchesSearch = user.id.toLowerCase().includes(profileSearch.toLowerCase());
    if (!matchesSearch) return false;
    if (filter === "HIGH") return user.riskCategory === "HIGH";
    if (filter === "ANOMALY") return user.anomaly;
    if (filter === "C0") return user.cluster === 0;
    if (filter === "C1") return user.cluster === 1;
    if (filter === "C2") return user.cluster === 2;
    return true;
  });

  const maxScoreBucket = Math.max(...riskData.scoreDistribution.map((b) => b.users));

  return (
    <div className="p-5 md:p-8 space-y-7">
      <div className="flex flex-wrap justify-between items-end gap-4">
        <div>
          <div className="text-cyan-400 text-sm font-medium">EXPERIMENTAL RISK SCORING</div>
          <h2 className="text-2xl md:text-3xl font-bold text-white mt-2">
            Risk Analysis &amp; ML Clustering
          </h2>
          <p className="text-slate-400 text-sm mt-2">
            Isolation Forest anomalies, K-Means behavioural clusters, and experimental risk scores across{" "}
            {riskData.totalUsers.toLocaleString()} pseudonymized profiles.
          </p>
        </div>
        <div className="date-chip">ISOLATION FOREST + K-MEANS</div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">High-Risk Category</span>
            <span className="metric-icon" style={{ color: "#fb7185", background: "#fb718518" }}>◈</span>
          </div>
          <div className="text-3xl font-bold mt-5 text-rose-400">{highCount}</div>
          <div className="text-xs text-slate-500 mt-2">Experimental risk score &ge; 70</div>
        </div>

        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">Medium-Risk Category</span>
            <span className="metric-icon" style={{ color: "#fbbf24", background: "#fbbf2418" }}>◐</span>
          </div>
          <div className="text-3xl font-bold mt-5 text-amber-300">{mediumCount}</div>
          <div className="text-xs text-slate-500 mt-2">Experimental risk score 40–69.99</div>
        </div>

        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">Isolation Forest Anomalies</span>
            <span className="metric-icon" style={{ color: "#a78bfa", background: "#a78bfa18" }}>⚠</span>
          </div>
          <div className="text-3xl font-bold mt-5 text-white">{riskData.anomalyCount}</div>
          <div className="text-xs text-slate-500 mt-2">
            {riskData.anomalyRate.toFixed(1)}% of {riskData.totalUsers.toLocaleString()} users
          </div>
        </div>

        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">Average Risk Score</span>
            <span className="metric-icon" style={{ color: "#38bdf8", background: "#38bdf818" }}>▤</span>
          </div>
          <div className="text-3xl font-bold mt-5 text-cyan-400">{riskData.avgRiskScore}</div>
          <div className="text-xs text-slate-500 mt-2">
            Observed range: {riskData.minRiskScore} – {riskData.maxRiskScore}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <div className="panel">
          <h3 className="font-semibold text-white">Risk categories &amp; score bands</h3>
          <p className="text-xs text-slate-500 mt-1 mb-5">
            Formula: 70% anomaly percentile + 30% clipped after-hours login ratio
          </p>

          <div className="grid grid-cols-3 gap-3 mb-6">
            {riskData.riskCategories.map((item) => (
              <div key={item.category} className="rounded-lg border border-slate-800 bg-slate-900/60 p-3">
                <div className="text-xs text-slate-400">{item.category}</div>
                <div
                  className="text-2xl font-bold mt-1"
                  style={{ color: categoryColors[item.category] ?? "#38bdf8" }}
                >
                  {item.users}
                </div>
                <div className="text-xs text-slate-500 mt-1">
                  {((item.users / riskData.totalUsers) * 100).toFixed(1)}%
                </div>
              </div>
            ))}
          </div>

          <div className="thin-divider my-5" />

          <div className="space-y-4">
            {riskData.scoreDistribution.map((band) => (
              <div key={band.range}>
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-slate-300">Score {band.range}</span>
                  <span className="text-white font-semibold">{band.users} users</span>
                </div>
                <div className="bar-track">
                  <div
                    className="bar-fill"
                    style={{
                      width: `${(band.users / maxScoreBucket) * 100}%`,
                      background: "#38bdf8",
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="panel">
          <h3 className="font-semibold text-white">K-Means behavioural clusters (k = 3)</h3>
          <p className="text-xs text-slate-500 mt-1 mb-5">
            Unsupervised grouping on 26 scaled behavioural features
          </p>

          <div className="space-y-4">
            {riskData.clusters.map((c) => (
              <div key={c.cluster} className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
                <div className="flex flex-wrap justify-between items-center gap-2">
                  <div>
                    <span className="text-sm font-semibold text-white">Cluster {c.cluster}</span>
                    <p className="text-xs text-slate-400 mt-0.5">
                      {clusterDescriptions[c.cluster] ?? "Behavioural group"}
                    </p>
                  </div>
                  <span className="date-chip">{c.users} USERS</span>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4 text-xs">
                  <div>
                    <span className="text-slate-500">Avg Risk</span>
                    <div className="text-cyan-400 font-semibold mt-0.5">{c.avgRiskScore}</div>
                  </div>
                  <div>
                    <span className="text-slate-500">Anomalies</span>
                    <div className="text-amber-300 font-semibold mt-0.5">{c.anomalies}</div>
                  </div>
                  <div>
                    <span className="text-slate-500">High Risk</span>
                    <div className="text-rose-400 font-semibold mt-0.5">{c.highRiskUsers}</div>
                  </div>
                  <div>
                    <span className="text-slate-500">Avg Device</span>
                    <div className="text-slate-200 font-semibold mt-0.5">{c.avgDeviceEvents}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="panel">
        <div className="flex flex-wrap justify-between items-center gap-3 mb-5">
          <div>
            <h3 className="font-semibold text-white">Flagged &amp; top-risk pseudonymized profiles</h3>
            <p className="text-xs text-slate-500 mt-1">
              Showing {filteredProfiles.length} of {riskData.flaggedProfiles.length} prioritized profiles
              (all {highCount} HIGH-risk &amp; all {riskData.anomalyCount} Isolation Forest anomalies)
            </p>
          </div>
          <input
            className="search-input"
            placeholder="Search USER_ ID..."
            value={profileSearch}
            onChange={(e) => setProfileSearch(e.target.value)}
          />
        </div>

        <div className="flex flex-wrap gap-2 mb-5">
          {[
            { key: "ALL" as ProfileFilter, label: `All (${riskData.flaggedProfiles.length})` },
            { key: "HIGH" as ProfileFilter, label: `HIGH Risk (${highCount})` },
            { key: "ANOMALY" as ProfileFilter, label: `Anomalies (${riskData.anomalyCount})` },
            { key: "C0" as ProfileFilter, label: "Cluster 0" },
            { key: "C1" as ProfileFilter, label: "Cluster 1" },
            { key: "C2" as ProfileFilter, label: "Cluster 2" },
          ].map((btn) => (
            <button
              key={btn.key}
              type="button"
              onClick={() => setFilter(btn.key)}
              className={`px-3 py-1.5 rounded-lg text-xs border transition ${
                filter === btn.key
                  ? "bg-cyan-950/60 border-cyan-700 text-cyan-300"
                  : "bg-slate-900/60 border-slate-700 text-slate-400 hover:text-white"
              }`}
            >
              {btn.label}
            </button>
          ))}
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead>
              <tr className="text-slate-500 border-b border-slate-800">
                <th className="py-3 pr-4 font-medium">Pseudonymized ID</th>
                <th className="py-3 pr-4 font-medium">Risk Score</th>
                <th className="py-3 pr-4 font-medium">Level</th>
                <th className="py-3 pr-4 font-medium">Isolation Forest</th>
                <th className="py-3 pr-4 font-medium">Cluster</th>
                <th className="py-3 pr-4 font-medium">Logins</th>
                <th className="py-3 pr-4 font-medium">After-Hours</th>
                <th className="py-3 pr-4 font-medium">HTTP</th>
                <th className="py-3 font-medium">Device</th>
              </tr>
            </thead>
            <tbody>
              {filteredProfiles.map((user) => (
                <tr key={user.id} className="border-b border-slate-800/70">
                  <td className="py-3 pr-4 font-mono text-xs text-cyan-300">{user.id}</td>
                  <td className="py-3 pr-4 text-white font-semibold">{user.riskScore.toFixed(2)}</td>
                  <td className="py-3 pr-4">
                    <span
                      className="inline-block px-2.5 py-0.5 rounded-full text-xs border"
                      style={{
                        color: categoryColors[user.riskCategory] ?? "#94a3b8",
                        borderColor: `${categoryColors[user.riskCategory] ?? "#475569"}66`,
                        background: `${categoryColors[user.riskCategory] ?? "#475569"}18`,
                      }}
                    >
                      {user.riskCategory}
                    </span>
                  </td>
                  <td className="py-3 pr-4 text-xs">
                    {user.anomaly ? (
                      <span className="review-tag">Anomaly</span>
                    ) : (
                      <span className="text-slate-500">Normal</span>
                    )}
                  </td>
                  <td className="py-3 pr-4 text-slate-300">Cluster {user.cluster}</td>
                  <td className="py-3 pr-4 text-slate-300">{user.totalLogins.toLocaleString()}</td>
                  <td className="py-3 pr-4 text-slate-300">
                    {user.afterHoursLogins} ({(user.afterHoursLoginRatio * 100).toFixed(1)}%)
                  </td>
                  <td className="py-3 pr-4 text-slate-300">{user.httpRequests.toLocaleString()}</td>
                  <td className="py-3 text-slate-300">{user.deviceEvents.toLocaleString()}</td>
                </tr>
              ))}
              {filteredProfiles.length === 0 && (
                <tr>
                  <td colSpan={9} className="py-6 text-center text-slate-500">
                    No pseudonymized profiles match the current filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="notice">
        <span className="text-amber-400 text-lg">ⓘ</span>
        <p className="text-xs text-slate-400">
          Risk scores and Isolation Forest flags are experimental unsupervised indicators on pseudonymized
          profiles (HMAC-SHA256). They do not represent confirmed malicious insider classifications.
        </p>
      </div>
    </div>
  );
}
