import React, { useState } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  Activity,
  BarChart3,
  BrainCircuit,
  CheckCircle2,
  ChevronDown,
  Globe2,
  Layers3,
  Menu,
  Package,
  Radio,
  Route,
  ShieldCheck,
  Sparkles,
  Truck,
  Users,
  Workflow,
  X,
  Zap,
  MapPin,
} from "lucide-react";
export default function Landing() {
  const navigateToLogin = () => {
    window.location.href = '/login';
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 antialiased flex flex-col font-sans">
      
      {/* Navigation */}
      <nav className="sticky top-0 z-50 flex justify-between items-center px-6 md:px-12 py-4 border-b border-slate-900 bg-slate-950/80 backdrop-blur-md">
        <div className="flex items-center gap-2 font-bold text-lg tracking-tight select-none">
          <div className="w-7 h-7 bg-white rounded-lg flex items-center justify-center text-black">
            <Zap size={14} className="fill-black" />
          </div>
          <span className="bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
            DispatchIQ
          </span>
        </div>
        <div className="hidden md:flex gap-8 text-slate-400 text-sm font-medium">
          <span className="hover:text-white cursor-pointer transition-colors">Features</span>
          <span className="hover:text-white cursor-pointer transition-colors">Customers</span>
          <span className="hover:text-white cursor-pointer transition-colors">Pricing</span>
          <span className="hover:text-white cursor-pointer transition-colors">Changelog</span>
        </div>
        <div className="flex items-center gap-4">
          <Button variant="ghost" onClick={navigateToLogin} className="text-slate-300 hover:text-white text-sm font-medium">
            Log in
          </Button>
          <Button variant="default" onClick={navigateToLogin} className="bg-slate-50 hover:bg-slate-200 text-slate-950 text-sm font-semibold rounded-lg px-4 py-2 transition-all">
            Book a Demo
          </Button>
        </div>
      </nav>

      {/* Hero Section */}
      <header className="flex flex-col items-center text-center px-4 py-24 md:py-32 max-w-4xl mx-auto space-y-6">
        <div 
          onClick={navigateToLogin}
          className="inline-flex items-center gap-2 bg-slate-900/60 hover:bg-slate-900/80 px-3 py-1.5 rounded-full text-xs text-slate-400 border border-slate-800 cursor-pointer transition-all hover:border-slate-700"
        >
          <span className="inline-block w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></span>
          <span>DispatchIQ Copilot 2.0 is now live</span>
          <ArrowRight size={12} className="text-slate-500" />
        </div>
        
        <h1 className="text-4xl md:text-6xl lg:text-7xl font-extrabold tracking-tight leading-[1.05] bg-gradient-to-b from-white to-slate-400 bg-clip-text text-transparent">
          The operating system for modern delivery.
        </h1>
        
        <p className="text-base md:text-xl text-slate-400 leading-relaxed max-w-2xl pt-2">
          Predict delays, automate customer retention, and resolve SLA breaches before they happen. Purpose-built for high-volume enterprise logistics.
        </p>
        
        <div className="flex justify-center gap-4 pt-6">
          <Button size="lg" onClick={navigateToLogin} className="bg-slate-50 hover:bg-slate-200 text-slate-950 font-semibold px-6 py-6 text-sm flex items-center gap-2 rounded-xl">
            Start Building <ArrowRight size={16} />
          </Button>
          <Button size="lg" variant="outline" onClick={navigateToLogin} className="border-slate-800 bg-transparent text-slate-300 hover:text-white px-6 py-6 text-sm rounded-xl">
            Read the Docs
          </Button>
        </div>
      </header>

      {/* Dashboard Preview */}
      <div className="px-6 md:px-12 flex justify-center mb-24">
        <div className="w-full max-w-6xl h-[300px] md:h-[500px] bg-slate-900/40 border border-slate-800/80 rounded-2xl shadow-[0_25px_50px_-12px_rgba(0,0,0,0.5)] overflow-hidden relative">
          <div className="absolute inset-0 bg-gradient-to-b from-transparent to-slate-950/90 z-10 pointer-events-none"></div>
          {/* Faux Dashboard Header */}
          <div className="h-12 border-b border-slate-800/50 flex items-center px-6 gap-2 bg-slate-950/40">
            <div className="w-2.5 h-2.5 rounded-full bg-slate-800"></div>
            <div className="w-2.5 h-2.5 rounded-full bg-slate-800"></div>
            <div className="w-2.5 h-2.5 rounded-full bg-slate-800"></div>
          </div>
          {/* Dashboard Skeleton */}
          <div className="p-8 grid grid-cols-[180px_1fr] gap-8 h-full">
            <div className="flex flex-col gap-4">
              <div className="h-7 bg-slate-900/60 rounded-md border border-slate-800/50"></div>
              <div className="h-7 bg-slate-900/20 rounded-md"></div>
              <div className="h-7 bg-slate-900/20 rounded-md"></div>
              <div className="h-7 bg-slate-900/20 rounded-md"></div>
            </div>
            <div>
              <div className="flex gap-4 mb-6">
                <div className="flex-1 h-24 bg-slate-900/30 rounded-xl border border-slate-800/40"></div>
                <div className="flex-1 h-24 bg-slate-900/30 rounded-xl border border-slate-800/40"></div>
                <div className="flex-1 h-24 bg-slate-900/30 rounded-xl border border-slate-800/40"></div>
              </div>
              <div className="h-64 bg-slate-900/20 rounded-xl border border-slate-800/30"></div>
            </div>
          </div>
        </div>
      </div>

      {/* Trusted By */}
      <section className="text-center py-12 px-6 border-y border-slate-900/60 bg-slate-950/40">
        <p className="text-slate-400 text-xs font-bold uppercase tracking-widest mb-8">
          Trusted by the world's most innovative delivery teams
        </p>
        <div className="flex flex-wrap justify-center items-center gap-12 md:gap-24 opacity-40 grayscale contrast-200">
          <span className="text-lg md:text-xl font-bold tracking-tight">Acme Corp</span>
          <span className="text-lg md:text-xl font-bold tracking-tight">GlobalX</span>
          <span className="text-lg md:text-xl font-bold tracking-tight">Nova Logistics</span>
          <span className="text-lg md:text-xl font-bold tracking-tight">Apex Freight</span>
        </div>
      </section>

      {/* Features Grid */}
      <section className="py-24 px-6 md:px-12 max-w-6xl mx-auto space-y-16 flex-1">
        <div className="text-center space-y-4">
          <h2 className="text-3xl md:text-5xl font-extrabold tracking-tight text-white">
            Everything you need to scale.
          </h2>
          <p className="text-slate-400 text-sm md:text-base max-w-lg mx-auto">
            A complete toolset designed for maximum operational velocity.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <FeatureCard icon={<BarChart3 />} title="Real-time Telemetry" description="Monitor millions of shipments across 40+ carriers with zero latency updates." />
          <FeatureCard icon={<Cpu />} title="AI Delay Prediction" description="Our proprietary model flags high-risk routes days before an SLA breach occurs." />
          <FeatureCard icon={<ShieldCheck />} title="Automated Resolution" description="Trigger instant workflows to divert packages, refund VIPs, or alert teams." />
          <FeatureCard icon={<Globe2 />} title="Global Orchestration" description="Manage regional hubs from a single pane of glass with role-based access." />
          <FeatureCard icon={<Users />} title="CRM Sync" description="Seamlessly integrate with Zendesk, Salesforce, and Intercom in one click." />
          <FeatureCard icon={<Zap />} title="Instant Analytics" description="Generate board-ready operational reports without touching a spreadsheet." />
        </div>
      </section>

      {/* Testimonial */}
      <section className="py-20 px-6 bg-slate-900/20 text-center border-t border-slate-900/60">
        <div className="flex justify-center gap-1 mb-6 text-amber-500">
          <Star fill="currentColor" size={16} />
          <Star fill="currentColor" size={16} />
          <Star fill="currentColor" size={16} />
          <Star fill="currentColor" size={16} />
          <Star fill="currentColor" size={16} />
        </div>
        <blockquote className="text-lg md:text-2xl font-medium max-w-3xl mx-auto leading-relaxed text-slate-200 mb-6">
          "DispatchIQ transformed our operations overnight. We reduced our SLA breaches by 45% in the first quarter alone while scaling our volume by 3x."
        </blockquote>
        <div className="text-sm">
          <p className="font-bold text-slate-100">Sarah Jenkins</p>
          <p className="text-slate-400">VP of Logistics, Acme Corp</p>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-6 md:px-12 border-t border-slate-900 bg-slate-950 flex flex-col md:flex-row justify-between items-center gap-4 text-slate-400 text-xs">
        <div className="flex items-center gap-2 font-bold text-slate-200">
          <div className="w-5 h-5 bg-white rounded-md flex items-center justify-center text-black">
            <Zap size={10} className="fill-black" />
          </div>
          <span>DispatchIQ</span>
        </div>
        <div className="flex gap-6">
          <span className="hover:text-white cursor-pointer transition-colors">Privacy Policy</span>
          <span className="hover:text-white cursor-pointer transition-colors">Terms of Service</span>
          <span className="hover:text-white cursor-pointer transition-colors">Contact Sales</span>
        </div>
        <div>
          © 2026 DispatchIQ, Inc. All rights reserved.
        </div>
      </footer>
    </div>
  );
}

function FeatureCard({ icon, title, description }) {
  return (
    <div className="p-8 bg-slate-900/30 border border-slate-800/40 rounded-xl space-y-4 hover:border-slate-800 hover:bg-slate-900/40 transition-all duration-300">
      <div className="w-10 h-10 bg-slate-800/40 rounded-lg flex items-center justify-center text-slate-300 border border-slate-800/60">
        {icon}
      </div>
      <h3 className="text-base font-bold text-slate-200">{title}</h3>
      <p className="text-sm text-slate-400 leading-relaxed">{description}</p>
    </div>
  );
}
