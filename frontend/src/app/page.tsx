"use client";

import { useState } from "react";
import Link from "next/link";
import {
  Bot,
  Brain,
  Cpu,
  FileSearch,
  Globe,
  Lock,
  Mic,
  Moon,
  Plug,
  ScanSearch,
  Shield,
  ShieldAlert,
  Sparkles,
  Sun,
  Workflow,
} from "lucide-react";
import { NeuralOrbit } from "@/components/NeuralOrbit";
import { Lang, TRANSLATIONS } from "@/lib/i18n";

export default function LandingPage() {
  const [lang, setLang] = useState<Lang>("en");
  const [dark, setDark] = useState(true);
  const t = TRANSLATIONS[lang];

  const toggleTheme = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
  };

  const features = [
    { icon: Brain, title: "Personal AI Brain", desc: "Modular multi-provider intelligence with Gemini, OpenAI, and Anthropic server-side adapters." },
    { icon: ScanSearch, title: "Universal AI Scanner", desc: "Heuristic URL, email, message, payment, subscription, and QR analysis with evidence and risk labels." },
    { icon: ShieldAlert, title: "AI Intent Shield", desc: "Simulates high-impact actions, shows data accessed and risks, and waits for your explicit approval." },
    { icon: Bot, title: "12 Specialized Agents", desc: "Orchestrated lifecycle: Understand → Plan → Check Permissions → Execute → Verify → Report." },
    { icon: FileSearch, title: "File Intelligence", desc: "Private per-user storage with validation, SHA-256 duplicate detection, and secure downloads." },
    { icon: Workflow, title: "Automation Center", desc: "Create trigger-based workflows with pause/resume control and auditable execution state." },
    { icon: Plug, title: "Connected Apps", desc: "Official OAuth 2.0 ready registry for Drive, Gmail, Calendar, Outlook, Dropbox, Notion, Slack, GitHub." },
    { icon: Mic, title: "Tamil-First Voice Ready", desc: "Designed around Tamil-first accessibility with scalable multilingual interface support." },
  ];

  const agents = [
    "Personal Security Agent", "Research Agent", "File Management Agent", "Document Intelligence Agent",
    "Voice Assistant Agent", "Automation Agent", "App Integration Agent", "Personal Memory Agent",
    "Task Planning Agent", "Privacy Guardian Agent", "Digital Identity Agent", "Subscription Guardian Agent",
  ];

  return (
    <div id="home" className="min-h-screen neural-grid">
      {/* Header */}
      <header className="sticky top-0 z-50 glass-panel border-x-0 border-t-0">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link href="#home" className="flex items-center gap-2 font-bold tracking-wider text-sm sm:text-base">
            <Shield className="w-6 h-6 text-cyan-electric" />
            <span>{t.brand}</span>
          </Link>
          <nav className="hidden lg:flex items-center gap-6 text-sm opacity-85">
            <a href="#home" className="hover:text-cyan-electric transition">{t.navHome}</a>
            <a href="#features" className="hover:text-cyan-electric transition">{t.navFeatures}</a>
            <a href="#security" className="hover:text-cyan-electric transition">{t.navSecurity}</a>
            <a href="#agents" className="hover:text-cyan-electric transition">{t.navAgents}</a>
            <a href="#integrations" className="hover:text-cyan-electric transition">{t.navIntegrations}</a>
            <a href="#about" className="hover:text-cyan-electric transition">{t.navAbout}</a>
          </nav>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setLang(lang === "en" ? "ta" : "en")}
              className="px-2.5 py-1.5 rounded-lg glass-panel text-xs font-medium flex items-center gap-1 hover:border-cyan-electric/60"
              aria-label="Toggle language"
            >
              <Globe className="w-3.5 h-3.5" />
              {lang === "en" ? "தமிழ்" : "EN"}
            </button>
            <button
              onClick={toggleTheme}
              className="p-2 rounded-lg glass-panel hover:border-cyan-electric/60"
              aria-label="Toggle theme"
            >
              {dark ? <Sun className="w-4 h-4 text-cyan-electric" /> : <Moon className="w-4 h-4" />}
            </button>
            <Link
              href="/login"
              className="hidden sm:inline-flex px-3.5 py-1.5 rounded-lg text-sm hover:text-cyan-electric transition"
            >
              {t.login}
            </Link>
            <Link
              href="/register"
              className="px-4 py-1.5 rounded-lg bg-cyan-electric text-obsidian font-semibold text-sm hover:brightness-110 transition"
            >
              {t.getStarted}
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 pt-16 pb-20 grid lg:grid-cols-2 gap-12 items-center">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full glass-panel text-xs font-medium text-cyan-electric mb-6">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Version 1.0 — Neural OS Ecosystem</span>
          </div>
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-[1.08] bg-gradient-to-r from-cyan-electric via-blue-400 to-violet-neural bg-clip-text text-transparent">
            {t.heroTitle}
          </h1>
          <p className="mt-5 text-base sm:text-lg opacity-80 max-w-xl leading-relaxed">
            {t.heroSub}
          </p>
          <p className="mt-3 text-sm text-cyan-electric/90 font-medium">
            {t.tagline}
          </p>
          <div className="mt-8 flex flex-wrap gap-4">
            <Link
              href="/register"
              className="px-6 py-3 rounded-xl bg-cyan-electric text-obsidian font-bold hover:brightness-110 transition shadow-[0_0_25px_rgba(0,229,255,0.3)]"
            >
              {t.getStarted}
            </Link>
            <Link
              href="/dashboard"
              className="px-6 py-3 rounded-xl glass-panel font-semibold hover:border-cyan-electric/60 transition"
            >
              {t.meetYourAI}
            </Link>
          </div>
        </div>
        <div className="flex flex-col items-center">
          <NeuralOrbit />
        </div>
      </section>

      {/* Features */}
      <section id="features" className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <h2 className="text-3xl font-bold">One Unified Personal AI Ecosystem</h2>
          <p className="mt-2 opacity-75 text-sm sm:text-base">
            Built with honest integration states, server-side security, and real database persistence.
          </p>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {features.map((f) => (
            <div key={f.title} className="glass-panel rounded-2xl p-5 hover:border-cyan-electric/50 transition">
              <f.icon className="w-7 h-7 text-cyan-electric mb-3" />
              <h3 className="font-semibold mb-1.5">{f.title}</h3>
              <p className="text-sm opacity-75 leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* AI Security & Intent Shield */}
      <section id="security" className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <div className="glass-panel rounded-3xl p-8 sm:p-12 grid lg:grid-cols-2 gap-10 items-center">
          <div>
            <span className="text-xs uppercase tracking-widest text-violet-neural font-semibold">
              Signature Technology
            </span>
            <h2 className="mt-2 text-3xl font-bold">AI Intent Shield</h2>
            <p className="mt-3 opacity-80 leading-relaxed">
              Before any high-impact agent action runs, AI Intent Shield identifies the target,
              shows exactly what data will be accessed, estimates risk, and waits for your explicit
              approval. Every decision is recorded in an auditable history.
            </p>
            <div className="mt-6 flex flex-wrap gap-2 text-xs font-semibold">
              <span className="px-3 py-1 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">LOW</span>
              <span className="px-3 py-1 rounded-full bg-amber-500/15 text-amber-400 border border-amber-500/30">MEDIUM</span>
              <span className="px-3 py-1 rounded-full bg-orange-500/15 text-orange-400 border border-orange-500/30">HIGH</span>
              <span className="px-3 py-1 rounded-full bg-red-500/15 text-red-400 border border-red-500/30">CRITICAL</span>
            </div>
          </div>
          <div className="space-y-3">
            {[
              "1. Understand user intent & target resource",
              "2. Inspect data accessed & expected changes",
              "3. Evaluate risk level & request explicit approval",
              "4. Record auditable decision & verify outcome",
            ].map((step) => (
              <div key={step} className="glass-panel rounded-xl px-4 py-3 text-sm flex items-center gap-3">
                <Lock className="w-4 h-4 text-cyan-electric shrink-0" />
                <span>{step}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* AI Agents */}
      <section id="agents" className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <div className="text-center max-w-2xl mx-auto mb-10">
          <h2 className="text-3xl font-bold">12 Specialized Personal AI Agents</h2>
          <p className="mt-2 opacity-75 text-sm">
            Coordinated by a central orchestrator operating strictly within granted permissions.
          </p>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
          {agents.map((name) => (
            <div key={name} className="glass-panel rounded-xl p-4 text-sm font-medium flex items-center gap-2.5">
              <Cpu className="w-4 h-4 text-violet-neural shrink-0" />
              <span>{name}</span>
            </div>
          ))}
        </div>
      </section>

      {/* Integrations */}
      <section id="integrations" className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <div className="text-center max-w-2xl mx-auto mb-10">
          <h2 className="text-3xl font-bold">Official OAuth 2.0 Connector Registry</h2>
          <p className="mt-2 opacity-75 text-sm">
            We never ask for third-party passwords and never display unverified apps as connected.
          </p>
        </div>
        <div className="flex flex-wrap justify-center gap-3">
          {["Google Drive", "Gmail", "Google Calendar", "Microsoft Outlook", "OneDrive", "Dropbox", "Notion", "Slack", "GitHub"].map((app) => (
            <span key={app} className="px-4 py-2 rounded-xl glass-panel text-sm font-medium">
              {app}
            </span>
          ))}
        </div>
      </section>

      {/* About / Digital Life Awareness + Pricing-ready */}
      <section id="about" className="max-w-7xl mx-auto px-4 sm:px-6 py-16 grid md:grid-cols-2 gap-6">
        <div className="glass-panel rounded-2xl p-6">
          <span className="text-xs uppercase tracking-widest text-cyan-electric font-semibold">
            Research Concept
          </span>
          <h3 className="mt-2 text-2xl font-bold">AI Digital Life Awareness Engine</h3>
          <p className="mt-2 text-sm opacity-80 leading-relaxed">
            Helping you understand permission exposure, unexpected subscriptions, and digital
            activity consequences — clearly distinguishing implemented features from future
            research concepts.
          </p>
        </div>
        <div className="glass-panel rounded-2xl p-6">
          <span className="text-xs uppercase tracking-widest text-violet-neural font-semibold">
            Pricing-Ready Architecture
          </span>
          <h3 className="mt-2 text-2xl font-bold">Transparent Plans Coming Soon</h3>
          <p className="mt-2 text-sm opacity-80 leading-relaxed">
            Core personal security scanning, memory, file intelligence, and Intent Shield run
            in your self-hosted workspace without invented pricing or hidden charges.
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/10 py-10 mt-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm opacity-75">
          <div className="flex items-center gap-2 font-semibold">
            <Shield className="w-5 h-5 text-cyan-electric" />
            <span>AI PERSONAL SECURITY</span>
          </div>
          <p>{t.tagline}</p>
        </div>
      </footer>
    </div>
  );
}
