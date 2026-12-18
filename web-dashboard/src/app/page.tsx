
"use client";

import { useState } from "react";
import summary from "../../data/dashboard-summary.json"; 
 import analytics from "../../data/user-analytics.json";
import RoleAnalyticsView from "../components/RoleAnalyticsView";
import ActivityMonitoringView from "../components/ActivityMonitoringView";
import RiskAnalysisView from "../components/RiskAnalysisView";
import ReportsView from "../components/ReportsView";
import FluxLines from "../components/FluxLines";

const navigation = [
  { name: "Overview", icon: "◫" },
  { name: "Threat Detection", icon: "⌁" },
  { name: "User Analytics", icon: "♙" },
  { name: "Role Analytics", icon: "♧" },
  { name: "Activity Monitoring", icon: "◷" },
  { name: "Risk Analysis", icon: "◈" },
  { name: "Reports", icon: "▤" },
];

const indicators = summary.indicators.map((item, index) => ({
  ...item,
  color: ["#a78bfa", "#38bdf8", "#34d399", "#fbbf24", "#fb7185"][index]
})); 
function MetricCard({ title, value, detail, icon, color }: {
  title: string; value: string; detail: string; icon: string; color: string;
}) {
  return (
    <div className="metric-card">
      <div className="flex justify-between items-center">
        <span className="text-sm text-slate-400">{title}</span>
        <span className="metric-icon" style={{ color, background: `${color}18` }}>{icon}</span>
      </div>
      <div className="text-3xl font-bold mt-5 text-white">{value}</div>
      <div className="text-xs text-slate-500 mt-2">{detail}</div>
    </div>
  );
}

export default function Home() {
  const [active, setActive] = useState("Overview");
  const [search, setSearch] = useState("");

  return (
    <main className="dashboard min-h-screen flex">
      <div className="flux-bg" aria-hidden="true">
        <FluxLines
          colors={["#22d3ee", "#38bdf8", "#6366f1"]}
          opacity={0.42}
          speed={0.45}
          scale={1.5}
          glow={1.9}
          transparent={true}
        />
      </div>
      <aside className="sidebar">
        <div className="flex items-center gap-3 mb-12">
          <div className="brand-icon">⌘</div>
          <div>
            <div className="font-bold text-white tracking-wide">THREAT<span className="text-cyan-400">SCOPE</span></div>
            <div className="text-xs text-slate-500">SECURITY INTELLIGENCE</div>
          </div>
        </div>

        <div className="text-xs text-slate-500 uppercase tracking-widest mb-4">Workspace</div>
        <nav className="space-y-2">
          {navigation.map((item) => (
            <button
              key={item.name}
              onClick={() => setActive(item.name)}
              className={`nav-item ${active === item.name ? "nav-active" : ""}`}
            >
              <span className="text-lg">{item.icon}</span>
              {item.name}
              {active === item.name && <span className="ml-auto text-cyan-400">●</span>}
            </button>
          ))}
        </nav>

        <div className="mt-auto pt-10">
          <div className="sidebar-note">
            <div className="text-cyan-400 text-sm font-semibold mb-2">SYSTEM STATUS</div>
            <div className="flex items-center gap-2 text-sm text-slate-300">
              <span className="status-dot" /> Analysis pipeline ready
            </div>
            <div className="text-xs text-slate-500 mt-2">CERT R1 dataset</div>
          </div>
          <div className="text-xs text-slate-600 mt-6">INSIDER THREAT DETECTION</div>
          <div className="text-xs text-slate-600 mt-1">Machine Learning Project</div>
        </div>
      </aside>

      <section className="main-content flex-1 min-w-0">
        <header className="topbar">
          <div>
            <div className="text-xs text-slate-500">SECURITY / {active.toUpperCase()}</div>
            <h1 className="text-xl font-bold text-white mt-1">
  {active === "Overview" ? "Security Overview" : active}
</h1>
          </div>
          <div className="flex items-center gap-3">
            <div className="hidden sm:block text-xs text-slate-400">CERT R1 · RELEASE 1</div>
            <div className="avatar">HK</div>
          </div>
        </header>

        <div className={`p-5 md:p-8 space-y-7 ${active === "Overview" ? "" : "hidden"}`}>
          <div className="flex flex-wrap justify-between items-end gap-4">
            <div>
              <div className="text-cyan-400 text-sm font-medium">SECURITY OVERVIEW</div>
              <h2 className="text-2xl md:text-3xl font-bold text-white mt-2">
                Insider Threat Intelligence
              </h2>
              <p className="text-slate-400 text-sm mt-2">
                Monitor user behaviour and investigate unusual activity.
              </p>
            </div>
            <div className="date-chip">CERT R1 DATASET</div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <MetricCard
  title="Users Processed"
  value={summary.statistics.totalUsers.toLocaleString()}
  detail="CERT R1 user records"
  icon="♙"
  color="#38bdf8"
/>

<MetricCard
  title="Flagged for Review"
  value={summary.statistics.flaggedUsers.toLocaleString()}
  detail="Activity indicators triggered"
  icon="⚠"
  color="#fb7185"
/>

<MetricCard
  title="Role Profiles"
  value={summary.statistics.roleProfiles.toString()}
  detail="Employee role categories"
  icon="▦"
  color="#a78bfa"
/>

<MetricCard
  title="Behavioural Features"
  value={summary.statistics.behavioralFeatures.toString()}
  detail="Engineered user features"
  icon="⌁"
  color="#34d399"
/>
     </div>       

          <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
            <div className="panel xl:col-span-2">
              <div className="flex justify-between items-center mb-6">
                <div>
                  <h3 className="font-semibold text-white">Activity indicator analysis</h3>
                  <p className="text-xs text-slate-500 mt-1">Users triggering each indicator</p>
                </div>
                <span className="text-xs text-cyan-400">5 INDICATORS</span>
              </div>
              <div className="space-y-6">
                {indicators.map((item) => (
                  <div key={item.name}>
                    <div className="flex justify-between text-sm mb-2">
                      <span className="text-slate-300">{item.name}</span>
                      <span className="text-white font-semibold">{item.count}</span>
                    </div>
                    <div className="bar-track">
                      <div className="bar-fill" style={{
                        width: `${item.count / 79 * 100}%`,
                        background: item.color
                      }} />
                    </div>
                  </div>
                ))}
              </div>
              <p className="text-xs text-slate-500 mt-6">
                Counts overlap: one user can trigger multiple indicators.
              </p>
            </div>

            <div className="panel">
              <h3 className="font-semibold text-white">Analysis summary</h3>
              <p className="text-xs text-slate-500 mt-1">Current project snapshot</p>
              <div className="summary-number mt-8">
  {summary.statistics.referenceUsers.toLocaleString()}
</div>
              <div className="text-sm text-slate-300 mt-1">Reference users</div>
              <div className="text-xs text-slate-500 mt-2">Used to establish behavioural baselines</div>
              <div className="thin-divider my-6" />
              <div className="flex justify-between text-sm">
                <span className="text-slate-400">LDAP role matches</span>
                <span className="text-emerald-400 font-semibold">{summary.statistics.ldapMatches.toLocaleString()}</span>
              </div>
              <div className="flex justify-between text-sm mt-4">
                <span className="text-slate-400">Activity indicators</span>
                <span className="text-cyan-400 font-semibold">{summary.statistics.activityIndicators}</span>
              </div>
              <div className="flex justify-between text-sm mt-4">
                <span className="text-slate-400">Detection models</span>
                <span className="text-purple-400 font-semibold">2</span>
              </div>
            </div>
          </div>

          <div className="panel">
            <div className="flex flex-wrap justify-between items-center gap-3 mb-5">
              <div>
                <h3 className="font-semibold text-white">Activity indicators</h3>
                <p className="text-xs text-slate-500 mt-1">Implemented behavioural checks</p>
              </div>
              <input
                className="search-input"
                placeholder="Search indicators..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead>
                  <tr className="text-slate-500 border-b border-slate-800">
                    <th className="py-3 font-medium">Indicator</th>
                    <th className="py-3 font-medium">Users flagged</th>
                    <th className="py-3 font-medium">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {indicators.filter(x => x.name.toLowerCase().includes(search.toLowerCase())).map((item) => (
                    <tr key={item.name} className="border-b border-slate-800/70">
                      <td className="py-4 text-slate-300">{item.name}</td>
                      <td className="py-4 text-white font-semibold">{item.count}</td>
                      <td className="py-4">
                        <span className="review-tag">Review indicator</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="notice">
            <span className="text-amber-400 text-lg">ⓘ</span>
            <p className="text-xs text-slate-400">
              These are experimental analytical results. Flagged users are not confirmed insider threats.
              Human investigation is required before drawing conclusions.
            </p>
          </div>

          <footer className="text-center text-xs text-slate-600 pb-4">
            INSIDER THREAT DETECTION · MACHINE LEARNING · CERT R1
          </footer>
        </div>

{active === "Threat Detection" && (
  <div className="p-5 md:p-8 space-y-7">
    <div>
      <div className="text-cyan-400 text-sm font-medium">SECURITY INVESTIGATION</div>
      <h2 className="text-3xl font-bold text-white mt-2">
        Threat Detection Center
      </h2>
      <p className="text-slate-400 text-sm mt-2">
        Review unusual user behaviour identified by the detection pipeline.
      </p>
    </div>

    <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
      <div className="panel">
        <div className="text-sm text-slate-400">Users flagged for review</div>
        <div className="text-4xl font-bold text-rose-400 mt-4">
          {summary.statistics.flaggedUsers}
        </div>
        <p className="text-xs text-slate-500 mt-2">
          Users triggering one or more activity indicators
        </p>
      </div>

      <div className="panel">
        <div className="text-sm text-slate-400">Detection indicators</div>
        <div className="text-4xl font-bold text-cyan-400 mt-4">
          {summary.statistics.activityIndicators}
        </div>
        <p className="text-xs text-slate-500 mt-2">
          Behavioural checks implemented
        </p>
      </div>
    </div>

    <div className="panel">
      <h3 className="text-lg font-semibold text-white mb-5">
        Detected activity patterns
      </h3>

      <div className="space-y-5">
        {indicators.map((item) => (
          <div key={item.name}>
            <div className="flex justify-between text-sm mb-2">
              <span className="text-slate-300">{item.name}</span>
              <span className="text-white font-semibold">{item.count}</span>
            </div>
            <div className="bar-track">
              <div
                className="bar-fill"
                style={{
                  width: `${(item.count / 79) * 100}%`,
                  background: item.color
                }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>

    <div className="notice">
      <span className="text-amber-400">ⓘ</span>
      <p className="text-xs text-slate-400">
        Flagged users are not confirmed insider threats. These results
        require further investigation by a security analyst.
      </p>
    </div>
  </div>
)}

{active === "User Analytics" && (
  <div className="p-5 md:p-8 space-y-7">
    <div>
      <div className="text-cyan-400 text-sm font-medium">USER BEHAVIOUR ANALYSIS</div>
      <h2 className="text-3xl font-bold text-white mt-2">User Analytics</h2>
      <p className="text-slate-400 text-sm mt-2">
        Aggregated behavioural statistics from the CERT R1 dataset.
      </p>
    </div>

    <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
      <div className="panel">
        <p className="text-sm text-slate-400">Total users</p>
        <div className="text-3xl font-bold text-cyan-400 mt-3">
          {analytics.totalUsers.toLocaleString()}
        </div>
      </div>
      <div className="panel">
        <p className="text-sm text-slate-400">Reference users</p>
        <div className="text-3xl font-bold text-emerald-400 mt-3">
          {analytics.referenceUsers.toLocaleString()}
        </div>
      </div>
      <div className="panel">
        <p className="text-sm text-slate-400">Employee role categories</p>
        <div className="text-3xl font-bold text-purple-400 mt-3">
          {analytics.roleCount}
        </div>
      </div>
    </div>

    <div className="panel">
      <h3 className="text-lg font-semibold text-white mb-5">
        Average user behaviour
      </h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
        {[
          { label: "Average total logins", value: analytics.averages.totalLogins.toLocaleString() },
          { label: "Average after-hours login ratio", value: `${(analytics.averages.afterHoursLoginRatio * 100).toFixed(2)}%` },
          { label: "Average HTTP requests", value: analytics.averages.httpRequests.toLocaleString() },
          { label: "Average unique URLs", value: analytics.averages.uniqueUrls.toLocaleString() },
          { label: "Average device events", value: analytics.averages.deviceEvents.toLocaleString() }
        ].map((item) => (
          <div key={item.label} className="rounded-lg border border-slate-700 bg-slate-900/60 p-4">
            <p className="text-xs text-slate-400">{item.label}</p>
            <p className="text-xl font-bold text-white mt-2">{item.value}</p>
          </div>
        ))}
      </div>
    </div>

    <div className="panel">
      <h3 className="text-lg font-semibold text-white mb-2">
        Employee role distribution
      </h3>
      <p className="text-xs text-slate-500 mb-6">
        Number of users in each role
      </p>
      <div className="space-y-5">
        {analytics.roles.map((role) => (
          <div key={role.role}>
            <div className="flex justify-between text-sm mb-2 gap-3">
              <span className="text-slate-300">{role.role}</span>
              <span className="text-white font-semibold">{role.users}</span>
            </div>
            <div className="bar-track">
              <div
                className="bar-fill"
                style={{
                  width: `${(role.users / analytics.totalUsers) * 100}%`,
                  background: "#38bdf8"
                }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>

    <div className="notice">
      <span className="text-cyan-400">ⓘ</span>
      <p className="text-xs text-slate-400">
        These are aggregate statistics calculated from pseudonymized user profiles.
        Average values describe the dataset and do not represent a confirmed threat.
      </p>
    </div>
  </div>
)}

{active === "Role Analytics" && <RoleAnalyticsView />}

{active === "Activity Monitoring" && <ActivityMonitoringView />}

{active === "Risk Analysis" && <RiskAnalysisView />}

{active === "Reports" && <ReportsView />}

      </section>
    </main>
  );
}
