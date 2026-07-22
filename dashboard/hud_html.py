import json


def build(data: dict) -> str:
    w   = data["weather"]
    sy  = data["system"]
    now = data["time"]
    date = data["date"]

    bat      = sy["battery"]
    bat_str  = f'{bat}%' if bat is not None else 'N/A'
    bat_pct  = bat if bat is not None else 0
    charging = ' CHG' if sy.get("charging") else ''

    ram_pct = 0
    try:
        ram_pct = round(float(sy["ram_used"]) / float(sy["ram_total"]) * 100)
    except (ValueError, ZeroDivisionError, TypeError):
        pass

    cpu_pct = 0
    try:
        cpu_pct = round(float(sy["cpu"]))
    except (ValueError, TypeError):
        pass

    stocks_js = json.dumps([
        {"t": s["ticker"], "p": f'${s["price"]}', "c": s["change"], "pos": s["positive"]}
        for s in data["stocks"]
    ])
    events_js = json.dumps([
        {"time": e.get("time", ""), "title": e.get("title", "")}
        for e in data.get("calendar", [])
    ])

    html = _TEMPLATE
    for token, value in {
        "__TIME__":      str(now),
        "__DATE__":      str(date),
        "__TEMP__":      str(w["temp"]),
        "__COND__":      str(w["condition"]),
        "__CITY__":      str(w["city"]),
        "__WIND__":      str(w["wind"]),
        "__CPU__":       str(sy["cpu"]),
        "__CPU_PCT__":   str(min(cpu_pct, 100)),
        "__RAM_USED__":  str(sy["ram_used"]),
        "__RAM_TOTAL__": str(sy["ram_total"]),
        "__RAM_PCT__":   str(min(ram_pct, 100)),
        "__BAT_STR__":   bat_str + charging,
        "__BAT_PCT__":   str(min(bat_pct, 100)),
        "__STOCKS_JS__": stocks_js,
        "__EVENTS_JS__": events_js,
    }.items():
        html = html.replace(token, value)
    return html


_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Share+Tech+Mono&display=swap');

  :root {
    --cyan:       #00d4ff;
    --cyan-dim:   rgba(0,212,255,.45);
    --cyan-faint: rgba(0,212,255,.12);
    --text:       #a0d8ef;
    --text-dim:   rgba(160,216,239,.55);
    --bg:         #010812;
    --green:      #00ff88;
    --red:        #ff4466;
  }

  * { margin:0; padding:0; box-sizing:border-box; }

  body {
    background:
      radial-gradient(ellipse 80% 60% at 50% 42%, rgba(0,60,110,.22), transparent 70%),
      radial-gradient(ellipse 120% 100% at 50% 110%, rgba(0,30,60,.35), transparent 60%),
      var(--bg);
    color: var(--text);
    font-family: 'Share Tech Mono','SF Mono','Courier New',monospace;
    height: 100vh;
    overflow: hidden;
  }

  /* hex grid backdrop */
  body::before {
    content:''; position:fixed; inset:0; pointer-events:none; z-index:0;
    background-image:
      linear-gradient(rgba(0,212,255,.025) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,212,255,.025) 1px, transparent 1px);
    background-size: 44px 44px;
    mask-image: radial-gradient(ellipse 90% 80% at 50% 50%, black 30%, transparent 100%);
    -webkit-mask-image: radial-gradient(ellipse 90% 80% at 50% 50%, black 30%, transparent 100%);
  }

  /* scanlines + vignette */
  body::after {
    content:''; position:fixed; inset:0; pointer-events:none; z-index:9999;
    background:
      repeating-linear-gradient(0deg, transparent 0, transparent 3px,
        rgba(0,0,0,.08) 3px, rgba(0,0,0,.08) 4px),
      radial-gradient(ellipse 120% 120% at 50% 50%, transparent 60%, rgba(0,0,0,.5) 100%);
  }

  /* moving scan sweep */
  .sweep {
    position:fixed; left:0; right:0; height:120px; z-index:9998; pointer-events:none;
    background: linear-gradient(180deg, transparent,
      rgba(0,212,255,.04) 50%, transparent);
    animation: sweep 9s linear infinite;
  }
  @keyframes sweep { 0%{top:-140px} 100%{top:110vh} }

  /* ── boot-in animation ─────────────────────────────────────── */
  .boot {
    opacity: 0;
    animation: bootIn .5s ease-out forwards;
  }
  @keyframes bootIn {
    0%   { opacity:0; transform: translateY(8px); }
    55%  { opacity:.9; transform: translateY(0); }
    65%  { opacity:.3; }
    75%  { opacity:1; }
    85%  { opacity:.6; }
    100% { opacity:1; transform: translateY(0); }
  }
  .d1 { animation-delay:.15s } .d2 { animation-delay:.35s }
  .d3 { animation-delay:.55s } .d4 { animation-delay:.75s }
  .d5 { animation-delay:.95s } .d6 { animation-delay:1.15s }

  @media (prefers-reduced-motion: reduce) {
    .sweep { display:none; }
    .boot  { animation-duration:.01s; animation-delay:0s !important; }
  }

  /* ── corner brackets ───────────────────────────────────────── */
  .corner { position:fixed; width:44px; height:44px; z-index:5; }
  .corner::before, .corner::after { content:''; position:absolute; background:var(--cyan-dim); }
  .tl { top:14px; left:14px; }   .tl::before { top:0; left:0; width:100%; height:2px; } .tl::after { top:0; left:0; width:2px; height:100%; }
  .tr { top:14px; right:14px; }  .tr::before { top:0; right:0; width:100%; height:2px; } .tr::after { top:0; right:0; width:2px; height:100%; }
  .bl { bottom:14px; left:14px; } .bl::before { bottom:0; left:0; width:100%; height:2px; } .bl::after { bottom:0; left:0; width:2px; height:100%; }
  .br { bottom:14px; right:14px; } .br::before { bottom:0; right:0; width:100%; height:2px; } .br::after { bottom:0; right:0; width:2px; height:100%; }

  /* ── header ────────────────────────────────────────────────── */
  .header {
    position: fixed; top:0; left:0; right:0; z-index:10;
    display:flex; align-items:flex-start; justify-content:space-between;
    padding: 26px 48px 0;
  }
  .logo-block { position:relative; }
  .logo {
    font-family:'Orbitron',monospace;
    font-size: 1.6rem; font-weight: 900; letter-spacing: 14px;
    color: var(--cyan); text-shadow: 0 0 26px rgba(0,212,255,.55);
  }
  .logo-sub {
    font-size:.58rem; letter-spacing:5px; color:var(--cyan-dim); margin-top:6px;
  }
  .logo-line {
    margin-top:8px; height:1px; width:100%;
    background: linear-gradient(90deg, var(--cyan), transparent);
    box-shadow: 0 0 8px rgba(0,212,255,.4);
  }
  .time-block { text-align:right; }
  .htime {
    font-family:'Orbitron',monospace;
    font-size: 2.3rem; font-weight: 700;
    color: var(--cyan); text-shadow: 0 0 20px rgba(0,212,255,.4);
  }
  .hdate { font-size:.66rem; color:var(--cyan-dim); letter-spacing:4px; margin-top:4px; }

  /* ── main 3-column grid ────────────────────────────────────── */
  .main {
    position:fixed; top:118px; bottom:96px; left:0; right:0;
    display:grid; grid-template-columns: 290px 1fr 300px;
    align-items:center; padding:0 48px; gap:24px; z-index:2;
  }

  .panel {
    border:1px solid var(--cyan-faint);
    background: rgba(2,14,30,.55);
    backdrop-filter: blur(4px);
    padding:16px 18px;
    position:relative;
  }
  .panel::before {
    content:''; position:absolute; top:-1px; left:-1px;
    width:14px; height:14px;
    border-top:2px solid var(--cyan); border-left:2px solid var(--cyan);
  }
  .panel + .panel { margin-top:18px; }
  .panel-title {
    font-size:.6rem; letter-spacing:4px; color:var(--cyan);
    margin-bottom:14px; display:flex; align-items:center; gap:8px;
  }
  .panel-title::after {
    content:''; flex:1; height:1px;
    background: linear-gradient(90deg, var(--cyan-faint), transparent);
  }

  /* diagnostics bars */
  .diag-row { margin-bottom:13px; }
  .diag-row:last-child { margin-bottom:2px; }
  .diag-head { display:flex; justify-content:space-between; font-size:.64rem; margin-bottom:5px; }
  .diag-label { color:var(--cyan-dim); letter-spacing:2px; }
  .diag-val   { color:var(--cyan); font-weight:700; }
  .diag-track {
    height:5px; background: rgba(0,212,255,.08);
    border:1px solid rgba(0,212,255,.1); position:relative; overflow:hidden;
  }
  .diag-fill {
    height:100%;
    background: linear-gradient(90deg, rgba(0,212,255,.35), var(--cyan));
    box-shadow: 0 0 8px rgba(0,212,255,.5);
    transform-origin:left;
    animation: barIn 1.1s cubic-bezier(.2,.8,.2,1) 1.2s backwards;
  }
  @keyframes barIn { from { transform: scaleX(0); } }

  #waveform { display:block; width:100%; height:54px; }

  /* schedule */
  .evt { display:flex; gap:12px; font-size:.7rem; padding:7px 0;
         border-bottom:1px dashed rgba(0,212,255,.08); }
  .evt:last-child { border-bottom:none; }
  .evt-time { color:var(--cyan); min-width:62px; font-weight:700; }
  .evt-title { color:var(--text-dim); overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .evt-empty { font-size:.68rem; color:var(--text-dim); font-style:italic; }

  /* data stream */
  #stream {
    height:128px; overflow:hidden; font-size:.6rem; line-height:1.7;
    color:rgba(0,212,255,.4);
  }
  #stream .ln-hi { color:var(--cyan-dim); }

  /* ── center reactor ────────────────────────────────────────── */
  .center { display:flex; flex-direction:column; align-items:center; justify-content:center; }
  #sphere { display:block; filter: drop-shadow(0 0 40px rgba(0,212,255,.35)); }

  .state-label {
    margin-top:6px; display:flex; align-items:center; gap:14px;
    font-family:'Orbitron',monospace;
    font-size:.85rem; font-weight:700; letter-spacing:8px;
    color:var(--cyan); text-shadow:0 0 16px rgba(0,212,255,.5);
  }
  .state-label .chev { font-size:.7rem; opacity:.5; animation: chevPulse 1.6s infinite; }
  .state-label .chev.r { animation-delay:.8s; }
  @keyframes chevPulse { 0%,100%{opacity:.15} 50%{opacity:.8} }

  .state-sub {
    margin-top:10px; font-size:.6rem; letter-spacing:3px; color:var(--text-dim);
  }

  /* ── bottom data strip ─────────────────────────────────────── */
  .strip {
    position:fixed; bottom:0; left:0; right:0; z-index:10;
    display:flex; align-items:stretch;
    border-top:1px solid var(--cyan-faint);
    background: rgba(1,11,26,.88);
    backdrop-filter: blur(6px);
  }
  .strip-item {
    flex:1; padding:14px 24px;
    border-right:1px solid rgba(0,212,255,.08);
    display:flex; flex-direction:column; justify-content:center;
  }
  .strip-item:last-child { border-right:none; }
  .strip-label { font-size:.56rem; color:var(--cyan-dim); letter-spacing:3px; margin-bottom:6px; }
  .strip-val   { font-size:.95rem; font-weight:700; color:var(--cyan); }
  .strip-sub   { font-size:.7rem; color:var(--text-dim); margin-top:3px; }

  .stocks-row { display:flex; gap:22px; align-items:baseline; flex-wrap:wrap; }
  .stock   { display:flex; flex-direction:column; }
  .stock-t { font-size:.62rem; color:var(--cyan-dim); letter-spacing:1px; }
  .stock-p { font-size:.86rem; font-weight:700; color:var(--cyan); }
  .stock-c { font-size:.68rem; }
  .pos { color:var(--green); }
  .neg { color:var(--red); }

  .sys-row  { display:flex; gap:20px; }
  .sys-stat { display:flex; flex-direction:column; }
  .sys-l { font-size:.58rem; color:var(--cyan-dim); letter-spacing:2px; }
  .sys-v { font-size:.86rem; font-weight:700; color:var(--cyan); }

  /* ── footer controls ───────────────────────────────────────── */
  .footer-bar {
    position:fixed; bottom:96px; right:24px; z-index:10;
    display:flex; align-items:center; gap:16px;
    font-size:.64rem; color:var(--cyan-dim); letter-spacing:1px;
  }
  .dot {
    display:inline-block; width:6px; height:6px; background:var(--green);
    border-radius:50%; box-shadow:0 0 6px var(--green);
    animation:pulse 1.5s infinite; margin-right:6px;
  }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.2} }
  .close-btn {
    cursor:pointer; padding:4px 14px;
    border:1px solid rgba(0,212,255,.2);
    transition: color .2s, border-color .2s, box-shadow .2s;
  }
  .close-btn:hover { color:var(--cyan); border-color:var(--cyan); box-shadow:0 0 10px rgba(0,212,255,.25); }
</style>
</head>
<body>

<div class="sweep"></div>
<div class="corner tl"></div>
<div class="corner tr"></div>
<div class="corner bl"></div>
<div class="corner br"></div>

<!-- HEADER -->
<div class="header">
  <div class="logo-block boot d1">
    <div class="logo">J.A.R.V.I.S</div>
    <div class="logo-sub">JUST A RATHER VERY INTELLIGENT SYSTEM</div>
    <div class="logo-line"></div>
  </div>
  <div class="time-block boot d2">
    <div class="htime" id="clk">__TIME__</div>
    <div class="hdate">__DATE__</div>
  </div>
</div>

<!-- MAIN GRID -->
<div class="main">

  <!-- LEFT: diagnostics + waveform -->
  <div>
    <div class="panel boot d3">
      <div class="panel-title">SYSTEM DIAGNOSTICS</div>
      <div class="diag-row">
        <div class="diag-head"><span class="diag-label">CPU LOAD</span><span class="diag-val">__CPU__%</span></div>
        <div class="diag-track"><div class="diag-fill" style="width:__CPU_PCT__%"></div></div>
      </div>
      <div class="diag-row">
        <div class="diag-head"><span class="diag-label">MEMORY</span><span class="diag-val">__RAM_USED__/__RAM_TOTAL__ GB</span></div>
        <div class="diag-track"><div class="diag-fill" style="width:__RAM_PCT__%"></div></div>
      </div>
      <div class="diag-row">
        <div class="diag-head"><span class="diag-label">POWER CELL</span><span class="diag-val">__BAT_STR__</span></div>
        <div class="diag-track"><div class="diag-fill" style="width:__BAT_PCT__%"></div></div>
      </div>
    </div>
    <div class="panel boot d4">
      <div class="panel-title">AUDIO INPUT</div>
      <canvas id="waveform" width="252" height="54"></canvas>
    </div>
  </div>

  <!-- CENTER: reactor -->
  <div class="center boot d2">
    <canvas id="sphere" width="460" height="460"></canvas>
    <div class="state-label">
      <span class="chev">&#9666;&#9666;</span>
      <span id="stateText">STANDBY</span>
      <span class="chev r">&#9656;&#9656;</span>
    </div>
    <div class="state-sub" id="stateSub">AWAITING VOICE COMMAND</div>
  </div>

  <!-- RIGHT: schedule + data stream -->
  <div>
    <div class="panel boot d3">
      <div class="panel-title">TODAY'S SCHEDULE</div>
      <div id="events"></div>
    </div>
    <div class="panel boot d5">
      <div class="panel-title">DATA STREAM</div>
      <div id="stream"></div>
    </div>
  </div>

</div>

<!-- BOTTOM STATUS BAR -->
<div class="strip boot d6">

  <div class="strip-item">
    <div class="strip-label">ATMOSPHERIC</div>
    <div class="strip-val">__TEMP__&deg;C &nbsp;<span style="font-size:.72rem;font-weight:400;color:var(--text-dim)">__COND__</span></div>
    <div class="strip-sub">__CITY__ &nbsp;&middot;&nbsp; WIND __WIND__ KM/H</div>
  </div>

  <div class="strip-item">
    <div class="strip-label">MARKET FEED</div>
    <div class="stocks-row" id="stocks"></div>
  </div>

  <div class="strip-item">
    <div class="strip-label">CORE SYSTEMS</div>
    <div class="sys-row">
      <div class="sys-stat"><div class="sys-l">CPU</div><div class="sys-v">__CPU__%</div></div>
      <div class="sys-stat"><div class="sys-l">RAM</div><div class="sys-v">__RAM_USED__/__RAM_TOTAL__ GB</div></div>
      <div class="sys-stat"><div class="sys-l">PWR</div><div class="sys-v">__BAT_STR__</div></div>
    </div>
  </div>

</div>

<!-- FOOTER CONTROLS -->
<div class="footer-bar boot d6">
  <span><span class="dot"></span>ALL SYSTEMS OPERATIONAL</span>
  <span>ESC TO CLOSE</span>
  <span class="close-btn" onclick="closeHud()">[ CLOSE ]</span>
</div>

<script>
// ── Clock ──────────────────────────────────────────────────────
function updateClock() {
  const n = new Date();
  const h = n.getHours() % 12 || 12;
  const m = String(n.getMinutes()).padStart(2,'0');
  const s = String(n.getSeconds()).padStart(2,'0');
  document.getElementById('clk').textContent =
    h + ':' + m + ':' + s + ' ' + (n.getHours() < 12 ? 'AM' : 'PM');
}
setInterval(updateClock, 1000);

// ── Stocks ─────────────────────────────────────────────────────
const stocks = __STOCKS_JS__;
const sr = document.getElementById('stocks');
stocks.forEach(s => {
  const d = document.createElement('div');
  d.className = 'stock';
  d.innerHTML = '<span class="stock-t"></span><span class="stock-p"></span><span class="stock-c"></span>';
  d.children[0].textContent = s.t;
  d.children[1].textContent = s.p;
  d.children[2].textContent = s.c;
  d.children[2].classList.add(s.pos ? 'pos' : 'neg');
  sr.appendChild(d);
});

// ── Schedule ───────────────────────────────────────────────────
const events = __EVENTS_JS__;
const ev = document.getElementById('events');
if (events.length === 0) {
  ev.innerHTML = '<div class="evt-empty">No events scheduled today.</div>';
} else {
  events.forEach(e => {
    const d = document.createElement('div');
    d.className = 'evt';
    d.innerHTML = '<span class="evt-time"></span><span class="evt-title"></span>';
    d.children[0].textContent = e.time || '--:--';
    d.children[1].textContent = e.title;
    ev.appendChild(d);
  });
}

// ── Data stream ────────────────────────────────────────────────
const STREAM_MSGS = [
  'SENSOR ARRAY NOMINAL', 'UPLINK STABLE', 'AUDIO BUFFER OK',
  'NEURAL NET SYNC', 'TELEMETRY ACTIVE', 'CACHE FLUSH OK',
  'THREAT SCAN CLEAR', 'MIC GAIN AUTO', 'NET LATENCY LOW',
  'POWER FLOW STEADY', 'THERMALS NOMINAL', 'SIGNAL LOCK',
];
const streamEl = document.getElementById('stream');
function hex(n) { return Math.floor(Math.random()*Math.pow(16,n)).toString(16).toUpperCase().padStart(n,'0'); }
function pushStream() {
  const n = new Date();
  const ts = String(n.getHours()).padStart(2,'0') + ':' +
             String(n.getMinutes()).padStart(2,'0') + ':' +
             String(n.getSeconds()).padStart(2,'0');
  const msg = STREAM_MSGS[Math.floor(Math.random()*STREAM_MSGS.length)];
  const ln = document.createElement('div');
  ln.textContent = ts + '  0x' + hex(4) + '  ' + msg;
  if (Math.random() < 0.25) ln.className = 'ln-hi';
  streamEl.appendChild(ln);
  while (streamEl.children.length > 12) streamEl.removeChild(streamEl.firstChild);
  setTimeout(pushStream, 600 + Math.random() * 1800);
}
setTimeout(pushStream, 1500);

// ── State handling ─────────────────────────────────────────────
// Per-state: [speedMult, r, g, b, glowIntensity, coreBrightness, pulseSpeed]
const STATE_PARAMS = {
  sleeping:   [0.25, 0,   212, 255, 0.25, 0.55, 0.0015],
  listening:  [1.0,  0,   212, 255, 0.70, 1.00, 0.004 ],
  thinking:   [0.65, 255, 165,   0, 0.55, 0.85, 0.006 ],
  responding: [2.2,  0,   255, 136, 1.00, 1.10, 0.009 ],
};
const STATE_TEXT = {
  sleeping:   ['STANDBY',    'AWAITING VOICE COMMAND'],
  listening:  ['LISTENING',  'VOICE INPUT DETECTED'],
  thinking:   ['PROCESSING', 'ANALYZING REQUEST'],
  responding: ['RESPONDING', 'OUTPUT IN PROGRESS'],
};

let cur = { spd:0.25, r:0, g:212, b:255, glow:0.25, core:0.55, pspd:0.0015 };
let jarvisState = 'sleeping';

const stateText = document.getElementById('stateText');
const stateSub  = document.getElementById('stateSub');

function pollState() {
  if (window.pywebview && window.pywebview.api) {
    window.pywebview.api.get_state().then(s => {
      const ns = s || 'sleeping';
      if (ns !== jarvisState) {
        jarvisState = ns;
        const [t, sub] = STATE_TEXT[ns] || STATE_TEXT.sleeping;
        stateText.textContent = t;
        stateSub.textContent  = sub;
      }
    }).catch(()=>{});
  }
  setTimeout(pollState, 250);
}
setTimeout(pollState, 800);

// ── Waveform ───────────────────────────────────────────────────
const wf  = document.getElementById('waveform');
const wfx = wf.getContext('2d');
const BAR_N = 36;
function drawWave() {
  wfx.clearRect(0, 0, wf.width, wf.height);
  const t = Date.now() / 1000;
  const energy = Math.min(cur.spd, 2.2) / 2.2;        // 0..1, follows state
  const bw = wf.width / BAR_N;
  for (let i = 0; i < BAR_N; i++) {
    const ph = t * (2 + energy * 7) + i * 0.55;
    const amp = (Math.sin(ph) * 0.5 + 0.5) * (Math.sin(ph * 0.31 + i) * 0.5 + 0.5);
    const h = 3 + amp * (6 + energy * 40);
    const y = (wf.height - h) / 2;
    wfx.fillStyle = `rgba(${Math.round(cur.r)},${Math.round(cur.g)},${Math.round(cur.b)},${(0.3 + amp * 0.65).toFixed(2)})`;
    wfx.fillRect(i * bw + 1, y, bw - 2, h);
  }
  requestAnimationFrame(drawWave);
}
drawWave();

// ── Arc Reactor ─────────────────────────────────────────────────
const canvas = document.getElementById('sphere');
const ctx    = canvas.getContext('2d');
const W = canvas.width, H = canvas.height;
const CX = W / 2, CY = H / 2;

// Rings: radius, lineWidth, dashLen, gapLen, baseAngularSpeed, direction
const RINGS = [
  { r:  48, lw: 2.5, dl:  0, gl:  0, spd: 0,      dir:  1, phase: 0 },
  { r:  68, lw: 1.8, dl:  8, gl: 12, spd: 0.020,  dir:  1, phase: 0 },
  { r:  93, lw: 2.0, dl:  5, gl: 20, spd: 0.013,  dir: -1, phase: 0 },
  { r: 122, lw: 1.5, dl: 16, gl: 10, spd: 0.009,  dir:  1, phase: 0 },
  { r: 152, lw: 1.2, dl:  4, gl: 28, spd: 0.006,  dir: -1, phase: 0 },
  { r: 178, lw: 0.8, dl: 28, gl: 18, spd: 0.003,  dir:  1, phase: 0 },
];

let sweepAngle = 0;

function lerp(a, b, t) { return a + (b - a) * t; }

function draw() {
  const [tSpd, tr, tg, tb, tGlow, tCore, tPspd] =
    STATE_PARAMS[jarvisState] || STATE_PARAMS.sleeping;
  const k = 0.03;
  cur.spd  = lerp(cur.spd,  tSpd,  k);
  cur.r    = lerp(cur.r,    tr,    k);
  cur.g    = lerp(cur.g,    tg,    k);
  cur.b    = lerp(cur.b,    tb,    k);
  cur.glow = lerp(cur.glow, tGlow, k);
  cur.core = lerp(cur.core, tCore, k);
  cur.pspd = lerp(cur.pspd, tPspd, k);

  ctx.clearRect(0, 0, W, H);

  const ri = Math.round(cur.r), gi = Math.round(cur.g), bi = Math.round(cur.b);
  const col = a => `rgba(${ri},${gi},${bi},${a.toFixed(3)})`;
  const pulse = 1 + Math.sin(Date.now() * cur.pspd) * 0.06;

  // ── Outer halo glow ───────────────────────────────────────────
  const halo = ctx.createRadialGradient(CX, CY, 120, CX, CY, 215);
  halo.addColorStop(0,   col(cur.glow * 0.45));
  halo.addColorStop(0.5, col(cur.glow * 0.18));
  halo.addColorStop(1,   col(0));
  ctx.beginPath();
  ctx.arc(CX, CY, 215, 0, Math.PI * 2);
  ctx.fillStyle = halo;
  ctx.fill();

  // ── Radar sweep ───────────────────────────────────────────────
  sweepAngle += 0.012 * cur.spd;
  const sweepGrad = ctx.createConicGradient
    ? ctx.createConicGradient(sweepAngle, CX, CY)
    : null;
  if (sweepGrad) {
    sweepGrad.addColorStop(0,    col(0.10));
    sweepGrad.addColorStop(0.08, col(0));
    sweepGrad.addColorStop(1,    col(0));
    ctx.beginPath();
    ctx.moveTo(CX, CY);
    ctx.arc(CX, CY, 178 * pulse, 0, Math.PI * 2);
    ctx.closePath();
    ctx.fillStyle = sweepGrad;
    ctx.fill();
  }

  // ── Advance ring phases ───────────────────────────────────────
  RINGS.forEach(ring => { ring.phase += ring.spd * cur.spd * ring.dir; });

  // ── Rings ─────────────────────────────────────────────────────
  RINGS.forEach(ring => {
    ctx.save();
    ctx.translate(CX, CY);
    ctx.rotate(ring.phase);
    ctx.beginPath();
    ctx.arc(0, 0, ring.r * pulse, 0, Math.PI * 2);
    ctx.strokeStyle = col(0.75);
    ctx.lineWidth   = ring.lw;
    ctx.setLineDash(ring.dl > 0 ? [ring.dl, ring.gl] : []);
    ctx.shadowBlur  = 10;
    ctx.shadowColor = col(0.55);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.shadowBlur = 0;
    ctx.restore();
  });

  // ── 8 bolt nodes on ring index 2 (r=93) ──────────────────────
  ctx.save();
  ctx.translate(CX, CY);
  ctx.rotate(RINGS[2].phase);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const bx = Math.cos(a) * 93 * pulse;
    const by = Math.sin(a) * 93 * pulse;
    ctx.beginPath();
    ctx.arc(bx, by, 4.5, 0, Math.PI * 2);
    ctx.fillStyle   = col(0.95);
    ctx.shadowBlur  = 8;
    ctx.shadowColor = col(0.8);
    ctx.fill();
    ctx.shadowBlur = 0;
  }
  ctx.restore();

  // ── 3 triangular blades between ring 0 and ring 1 ────────────
  ctx.save();
  ctx.translate(CX, CY);
  ctx.rotate(RINGS[1].phase);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * 48 * pulse, Math.sin(a) * 48 * pulse);
    ctx.lineTo(Math.cos(a - 0.22) * 68 * pulse, Math.sin(a - 0.22) * 68 * pulse);
    ctx.lineTo(Math.cos(a + 0.22) * 68 * pulse, Math.sin(a + 0.22) * 68 * pulse);
    ctx.closePath();
    ctx.fillStyle   = col(0.18);
    ctx.strokeStyle = col(0.55);
    ctx.lineWidth   = 1;
    ctx.fill();
    ctx.stroke();
  }
  ctx.restore();

  // ── 6 spoke connectors between ring 3 and ring 4 ─────────────
  ctx.save();
  ctx.translate(CX, CY);
  ctx.rotate(RINGS[3].phase);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * 122 * pulse, Math.sin(a) * 122 * pulse);
    ctx.lineTo(Math.cos(a) * 152 * pulse, Math.sin(a) * 152 * pulse);
    ctx.strokeStyle = col(0.35);
    ctx.lineWidth   = 1;
    ctx.stroke();
  }
  ctx.restore();

  // ── 12 tick marks on innermost ring ──────────────────────────
  for (let i = 0; i < 12; i++) {
    const a  = (i / 12) * Math.PI * 2;
    const r1 = (i % 3 === 0 ? 28 : 33) * pulse;
    const r2 = 42 * pulse;
    ctx.beginPath();
    ctx.moveTo(CX + Math.cos(a) * r1, CY + Math.sin(a) * r1);
    ctx.lineTo(CX + Math.cos(a) * r2, CY + Math.sin(a) * r2);
    ctx.strokeStyle = col(i % 3 === 0 ? 0.9 : 0.45);
    ctx.lineWidth   = i % 3 === 0 ? 2 : 1;
    ctx.stroke();
  }

  // ── Center core ───────────────────────────────────────────────
  const coreR = 20 * pulse * Math.min(cur.core, 1.1);
  const coreGlow = ctx.createRadialGradient(CX, CY, 0, CX, CY, coreR * 3);
  coreGlow.addColorStop(0,   col(cur.core * 0.85));
  coreGlow.addColorStop(0.4, col(cur.core * 0.4));
  coreGlow.addColorStop(1,   col(0));
  ctx.beginPath();
  ctx.arc(CX, CY, coreR * 3, 0, Math.PI * 2);
  ctx.fillStyle = coreGlow;
  ctx.fill();

  const coreCenter = ctx.createRadialGradient(CX, CY, 0, CX, CY, coreR);
  coreCenter.addColorStop(0,   `rgba(255,255,255,${(cur.core * 0.95).toFixed(3)})`);
  coreCenter.addColorStop(0.35, col(cur.core));
  coreCenter.addColorStop(1,   col(0.15));
  ctx.beginPath();
  ctx.arc(CX, CY, coreR, 0, Math.PI * 2);
  ctx.fillStyle = coreCenter;
  ctx.fill();

  requestAnimationFrame(draw);
}
draw();

// ── Close ──────────────────────────────────────────────────────
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeHud(); });
function closeHud() { window.pywebview.api.close_hud(); }
</script>
</body>
</html>"""
