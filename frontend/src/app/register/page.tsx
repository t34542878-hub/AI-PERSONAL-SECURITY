"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Shield } from "lucide-react";
import { apiFetch, setToken } from "@/lib/api";

export default function RegisterPage() {
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [language, setLanguage] = useState("ta");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await apiFetch("/auth/register", {
        method: "POST",
        body: JSON.stringify({
          full_name: fullName,
          email,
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

  return (
    <div className="min-h-screen neural-grid flex items-center justify-center px-4">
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
