"use client";

import { useState } from "react";
import summary from "../../data/dashboard-summary.json";
import activity from "../../data/activity-monitoring.json";

type ChannelFilter = "All" | "Logon" | "Device" | "HTTP";

export default function ActivityMonitoringView() {
  const [channel, setChannel] = useState<ChannelFilter>("All");
  const { logon, device, http } = activity.channels;

  const coverageBars = [
    {
      label: "Users with after-hours HTTP activity (18:00–06:00)",
      count: http.usersWithAfterHoursHttp,
      color: "#38bdf8",
    },
    {
      label: "Users logging in across multiple PCs",
      count: logon.usersWithMultipleLoginPcs,
      color: "#a78bfa",
    },
    {
      label: "Users with USB / removable device events",
      count: device.activeDeviceUsers,
      color: "#34d399",
    },
    {
      label: "Users with after-hours logins (18:00–06:00)",
      count: logon.usersWithAfterHoursLogin,
      color: "#fbbf24",
    },
    {
      label: "Users with weekend login activity",
      count: logon.usersWithWeekendLogin,
      color: "#fb7185",
    },
  ];

  const indicatorColors = ["#a78bfa", "#38bdf8", "#34d399", "#fbbf24", "#fb7185"];
  const maxIndicator = Math.max(...summary.indicators.map((i) => i.count));

  return (
    <div className="p-5 md:p-8 space-y-7">
      <div className="flex flex-wrap justify-between items-end gap-4">
        <div>
          <div className="text-cyan-400 text-sm font-medium">ACTIVITY MONITORING</div>
          <h2 className="text-2xl md:text-3xl font-bold text-white mt-2">
            Telemetry &amp; Behavioural Channels
          </h2>
          <p className="text-slate-400 text-sm mt-2">
            Observed activity volumes across the three CERT R1 event sources: Logon, Device, and HTTP.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {(["All", "Logon", "Device", "HTTP"] as ChannelFilter[]).map((item) => (
            <button
              key={item}
              type="button"
              onClick={() => setChannel(item)}
              className={`px-3 py-2 rounded-lg text-xs border transition ${
                channel === item
                  ? "bg-cyan-950/60 border-cyan-700 text-cyan-300"
                  : "bg-slate-900/60 border-slate-700 text-slate-400 hover:text-white"
              }`}
            >
              {item === "All" ? "All Channels" : `${item} Events`}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">Total Login Events</span>
            <span className="metric-icon" style={{ color: "#38bdf8", background: "#38bdf818" }}>◷</span>
          </div>
          <div className="text-3xl font-bold mt-5 text-white">
            {logon.totalLogins.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-2">
            {logon.afterHoursLogins.toLocaleString()} after-hours · {logon.weekendLogins.toLocaleString()} weekend
          </div>
        </div>

        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">Total Device Events</span>
            <span className="metric-icon" style={{ color: "#34d399", background: "#34d39918" }}>⏏</span>
          </div>
          <div className="text-3xl font-bold mt-5 text-white">
            {device.totalDeviceEvents.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-2">
            {device.totalConnects.toLocaleString()} connects · {device.totalDisconnects.toLocaleString()} disconnects
          </div>
        </div>

        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">Total HTTP Requests</span>
            <span className="metric-icon" style={{ color: "#a78bfa", background: "#a78bfa18" }}>⌁</span>
          </div>
          <div className="text-3xl font-bold mt-5 text-white">
            {http.totalHttpRequests.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-2">
            {http.afterHoursHttpRequests.toLocaleString()} after-hours ({(http.avgAfterHoursHttpRatio * 100).toFixed(2)}% avg ratio)
          </div>
        </div>
      </div>

      {(channel === "All" || channel === "Logon") && (
        <div className="panel">
          <div className="flex justify-between items-center mb-5">
            <div>
              <h3 className="font-semibold text-white">Authentication activity (logon.csv)</h3>
              <p className="text-xs text-slate-500 mt-1">Login, logoff, after-hours, and workstation spread</p>
            </div>
            <span className="text-xs text-cyan-400">LOGON CHANNEL</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            {[
              { label: "Total logoffs", value: logon.totalLogoffs.toLocaleString() },
              { label: "Avg logins / user", value: logon.avgLoginsPerUser.toLocaleString() },
              { label: "Avg logins / active day", value: logon.avgLoginsPerActiveDay.toString() },
              { label: "Avg unique login PCs", value: logon.avgUniqueLoginPcs.toString() },
            ].map((stat) => (
              <div key={stat.label} className="rounded-lg border border-slate-800 bg-slate-900/60 p-4">
                <p className="text-xs text-slate-400">{stat.label}</p>
                <p className="text-xl font-bold text-white mt-2">{stat.value}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {(channel === "All" || channel === "Device") && (
        <div className="panel">
          <div className="flex justify-between items-center mb-5">
            <div>
              <h3 className="font-semibold text-white">Removable device activity (device.csv)</h3>
              <p className="text-xs text-slate-500 mt-1">USB connect and disconnect patterns across users</p>
            </div>
            <span className="text-xs text-emerald-400">DEVICE CHANNEL</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            {[
              { label: "Active device users", value: `${device.activeDeviceUsers} / ${activity.totalUsers}` },
              { label: "Avg events (all users)", value: device.avgDeviceEventsPerUser.toString() },
              { label: "Avg events (device users)", value: device.avgDeviceEventsAmongActiveUsers.toString() },
              { label: "Avg active device days", value: device.avgUniqueDeviceDaysAmongActiveUsers.toString() },
            ].map((stat) => (
              <div key={stat.label} className="rounded-lg border border-slate-800 bg-slate-900/60 p-4">
                <p className="text-xs text-slate-400">{stat.label}</p>
                <p className="text-xl font-bold text-white mt-2">{stat.value}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {(channel === "All" || channel === "HTTP") && (
        <div className="panel">
          <div className="flex justify-between items-center mb-5">
            <div>
              <h3 className="font-semibold text-white">Web browsing activity (http.csv)</h3>
              <p className="text-xs text-slate-500 mt-1">HTTP requests, URL/domain volume, and after-hours web usage</p>
            </div>
            <span className="text-xs text-purple-400">HTTP CHANNEL</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            {[
              { label: "Avg HTTP requests / user", value: http.avgHttpRequestsPerUser.toLocaleString() },
              { label: "Avg unique URLs / user", value: http.avgUniqueUrlsPerUser.toLocaleString() },
              { label: "Avg unique domains / user", value: http.avgUniqueDomainsPerUser.toLocaleString() },
              { label: "Avg HTTP / active day", value: http.avgHttpPerActiveDay.toString() },
            ].map((stat) => (
              <div key={stat.label} className="rounded-lg border border-slate-800 bg-slate-900/60 p-4">
                <p className="text-xs text-slate-400">{stat.label}</p>
                <p className="text-xl font-bold text-white mt-2">{stat.value}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <div className="panel">
          <h3 className="font-semibold text-white">Cohort activity prevalence</h3>
          <p className="text-xs text-slate-500 mt-1 mb-6">
            Share of the 1,000 users exhibiting each behaviour
          </p>
          <div className="space-y-5">
            {coverageBars.map((item) => (
              <div key={item.label}>
                <div className="flex justify-between text-sm mb-2 gap-3">
                  <span className="text-slate-300">{item.label}</span>
                  <span className="text-white font-semibold">
                    {item.count}{" "}
                    <span className="text-xs text-slate-500 font-normal">
                      ({((item.count / activity.totalUsers) * 100).toFixed(1)}%)
                    </span>
                  </span>
                </div>
                <div className="bar-track">
                  <div
                    className="bar-fill"
                    style={{
                      width: `${(item.count / activity.totalUsers) * 100}%`,
                      background: item.color,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="panel">
          <h3 className="font-semibold text-white">Flagged indicator breakdown</h3>
          <p className="text-xs text-slate-500 mt-1 mb-6">
            Users triggering each of the {summary.statistics.activityIndicators} monitoring rules
          </p>
          <div className="space-y-5">
            {summary.indicators.map((item, idx) => (
              <div key={item.name}>
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-slate-300">{item.name}</span>
                  <span className="text-white font-semibold">{item.count}</span>
                </div>
                <div className="bar-track">
                  <div
                    className="bar-fill"
                    style={{
                      width: `${(item.count / maxIndicator) * 100}%`,
                      background: indicatorColors[idx],
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="notice">
        <span className="text-amber-400 text-lg">ⓘ</span>
        <p className="text-xs text-slate-400">
          CERT Release 1 (R1) contains logon/logoff, USB device, and HTTP logs only. Separate file-access
          or application-event logs are not present in this dataset.
        </p>
      </div>
    </div>
  );
}
