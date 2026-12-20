import { createRoot } from "react-dom/client";

const MARK = [
  "..######..",
  ".########.",
  "##########",
  "##......##",
  "##.####.##",
  "##......##",
  "##.##...##",
  ".########.",
  "..###.....",
  "...##.....",
];

const BADGES = [
  { label: "build", value: "passing", color: "#2DA44E" },
  { label: "coverage", value: "100%", color: "#2DA44E" },
  { label: "license", value: "MIT", color: "#2DA44E" },
  { label: "npm", value: "v2.0.1", color: "#388BFD" },
  { label: "PRs", value: "welcome", color: "#A371F7" },
  { label: "AI", value: "powered", color: "#A371F7" },
  { label: "docs", value: "amazing", color: "#D29922" },
  { label: "stars", value: "10k+", color: "#D29922" },
];

const TOC = [
  "Installation",
  "Usage",
  "Features",
  "Configuration",
  "API Reference",
  "FAQ",
  "Contributing",
  "License",
];

const FEATURES = [
  "🚀 Blazingly fast performance",
  "🤖 AI-powered smart detection",
  "🔒 Enterprise-grade security",
  "⚡ Lightning-fast execution",
  "🎯 100% accurate results",
  "📈 Scalable & robust architecture",
  "💡 Intuitive & seamless UX",
  "🌍 Cross-platform compatibility",
];

function Mark() {
  const cell = 3;
  const offset = 2;
  const rects = [];
  MARK.forEach((row, y) => {
    [...row].forEach((bit, x) => {
      if (bit === "#") {
        rects.push({ x: x * cell, y: y * cell, key: `${x}-${y}` });
      }
    });
  });
  return (
    <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true">
      <defs>
        <linearGradient id="markFill" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#6EE7A8" />
          <stop offset="1" stopColor="#16A34A" />
        </linearGradient>
      </defs>
      {rects.map((r) => (
        <rect key={`s-${r.key}`} x={r.x + offset} y={r.y + offset} width={cell} height={cell} fill="rgba(1,18,12,.7)" />
      ))}
      {rects.map((r) => (
        <rect key={r.key} x={r.x} y={r.y} width={cell} height={cell} fill="url(#markFill)" />
      ))}
    </svg>
  );
}

function Backdrop() {
  return (
    <div className="backdrop" aria-hidden="true">
      <div className="bg-base" />
      <div className="orb orb-a" />
      <div className="orb orb-b" />
      <div className="orb orb-c" />
      <div className="orb orb-warm" />
      <div className="ribbon" />
      <div className="sweep" />
      <div className="aurora" />
      <svg className="hills" viewBox="0 0 1600 800" preserveAspectRatio="none">
        <defs>
          <linearGradient id="hillFar" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#3DDC9A" stopOpacity="0.48" />
            <stop offset="0.55" stopColor="#0B4737" stopOpacity="0.88" />
            <stop offset="1" stopColor="#072A21" stopOpacity="0.98" />
          </linearGradient>
          <linearGradient id="hillMid" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#1AA27A" stopOpacity="0.96" />
            <stop offset="0.6" stopColor="#0A4334" stopOpacity="0.98" />
            <stop offset="1" stopColor="#052A20" stopOpacity="1" />
          </linearGradient>
          <linearGradient id="hillNear" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#0A3B2E" />
            <stop offset="1" stopColor="#031712" />
          </linearGradient>
        </defs>
        <path
          d="M0,648 C 210,610 390,668 610,646 C 860,621 1035,570 1245,602 C 1402,626 1522,612 1600,590 L 1600,800 L 0,800 Z"
          fill="url(#hillFar)"
        />
        <path
          d="M0,708 C 230,668 470,730 720,706 C 980,680 1215,626 1400,668 C 1492,689 1552,686 1600,676 L 1600,800 L 0,800 Z"
          fill="url(#hillMid)"
        />
        <path
          d="M0,708 C 230,668 470,730 720,706 C 980,680 1215,626 1400,668 C 1492,689 1552,686 1600,676"
          fill="none"
          stroke="rgba(167,243,208,0.42)"
          strokeWidth="1.5"
        />
        <path
          d="M0,758 C 260,728 520,776 800,756 C 1080,736 1330,786 1600,752 L 1600,800 L 0,800 Z"
          fill="url(#hillNear)"
        />
      </svg>
      <div className="horizon-glow" />
      <div className="grain" />
      <div className="vignette" />
    </div>
  );
}

function Badge({ label, value, color }) {
  return (
    <span className="badge">
      <span className="badge-label">{label}</span>
      <span className="badge-value" style={{ background: color }}>
        {value}
      </span>
    </span>
  );
}

function Code({ children }) {
  return <code className="ic">{children}</code>;
}

function CodeBlock({ lines }) {
  return (
    <pre className="code-block">
      <code>
        {lines.map((line, i) => (
          <span className="code-line" key={i}>
            {line.map(([text, cls], j) => (
              <span key={j} className={cls}>
                {text}
              </span>
            ))}
            {"\n"}
          </span>
        ))}
      </code>
    </pre>
  );
}

function Window({ variant, style, title, subtitle, chip, children }) {
  return (
    <section className={`win win-${variant}`} style={style}>
      <div className="win-bar">
        <div className="dots">
          <i />
          <i />
          <i />
        </div>
        <div className="win-title">
          <b>README.md</b>
          <span> — {subtitle}</span>
        </div>
        <span className={`chip chip-${variant}`}>{chip}</span>
      </div>
      <div className="win-body">{children}</div>
      {variant === "ai" && <div className="win-fade" />}
    </section>
  );
}

function AiReadme() {
  return (
    <>
      <div className="badges">
        <div className="badge-row">
          {BADGES.slice(0, 4).map((b) => (
            <Badge key={b.label} {...b} />
          ))}
        </div>
        <div className="badge-row">
          {BADGES.slice(4).map((b) => (
            <Badge key={b.label} {...b} />
          ))}
        </div>
      </div>
      <h1 className="md-h1 ai-h1">
        <span>🚀 EnvLint — The Ultimate AI-Powered</span>
        <br />
        <span>Environment Variable Validation Platform ✨</span>
      </h1>
      <p className="ai-tagline">✨ Seamlessly elevate your workflow with our enterprise-grade AI solution! 🎯</p>

      <h2 className="md-h2">📋 Table of Contents</h2>
      <div className="toc">
        {TOC.map((item) => (
          <a key={item} className="toc-item">
            {item}
          </a>
        ))}
      </div>

      <h2 className="md-h2">✨ Key Features</h2>
      <ul className="features">
        {FEATURES.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>

      <h2 className="md-h2">🚀 Quick Start</h2>
      <CodeBlock
        lines={[
          [
            ["$ ", "prompt"],
            ["npm install envlint-ultimate --save-dev", "cmd"],
          ],
          [
            ["$ ", "prompt"],
            ["npx envlint-ultimate --init --ai --all", "cmd"],
          ],
        ]}
      />
      <p className="ai-tail">For more information, please refer to our comprehensive documentation. 📖</p>
    </>
  );
}

function HumanReadme() {
  return (
    <>
      <h1 className="md-h1 human-h1">envlint</h1>
      <p className="md-p">
        Checks your <Code>.env</Code> files against the variables your code actually reads, and fails CI when they drift.
      </p>

      <h2 className="md-h2">Install</h2>
      <CodeBlock
        lines={[
          [
            ["npm install --save-dev envlint", "cmd"],
          ],
        ]}
      />

      <h2 className="md-h2">Usage</h2>
      <CodeBlock
        lines={[
          [
            ["$ ", "prompt"],
            ["npx envlint --example .env.example src/", "cmd"],
          ],
          [["# missing: STRIPE_WEBHOOK_SECRET", "comment"]],
          [["# exit code 1", "comment"]],
        ]}
      />

      <p className="md-p">
        It reads <Code>process.env.*</Code> and <Code>import.meta.env.*</Code>, diffs them against your example file, and exits 1 on
        drift. About 200 ms on a 10k-file repo.
      </p>

      <h2 className="md-h2">Limitations</h2>
      <ul className="md-list">
        <li>
          Doesn't follow dynamic lookups like <Code>env[name]</Code>.
        </li>
        <li>
          No shell expansion inside <Code>.env</Code> files.
        </li>
      </ul>

      <p className="md-muted">MIT licensed.</p>
    </>
  );
}

function ArrowBadge() {
  return (
    <div className="arrow-badge" aria-hidden="true">
      <div className="arrow-ring" />
      <div className="arrow-core">
        <svg viewBox="0 0 48 48" width="42" height="42">
          <path
            d="M11 24h24M24.5 12l12 12-12 12"
            fill="none"
            stroke="#04231A"
            strokeWidth="6"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </div>
    </div>
  );
}

function App() {
  return (
    <main className="stage">
      <Backdrop />

      <header className="topbar">
        <div className="brand">
          <Mark />
          <span className="brand-name">Human README</span>
        </div>
        <div className="top-pill">MIT · OPEN SOURCE</div>
      </header>

      <h1 className="headline">
        Same project. <span className="headline-accent">Two READMEs.</span>
      </h1>

      <Window
        variant="ai"
        style={{ left: 56, top: 156, width: 632, height: 572 }}
        subtitle="typical AI output"
        chip="Before"
      >
        <AiReadme />
      </Window>

      <ArrowBadge />

      <Window
        variant="human"
        style={{ left: 912, top: 170, width: 632, height: 572 }}
        subtitle="written with Human README"
        chip="After"
      >
        <HumanReadme />
      </Window>

      <footer className="foot-pill">3,871 QUALIFYING REPOS · 5,000 PARSED · 264 BLIND REVIEWS</footer>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
