"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  Activity,
  Bot,
  Brain,
  CheckCircle2,
  Database,
  FileSearch,
  Home,
  KeyRound,
  LogOut,
  Plug,
  ScanSearch,
  Settings,
  Shield,
  ShieldAlert,
  Trash2,
  Upload,
  Workflow,
  XCircle,
} from "lucide-react";
import { NeuralOrbit } from "@/components/NeuralOrbit";
import { apiFetch, clearToken, getToken } from "@/lib/api";

type Tab =
  | "overview"
  | "chat"
  | "scanner"
  | "network"
  | "apimgmt"
  | "intent"
  | "agents"
  | "apps"
  | "files"
  | "memory"
  | "automations"
  | "security"
  | "settings";

const RISK_BADGE: Record<string, string> = {
  LOW: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
  MEDIUM: "bg-amber-500/15 text-amber-400 border-amber-500/30",
  HIGH: "bg-orange-500/15 text-orange-400 border-orange-500/30",
  CRITICAL: "bg-red-500/15 text-red-400 border-red-500/30",
};

export default function DashboardPage() {
  const router = useRouter();
  const [tab, setTab] = useState<Tab>("overview");
  const [user, setUser] = useState<any>(null);
  const [sysStatus, setSysStatus] = useState<any>(null);
  const [notice, setNotice] = useState("");

  // AI Chat
  const [models, setModels] = useState<any[]>([]);
  const [modelId, setModelId] = useState("gemini-2.5-flash");
  const [chatInput, setChatInput] = useState("");
  const [chatLog, setChatLog] = useState<{ role: string; text: string; status?: string }[]>([]);

  // Scanner
  const [scanType, setScanType] = useState("url");
  const [scanContent, setScanContent] = useState("");
  const [scanResult, setScanResult] = useState<any>(null);
  const [scanHistory, setScanHistory] = useState<any[]>([]);

  // Intent Shield
  const [intentActions, setIntentActions] = useState<any[]>([]);
  const [intentTitle, setIntentTitle] = useState("");
  const [intentDesc, setIntentDesc] = useState("");
  const [intentTarget, setIntentTarget] = useState("");
  const [intentData, setIntentData] = useState("");
  const [intentChanges, setIntentChanges] = useState("");

  // Agents
  const [agents, setAgents] = useState<any[]>([]);
  const [agentRuns, setAgentRuns] = useState<any[]>([]);
  const [selectedAgent, setSelectedAgent] = useState("personal_security");
  const [agentGoal, setAgentGoal] = useState("");

  // Apps
  const [connectors, setConnectors] = useState<any[]>([]);

  // Memory
  const [memories, setMemories] = useState<any[]>([]);
  const [memTitle, setMemTitle] = useState("");
  const [memContent, setMemContent] = useState("");

  // Files
  const [files, setFiles] = useState<any[]>([]);

  // Automations
  const [automations, setAutomations] = useState<any[]>([]);
  const [autoName, setAutoName] = useState("");
  const [autoAction, setAutoAction] = useState("");

  // Sessions
  const [sessions, setSessions] = useState<any[]>([]);

  // API Management Center & Health
  const [apiHealth, setApiHealth] = useState<"checking" | "online" | "offline">("checking");
  const [providers, setProviders] = useState<any[]>([]);
  const [auditLogs, setAuditLogs] = useState<any[]>([]);

  // Network Security & Threat Intel
  const [dnsInput, setDnsInput] = useState("");
  const [dnsResult, setDnsResult] = useState<any>(null);
  const [ipInput, setIpInput] = useState("");
  const [ipResult, setIpResult] = useState<any>(null);

  const loadAll = async () => {
    const [hl, me, st, md, sh, ia, ag, ar, cn, mm, fl, au, se, pv, al] = await Promise.all([
      apiFetch("/system/health"),
      apiFetch("/auth/me"),
      apiFetch("/system/status"),
      apiFetch("/ai/models"),
      apiFetch("/scanner/history"),
      apiFetch("/intent-shield/actions"),
      apiFetch("/agents"),
      apiFetch("/agents/runs"),
      apiFetch("/connectors"),
      apiFetch("/memory"),
      apiFetch("/files"),
      apiFetch("/automations"),
      apiFetch("/auth/sessions"),
      apiFetch("/api-management/providers"),
      apiFetch("/api-management/audit-logs"),
    ]);
    setApiHealth(hl?.status === "ok" ? "online" : "offline");
    setUser(me);
    setSysStatus(st);
    setModels(md.models || []);
    setScanHistory(sh || []);
    setIntentActions(ia.actions || []);
    setAgents(ag.agents || []);
    setAgentRuns(ar.runs || []);
    setConnectors(cn.connectors || []);
    setMemories(mm.memories || []);
    setFiles(fl.files || []);
    setAutomations(au.automations || []);
    setSessions(se || []);
    setProviders(pv.providers || []);
    setAuditLogs(al.logs || []);
  };

  useEffect(() => {
    if (!getToken()) {
      router.replace("/login");
      return;
    }
    loadAll().catch(() => {
      clearToken();
      router.replace("/login");
    });
  }, [router]);

  const logout = async () => {
    try {
      await apiFetch("/auth/logout", { method: "POST" });
    } catch {
      // ignore
    }
    clearToken();
    router.push("/login");
  };

  const sendChat = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!chatInput.trim()) return;
    const msg = chatInput.trim();
    setChatInput("");
    setChatLog((prev) => [...prev, { role: "user", text: msg }]);
    try {
      const res = await apiFetch("/ai/chat", {
        method: "POST",
        body: JSON.stringify({ message: msg, model_id: modelId }),
      });
      setChatLog((prev) => [
        ...prev,
        { role: "assistant", text: res.reply, status: res.provider_status },
      ]);
    } catch (err: any) {
      setNotice(err.message);
    }
  };

  const runScan = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!scanContent.trim()) return;
    try {
      const res = await apiFetch("/scanner/analyze", {
        method: "POST",
        body: JSON.stringify({ scan_type: scanType, content: scanContent }),
      });
      setScanResult(res);
      setScanHistory((prev) => [res, ...prev]);
    } catch (err: any) {
      setNotice(err.message);
    }
  };

  const proposeIntent = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiFetch("/intent-shield/actions", {
        method: "POST",
        body: JSON.stringify({
          title: intentTitle,
          user_intent: intentDesc,
          target_resource: intentTarget,
          data_accessed: intentData,
          expected_changes: intentChanges,
        }),
      });
      setIntentActions((prev) => [res, ...prev]);
      setIntentTitle("");
      setIntentDesc("");
      setIntentTarget("");
      setIntentData("");
      setIntentChanges("");
    } catch (err: any) {
      setNotice(err.message);
    }
  };

  const decideIntent = async (id: number, decision: "approve" | "cancel") => {
    try {
      const res = await apiFetch(`/intent-shield/actions/${id}/decide`, {
        method: "POST",
        body: JSON.stringify({ decision }),
      });
      setIntentActions((prev) => prev.map((a) => (a.id === id ? res : a)));
    } catch (err: any) {
      setNotice(err.message);
    }
  };

  const runAgent = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!agentGoal.trim()) return;
    try {
      const res = await apiFetch("/agents/run", {
        method: "POST",
        body: JSON.stringify({ agent_id: selectedAgent, goal: agentGoal }),
      });
      setAgentRuns((prev) => [res, ...prev]);
      setAgentGoal("");
    } catch (err: any) {
      setNotice(err.message);
    }
  };

  const addMemory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!memTitle.trim() || !memContent.trim()) return;
    const res = await apiFetch("/memory", {
      method: "POST",
      body: JSON.stringify({ category: "preference", title: memTitle, content: memContent }),
    });
    setMemories((prev) => [res, ...prev]);
    setMemTitle("");
    setMemContent("");
  };

  const delMemory = async (id: number) => {
    await apiFetch(`/memory/${id}`, { method: "DELETE" });
    setMemories((prev) => prev.filter((m) => m.id !== id));
  };

  const uploadFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    const fd = new FormData();
    fd.append("file", f);
    try {
      const res = await apiFetch("/files/upload", { method: "POST", body: fd });
      setFiles((prev) => [res, ...prev]);
      setNotice(res.is_duplicate ? "Duplicate file detected via SHA-256." : "File uploaded securely.");
    } catch (err: any) {
      setNotice(err.message);
    }
    e.target.value = "";
  };

  const delFile = async (id: number) => {
    await apiFetch(`/files/${id}`, { method: "DELETE" });
    setFiles((prev) => prev.filter((f) => f.id !== id));
  };

  const addAutomation = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!autoName.trim() || !autoAction.trim()) return;
    const res = await apiFetch("/automations", {
      method: "POST",
      body: JSON.stringify({
        name: autoName,
        trigger_type: "file_upload",
        trigger_config: "*.pdf",
        action_description: autoAction,
      }),
    });
    setAutomations((prev) => [res, ...prev]);
    setAutoName("");
    setAutoAction("");
  };

  const toggleAutomation = async (id: number) => {
    const res = await apiFetch(`/automations/${id}/toggle`, { method: "POST" });
    setAutomations((prev) => prev.map((a) => (a.id === id ? res : a)));
  };

  const toggleProvider = async (providerId: string) => {
    try {
      const res = await apiFetch(`/api-management/providers/${providerId}/toggle`, { method: "POST" });
      setProviders((prev) => prev.map((p) => (p.provider_id === providerId ? { ...p, enabled: res.enabled } : p)));
      const al = await apiFetch("/api-management/audit-logs");
      setAuditLogs(al.logs || []);
    } catch (err: any) {
      setNotice(err.message);
    }
  };

  const testProvider = async (providerId: string) => {
    try {
      const res = await apiFetch(`/api-management/providers/${providerId}/test`, { method: "POST" });
      setNotice(`${providerId}: ${res.status} — ${res.message}`);
      const [pv, al] = await Promise.all([
        apiFetch("/api-management/providers"),
        apiFetch("/api-management/audit-logs"),
      ]);
      setProviders(pv.providers || []);
      setAuditLogs(al.logs || []);
    } catch (err: any) {
      setNotice(err.message);
    }
  };

  const runDnsCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!dnsInput.trim()) return;
    try {
      const res = await apiFetch("/network-security/dns-check", {
        method: "POST",
        body: JSON.stringify({ domain: dnsInput.trim() }),
      });
      setDnsResult(res);
    } catch (err: any) {
      setNotice(err.message);
    }
  };

  const runIpCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ipInput.trim()) return;
    try {
      const res = await apiFetch("/network-security/ip-reputation", {
        method: "POST",
        body: JSON.stringify({ ip: ipInput.trim() }),
      });
      setIpResult(res);
    } catch (err: any) {
      setNotice(err.message);
    }
  };

  const navItems: { id: Tab; label: string; icon: any }[] = [
    { id: "overview", label: "Command Center", icon: Home },
    { id: "chat", label: "AI Assistant", icon: Brain },
    { id: "scanner", label: "Security Scanner", icon: ScanSearch },
    { id: "network", label: "Network Security", icon: Activity },
    { id: "apimgmt", label: "API Management", icon: KeyRound },
    { id: "intent", label: "Intent Shield", icon: ShieldAlert },
    { id: "agents", label: "AI Agents", icon: Bot },
    { id: "apps", label: "Connected Apps", icon: Plug },
    { id: "files", label: "File Intelligence", icon: FileSearch },
    { id: "memory", label: "Personal Memory", icon: Database },
    { id: "automations", label: "Automations", icon: Workflow },
    { id: "security", label: "Security Center", icon: Shield },
    { id: "settings", label: "Settings", icon: Settings },
  ];

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center text-sm opacity-75">
        Loading Personal AI Command Center...
      </div>
    );
  }

  return (
    <div className="min-h-screen flex bg-obsidian text-slate-100">
      {/* Left Sidebar */}
      <aside className="hidden md:flex w-64 flex-col border-r border-white/10 bg-navy p-4 shrink-0">
        <div className="flex items-center gap-2 font-bold text-sm tracking-wider mb-6 px-2">
          <Shield className="w-5 h-5 text-cyan-electric" />
          <span>AI PERSONAL SECURITY</span>
        </div>
        <nav className="space-y-1 flex-1 overflow-y-auto">
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => setTab(item.id)}
              className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-sm transition ${
                tab === item.id
                  ? "bg-cyan-electric/15 text-cyan-electric border border-cyan-electric/30"
                  : "text-slate-300 hover:bg-white/5"
              }`}
            >
              <item.icon className="w-4 h-4 shrink-0" />
              <span>{item.label}</span>
            </button>
          ))}
        </nav>
        <button
          onClick={logout}
          className="mt-4 flex items-center gap-2 px-3 py-2 rounded-xl text-sm text-red-300 hover:bg-red-500/10"
        >
          <LogOut className="w-4 h-4" />
          <span>Logout</span>
        </button>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col min-w-0">
        <header className="h-14 border-b border-white/10 px-4 sm:px-6 flex items-center justify-between bg-navy/60">
          <h1 className="font-semibold text-sm sm:text-base truncate">
            {navItems.find((n) => n.id === tab)?.label}
          </h1>
          <div className="flex items-center gap-3 text-xs">
            <span
              className={`px-2.5 py-0.5 rounded-full border font-medium ${
                apiHealth === "online"
                  ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/30"
                  : "bg-red-500/15 text-red-300 border-red-500/30"
              }`}
            >
              API: {apiHealth}
            </span>
            <span className="hidden sm:inline opacity-75">{user.full_name} ({user.preferred_language})</span>
            <button onClick={logout} className="md:hidden text-red-300">Logout</button>
          </div>
        </header>

        {notice && (
          <div className="mx-4 sm:mx-6 mt-4 p-3 rounded-xl bg-cyan-electric/10 border border-cyan-electric/30 text-xs flex items-center justify-between">
            <span>{notice}</span>
            <button onClick={() => setNotice("")} className="opacity-70 hover:opacity-100">✕</button>
          </div>
        )}

        <div className="flex-1 p-4 sm:p-6 overflow-y-auto space-y-6">
          {tab === "overview" && (
            <div className="space-y-6">
              <div className="glass-panel rounded-3xl p-6 grid md:grid-cols-2 gap-6 items-center">
                <div>
                  <h2 className="text-2xl font-bold">Welcome, {user.full_name}</h2>
                  <p className="text-sm opacity-75 mt-1">My Personal AI Command Center — Neural OS v1.0</p>
                  <div className="mt-5 flex flex-wrap gap-2">
                    <button onClick={() => setTab("scanner")} className="px-4 py-2 rounded-xl bg-cyan-electric text-obsidian text-xs font-bold">
                      Run Security Scan
                    </button>
                    <button onClick={() => setTab("chat")} className="px-4 py-2 rounded-xl glass-panel text-xs font-semibold">
                      Open AI Assistant
                    </button>
                    <button onClick={() => setTab("intent")} className="px-4 py-2 rounded-xl glass-panel text-xs font-semibold">
                      Intent Shield
                    </button>
                  </div>
                </div>
                <NeuralOrbit compact />
              </div>
              <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
                {[
                  { label: "Security Scans", value: scanHistory.length },
                  { label: "Intent Shield Items", value: intentActions.length },
                  { label: "Personal Memories", value: memories.length },
                  { label: "Uploaded Files", value: files.length },
                ].map((c) => (
                  <div key={c.label} className="glass-panel rounded-2xl p-4">
                    <div className="text-xs opacity-70">{c.label}</div>
                    <div className="text-2xl font-bold text-cyan-electric mt-1">{c.value}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === "chat" && (
            <div className="max-w-3xl space-y-4">
              <div className="flex flex-wrap items-center gap-3">
                <label className="text-xs opacity-75">Model:</label>
                <select
                  value={modelId}
                  onChange={(e) => setModelId(e.target.value)}
                  className="px-3 py-1.5 rounded-lg bg-navy-low border border-white/15 text-xs"
                >
                  {models.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.name} ({m.configured ? "Configured" : "API Key Missing"})
                    </option>
                  ))}
                </select>
              </div>
              <div className="glass-panel rounded-2xl p-4 min-h-[260px] space-y-3">
                {chatLog.length === 0 && (
                  <p className="text-xs opacity-60">Send a message to test the Personal AI Brain adapter.</p>
                )}
                {chatLog.map((m, i) => (
                  <div
                    key={i}
                    className={`p-3 rounded-xl text-sm ${
                      m.role === "user"
                        ? "bg-cyan-electric/15 ml-auto max-w-[85%]"
                        : "bg-white/5 mr-auto max-w-[90%]"
                    }`}
                  >
                    <div className="text-[10px] uppercase opacity-60 mb-1">
                      {m.role} {m.status === "not_configured" ? "• provider not configured" : ""}
                    </div>
                    {m.text}
                  </div>
                ))}
              </div>
              <form onSubmit={sendChat} className="flex gap-2">
                <input
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  placeholder="Ask your Personal AI..."
                  className="flex-1 px-4 py-2.5 rounded-xl bg-navy-low border border-white/15 text-sm outline-none focus:border-cyan-electric"
                />
                <button type="submit" className="px-5 py-2.5 rounded-xl bg-cyan-electric text-obsidian font-bold text-sm">
                  Send
                </button>
              </form>
            </div>
          )}

          {tab === "scanner" && (
            <div className="max-w-3xl space-y-5">
              <form onSubmit={runScan} className="glass-panel rounded-2xl p-5 space-y-4">
                <div className="flex flex-wrap gap-2">
                  {["url", "email", "message", "payment", "subscription", "qr"].map((t) => (
                    <button
                      type="button"
                      key={t}
                      onClick={() => setScanType(t)}
                      className={`px-3 py-1 rounded-lg text-xs uppercase font-semibold ${
                        scanType === t ? "bg-cyan-electric text-obsidian" : "bg-white/5 opacity-80"
                      }`}
                    >
                      {t}
                    </button>
                  ))}
                </div>
                <textarea
                  rows={4}
                  value={scanContent}
                  onChange={(e) => setScanContent(e.target.value)}
                  placeholder="Paste a URL, email text, suspicious message, payment alert, subscription terms, or QR payload..."
                  className="w-full p-3 rounded-xl bg-navy-low border border-white/15 text-sm outline-none focus:border-cyan-electric"
                />
                <button type="submit" className="px-5 py-2.5 rounded-xl bg-cyan-electric text-obsidian font-bold text-sm">
                  Analyze Now
                </button>
              </form>
              {scanResult && (
                <div className="glass-panel rounded-2xl p-5 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold">Scan Result ({scanResult.scan_type.toUpperCase()})</span>
                    <span className={`px-3 py-1 rounded-full border text-xs font-bold ${RISK_BADGE[scanResult.risk_level] || ""}`}>
                      {scanResult.risk_level}
                    </span>
                  </div>
                  <p className="text-sm opacity-85">{scanResult.summary}</p>
                  <div>
                    <div className="text-xs font-semibold opacity-70 mb-1">Evidence:</div>
                    <ul className="list-disc list-inside text-xs space-y-1 opacity-85">
                      {scanResult.evidence.map((e: string, i: number) => <li key={i}>{e}</li>)}
                    </ul>
                  </div>
                  <div>
                    <div className="text-xs font-semibold opacity-70 mb-1">Recommendations:</div>
                    <ul className="list-disc list-inside text-xs space-y-1 opacity-85">
                      {scanResult.recommendations.map((r: string, i: number) => <li key={i}>{r}</li>)}
                    </ul>
                  </div>
                </div>
              )}
            </div>
          )}

          {tab === "network" && (
            <div className="grid lg:grid-cols-2 gap-6 max-w-5xl">
              <form onSubmit={runDnsCheck} className="glass-panel rounded-2xl p-5 space-y-3 h-fit">
                <h2 className="font-bold text-sm">Domain DNS Security Check</h2>
                <div className="flex gap-2">
                  <input value={dnsInput} onChange={(e) => setDnsInput(e.target.value)} placeholder="example.com" className="flex-1 px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                  <button type="submit" className="px-4 py-2 rounded-xl bg-cyan-electric text-obsidian font-bold text-sm">Check</button>
                </div>
                {dnsResult && (
                  <pre className="p-3 rounded-xl bg-black/30 text-xs overflow-x-auto">{JSON.stringify(dnsResult, null, 2)}</pre>
                )}
              </form>
              <form onSubmit={runIpCheck} className="glass-panel rounded-2xl p-5 space-y-3 h-fit">
                <h2 className="font-bold text-sm">IP Reputation Check (SSRF Guarded)</h2>
                <div className="flex gap-2">
                  <input value={ipInput} onChange={(e) => setIpInput(e.target.value)} placeholder="8.8.8.8" className="flex-1 px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                  <button type="submit" className="px-4 py-2 rounded-xl bg-cyan-electric text-obsidian font-bold text-sm">Lookup</button>
                </div>
                {ipResult && (
                  <pre className="p-3 rounded-xl bg-black/30 text-xs overflow-x-auto">{JSON.stringify(ipResult, null, 2)}</pre>
                )}
              </form>
            </div>
          )}

          {tab === "apimgmt" && (
            <div className="space-y-6 max-w-5xl">
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {providers.map((p) => (
                  <div key={p.provider_id} className="glass-panel rounded-2xl p-4 space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-sm">{p.display_name}</span>
                      <span className={`text-[10px] px-2 py-0.5 rounded-full border ${
                        p.configured ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/30" : "bg-white/5 text-slate-300 border-white/15"
                      }`}>
                        {p.configured ? "Configured" : "Not Configured"}
                      </span>
                    </div>
                    <div className="text-xs opacity-70">{p.category} • {p.env_var}</div>
                    <div className="text-[11px] opacity-65">Status: {p.last_status} • Calls: {p.usage_count} • Errors: {p.error_count}</div>
                    <div className="flex gap-2 pt-1">
                      <button onClick={() => testProvider(p.provider_id)} className="px-3 py-1 rounded-lg bg-cyan-electric/20 text-cyan-electric text-xs font-medium">
                        Test
                      </button>
                      <button onClick={() => toggleProvider(p.provider_id)} className="px-3 py-1 rounded-lg bg-white/10 text-xs">
                        {p.enabled ? "Disable" : "Enable"}
                      </button>
                    </div>
                  </div>
                ))}
              </div>
              {auditLogs.length > 0 && (
                <div className="glass-panel rounded-2xl p-4 space-y-2">
                  <h3 className="text-sm font-semibold">Recent API Audit Logs</h3>
                  {auditLogs.slice(0, 12).map((l) => (
                    <div key={l.id} className="text-xs border-t border-white/10 pt-2 flex justify-between gap-4">
                      <span><strong>{l.provider_id}</strong> ({l.action}): {l.message}</span>
                      <span className="opacity-70 shrink-0">{l.status}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {tab === "intent" && (
            <div className="grid lg:grid-cols-2 gap-6">
              <form onSubmit={proposeIntent} className="glass-panel rounded-2xl p-5 space-y-3 h-fit">
                <h2 className="font-bold">Propose Action to Intent Shield</h2>
                <input required value={intentTitle} onChange={(e) => setIntentTitle(e.target.value)} placeholder="Action title (e.g., Share report PDF)" className="w-full px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <input required value={intentDesc} onChange={(e) => setIntentDesc(e.target.value)} placeholder="User intent" className="w-full px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <input required value={intentTarget} onChange={(e) => setIntentTarget(e.target.value)} placeholder="Target resource (e.g., Google Drive / Team)" className="w-full px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <input required value={intentData} onChange={(e) => setIntentData(e.target.value)} placeholder="Data accessed" className="w-full px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <input required value={intentChanges} onChange={(e) => setIntentChanges(e.target.value)} placeholder="Expected changes" className="w-full px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <button type="submit" className="px-4 py-2 rounded-xl bg-cyan-electric text-obsidian font-bold text-sm">
                  Evaluate & Queue for Approval
                </button>
              </form>
              <div className="space-y-3">
                {intentActions.length === 0 && <p className="text-xs opacity-60">No Intent Shield actions yet.</p>}
                {intentActions.map((a) => (
                  <div key={a.id} className="glass-panel rounded-2xl p-4 space-y-2 text-sm">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold">{a.title}</span>
                      <span className={`px-2 py-0.5 rounded-full border text-[10px] font-bold ${RISK_BADGE[a.risk_level] || ""}`}>
                        {a.risk_level}
                      </span>
                    </div>
                    <div className="text-xs opacity-75">Target: {a.target_resource} • Data: {a.data_accessed}</div>
                    <div className="text-xs opacity-75">Status: <strong>{a.status}</strong> — {a.verification_note}</div>
                    {a.status === "pending_approval" && (
                      <div className="flex gap-2 pt-1">
                        <button onClick={() => decideIntent(a.id, "approve")} className="px-3 py-1 rounded-lg bg-emerald-500/20 text-emerald-300 text-xs flex items-center gap-1">
                          <CheckCircle2 className="w-3.5 h-3.5" /> Approve
                        </button>
                        <button onClick={() => decideIntent(a.id, "cancel")} className="px-3 py-1 rounded-lg bg-red-500/20 text-red-300 text-xs flex items-center gap-1">
                          <XCircle className="w-3.5 h-3.5" /> Cancel
                        </button>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === "agents" && (
            <div className="space-y-5">
              <form onSubmit={runAgent} className="glass-panel rounded-2xl p-4 flex flex-col sm:flex-row gap-3">
                <select value={selectedAgent} onChange={(e) => setSelectedAgent(e.target.value)} className="px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm">
                  {agents.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
                </select>
                <input value={agentGoal} onChange={(e) => setAgentGoal(e.target.value)} placeholder="Describe goal for agent orchestration..." className="flex-1 px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <button type="submit" className="px-4 py-2 rounded-xl bg-cyan-electric text-obsidian font-bold text-sm">Run Agent</button>
              </form>
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
                {agents.map((a) => (
                  <div key={a.id} className="glass-panel rounded-xl p-4">
                    <div className="font-semibold text-sm text-cyan-electric">{a.name}</div>
                    <div className="text-xs opacity-75 mt-1">{a.role}</div>
                  </div>
                ))}
              </div>
              {agentRuns.length > 0 && (
                <div className="glass-panel rounded-2xl p-4 space-y-2">
                  <h3 className="text-sm font-semibold">Recent Agent Runs</h3>
                  {agentRuns.map((r) => (
                    <div key={r.id} className="text-xs border-t border-white/10 pt-2 opacity-85">{r.result_summary}</div>
                  ))}
                </div>
              )}
            </div>
          )}

          {tab === "apps" && (
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {connectors.map((c) => (
                <div key={c.id} className="glass-panel rounded-2xl p-4 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-sm">{c.name}</span>
                    <span className="text-[10px] px-2 py-0.5 rounded-full bg-white/10">
                      {c.configured ? "Ready" : "Not Configured"}
                    </span>
                  </div>
                  <div className="text-xs opacity-70">{c.category} • Scopes: {c.permissions.join(", ")}</div>
                  <div className="text-[11px] opacity-60">Env: {c.required_env.join(", ")}</div>
                </div>
              ))}
            </div>
          )}

          {tab === "files" && (
            <div className="space-y-4 max-w-3xl">
              <label className="glass-panel rounded-2xl p-6 flex flex-col items-center justify-center gap-2 cursor-pointer border-dashed hover:border-cyan-electric/60">
                <Upload className="w-6 h-6 text-cyan-electric" />
                <span className="text-sm font-medium">Upload a private file (PDF, TXT, CSV, MD, Office, Image)</span>
                <input type="file" onChange={uploadFile} className="hidden" />
              </label>
              <div className="space-y-2">
                {files.map((f) => (
                  <div key={f.id} className="glass-panel rounded-xl px-4 py-3 flex items-center justify-between text-sm">
                    <div>
                      <div className="font-medium">
                        {f.original_name}{" "}
                        {f.is_duplicate && <span className="text-[10px] text-amber-300">(duplicate SHA-256)</span>}
                      </div>
                      <div className="text-xs opacity-60">{f.size_bytes} bytes • {f.category}</div>
                    </div>
                    <button onClick={() => delFile(f.id)} className="text-red-300 hover:text-red-200 p-1">
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === "memory" && (
            <div className="max-w-3xl space-y-4">
              <form onSubmit={addMemory} className="glass-panel rounded-2xl p-4 space-y-3">
                <input value={memTitle} onChange={(e) => setMemTitle(e.target.value)} placeholder="Memory title" className="w-full px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <textarea rows={2} value={memContent} onChange={(e) => setMemContent(e.target.value)} placeholder="Approved personal context or preference..." className="w-full px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <button type="submit" className="px-4 py-2 rounded-xl bg-cyan-electric text-obsidian font-bold text-sm">Save Memory</button>
              </form>
              <div className="space-y-2">
                {memories.map((m) => (
                  <div key={m.id} className="glass-panel rounded-xl p-4 flex items-start justify-between gap-3">
                    <div>
                      <div className="font-semibold text-sm">{m.title}</div>
                      <div className="text-xs opacity-80 mt-1">{m.content}</div>
                    </div>
                    <button onClick={() => delMemory(m.id)} className="text-red-300 p-1">
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === "automations" && (
            <div className="max-w-3xl space-y-4">
              <form onSubmit={addAutomation} className="glass-panel rounded-2xl p-4 space-y-3">
                <input value={autoName} onChange={(e) => setAutoName(e.target.value)} placeholder="Workflow name (e.g., Summarize uploaded PDFs)" className="w-full px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <input value={autoAction} onChange={(e) => setAutoAction(e.target.value)} placeholder="Action description" className="w-full px-3 py-2 rounded-xl bg-navy-low border border-white/15 text-sm" />
                <button type="submit" className="px-4 py-2 rounded-xl bg-cyan-electric text-obsidian font-bold text-sm">Create Workflow</button>
              </form>
              <div className="space-y-2">
                {automations.map((a) => (
                  <div key={a.id} className="glass-panel rounded-xl p-4 flex items-center justify-between text-sm">
                    <div>
                      <div className="font-semibold">{a.name}</div>
                      <div className="text-xs opacity-75">{a.trigger_type} → {a.action_description}</div>
                    </div>
                    <button onClick={() => toggleAutomation(a.id)} className="px-3 py-1 rounded-lg bg-white/10 text-xs">
                      {a.is_active ? "Active (Pause)" : "Paused (Resume)"}
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === "security" && (
            <div className="space-y-4 max-w-3xl">
              <div className="glass-panel rounded-2xl p-4">
                <h3 className="font-semibold text-sm mb-2">Recent Scan History ({scanHistory.length})</h3>
                <div className="space-y-2">
                  {scanHistory.map((s) => (
                    <div key={s.id} className="flex items-center justify-between text-xs border-t border-white/10 pt-2">
                      <span className="truncate max-w-[70%]">{s.scan_type.toUpperCase()}: {s.target_preview}</span>
                      <span className={`px-2 py-0.5 rounded-full border font-bold ${RISK_BADGE[s.risk_level] || ""}`}>{s.risk_level}</span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="glass-panel rounded-2xl p-4">
                <h3 className="font-semibold text-sm mb-2">Active Sessions ({sessions.length})</h3>
                {sessions.map((s) => (
                  <div key={s.id} className="text-xs border-t border-white/10 py-2 flex justify-between">
                    <span>{s.device_name}</span>
                    <span className={s.revoked ? "text-red-300" : "text-emerald-300"}>
                      {s.revoked ? "Revoked" : "Active"}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === "settings" && (
            <div className="max-w-2xl glass-panel rounded-2xl p-5 space-y-3 text-sm">
              <h2 className="font-bold">Account & Integration Status</h2>
              <div className="text-xs opacity-80">Email: {user.email}</div>
              <div className="text-xs opacity-80">Language: {user.preferred_language}</div>
              <div className="text-xs opacity-80">
                AI Providers configured:{" "}
                {sysStatus ? Object.entries(sysStatus.ai_providers).map(([k, v]) => `${k}=${v ? "yes" : "no"}`).join(", ") : "..."}
              </div>
              <div className="text-xs opacity-80">
                SMTP Email Delivery: {sysStatus?.email_smtp ? "configured" : "not configured"}
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
