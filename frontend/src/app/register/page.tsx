"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Shield } from "lucide-react";
import { API_BASE, apiFetch, setToken } from "@/lib/api";

export default function RegisterPage() {
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [language, setLanguage] = useState("ta");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [oauth, setOauth] = useState<{ google: boolean; github: boolean }>({
    google: false,
    github: false,
  });

  useEffect(() => {
    apiFetch("/auth/oauth/providers")
      .then((res) => {
        setOauth({
          google: Boolean(res?.google?.configured),
          github: Boolean(res?.github?.configured),
        });
      })
      .catch(() => {});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await apiFetch("/auth/register", {
        method: "POST",
        body: JSON.stringify({
          full_name: fullName,
          email: email.trim().toLowerCase(),
          password,
          preferred_language: language,
        }),
      });
      setToken(data.access_token);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  const startOAuth = (provider: "google" | "github") => {
    if (!oauth[provider]) {
      setError(
        `${provider === "google" ? "Google" : "GitHub"} OAuth is not configured on the server yet.`
      );
      return;
    }
    window.location.href = `${API_BASE}/auth/oauth/${provider}/login`;
  };

  return (
    <div className="min-h-screen neural-grid flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md glass-panel rounded-3xl p-8">
        <Link href="/" className="flex items-center gap-2 font-bold tracking-wider mb-6">
          <Shield className="w-6 h-6 text-cyan-electric" />
          <span>AI PERSONAL SECURITY</span>
        </Link>
        <h1 className="text-2xl font-bold mb-1">Create Your Account</h1>
        <p className="text-sm opacity-75 mb-6">Your personal AI ecosystem starts here.</p>
        {error && (
          <div className="mb-4 p-3 rounded-xl bg-red-500/15 border border-red-500/30 text-red-300 text-sm">
            {error}
          </div>
        )}

        <div className="space-y-2.5 mb-5">
          <button
            type="button"
            onClick={() => startOAuth("google")}
            className="w-full py-2.5 px-4 rounded-xl bg-white/5 hover:bg-white/10 border border-white/15 text-sm font-medium flex items-center justify-between transition"
          >
            <span>Continue with Google</span>
            <span className="text-[11px] opacity-60">
              {oauth.google ? "Ready" : "Not configured"}
            </span>
          </button>
          <button
            type="button"
            onClick={() => startOAuth("github")}
            className="w-full py-2.5 px-4 rounded-xl bg-white/5 hover:bg-white/10 border border-white/15 text-sm font-medium flex items-center justify-between transition"
          >
            <span>Continue with GitHub</span>
            <span className="text-[11px] opacity-60">
              {oauth.github ? "Ready" : "Not configured"}
            </span>
          </button>
        </div>

        <div className="flex items-center gap-3 my-4 text-xs opacity-50">
          <div className="h-px flex-1 bg-white/15" />
          <span>or create with email</span>
          <div className="h-px flex-1 bg-white/15" />
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium opacity-80 mb-1">Full Name</label>
            <input
              type="text"
              required
              minLength={2}
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl bg-black/20 border border-white/15 focus:border-cyan-electric outline-none text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium opacity-80 mb-1">Email</label>
            <input
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl bg-black/20 border border-white/15 focus:border-cyan-electric outline-none text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium opacity-80 mb-1">Password (min 8 chars)</label>
            <input
              type="password"
              required
              minLength={8}
              autoComplete="new-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl bg-black/20 border border-white/15 focus:border-cyan-electric outline-none text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium opacity-80 mb-1">Preferred Language</label>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl bg-navy-low border border-white/15 focus:border-cyan-electric outline-none text-sm"
            >
              <option value="ta">தமிழ் (Tamil - Default)</option>
              <option value="en">English</option>
            </select>
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 rounded-xl bg-cyan-electric text-obsidian font-bold hover:brightness-110 transition disabled:opacity-60"
          >
            {loading ? "Creating account..." : "Get Started"}
          </button>
        </form>
        <p className="mt-6 text-center text-sm opacity-75">
          Already have an account?{" "}
          <Link href="/login" className="text-cyan-electric hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
