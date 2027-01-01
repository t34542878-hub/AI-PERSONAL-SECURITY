"use client";

import { ShieldCheck } from "lucide-react";

export function NeuralOrbit({ compact = false }: { compact?: boolean }) {
  const size = compact ? "w-44 h-44" : "w-72 h-72 sm:w-96 sm:h-96";
  return (
    <div className={`relative ${size} mx-auto flex items-center justify-center select-none`}>
      <div className="absolute inset-0 rounded-full bg-cyan-electric/10 blur-3xl animate-pulse-glow" />
      <div className="absolute inset-2 rounded-full border border-cyan-electric/30 border-dashed animate-orbit-slow" />
      <div className="absolute inset-8 rounded-full border border-violet-neural/40 animate-orbit-reverse" />
      <div className="absolute inset-16 rounded-full border border-cyan-electric/20" />
      <div className="absolute top-2 left-1/2 -translate-x-1/2 w-3 h-3 rounded-full bg-cyan-electric shadow-[0_0_16px_#00E5FF]" />
      <div className="absolute bottom-8 right-10 w-2.5 h-2.5 rounded-full bg-violet-neural shadow-[0_0_16px_#8B5CF6]" />
      <div className="relative z-10 flex flex-col items-center justify-center w-24 h-24 sm:w-32 sm:h-32 rounded-full glass-panel shadow-[0_0_50px_rgba(0,229,255,0.22)]">
        <ShieldCheck className="w-10 h-10 sm:w-12 sm:h-12 text-cyan-electric" />
        <span className="mt-1 text-[10px] tracking-[0.2em] font-semibold text-cyan-electric/90">
          NEURAL OS
        </span>
      </div>
    </div>
  );
}
