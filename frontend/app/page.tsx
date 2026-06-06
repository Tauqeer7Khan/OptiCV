'use client';

import React, { useState } from 'react';

// --- Types ---
interface Rewrite {
  original: string;
  suggested: string;
  reasoning: string;
}

// --- Main Application Component ---
export default function ResumeAnalyzerDashboard() {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [score, setScore] = useState<number | null>(null);
  const [rewrites, setRewrites] = useState<Rewrite[]>([]);

  const handleUpload = () => {
    setIsAnalyzing(true);
    // Simulate API calls to Phase 1, 2, and 3 backends
    setTimeout(() => {
      setScore(84);
      setRewrites([
        {
          original: "Responsible for fixing bugs in the app.",
          suggested: "Engineered robust application features and resolved critical defects, improving user retention by 15%.",
          reasoning: "Replaced passive verb 'Responsible for' and added quantifiable impact."
        }
      ]);
      setIsAnalyzing(false);
    }, 2000);
  };

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-50 p-8 font-sans">
      <div className="max-w-6xl mx-auto space-y-8">
        {/* Header */}
        <header className="border-b border-neutral-800 pb-6">
          <h1 className="text-3xl font-bold tracking-tight">AI Resume Analyzer</h1>
          <p className="text-neutral-400 mt-2">Enterprise-Grade Candidate Optimization Platform</p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Left Column: Upload & Score */}
          <div className="lg:col-span-1 space-y-6">
            <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
              <h2 className="text-lg font-semibold mb-4">Upload Resume</h2>
              <div className="border-2 border-dashed border-neutral-700 rounded-lg p-8 text-center hover:border-blue-500 transition-colors cursor-pointer" onClick={handleUpload}>
                <span className="text-neutral-400 text-sm">
                  {isAnalyzing ? "Analyzing NLP & ATS Compatibility..." : "Click to Upload PDF/DOCX"}
                </span>
              </div>
            </div>

            {score !== null && (
              <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6 text-center shadow-lg">
                <h2 className="text-neutral-400 text-sm uppercase tracking-wider mb-2">Overall ATS Score</h2>
                <div className="text-5xl font-bold text-green-400">{score}</div>
                <p className="text-sm text-neutral-500 mt-4">Top 12% of candidates</p>
              </div>
            )}
          </div>

          {/* Right Column: AI Feedback & Rewrites */}
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
              <h2 className="text-lg font-semibold mb-6">AI Rewrite Suggestions</h2>
              
              {rewrites.length === 0 && !isAnalyzing && (
                <div className="text-neutral-500 text-sm italic">Upload a resume to see intelligent XYZ formula rewrites.</div>
              )}

              <div className="space-y-4">
                {rewrites.map((item, idx) => (
                  <div key={idx} className="bg-neutral-950 border border-neutral-800 rounded-lg p-4 flex flex-col gap-3">
                    <div>
                      <span className="text-xs font-bold text-red-400 uppercase tracking-wide">Original</span>
                      <p className="text-sm text-neutral-400 line-through mt-1">{item.original}</p>
                    </div>
                    <div>
                      <span className="text-xs font-bold text-green-400 uppercase tracking-wide">AI Suggestion</span>
                      <p className="text-sm text-neutral-100 font-medium mt-1">{item.suggested}</p>
                    </div>
                    <div className="bg-neutral-900 p-2 rounded text-xs text-neutral-400 mt-2 border border-neutral-800">
                      💡 <strong>Reasoning:</strong> {item.reasoning}
                    </div>
                    <div className="flex justify-end gap-2 mt-2">
                      <button className="px-3 py-1 text-xs bg-neutral-800 hover:bg-neutral-700 rounded text-neutral-200 transition-colors">Reject</button>
                      <button className="px-3 py-1 text-xs bg-blue-600 hover:bg-blue-700 rounded text-white font-medium transition-colors">Approve Edit</button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
