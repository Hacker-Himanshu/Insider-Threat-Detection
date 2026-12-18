"use client";

import { useState } from "react";
import summary from "../../data/dashboard-summary.json";
import analytics from "../../data/user-analytics.json";

export default function RoleAnalyticsView() {
  const [roleSearch, setRoleSearch] = useState("");
  const [sortBy, setSortBy] = useState<"users" | "name">("users");

  const sortedRoles = [...analytics.roles].sort((a, b) =>
    sortBy === "users" ? b.users - a.users : a.role.localeCompare(b.role)
  );

  const filteredRoles = sortedRoles.filter((item) =>
    item.role.toLowerCase().includes(roleSearch.toLowerCase())
  );

  const byUsersDesc = [...analytics.roles].sort((a, b) => b.users - a.users);
  const largestRole = byUsersDesc[0];
  const smallestRole = byUsersDesc[byUsersDesc.length - 1];
  const topFiveTotal = byUsersDesc.slice(0, 5).reduce((sum, r) => sum + r.users, 0);

  return (
    <div className="p-5 md:p-8 space-y-7">
      <div className="flex flex-wrap justify-between items-end gap-4">
        <div>
          <div className="text-cyan-400 text-sm font-medium">ROLE ANALYTICS</div>
          <h2 className="text-2xl md:text-3xl font-bold text-white mt-2">
            LDAP Role Distribution &amp; Coverage
          </h2>
          <p className="text-slate-400 text-sm mt-2">
            Breakdown of the {analytics.roleCount} employee role categories mapped across CERT R1 user profiles.
          </p>
        </div>
        <div className="date-chip">{analytics.roleCount} ROLE CATEGORIES</div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">Role Categories</span>
            <span className="metric-icon" style={{ color: "#a78bfa", background: "#a78bfa18" }}>♧</span>
          </div>
          <div className="text-3xl font-bold mt-5 text-white">{analytics.roleCount}</div>
          <div className="text-xs text-slate-500 mt-2">Distinct LDAP role groups</div>
        </div>

        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">LDAP Role Matches</span>
            <span className="metric-icon" style={{ color: "#34d399", background: "#34d39918" }}>✓</span>
          </div>
          <div className="text-3xl font-bold mt-5 text-white">
            {summary.statistics.ldapMatches.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-2">
            {((summary.statistics.ldapMatches / analytics.totalUsers) * 100).toFixed(0)}% coverage of processed users
          </div>
        </div>

        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">Largest Role</span>
            <span className="metric-icon" style={{ color: "#38bdf8", background: "#38bdf818" }}>▲</span>
          </div>
          <div className="text-2xl font-bold mt-5 text-white">{largestRole.role}</div>
          <div className="text-xs text-slate-500 mt-2">
            {largestRole.users} users ({((largestRole.users / analytics.totalUsers) * 100).toFixed(1)}%)
          </div>
        </div>

        <div className="metric-card">
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-400">Smallest Role</span>
            <span className="metric-icon" style={{ color: "#fbbf24", background: "#fbbf2418" }}>▼</span>
          </div>
          <div className="text-2xl font-bold mt-5 text-white">{smallestRole.role}</div>
          <div className="text-xs text-slate-500 mt-2">
            {smallestRole.users} users ({((smallestRole.users / analytics.totalUsers) * 100).toFixed(1)}%)
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        <div className="panel xl:col-span-2">
          <div className="flex flex-wrap justify-between items-center gap-3 mb-6">
            <div>
              <h3 className="font-semibold text-white">Role distribution ranking</h3>
              <p className="text-xs text-slate-500 mt-1">
                Showing {filteredRoles.length} of {analytics.roleCount} roles
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => setSortBy("users")}
                className={`px-3 py-2 rounded-lg text-xs border transition ${
                  sortBy === "users"
                    ? "bg-cyan-950/60 border-cyan-700 text-cyan-300"
                    : "bg-slate-900/60 border-slate-700 text-slate-400 hover:text-white"
                }`}
              >
                Highest count
              </button>
              <button
                type="button"
                onClick={() => setSortBy("name")}
                className={`px-3 py-2 rounded-lg text-xs border transition ${
                  sortBy === "name"
                    ? "bg-cyan-950/60 border-cyan-700 text-cyan-300"
                    : "bg-slate-900/60 border-slate-700 text-slate-400 hover:text-white"
                }`}
              >
                A–Z
              </button>
              <input
                className="search-input"
                placeholder="Search roles..."
                value={roleSearch}
                onChange={(e) => setRoleSearch(e.target.value)}
              />
            </div>
          </div>

          <div className="space-y-4">
            {filteredRoles.map((item) => {
              const share = (item.users / analytics.totalUsers) * 100;
              return (
                <div key={item.role}>
                  <div className="flex justify-between text-sm mb-2 gap-3">
                    <span className="text-slate-300">{item.role}</span>
                    <span className="text-white font-semibold">
                      {item.users}{" "}
                      <span className="text-xs text-slate-500 font-normal">({share.toFixed(1)}%)</span>
                    </span>
                  </div>
                  <div className="bar-track">
                    <div
                      className="bar-fill"
                      style={{
                        width: `${(item.users / largestRole.users) * 100}%`,
                        background: "#38bdf8",
                      }}
                    />
                  </div>
                </div>
              );
            })}
            {filteredRoles.length === 0 && (
              <p className="text-sm text-slate-500 py-4">No roles match &ldquo;{roleSearch}&rdquo;.</p>
            )}
          </div>
        </div>

        <div className="panel">
          <h3 className="font-semibold text-white">Workforce concentration</h3>
          <p className="text-xs text-slate-500 mt-1">Top 5 roles vs remaining roles</p>

          <div className="summary-number mt-8">
            {((topFiveTotal / analytics.totalUsers) * 100).toFixed(1)}%
          </div>
          <div className="text-sm text-slate-300 mt-1">
            {topFiveTotal.toLocaleString()} users in top 5 roles
          </div>
          <div className="text-xs text-slate-500 mt-2">
            Remaining {analytics.totalUsers - topFiveTotal} users span 10 specialized roles
          </div>

          <div className="thin-divider my-6" />

          <div className="space-y-3 text-sm">
            {byUsersDesc.slice(0, 5).map((role, idx) => (
              <div key={role.role} className="flex justify-between items-center">
                <span className="text-slate-400">
                  {idx + 1}. {role.role}
                </span>
                <span className="text-cyan-400 font-semibold">{role.users}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="panel">
        <h3 className="font-semibold text-white mb-1">Role directory</h3>
        <p className="text-xs text-slate-500 mb-5">
          Complete LDAP role count table from aggregated user analytics
        </p>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead>
              <tr className="text-slate-500 border-b border-slate-800">
                <th className="py-3 font-medium">Role Category</th>
                <th className="py-3 font-medium">Users</th>
                <th className="py-3 font-medium">Workforce Share</th>
              </tr>
            </thead>
            <tbody>
              {filteredRoles.map((item) => (
                <tr key={item.role} className="border-b border-slate-800/70">
                  <td className="py-3 text-slate-300">{item.role}</td>
                  <td className="py-3 text-white font-semibold">{item.users}</td>
                  <td className="py-3 text-slate-400">
                    {((item.users / analytics.totalUsers) * 100).toFixed(1)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="notice">
        <span className="text-cyan-400 text-lg">ⓘ</span>
        <p className="text-xs text-slate-400">
          Role counts reflect aggregated LDAP role mappings for the 1,000 processed CERT R1 users.
          Individual employee identifiers and per-role risk labels are not exposed in this view.
        </p>
      </div>
    </div>
  );
}
