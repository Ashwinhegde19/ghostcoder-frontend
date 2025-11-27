"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const DiffHighlighter = ({ code }: { code: string }) => {
  const lines = code.split("\n");
  return (
    <div className="font-mono text-sm">
      {lines.map((line, i) => {
        let className = "text-gray-300";
        if (line.startsWith("+") && !line.startsWith("+++")) {
          className = "text-green-400 bg-green-900/30";
        } else if (line.startsWith("-") && !line.startsWith("---")) {
          className = "text-red-400 bg-red-900/30";
        } else if (line.startsWith("@@")) {
          className = "text-cyan-400";
        } else if (line.startsWith("diff") || line.startsWith("---") || line.startsWith("+++")) {
          className = "text-purple-400 font-semibold";
        }
        return (
          <div key={i} className={`px-2 ${className}`}>
            {line || " "}
          </div>
        );
      })}
    </div>
  );
};

interface Bug {
  file: string;
  line: number;
  column: number;
  severity: string;
  message: string;
  symbol: string;
  message_id: string;
}

interface SummonResponse {
  status: string;
  task_id: string;
  score: number;
  bugs: Bug[];
  ghost_fix: string | null;
  files_scanned: number;
  repo_url: string;
}

export default function Home() {
  const [repoUrl, setRepoUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<SummonResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const summonGhost = async () => {
    if (!repoUrl.trim()) {
      setError("Please enter a repository URL");
      return;
    }
    setLoading(true);
    setError(null);
    setResponse(null);
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      const res = await fetch(`${apiUrl}/summon`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repo_url: repoUrl }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Failed to summon ghost");
      }
      const data: SummonResponse = await res.json();
      setResponse(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case "fatal": return "text-red-500 bg-red-500/10 border-red-500/30";
      case "error": return "text-orange-400 bg-orange-400/10 border-orange-400/30";
      case "warning": return "text-yellow-400 bg-yellow-400/10 border-yellow-400/30";
      default: return "text-purple-400 bg-purple-400/10 border-purple-400/30";
    }
  };

  const getScoreGrade = (score: number): string => {
    if (score >= 9) return "A";
    if (score >= 7) return "B";
    if (score >= 5) return "C";
    if (score >= 3) return "D";
    return "F";
  };

  const getScoreColor = (score: number) => {
    if (score >= 9) return "text-green-400";
    if (score >= 7) return "text-lime-400";
    if (score >= 5) return "text-yellow-400";
    if (score >= 3) return "text-orange-400";
    return "text-red-500";
  };

  return (
    <div className="min-h-screen bg-slate-950 text-purple-400">
      <div className="absolute inset-0 bg-gradient-to-br from-purple-900/20 via-slate-950 to-violet-900/20" />
      <div className="relative z-10 container mx-auto px-4 py-16">
        <div className="text-center mb-12">
          <h1 className="text-6xl font-bold mb-4 bg-gradient-to-r from-purple-400 via-violet-400 to-purple-600 bg-clip-text text-transparent">
            👻 GhostCoder
          </h1>
          <p className="text-purple-300/70 text-lg">
            AI-powered repo revival — scan, analyze, fix
          </p>
        </div>

        <Card className="max-w-2xl mx-auto bg-slate-900/80 border-purple-500/30 backdrop-blur-sm">
          <CardHeader>
            <CardTitle className="text-purple-300">Summon the Ghost</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <input
              type="url"
              placeholder="https://github.com/username/repo"
              value={repoUrl}
              onChange={(e) => setRepoUrl(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && summonGhost()}
              className="w-full px-4 py-3 bg-slate-800/50 border border-purple-500/30 rounded-lg text-purple-100 placeholder-purple-400/50 focus:outline-none focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500"
            />
            <Button
              onClick={summonGhost}
              disabled={loading}
              className="w-full bg-gradient-to-r from-purple-600 to-violet-600 hover:from-purple-500 hover:to-violet-500 text-white font-semibold py-3 transition-all duration-300 hover:shadow-lg hover:shadow-purple-500/25"
            >
              {loading ? (
                <span className="animate-pulse">👻 Summoning...</span>
              ) : (
                "👻 Summon Ghost"
              )}
            </Button>
            {error && <p className="text-red-400 text-center">{error}</p>}
          </CardContent>
        </Card>

        {response && (
          <div className="mt-8 max-w-4xl mx-auto space-y-6">
            <Card className="bg-slate-900/80 border-purple-500/30 backdrop-blur-sm">
              <CardHeader>
                <CardTitle className="text-purple-300 flex items-center justify-between">
                  <span>📊 Scan Results</span>
                  <div className="text-right">
                    <span className={`text-4xl font-bold ${getScoreColor(response.score)}`}>
                      {getScoreGrade(response.score)}
                    </span>
                    <p className="text-sm text-purple-400/70">{response.score.toFixed(1)}/10</p>
                  </div>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-3 gap-4 text-sm">
                  <div className="bg-slate-800/50 p-3 rounded-lg border border-purple-500/20">
                    <span className="text-purple-400/70">Files Scanned</span>
                    <p className="text-2xl font-bold text-purple-200">{response.files_scanned}</p>
                  </div>
                  <div className="bg-slate-800/50 p-3 rounded-lg border border-purple-500/20">
                    <span className="text-purple-400/70">Issues Found</span>
                    <p className="text-2xl font-bold text-purple-200">{response.bugs.length}</p>
                  </div>
                  <div className="bg-slate-800/50 p-3 rounded-lg border border-purple-500/20">
                    <span className="text-purple-400/70">Errors</span>
                    <p className="text-2xl font-bold text-red-400">
                      {response.bugs.filter(b => b.severity === "error" || b.severity === "fatal").length}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>

            {response.ghost_fix && (
              <Card className="bg-slate-900/80 border-green-500/30 backdrop-blur-sm overflow-hidden">
                <CardHeader className="bg-gradient-to-r from-green-900/30 to-emerald-900/20">
                  <CardTitle className="text-green-400 flex items-center gap-2">
                    <span className="text-2xl">👻</span>
                    <span>Ghost Fix Suggestion</span>
                  </CardTitle>
                </CardHeader>
                <CardContent className="p-0">
                  <div className="bg-slate-950/80 p-4 overflow-x-auto">
                    <DiffHighlighter code={response.ghost_fix} />
                  </div>
                  <div className="p-4 border-t border-green-500/20 flex gap-3">
                    <Button
                      onClick={() => {
                        navigator.clipboard.writeText(response.ghost_fix || "");
                        alert("Patch copied to clipboard!");
                      }}
                      className="bg-slate-700 hover:bg-slate-600 text-white"
                    >
                      📋 Copy Patch
                    </Button>
                    <Button
                      onClick={() => alert("🚧 Apply Fix coming soon! For now, copy the patch and apply manually with: git apply patch.diff")}
                      className="bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-500 hover:to-emerald-500 text-white"
                    >
                      ✨ Apply Fix (Mock)
                    </Button>
                  </div>
                </CardContent>
              </Card>
            )}

            {response.bugs.length > 0 && (
              <Card className="bg-slate-900/80 border-purple-500/30 backdrop-blur-sm">
                <CardHeader>
                  <CardTitle className="text-purple-300">🐛 Issues Detected</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  {response.bugs.map((bug, idx) => (
                    <div key={idx} className={`p-4 rounded-lg border ${getSeverityColor(bug.severity)}`}>
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-mono text-sm">{bug.file}:{bug.line}:{bug.column}</span>
                        <span className="text-xs uppercase font-semibold px-2 py-1 rounded bg-current/10">
                          {bug.severity}
                        </span>
                      </div>
                      <p className="text-purple-200">{bug.message}</p>
                      <p className="text-xs text-purple-400/60 mt-1">
                        {bug.symbol} ({bug.message_id})
                      </p>
                    </div>
                  ))}
                </CardContent>
              </Card>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
