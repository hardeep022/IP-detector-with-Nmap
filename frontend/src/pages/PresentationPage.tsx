import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ChevronLeft,
  ChevronRight,
  X,
  ShieldAlert,
  Search,
  AlertTriangle,
  GitFork,
  Bot,
  FileText,
  CheckCircle,
  Terminal,
  Layers,
  ArrowRight,
  Sparkles
} from 'lucide-react';
import { AttackSurfaceGraph } from '../components/AttackSurfaceGraph';

export const PresentationPage: React.FC = () => {
  const navigate = useNavigate();
  const [currentSlide, setCurrentSlide] = useState<number>(1);
  const totalSlides = 12;

  // Slide 10 AI Analyst Interactive State
  const [aiFindingSelected, setAiFindingSelected] = useState<boolean>(false);
  const [aiAnalyzing, setAiAnalyzing] = useState<boolean>(false);

  // Keybindings listener for ArrowLeft, ArrowRight, Escape
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'ArrowRight' || e.key === 'Space') {
        setCurrentSlide((prev) => Math.min(prev + 1, totalSlides));
      } else if (e.key === 'ArrowLeft') {
        setCurrentSlide((prev) => Math.max(prev - 1, 1));
      } else if (e.key === 'Escape') {
        navigate('/reports');
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [navigate]);

  const handleNext = () => setCurrentSlide((prev) => Math.min(prev + 1, totalSlides));
  const handlePrev = () => setCurrentSlide((prev) => Math.max(prev - 1, 1));

  // Render individual slide contents
  const renderSlideContent = () => {
    switch (currentSlide) {
      case 1:
        return (
          <div className="flex flex-col items-center justify-center h-full text-center space-y-6 max-w-4xl mx-auto px-6">
            <div className="p-4 bg-blue-600/20 border border-blue-500/40 rounded-2xl text-blue-400 shadow-2xl animate-pulse">
              <ShieldAlert className="w-16 h-16" />
            </div>
            <div className="space-y-2">
              <h1 className="text-5xl font-black tracking-tight text-white">
                REDOPS <span className="text-blue-500">AI</span>
              </h1>
              <h2 className="text-xl md:text-2xl font-bold text-slate-300">
                AI-Assisted Penetration Testing & Attack-Surface Analysis Platform
              </h2>
            </div>
            <div className="text-sm font-semibold text-blue-400 italic">
              &ldquo;From Reconnaissance to Risk &mdash; Powered by AI.&rdquo;
            </div>
            <div className="inline-flex items-center space-x-2 px-5 py-2 rounded-full bg-emerald-950/80 border border-emerald-700/80 text-emerald-300 text-sm font-semibold shadow-lg">
              <CheckCircle className="w-4 h-4" />
              <span>Authorized Security Laboratory Demonstration</span>
            </div>
            <div className="pt-2 text-xs text-slate-400 font-mono space-y-1">
              <p className="text-slate-300 font-semibold">Developed by Hardeep Singh &bull; 2026</p>
              <p className="text-slate-500">College Cybersecurity Demonstration Edition &bull; Safe Lab Scope &bull; 100% Offline Capable</p>
            </div>
          </div>
        );

      case 2:
        return (
          <div className="flex flex-col justify-center h-full max-w-4xl mx-auto px-6 space-y-8">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-rose-400 font-bold">The Problem</span>
              <h2 className="text-3xl font-extrabold text-white">Raw Technical Output Complexity</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-slate-900/90 border border-rose-900/50 p-6 rounded-xl space-y-3 shadow-xl">
                <div className="text-rose-400 font-mono text-xs font-bold uppercase">Traditional Scanners</div>
                <ul className="text-xs text-slate-300 space-y-2 list-disc list-inside">
                  <li>Generate thousands of raw uncontextualized lines of scan output.</li>
                  <li>Lack severity impact prioritization and business context.</li>
                  <li>Require significant manual correlation by senior security engineers.</li>
                  <li>No automated educational remediation guidance.</li>
                </ul>
              </div>
              <div className="bg-slate-900/90 border border-slate-800 p-6 rounded-xl space-y-3 shadow-xl">
                <div className="text-amber-400 font-mono text-xs font-bold uppercase">Executive Communication Gap</div>
                <ul className="text-xs text-slate-300 space-y-2 list-disc list-inside">
                  <li>Technical scan reports fail to convey attack surface topology.</li>
                  <li>Security decision-makers struggle to identify top risk priorities.</li>
                  <li>Lack of standardized MITRE ATT&amp;CK framework mapping.</li>
                </ul>
              </div>
            </div>
          </div>
        );

      case 3:
        return (
          <div className="flex flex-col justify-center h-full max-w-5xl mx-auto px-6 space-y-8">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-blue-400 font-bold">The Solution</span>
              <h2 className="text-3xl font-extrabold text-white">RedOps AI End-to-End Workflow</h2>
            </div>
            <div className="flex flex-col md:flex-row items-center justify-between gap-3 text-center">
              {[
                { label: 'Recon', icon: Search, color: 'text-blue-400' },
                { label: 'Analysis', icon: Layers, color: 'text-cyan-400' },
                { label: 'Risk', icon: AlertTriangle, color: 'text-amber-400' },
                { label: 'AI Analyst', icon: Bot, color: 'text-indigo-400' },
                { label: 'Attack Surface', icon: GitFork, color: 'text-purple-400' },
                { label: 'Report', icon: FileText, color: 'text-emerald-400' }
              ].map((step, idx, arr) => {
                const Icon = step.icon;
                return (
                  <React.Fragment key={step.label}>
                    <div className="bg-slate-900/90 border border-slate-800 p-4 rounded-xl flex-1 flex flex-col items-center space-y-2 shadow-lg hover:border-blue-500/50 transition">
                      <Icon className={`w-8 h-8 ${step.color}`} />
                      <span className="text-xs font-bold text-white">{step.label}</span>
                    </div>
                    {idx < arr.length - 1 && (
                      <ArrowRight className="w-5 h-5 text-slate-600 shrink-0 hidden md:block" />
                    )}
                  </React.Fragment>
                );
              })}
            </div>
          </div>
        );

      case 4:
        return (
          <div className="flex flex-col justify-center h-full max-w-4xl mx-auto px-6 space-y-6">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-emerald-400 font-bold">Scope Safeguards</span>
              <h2 className="text-3xl font-extrabold text-white">Authorized Lab Environment</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-slate-900/90 border border-slate-800 p-6 rounded-xl space-y-3">
                <h3 className="text-sm font-bold text-blue-400 flex items-center gap-2">
                  <Terminal className="w-4 h-4" />
                  <span>Windows Lab VM (192.168.56.101)</span>
                </h3>
                <p className="text-xs text-slate-300">
                  Simulated Active Directory &amp; legacy SMBv1 remote management sandbox. Intentionally configured for educational analysis.
                </p>
                <span className="inline-block px-2.5 py-1 rounded bg-amber-950/60 border border-amber-800/60 text-amber-300 text-[10px] font-mono">
                  SIMULATED LAB DATA
                </span>
              </div>

              <div className="bg-slate-900/90 border border-slate-800 p-6 rounded-xl space-y-3">
                <h3 className="text-sm font-bold text-emerald-400 flex items-center gap-2">
                  <Terminal className="w-4 h-4" />
                  <span>Linux Lab VM (192.168.56.102)</span>
                </h3>
                <p className="text-xs text-slate-300">
                  Simulated Apache HTTP web server &amp; OpenSSH administrative security gateway. Intentionally vulnerable testbed.
                </p>
                <span className="inline-block px-2.5 py-1 rounded bg-amber-950/60 border border-amber-800/60 text-amber-300 text-[10px] font-mono">
                  SIMULATED LAB DATA
                </span>
              </div>
            </div>
          </div>
        );

      case 5:
        return (
          <div className="flex flex-col justify-center h-full max-w-4xl mx-auto px-6 space-y-6">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-cyan-400 font-bold">Phase 1</span>
              <h2 className="text-3xl font-extrabold text-white">Reconnaissance &amp; Service Discovery</h2>
            </div>
            <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-6 space-y-4 shadow-xl">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
                <div className="bg-slate-950 p-4 rounded-lg border border-slate-800">
                  <div className="text-2xl font-bold text-white">4</div>
                  <div className="text-[11px] text-slate-400 uppercase">Open Ports</div>
                </div>
                <div className="bg-slate-950 p-4 rounded-lg border border-slate-800">
                  <div className="text-2xl font-bold text-emerald-400">100%</div>
                  <div className="text-[11px] text-slate-400 uppercase">Authorized</div>
                </div>
                <div className="bg-slate-950 p-4 rounded-lg border border-slate-800">
                  <div className="text-2xl font-bold text-blue-400">Nmap</div>
                  <div className="text-[11px] text-slate-400 uppercase">Parser Service</div>
                </div>
                <div className="bg-slate-950 p-4 rounded-lg border border-slate-800">
                  <div className="text-2xl font-bold text-cyan-400">XML</div>
                  <div className="text-[11px] text-slate-400 uppercase">Import Ready</div>
                </div>
              </div>

              <div className="space-y-2">
                <h4 className="text-xs font-bold text-slate-300">Discovered Lab Services:</h4>
                <div className="font-mono text-xs text-blue-300 bg-slate-950 p-4 rounded-lg border border-slate-800 space-y-1">
                  <div>&bull; Port 445/tcp — Microsoft SMB (Windows SMBv1 exposed)</div>
                  <div>&bull; Port 3389/tcp — Microsoft RDP (Remote Desktop Management)</div>
                  <div>&bull; Port 22/tcp — OpenSSH 8.2p1 (Secure Shell Access)</div>
                  <div>&bull; Port 80/tcp — Apache httpd 2.2.8 (HTTP Web Server)</div>
                </div>
              </div>
            </div>
          </div>
        );

      case 6:
        return (
          <div className="flex flex-col justify-center h-full max-w-4xl mx-auto px-6 space-y-6">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-amber-400 font-bold">Phase 2</span>
              <h2 className="text-3xl font-extrabold text-white">Rule Correlation &amp; Security Findings</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-slate-900/90 border border-rose-900/60 p-5 rounded-xl space-y-2">
                <span className="px-2 py-0.5 rounded bg-rose-950 text-rose-300 text-[10px] font-bold">CRITICAL</span>
                <h3 className="text-xs font-bold text-white">Exposed Legacy SMBv1 Protocol</h3>
                <p className="text-[11px] text-slate-400">Rule ID: REDOPS-ADMIN-001</p>
              </div>
              <div className="bg-slate-900/90 border border-amber-900/60 p-5 rounded-xl space-y-2">
                <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-300 text-[10px] font-bold">HIGH</span>
                <h3 className="text-xs font-bold text-white">Direct RDP Exposure (TCP/3389)</h3>
                <p className="text-[11px] text-slate-400">Rule ID: REDOPS-ADMIN-001</p>
              </div>
              <div className="bg-slate-900/90 border border-orange-900/60 p-5 rounded-xl space-y-2">
                <span className="px-2 py-0.5 rounded bg-orange-950 text-orange-300 text-[10px] font-bold">MEDIUM</span>
                <h3 className="text-xs font-bold text-white">Apache 2.2.8 Version Banner</h3>
                <p className="text-[11px] text-slate-400">Rule ID: REDOPS-WEB-001</p>
              </div>
            </div>
          </div>
        );

      case 7:
        return (
          <div className="flex flex-col justify-center h-full max-w-4xl mx-auto px-6 space-y-6">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-indigo-400 font-bold">Phase 3</span>
              <h2 className="text-3xl font-extrabold text-white">Multi-Factor Risk Prioritization Engine</h2>
            </div>
            <div className="bg-slate-900/90 border border-slate-800 p-6 rounded-xl space-y-4">
              <div className="font-mono text-xs text-slate-300 bg-slate-950 p-4 rounded-lg border border-slate-800">
                Risk Score = (Severity Weight &times; 0.35) + (CVSS &times; 0.25) + (Exposure &times; 0.20) + (Criticality &times; 0.20)
              </div>
              <div className="text-xs text-slate-300 space-y-2">
                <p>&bull; <strong>Highest Prioritized Finding:</strong> Exposed SMBv1 (Risk Score: <strong>85.0 / 100</strong>)</p>
                <p className="text-[11px] text-slate-400 italic">
                  * Note: This is an internal RedOps AI prioritization score and is not an official CVSS score.
                </p>
              </div>
            </div>
          </div>
        );

      case 8:
        return (
          <div className="flex flex-col justify-center h-full max-w-5xl mx-auto px-6 space-y-4">
            <div className="text-center space-y-1">
              <span className="text-xs uppercase font-mono tracking-widest text-purple-400 font-bold">Phase 4</span>
              <h2 className="text-2xl font-extrabold text-white">Interactive Attack Surface Graph</h2>
            </div>
            <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 h-[420px] shadow-2xl">
              <AttackSurfaceGraph projectId={1} height="380px" />
            </div>
          </div>
        );

      case 9:
        return (
          <div className="flex flex-col justify-center h-full max-w-4xl mx-auto px-6 space-y-6">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-amber-400 font-bold">Phase 5</span>
              <h2 className="text-3xl font-extrabold text-white">MITRE ATT&amp;CK Framework Mapping</h2>
            </div>
            <div className="bg-slate-900/90 border border-slate-800 p-6 rounded-xl space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div className="bg-slate-950 p-4 rounded-lg border border-slate-800">
                  <div className="font-bold text-amber-400 font-mono">T1021.002 — SMB/Windows Shares</div>
                  <div className="text-slate-400">Tactic: Lateral Movement</div>
                </div>
                <div className="bg-slate-950 p-4 rounded-lg border border-slate-800">
                  <div className="font-bold text-amber-400 font-mono">T1021.001 — Remote Desktop Protocol</div>
                  <div className="text-slate-400">Tactic: Lateral Movement</div>
                </div>
              </div>
              <div className="bg-amber-950/40 border border-amber-800/60 p-4 rounded-lg text-xs text-amber-200">
                <strong>Disclaimer:</strong> <em>"Relevant ATT&amp;CK Technique — mapping indicates architectural relevance, not proof that the technique was executed."</em>
              </div>
            </div>
          </div>
        );

      case 10:
        return (
          <div className="flex flex-col justify-center h-full max-w-4xl mx-auto px-6 space-y-6">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-indigo-400 font-bold">Phase 6</span>
              <h2 className="text-3xl font-extrabold text-white">AI Security Analyst Interactive Storyteller</h2>
            </div>

            <div className="bg-slate-900/90 border border-slate-800 p-6 rounded-xl space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-bold text-white">Target Finding: Remote Administration Service Exposed</h3>
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => {
                      setAiAnalyzing(true);
                      setTimeout(() => {
                        setAiAnalyzing(false);
                        setAiFindingSelected(true);
                      }, 400);
                    }}
                    disabled={aiAnalyzing}
                    className="px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold shadow-lg shadow-blue-600/20 transition disabled:opacity-50"
                  >
                    {aiAnalyzing ? 'Analyzing Finding...' : '[Analyze Finding]'}
                  </button>

                  <button
                    onClick={() => {
                      setAiFindingSelected(true);
                    }}
                    className="px-3 py-1.5 bg-amber-600 hover:bg-amber-500 text-white rounded-lg text-xs font-bold shadow-lg shadow-amber-600/20 flex items-center space-x-1.5 transition"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>[Explain in Real-World Terms]</span>
                  </button>
                </div>
              </div>

              {aiFindingSelected ? (
                <div className="bg-slate-950 p-5 rounded-lg border border-amber-500/40 space-y-3 text-xs">
                  <div className="flex items-center justify-between border-b border-slate-800 pb-2">
                    <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800 text-[10px] font-bold">
                      REAL-WORLD STORYTELLING MODE
                    </span>
                    <span className="text-[10px] text-slate-400 italic">Designed for teachers, classmates & non-technical leaders</span>
                  </div>

                  <div className="space-y-1 bg-slate-900/80 p-3 rounded border border-slate-800">
                    <strong className="text-cyan-400 block uppercase font-mono text-[10px]">WHAT WE FOUND:</strong>
                    <p className="text-slate-200">TCP/3389 was identified as open during authorized reconnaissance.</p>
                  </div>

                  <div className="space-y-1 bg-amber-950/20 p-3 rounded border border-amber-900/40">
                    <strong className="text-amber-400 block uppercase font-mono text-[10px]">REAL-WORLD EXAMPLE:</strong>
                    <p className="text-amber-100/90 italic leading-relaxed">
                      "Imagine a regional logistics company where IT staff need to remotely manage warehouse dispatch servers from home. To simplify access, the administrator configures RDP directly on the external firewall. Because the service is exposed to the broader network, any unauthorized entity scanning the perimeter can immediately detect the login prompt. If passwords are predictable or multi-factor authentication is omitted, unauthorized third parties can attempt password-guessing or exploit remote management flaws, ultimately compromising the administrative desktop and disrupting order fulfilment across the supply chain."
                    </p>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <div className="space-y-1 bg-slate-900/80 p-3 rounded border border-slate-800">
                      <strong className="text-purple-400 block uppercase font-mono text-[10px]">WHY IT MATTERS:</strong>
                      <p className="text-slate-300 text-[11px]">RDP is a remote administration service and should be carefully restricted and monitored.</p>
                    </div>

                    <div className="space-y-1 bg-slate-900/80 p-3 rounded border border-slate-800">
                      <strong className="text-pink-400 block uppercase font-mono text-[10px]">WHAT COULD HAPPEN (HYPOTHETICAL ATTACK SCENARIO):</strong>
                      <p className="text-slate-300 text-[11px] italic">An attacker could first identify the exposed service, investigate authentication and access controls, and look for additional weaknesses. If a separate weakness existed, the service could potentially contribute to unauthorized access.</p>
                    </div>
                  </div>

                  <div className="space-y-1 bg-red-950/20 p-3 rounded border border-red-900/40">
                    <strong className="text-red-400 block uppercase font-mono text-[10px]">POTENTIAL BUSINESS IMPACT:</strong>
                    <p className="text-red-200">Unauthorized access to an administrative workstation could potentially expose business systems and sensitive information.</p>
                  </div>

                  <div className="space-y-1 bg-emerald-950/30 p-3 rounded border border-emerald-800/80">
                    <strong className="text-emerald-400 block uppercase font-mono text-[10px]">WHAT WE DID NOT PROVE:</strong>
                    <p className="text-emerald-200">This assessment did not demonstrate successful authentication, exploitation, or unauthorized access.</p>
                  </div>

                  <div className="space-y-1 bg-blue-950/20 p-3 rounded border border-blue-900/40">
                    <strong className="text-blue-400 block uppercase font-mono text-[10px]">RECOMMENDATION:</strong>
                    <p className="text-blue-200">Verify whether RDP exposure is necessary, restrict access to trusted networks/VPN, and review authentication and monitoring controls.</p>
                  </div>
                </div>
              ) : (
                <div className="p-8 text-center text-xs text-slate-400 border border-dashed border-slate-800 rounded-lg">
                  Click <strong>[Explain in Real-World Terms]</strong> to view realistic storytelling analysis.
                </div>
              )}
            </div>
          </div>
        );

      case 11:
        return (
          <div className="flex flex-col justify-center h-full max-w-4xl mx-auto px-6 space-y-6">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-emerald-400 font-bold">Phase 7</span>
              <h2 className="text-3xl font-extrabold text-white">Professional Report Generator</h2>
            </div>
            <div className="bg-slate-900/90 border border-slate-800 p-6 rounded-xl space-y-4">
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3 text-xs font-mono">
                {['1. Cover Page', '2. Executive Summary', '3. Scope', '4. Methodology', '5. Target Overview', '6. Attack Surface', '7. Recon Results', '8. Security Findings', '9. Risk Scoring', '10. MITRE Mapping', '11. AI Analysis', '12. Evidence Locker', '13. Recommendations', '14. Remediation Plan', '15. Limitations'].map((sec) => (
                  <div key={sec} className="bg-slate-950 p-2.5 rounded border border-slate-800 text-slate-300">
                    {sec}
                  </div>
                ))}
              </div>
              <div className="flex justify-center gap-4 text-xs font-semibold pt-2">
                <span className="px-3 py-1.5 rounded bg-blue-950 border border-blue-800 text-blue-300">HTML Standalone Report</span>
                <span className="px-3 py-1.5 rounded bg-rose-950 border border-rose-800 text-rose-300">PDF Printable Assessment Package</span>
              </div>
            </div>
          </div>
        );

      case 12:
        return (
          <div className="flex flex-col justify-center h-full max-w-4xl mx-auto px-6 space-y-6">
            <div className="text-center space-y-2">
              <span className="text-xs uppercase font-mono tracking-widest text-blue-400 font-bold">Summary</span>
              <h2 className="text-3xl font-extrabold text-white">RedOps AI Core Pillars</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              {[
                'Automated Reconnaissance & Nmap Parsing',
                'Structured Rule-Based Finding Correlation',
                'Multi-Factor Composite Risk Prioritization',
                'AI-Assisted Security Interpretation & Guidance',
                'Interactive Cytoscape.js Attack Surface Graph',
                'Professional HTML & PDF Executive Reporting'
              ].map((pillar) => (
                <div key={pillar} className="bg-slate-900/90 border border-slate-800 p-4 rounded-xl flex items-center space-x-3">
                  <CheckCircle className="w-5 h-5 text-emerald-400 shrink-0" />
                  <span className="font-semibold text-white">{pillar}</span>
                </div>
              ))}
            </div>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="fixed inset-0 bg-[#090d16] text-white flex flex-col z-50 select-none">
      {/* Top Controls Bar */}
      <div className="h-14 border-b border-slate-800/80 px-6 flex items-center justify-between bg-slate-950/80 backdrop-blur-md shrink-0">
        <div className="flex items-center space-x-3">
          <div className="p-1.5 bg-blue-600/20 border border-blue-500/40 rounded-lg text-blue-400">
            <ShieldAlert className="w-5 h-5" />
          </div>
          <div>
            <span className="font-extrabold text-sm tracking-tight text-white">REDOPS <span className="text-blue-500">AI</span></span>
            <span className="text-xs text-slate-400 ml-2 font-mono hidden sm:inline">&bull; Presentation Mode</span>
          </div>
        </div>

        {/* Counter */}
        <div className="font-mono text-xs bg-slate-900 px-3 py-1 rounded-full border border-slate-800 text-slate-300">
          Slide <strong className="text-white">{currentSlide}</strong> / {totalSlides}
        </div>

        {/* Exit Button */}
        <button
          onClick={() => navigate('/reports')}
          className="flex items-center space-x-1.5 px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-semibold transition"
        >
          <X className="w-4 h-4" />
          <span>Exit Presentation</span>
        </button>
      </div>

      {/* Main Slide Content Canvas */}
      <div className="flex-1 overflow-hidden relative p-8">
        {renderSlideContent()}
      </div>

      {/* Bottom Navigation Toolbar */}
      <div className="h-16 border-t border-slate-800/80 px-8 flex items-center justify-between bg-slate-950/80 shrink-0">
        <button
          onClick={handlePrev}
          disabled={currentSlide === 1}
          className="flex items-center space-x-2 px-4 py-2 bg-slate-900 hover:bg-slate-800 text-slate-300 rounded-lg text-xs font-semibold border border-slate-800 transition disabled:opacity-30"
        >
          <ChevronLeft className="w-4 h-4" />
          <span>Previous</span>
        </button>

        <div className="text-[11px] text-slate-400 font-mono hidden md:block">
          Use Keyboard <kbd className="px-1.5 py-0.5 bg-slate-900 border border-slate-700 rounded text-white">&rarr;</kbd> Next &bull; <kbd className="px-1.5 py-0.5 bg-slate-900 border border-slate-700 rounded text-white">&larr;</kbd> Prev &bull; <kbd className="px-1.5 py-0.5 bg-slate-900 border border-slate-700 rounded text-white">Esc</kbd> Exit
        </div>

        <button
          onClick={handleNext}
          disabled={currentSlide === totalSlides}
          className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold shadow-lg shadow-blue-600/20 transition disabled:opacity-30"
        >
          <span>Next</span>
          <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};
