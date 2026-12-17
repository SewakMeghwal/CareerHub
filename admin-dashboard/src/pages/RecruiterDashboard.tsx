import React, { useEffect, useState } from "react";
import { Briefcase, Calendar, CheckCircle2, Plus, Users } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api, formatINR } from "@/lib/api";
import { Badge, Button, Card, StatCard } from "@/components/ui/Primitives";

export function RecruiterDashboard() {
  const [stats, setStats] = useState<any>(null);
  const [companies, setCompanies] = useState<any[]>([]);
  const [jobs, setJobs] = useState<any[]>([]);
  const [applications, setApplications] = useState<any[]>([]);
  const [tab, setTab] = useState<"overview" | "jobs" | "applicants" | "company">("overview");
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState("");

  // Job creation form state
  const [showJobForm, setShowJobForm] = useState(false);
  const [jobTitle, setJobTitle] = useState("");
  const [jobCompany, setJobCompany] = useState("");
  const [jobLocation, setJobLocation] = useState("Bengaluru, Karnataka");
  const [jobSalaryMin, setJobSalaryMin] = useState("800000");
  const [jobSalaryMax, setJobSalaryMax] = useState("1500000");
  const [jobSkills, setJobSkills] = useState("Python, Django, PostgreSQL");
  const [jobDesc, setJobDesc] = useState("");

  const loadData = async () => {
    setLoading(true);
    try {
      const [dashRes, compRes, jobsRes, appsRes] = await Promise.all([
        api.get("/recruiters/dashboard/"),
        api.get("/jobs/companies/?mine=true"),
        api.get("/jobs/?mine=true"),
        api.get("/applications/"),
      ]);
      setStats(dashRes.data);
      const compList = compRes.data.results || compRes.data || [];
      setCompanies(compList);
      if (compList.length > 0 && !jobCompany) {
        setJobCompany(compList[0].id);
      }
      setJobs(jobsRes.data.results || jobsRes.data || []);
      setApplications(appsRes.data.results || appsRes.data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleCreateJob = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post("/jobs/", {
      company: jobCompany,
      title: jobTitle,
      location: jobLocation,
      salary_min: Number(jobSalaryMin),
      salary_max: Number(jobSalaryMax),
      description: jobDesc || `We are hiring a ${jobTitle} in ${jobLocation}.`,
      skills: jobSkills.split(",").map((s) => s.trim()).filter(Boolean),
      is_published: true,
    });
    setShowJobForm(false);
    setJobTitle("");
    setJobDesc("");
    await loadData();
  };

  const togglePublish = async (job: any) => {
    await api.patch(`/jobs/${job.id}/`, { is_published: !job.is_published });
    await loadData();
  };

  const updateAppStatus = async (appId: string, status: string) => {
    await api.patch(`/applications/${appId}/status/`, { status });
    await loadData();
  };

  const filteredApps = statusFilter
    ? applications.filter((a) => a.status === statusFilter)
    : applications;

  const pipelineData = Object.entries(stats?.pipeline_breakdown || {}).map(([name, count]) => ({
    name: name.replace("_", " "),
    count,
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#101828] dark:text-white">Recruiter Console</h1>
          <p className="text-sm text-[#64748B]">Manage job postings, candidates, and hiring pipeline</p>
        </div>
        <div className="flex gap-2">
          {(["overview", "jobs", "applicants", "company"] as const).map((t) => (
            <Button
              key={t}
              variant={tab === t ? "primary" : "outline"}
              size="sm"
              onClick={() => setTab(t)}
            >
              {t.charAt(0).toUpperCase() + t.slice(1)}
            </Button>
          ))}
        </div>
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
            <StatCard label="Total Jobs" value={stats?.total_jobs ?? 0} icon={<Briefcase className="h-5 w-5" />} />
            <StatCard label="Active Jobs" value={stats?.active_jobs ?? 0} icon={<CheckCircle2 className="h-5 w-5" />} />
            <StatCard label="Applications" value={stats?.total_applications ?? 0} icon={<Users className="h-5 w-5" />} />
            <StatCard
              label="Interviews Scheduled"
              value={stats?.interviews_scheduled ?? 0}
              icon={<Calendar className="h-5 w-5" />}
            />
          </div>

          {tab === "overview" && (
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
              <Card>
                <h2 className="mb-4 text-base font-semibold">Hiring Pipeline</h2>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={pipelineData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                      <XAxis dataKey="name" fontSize={12} />
                      <YAxis allowDecimals={false} fontSize={12} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#4F46E5" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Card>

              <Card>
                <h2 className="mb-4 text-base font-semibold">Top Performing Jobs</h2>
                <div className="space-y-3">
                  {(stats?.top_jobs || []).map((j: any) => (
                    <div
                      key={j.id}
                      className="flex items-center justify-between rounded-xl border border-slate-100 p-3 dark:border-slate-800"
                    >
                      <div>
                        <p className="text-sm font-medium">{j.title}</p>
                        <p className="text-xs text-[#64748B]">{j.views_count} views</p>
                      </div>
                      <Badge color={j.is_published ? "green" : "slate"}>
                        {j.app_count} applicants
                      </Badge>
                    </div>
                  ))}
                </div>
              </Card>
            </div>
          )}

          {tab === "jobs" && (
            <Card className="space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-semibold">Job Postings</h2>
                <Button size="sm" onClick={() => setShowJobForm((v) => !v)}>
                  <Plus className="h-4 w-4" /> Post Job
                </Button>
              </div>

              {showJobForm && (
                <form onSubmit={handleCreateJob} className="grid grid-cols-1 gap-3 rounded-xl bg-slate-50 p-4 dark:bg-slate-800/50 md:grid-cols-2">
                  <input
                    required
                    placeholder="Job Title"
                    value={jobTitle}
                    onChange={(e) => setJobTitle(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
                  />
                  <select
                    value={jobCompany}
                    onChange={(e) => setJobCompany(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
                  >
                    {companies.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.name}
                      </option>
                    ))}
                  </select>
                  <input
                    placeholder="Location"
                    value={jobLocation}
                    onChange={(e) => setJobLocation(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
                  />
                  <input
                    placeholder="Skills (comma-separated)"
                    value={jobSkills}
                    onChange={(e) => setJobSkills(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
                  />
                  <input
                    type="number"
                    placeholder="Min Salary (INR)"
                    value={jobSalaryMin}
                    onChange={(e) => setJobSalaryMin(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
                  />
                  <input
                    type="number"
                    placeholder="Max Salary (INR)"
                    value={jobSalaryMax}
                    onChange={(e) => setJobSalaryMax(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
                  />
                  <textarea
                    placeholder="Job Description"
                    value={jobDesc}
                    onChange={(e) => setJobDesc(e.target.value)}
                    className="md:col-span-2 rounded-xl border border-slate-200 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
                  />
                  <div className="md:col-span-2 flex justify-end gap-2">
                    <Button type="button" variant="outline" size="sm" onClick={() => setShowJobForm(false)}>
                      Cancel
                    </Button>
                    <Button type="submit" size="sm">Publish Job</Button>
                  </div>
                </form>
              )}

              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-200 text-xs uppercase text-[#64748B] dark:border-slate-800">
                    <tr>
                      <th className="py-3">Title</th>
                      <th className="py-3">Location</th>
                      <th className="py-3">Salary (INR)</th>
                      <th className="py-3">Status</th>
                      <th className="py-3 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {jobs.map((job) => (
                      <tr key={job.id}>
                        <td className="py-3 font-medium">{job.title}</td>
                        <td className="py-3 text-[#64748B]">{job.location}</td>
                        <td className="py-3">
                          {formatINR(job.salary_min)} - {formatINR(job.salary_max)}
                        </td>
                        <td className="py-3">
                          <Badge color={job.is_published ? "green" : "slate"}>
                            {job.is_published ? "Published" : "Draft"}
                          </Badge>
                        </td>
                        <td className="py-3 text-right">
                          <Button variant="outline" size="sm" onClick={() => togglePublish(job)}>
                            {job.is_published ? "Unpublish" : "Publish"}
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          )}

          {tab === "applicants" && (
            <Card className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h2 className="text-base font-semibold">Candidate Applications</h2>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="rounded-xl border border-slate-200 px-3 py-1.5 text-sm dark:border-slate-700 dark:bg-slate-900"
                >
                  <option value="">All Statuses</option>
                  <option value="applied">Applied</option>
                  <option value="under_review">Under Review</option>
                  <option value="shortlisted">Shortlisted</option>
                  <option value="interview_scheduled">Interview Scheduled</option>
                  <option value="selected">Selected</option>
                  <option value="rejected">Rejected</option>
                </select>
              </div>
              <div className="space-y-3">
                {filteredApps.map((app) => (
                  <div
                    key={app.id}
                    className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 p-4 dark:border-slate-800"
                  >
                    <div>
                      <p className="font-semibold">{app.applicant_name || app.applicant_email}</p>
                      <p className="text-xs text-[#64748B]">
                        Applied for <span className="font-medium">{app.job_detail?.title}</span>
                      </p>
                    </div>
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge color="indigo">{app.status.replace("_", " ")}</Badge>
                      <Button size="sm" variant="outline" onClick={() => updateAppStatus(app.id, "shortlisted")}>
                        Shortlist
                      </Button>
                      <Button size="sm" variant="secondary" onClick={() => updateAppStatus(app.id, "interview_scheduled")}>
                        Schedule Interview
                      </Button>
                      <Button size="sm" variant="danger" onClick={() => updateAppStatus(app.id, "rejected")}>
                        Reject
                      </Button>
                    </div>
                  </div>
                ))}
                {filteredApps.length === 0 && (
                  <p className="py-8 text-center text-sm text-[#64748B]">No applications found.</p>
                )}
              </div>
            </Card>
          )}

          {tab === "company" && (
            <Card className="space-y-4">
              <h2 className="text-base font-semibold">Your Companies</h2>
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                {companies.map((c) => (
                  <div key={c.id} className="rounded-xl border border-slate-200 p-4 dark:border-slate-800">
                    <div className="flex items-center justify-between">
                      <h3 className="font-semibold">{c.name}</h3>
                      <Badge color={c.is_verified ? "green" : "amber"}>
                        {c.is_verified ? "Verified" : "Pending"}
                      </Badge>
                    </div>
                    <p className="mt-1 text-xs text-[#64748B]">
                      {c.industry} • {c.location}
                    </p>
                    <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">{c.description}</p>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </>
      )}
    </div>
  );
}
