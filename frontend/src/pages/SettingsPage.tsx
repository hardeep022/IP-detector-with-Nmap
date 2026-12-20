import React, { useState } from 'react';
import { Settings, ShieldCheck, Key, ShieldAlert } from 'lucide-react';

export const SettingsPage: React.FC = () => {
  const [apiKey, setApiKey] = useState('');
  const [aiProvider, setAiProvider] = useState('mock');
  const [labMode, setLabMode] = useState(true);

  return (
    <div className="space-y-6 max-w-4xl">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
          <Settings className="w-5 h-5 text-blue-400" />
          <span>System Settings & Safeguards</span>
        </h2>
        <p className="text-xs text-slate-400 mt-1">Configure AI provider parameters, API credentials, and target lab scope controls.</p>
      </div>

      {/* AI Config Card */}
      <div className="bg-[#111622] border border-slate-800 rounded-xl p-6 space-y-4 shadow-xl">
        <div className="flex items-center space-x-3 border-b border-slate-800 pb-3">
          <Key className="w-5 h-5 text-amber-400" />
          <div>
            <h3 className="text-sm font-bold text-white">AI Security Analyst Provider</h3>
            <p className="text-xs text-slate-400">Select AI model or activate local Security Analyst Mock Engine for offline demos.</p>
          </div>
        </div>

        <div className="space-y-4 text-xs">
          <div>
            <label className="font-semibold text-slate-300 block mb-1">AI Service Provider</label>
            <select
              value={aiProvider}
              onChange={(e) => setAiProvider(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:border-blue-500 focus:outline-none"
            >
              <option value="mock">Offline Security Analyst Mock Engine (100% Offline Demo Ready)</option>
              <option value="openai">OpenAI (GPT-4o / GPT-4o-mini)</option>
              <option value="openrouter">OpenRouter API</option>
            </select>
          </div>

          {aiProvider !== 'mock' && (
            <div>
              <label className="font-semibold text-slate-300 block mb-1">API Key</label>
              <input
                type="password"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                placeholder="sk-..."
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white font-mono focus:border-blue-500 focus:outline-none"
              />
              <span className="text-[10px] text-slate-500 mt-1 block">API keys are loaded via environment variables and are never stored in the database.</span>
            </div>
          )}
        </div>
      </div>

      {/* Safeguards Card */}
      <div className="bg-[#111622] border border-slate-800 rounded-xl p-6 space-y-4 shadow-xl">
        <div className="flex items-center space-x-3 border-b border-slate-800 pb-3">
          <ShieldCheck className="w-5 h-5 text-emerald-400" />
          <div>
            <h3 className="text-sm font-bold text-white">Target Scope Safeguards</h3>
            <p className="text-xs text-slate-400">Strictly restricts scanning to confirmed laboratory assets.</p>
          </div>
        </div>

        <label className="flex items-center space-x-3 p-3 bg-slate-900 border border-slate-800 rounded-lg cursor-pointer">
          <input
            type="checkbox"
            checked={labMode}
            onChange={(e) => setLabMode(e.target.checked)}
            className="w-4 h-4 text-blue-600 rounded bg-slate-950 border-slate-700"
          />
          <div className="text-xs">
            <span className="font-bold text-slate-200 block">Enforce Mandatory Target Authorization Confirmation</span>
            <span className="text-slate-400">Disables scanner execution controls whenever target authorization is unverified.</span>
          </div>
        </label>
      </div>

      {/* Platform Info / About Card */}
      <div className="bg-[#111622] border border-slate-800 rounded-xl p-6 space-y-4 shadow-xl">
        <div className="flex items-center space-x-3 border-b border-slate-800 pb-3">
          <ShieldAlert className="w-5 h-5 text-blue-400" />
          <div>
            <h3 className="text-sm font-bold text-white">About RedOps AI</h3>
            <p className="text-xs text-slate-400">Platform information &amp; developer attribution</p>
          </div>
        </div>

        <div className="space-y-2 text-xs">
          <div className="font-extrabold text-base text-white flex items-center space-x-1">
            <span>REDOPS</span>
            <span className="text-blue-500">AI</span>
          </div>
          <div className="text-xs font-semibold text-slate-300">
            AI-Assisted Penetration Testing &amp; Attack-Surface Analysis Platform
          </div>
          <div className="text-xs text-blue-400 italic">
            &ldquo;From Reconnaissance to Risk &mdash; Powered by AI.&rdquo;
          </div>
          <div className="pt-3 text-[11px] text-slate-400 font-mono space-y-1 border-t border-slate-800/80">
            <p><span className="text-slate-500">Developer:</span> <span className="text-slate-200 font-semibold">Hardeep Singh</span></p>
            <p><span className="text-slate-500">Year:</span> <span className="text-slate-200 font-semibold">2026</span></p>
            <p><span className="text-slate-500">Edition:</span> <span className="text-slate-200">Authorized Educational &amp; Security Lab Edition</span></p>
          </div>
        </div>
      </div>
    </div>
  );
};
