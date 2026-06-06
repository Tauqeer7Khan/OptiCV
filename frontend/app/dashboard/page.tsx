import { Suspense } from 'react';
import { UploadCloud, FileText, CheckCircle, TrendingUp, AlertCircle } from 'lucide-react';

export default function Dashboard() {
  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8">
      <header className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Overview</h1>
          <p className="text-gray-400 mt-1">Manage your resumes and track your career progress.</p>
        </div>
        <button className="bg-primary text-primary-foreground px-4 py-2 rounded-md font-medium flex items-center gap-2 hover:opacity-90 transition-opacity">
          <UploadCloud className="w-5 h-5" />
          Upload Resume
        </button>
      </header>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <MetricCard title="Total Resumes" value="4" icon={<FileText className="w-5 h-5 text-gray-400" />} />
        <MetricCard title="Avg. ATS Score" value="82%" icon={<CheckCircle className="w-5 h-5 text-green-500" />} trend="+5%" />
        <MetricCard title="Career Alignment" value="Strong" icon={<TrendingUp className="w-5 h-5 text-blue-500" />} />
        <MetricCard title="Critical Warnings" value="2" icon={<AlertCircle className="w-5 h-5 text-red-500" />} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Recent Analyses */}
        <div className="lg:col-span-2 border border-gray-800 rounded-lg bg-[#0a0a0a] p-6">
          <h2 className="text-xl font-semibold mb-4">Recent Analyses</h2>
          <div className="space-y-4">
            <AnalysisRow name="Software Engineer Resume v3" score={88} date="2 hours ago" />
            <AnalysisRow name="Product Manager Target" score={71} date="Yesterday" />
            <AnalysisRow name="Tech Lead Resume" score={94} date="3 days ago" />
          </div>
        </div>

        {/* Skill Gap Radar / Overview */}
        <div className="border border-gray-800 rounded-lg bg-[#0a0a0a] p-6">
          <h2 className="text-xl font-semibold mb-4">Skill Gaps</h2>
          <div className="flex flex-col gap-3">
            <div className="flex justify-between items-center p-3 rounded-md bg-gray-900 border border-gray-800">
              <span className="font-medium">Kubernetes</span>
              <span className="text-sm text-red-400">Missing</span>
            </div>
            <div className="flex justify-between items-center p-3 rounded-md bg-gray-900 border border-gray-800">
              <span className="font-medium">React</span>
              <span className="text-sm text-green-400">Strong</span>
            </div>
            <div className="flex justify-between items-center p-3 rounded-md bg-gray-900 border border-gray-800">
              <span className="font-medium">AWS</span>
              <span className="text-sm text-yellow-400">Underrepresented</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function MetricCard({ title, value, icon, trend }: { title: string, value: string, icon: React.ReactNode, trend?: string }) {
  return (
    <div className="border border-gray-800 rounded-lg p-6 bg-[#0a0a0a]">
      <div className="flex justify-between items-start mb-4">
        <h3 className="text-sm font-medium text-gray-400">{title}</h3>
        {icon}
      </div>
      <div className="flex items-end gap-2">
        <div className="text-3xl font-bold">{value}</div>
        {trend && <div className="text-sm text-green-500 font-medium mb-1">{trend}</div>}
      </div>
    </div>
  );
}

function AnalysisRow({ name, score, date }: { name: string, score: number, date: string }) {
  const getScoreColor = (s: number) => {
    if (s >= 85) return 'text-green-500';
    if (s >= 70) return 'text-yellow-500';
    return 'text-red-500';
  };

  return (
    <div className="flex items-center justify-between p-4 rounded-md bg-gray-900 border border-gray-800 hover:bg-gray-800 transition-colors cursor-pointer">
      <div>
        <h4 className="font-medium">{name}</h4>
        <p className="text-sm text-gray-400">{date}</p>
      </div>
      <div className="flex items-center gap-4">
        <div className="text-right">
          <div className={`text-xl font-bold ${getScoreColor(score)}`}>{score}</div>
          <div className="text-xs text-gray-400 uppercase tracking-wider">ATS Score</div>
        </div>
        <button className="text-sm font-medium text-primary hover:underline">View Report</button>
      </div>
    </div>
  );
}
