"use client";

import { useEffect, useMemo, useState } from "react";

const groups = [
  { name: "Command Center", icon: "⌂", items: ["Overview Dashboard", "Portfolio Summary", "Performance Analytics", "Notifications"] },
  { name: "Prop Firm OS", icon: "◈", items: ["All Prop Firms", "Account Manager", "Account Launchpad", "Purchase History", "Rules & Conditions", "Payout Manager", "Payment Methods", "Email Intelligence"] },
  { name: "Trading", icon: "⌁", items: ["Broker Directory", "MT5 Connections", "Trading Accounts", "Trade Explorer", "Historical Trade Ledger", "SL / TP History", "Account Snapshots", "Daily Reports"] },
  { name: "Chart Studio", icon: "⌗", items: ["Advanced Charts", "Drawing Tools", "Indicators", "Multi-Chart Layout", "Watchlists", "Replay Mode", "Trade Overlays", "Chart Alerts"] },
  { name: "Forex Intelligence", icon: "◉", items: ["Economic Calendar", "Forex News", "Central Bank Tracker", "Interest Rate Monitor", "Inflation Tracker", "Historical Event Reactions", "Gold Intelligence", "Currency Intelligence"] },
  { name: "ATEX Macro AI", icon: "✳", items: ["AI Research Chat", "Upcoming News Analysis", "Market Scenario Engine", "Historical Comparison", "AI Reports", "Model Evaluation", "Research Knowledge Base"] },
  { name: "System", icon: "⚙", items: ["User Management", "API Integrations", "Model Management", "Data Sources", "Security & Audit", "System Health"] },
];

const activity = [
  { time: "TODAY", title: "Macro briefing", detail: "Global market overview", icon: "✳" },
  { time: "TODAY", title: "Account review", detail: "Portfolio health check", icon: "◈" },
  { time: "YESTERDAY", title: "Gold analysis", detail: "XAUUSD event reaction", icon: "◉" },
  { time: "2 DAYS AGO", title: "Trade journal", detail: "MT5 performance review", icon: "⌁" },
];

const stats = [
  { label: "Trading accounts", value: "—", meta: "Connect an MT5 account", icon: "◈" },
  { label: "Portfolio balance", value: "—", meta: "Waiting for account sync", icon: "◉" },
  { label: "Payouts received", value: "—", meta: "No payout records yet", icon: "↗" },
  { label: "Open positions", value: "—", meta: "Live connection not configured", icon: "⌁" },
];

export default function Home() {
  const [activeGroup, setActiveGroup] = useState("Command Center");
  const [activeItem, setActiveItem] = useState("Overview Dashboard");
  const [openGroup, setOpenGroup] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [prompt, setPrompt] = useState("");
  const [historyOpen, setHistoryOpen] = useState(true);
  const [theme, setTheme] = useState<"golden-black" | "golden-cream">("golden-cream");

  useEffect(() => {
    // Keep theme persistence resilient when storage is disabled/private.
    try {
      const saved = window.localStorage.getItem("atex-theme");
      if (saved === "golden-cream" || saved === "golden-black") setTheme(saved);
    } catch {
      // The UI remains usable with the in-memory default theme.
    }
  }, []);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try {
      window.localStorage.setItem("atex-theme", theme);
    } catch {
      // Theme changes still work for the current session.
    }
  }, [theme]);

  const filtered = useMemo(() => groups.map(g => ({...g, items: g.items.filter(i => i.toLowerCase().includes(query.toLowerCase()))})).filter(g => g.items.length), [query]);

  function selectItem(group: string, item: string) {
    setActiveGroup(group); setActiveItem(item); setOpenGroup(null);
  }

  return (
    <main className="atex-stage">
      <div className="ambient-word" aria-hidden="true">ATEX</div>
      <div className="stage-topline">
        <div className="topline-left"><span className="topline-dot"/> TRADING INTELLIGENCE OS <span className="topline-divider"/> PERSONAL WORKSPACE</div>
        <div className="topline-right"><span className="live-dot"/> SYSTEM READY <span className="topline-date">FOUNDATION BUILD · 01</span></div>
      </div>

      <section className="app-window">
        <header className="app-header">
          <div className="brand-lockup">
            <div className="brand-mark"><span>Æ</span></div>
            <div><div className="brand-name">ATEX<span className="brand-period">.</span></div><div className="brand-sub">TRADING INTELLIGENCE</div></div>
          </div>

          <nav className="main-nav" aria-label="Main navigation">
            {groups.map(group => (
              <div className="nav-group" key={group.name}>
                <button
                  className={`nav-trigger ${activeGroup === group.name ? "selected" : ""} ${openGroup === group.name ? "expanded" : ""}`}
                  onClick={() => setOpenGroup(openGroup === group.name ? null : group.name)}
                  aria-expanded={openGroup === group.name}
                >
                  <span className="nav-symbol">{group.icon}</span><span>{group.name}</span><span className="chevron">⌄</span>
                </button>
                {openGroup === group.name && (
                  <div className="mega-menu">
                    <div className="mega-heading"><span>{group.icon}</span><div><b>{group.name}</b><small>Explore workspace</small></div></div>
                    <div className="mega-items">
                      {group.items.map((item, index) => (
                        <button key={item} className={`mega-item ${activeItem === item ? "current" : ""}`} onClick={() => selectItem(group.name, item)}>
                          <span className="mega-index">{String(index + 1).padStart(2, "0")}</span><span>{item}</span><span className="item-arrow">↗</span>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </nav>

          <div className="header-actions">
            <button className="icon-button search-button" aria-label="Search" onClick={() => document.getElementById("global-search")?.focus()}>⌕</button>
            <button
              className="theme-toggle"
              aria-label={theme === "golden-black" ? "Switch to Golden Cream theme" : "Switch to Golden Black theme"}
              title={theme === "golden-black" ? "Switch to Golden Cream" : "Switch to Golden Black"}
              onClick={() => setTheme(theme === "golden-black" ? "golden-cream" : "golden-black")}
            >
              <span className="theme-toggle-icon">{theme === "golden-black" ? "☼" : "☾"}</span>
              <span className="theme-toggle-label">{theme === "golden-black" ? "Golden Cream" : "Golden Black"}</span>
            </button>
            <button className="profile-button" aria-label="Profile">A</button>
          </div>
        </header>

        <div className="workspace">
          {historyOpen && <aside className="history-rail">
            <div className="rail-top"><span className="rail-label">WORKSPACE HISTORY</span><button className="rail-close" onClick={() => setHistoryOpen(false)} aria-label="Close history">×</button></div>
            <div className="search-field"><span>⌕</span><input id="global-search" value={query} onChange={e => setQuery(e.target.value)} placeholder="Search ATEX modules..." /></div>
            {query ? <div className="search-results">{filtered.length ? filtered.map(g => <div key={g.name}><div className="history-date">{g.name}</div>{g.items.map(item => <button key={item} className="history-entry" onClick={() => selectItem(g.name,item)}>{item}<span>↗</span></button>)}</div>) : <p className="empty-search">No ATEX modules match “{query}”.</p>}</div> : <>
              {activity.map((a,i) => <div className="activity-block" key={i}><div className="history-date">{a.time}</div><button className="activity-card" onClick={() => {setActiveGroup("ATEX Macro AI");setActiveItem(a.title)}}><span className="activity-icon">{a.icon}</span><span className="activity-copy"><b>{a.title}</b><small>{a.detail}</small></span><span className="activity-more">···</span></button></div>)}
            </>}
            <div className="rail-bottom">
              <div className="upgrade-glow"><div className="upgrade-icon">✳</div><b>ATEX intelligence</b><p>Your trading command center, connected.</p><span className="upgrade-link">Explore capabilities ↗</span></div>
              <div className="rail-foot"><span className="avatar-mini">A</span><span><b>Personal workspace</b><small>Local foundation</small></span><span className="status-check">●</span></div>
            </div>
          </aside>}

          <section className="main-content">
            <div className="content-toolbar">
              <div className="breadcrumbs"><span>ATEX</span><i>/</i><span>{activeGroup}</span><i>/</i><b>{activeItem}</b></div>
              <div className="toolbar-right">{!historyOpen && <button className="subtle-button" onClick={() => setHistoryOpen(true)}>☷ History</button>}<span className="date-chip">◷ &nbsp; LIVE WORKSPACE</span></div>
            </div>

            <div className="hero-section">
              <div className="orb-wrap"><div className="orb-core"><span>Æ</span></div><div className="orb-ring ring-one"/><div className="orb-ring ring-two"/></div>
              <div className="hero-kicker"><span className="kicker-line"/> YOUR TRADING COMMAND CENTER</div>
              <h1>Welcome to <span>ATEX.</span></h1>
              <p className="hero-subtitle">One workspace. Every account. A clearer view of the markets.</p>
              <div className="hero-caption"><span className="caption-dot"/> {activeGroup} <span className="caption-slash">/</span> {activeItem}</div>
            </div>

            <div className="ai-composer">
              <div className="composer-top"><span className="composer-label">ATEX MACRO AI</span><span className="model-chip"><span/> HYBRID INTELLIGENCE</span></div>
              <textarea value={prompt} onChange={e => setPrompt(e.target.value)} placeholder="Ask ATEX to analyze your portfolio, upcoming news, XAUUSD or trading performance..." rows={2}/>
              <div className="composer-bottom"><div className="composer-tools"><span className="ai-pulse">✳</span><span>Research mode</span><span className="tool-divider"/> <span className="composer-hint">Sources · Market context · Your connected accounts</span></div><button className="send-button" onClick={() => { if(prompt.trim()) { setActiveGroup("ATEX Macro AI"); setActiveItem("AI Research Chat"); } }} aria-label="Submit prompt">↗</button></div>
            </div>

            <div className="quick-actions">
              <button className="quick-card" onClick={() => selectItem("Trading","Trade Explorer")}><span className="quick-icon">⌁</span><span><b>Explore trades</b><small>Review execution history and performance</small></span><span className="quick-arrow">↗</span></button>
              <button className="quick-card" onClick={() => selectItem("Forex Intelligence","Economic Calendar")}><span className="quick-icon">◉</span><span><b>Market intelligence</b><small>Track news, rates and economic events</small></span><span className="quick-arrow">↗</span></button>
              <button className="quick-card" onClick={() => selectItem("Prop Firm OS","Account Launchpad")}><span className="quick-icon">＋</span><span><b>Launch an account</b><small>Connect a provider or create an account record</small></span><span className="quick-arrow">↗</span></button>
            </div>

            <div className="section-heading"><div><span className="section-kicker">AT A GLANCE</span><h2>Workspace overview</h2></div><span className="muted-label">SYNC STATUS <i className="tiny-live"/> AWAITING CONNECTIONS</span></div>
            <div className="metrics-grid">{stats.map(s => <div className="metric-card" key={s.label}><div className="metric-top"><span>{s.label}</span><span className="metric-icon">{s.icon}</span></div><strong>{s.value}</strong><small>{s.meta}</small><div className="metric-track"><span/></div></div>)}</div>

            <div className="bottom-grid">
              <div className="bottom-panel"><div className="panel-heading"><div><span className="section-kicker">INTELLIGENCE LAYER</span><h3>Agentic AI system</h3></div><span className="panel-tag">SCAFFOLDED</span></div><p>Specialist agents coordinate through a supervisor and secured MCP tools. Operational records remain independent of AI availability.</p><div className="agent-pills"><span>Supervisor</span><span>Macro Research</span><span>Trade Intelligence</span><span>Risk Agent</span><span>+8 agents</span></div></div>
              <div className="bottom-panel market-panel"><div className="panel-heading"><div><span className="section-kicker">MULTI-ASSET COVERAGE</span><h3>Markets in scope</h3></div><span className="market-orbit">◎</span></div><div className="asset-list">{["FOREX","GOLD & SILVER","INDICES","CRYPTO","COMMODITIES"].map((a,i)=><span key={a}><i>{["◉","◈","⌁","◇","▦"][i]}</i>{a}</span>)}</div></div>
            </div>
            <footer className="content-footer"><span>ATEX © 2026 · TRADING INTELLIGENCE OS</span><span>BUILT FOR CLARITY <b>✳</b></span></footer>
          </section>
        </div>
      </section>
      <div className="stage-footer"><span>DESIGNED FOR PRECISION</span><span>ATEX / FOUNDATION INTERFACE <b>01—07</b></span></div>
    </main>
  );
}
