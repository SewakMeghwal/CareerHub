import React, { useEffect, useState } from "react";
import { BookOpen, Briefcase, Building2, Code2, ShieldAlert, Users } from "lucide-react";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { api } from "@/lib/api";
import { Badge, Button, Card, StatCard } from "@/components/ui/Primitives";

const COLORS = ["#4F46E5", "#7C3AED", "#16A34A", "#F59E0B"];

export function AdminDashboard() {
  const [analytics, setAnalytics] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState("");
  const [loading, setLoading] = useState(true);

  const loadAdminData = async () => {
    setLoading(true);
    try {
      const [anRes, usersRes] = await Promise.all([
        api.get("/analytics/admin/"),
        api.get(`/analytics/admin/users/?search=${encodeURIComponent(search)}&role=${roleFilter}`),
      ]);
      setAnalytics(anRes.data);
      setUsers(usersRes.data.results || usersRes.data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAdminData();
  }, [roleFilter]);

  const toggleUserActive = async (userId: string) => {
    await api.post(`/analytics/admin/users/${userId}/toggle_active/`);
    await loadAdminData();
  };

  const roleChartData = Object.entries(analytics?.role_distribution || {}).map(([name, value]) => ({
    name: name.replace("_", " "),
    value,
  }));

  const totals = analytics?.totals || {};

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#101828] dark:text-white">Platform Administration</h1>
        <p className="text-sm text-[#64748B]">Global CareerHub metrics, users, and content governance</p>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Card key={i} className="h-28 animate-pulse bg-slate-100 dark:bg-slate-800" />
          ))}
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard label="Total Users" value={totals.users ?? 0} icon={<Users className="h-5 w-5" />} />
            <StatCard label="Companies" value={totals.companies ?? 0} icon={<Building2 className="h-5 w-5" />} />
            <StatCard label="Jobs Posted" value={totals.jobs ?? 0} icon={<Briefcase className="h-5 w-5" />} />
            <StatCard label="Courses" value={totals.courses ?? 0} icon={<BookOpen className="h-5 w-5" />} />
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            <Card>
              <h2 className="mb-4 text-base font-semibold">User Role Distribution</h2>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={roleChartData} dataKey="value" nameKey="name" outerRadius={80} label>
                      {roleChartData.map((_, idx) => (
                        <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <Card className="lg:col-span-2 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h2 className="text-base font-semibold">User Management</h2>
                <div className="flex gap-2">
                  <input
                    placeholder="Search email or name..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && loadAdminData()}
                    className="rounded-xl border border-slate-200 px-3 py-1.5 text-sm dark:border-slate-700 dark:bg-slate-900"
                  />
                  <select
                    value={roleFilter}
                    onChange={(e) => setRoleFilter(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-1.5 text-sm dark:border-slate-700 dark:bg-slate-900"
                  >
                    <option value="">All Roles</option>
                    <option value="job_seeker">Job Seeker</option>
                    <option value="recruiter">Recruiter</option>
                    <option value="admin">Admin</option>
                  </select>
                  <Button size="sm" onClick={loadAdminData}>Search</Button>
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-200 text-xs uppercase text-[#64748B] dark:border-slate-800">
                    <tr>
                      <th className="py-2.5">User</th>
                      <th className="py-2.5">Role</th>
                      <th className="py-2.5">Status</th>
                      <th className="py-2.5 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {users.map((u) => (
                      <tr key={u.id}>
                        <td className="py-2.5">
                          <p className="font-medium">{u.full_name || "—"}</p>
                          <p className="text-xs text-[#64748B]">{u.email}</p>
                        </td>
                        <td className="py-2.5">
                          <Badge color={u.role === "admin" ? "indigo" : u.role === "recruiter" ? "green" : "slate"}>
                            {u.role}
                          </Badge>
                        </td>
                        <td className="py-2.5">
                          <Badge color={u.is_active ? "green" : "red"}>
                            {u.is_active ? "Active" : "Suspended"}
                          </Badge>
                        </td>
                        <td className="py-2.5 text-right">
                          <Button
                            size="sm"
                            variant={u.is_active ? "outline" : "primary"}
                            onClick={() => toggleUserActive(u.id)}
                          >
                            {u.is_active ? "Suspend" : "Activate"}
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
