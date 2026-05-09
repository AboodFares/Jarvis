def build(data: dict) -> str:
    w   = data["weather"]
    sy  = data["system"]
    now = data["time"]
    date = data["date"]

    bat     = sy["battery"]
    bat_str = f'{bat}%' if bat is not None else 'N/A'
    charging = ' ⚡' if sy.get("charging") else ''

    stocks_js = "[" + ",".join(
        f'{{"t":"{s["ticker"]}","p":"${s["price"]}","c":"{s["change"]}","pos":{str(s["positive"]).lower()}}}'
        for s in data["stocks"]
    ) + "]"

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}

  body {{
    background: #010b1a;
    color: #a0d8ef;
    font-family: 'SF Mono','Courier New',monospace;
    height: 100vh;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }}

  /* scanlines */
  body::after {{
    content:''; position:fixed; inset:0; pointer-events:none; z-index:9999;
    background: repeating-linear-gradient(
      0deg, transparent 0, transparent 3px,
      rgba(0,0,0,0.07) 3px, rgba(0,0,0,0.07) 4px
    );
  }}

  /* corners */
  .corner {{ position:fixed; width:32px; height:32px; }}
  .tl {{ top:12px; left:12px;  border-top:2px solid rgba(0,212,255,.4); border-left:2px solid rgba(0,212,255,.4); }}
  .tr {{ top:12px; right:12px; border-top:2px solid rgba(0,212,255,.4); border-right:2px solid rgba(0,212,255,.4); }}
  .bl {{ bottom:12px; left:12px;  border-bottom:2px solid rgba(0,212,255,.4); border-left:2px solid rgba(0,212,255,.4); }}
  .br {{ bottom:12px; right:12px; border-bottom:2px solid rgba(0,212,255,.4); border-right:2px solid rgba(0,212,255,.4); }}

  /* header */
  .header {{
    position: fixed; top: 0; left: 0; right: 0;
    display: flex; align-items: center; justify-content: space-between;
    padding: 20px 40px 0;
  }}
  .logo {{
    font-size: 1.5rem; font-weight: 900; letter-spacing: 12px;
    color: #00d4ff; text-shadow: 0 0 30px rgba(0,212,255,.5);
    opacity: .6;
  }}
  .time-block {{ text-align: right; }}
  .htime {{
    font-size: 2.2rem; font-weight: 700;
    color: #00d4ff; text-shadow: 0 0 20px rgba(0,212,255,.4);
  }}
  .hdate {{ font-size: .7rem; color: rgba(0,212,255,.45); letter-spacing: 3px; margin-top: 2px; }}

  /* sphere canvas */
  #sphere {{
    display: block;
    filter: drop-shadow(0 0 40px rgba(0,212,255,.35));
  }}

  /* greeting below sphere */
  .greeting {{
    margin-top: 18px;
    font-size: .85rem;
    color: rgba(160,216,239,.55);
    font-style: italic;
    letter-spacing: 1px;
    text-align: center;
    max-width: 600px;
  }}

  /* bottom data strip */
  .strip {{
    position: fixed; bottom: 0; left: 0; right: 0;
    display: flex; align-items: stretch;
    border-top: 1px solid rgba(0,212,255,.12);
    background: rgba(1,11,26,.85);
    backdrop-filter: blur(6px);
  }}
  .strip-item {{
    flex: 1; padding: 14px 20px;
    border-right: 1px solid rgba(0,212,255,.08);
    display: flex; flex-direction: column; justify-content: center;
  }}
  .strip-item:last-child {{ border-right: none; }}
  .strip-label {{
    font-size: .58rem; color: rgba(0,212,255,.45);
    letter-spacing: 3px; margin-bottom: 5px;
  }}
  .strip-val {{
    font-size: .95rem; font-weight: 700; color: #00d4ff;
  }}
  .strip-sub {{ font-size: .72rem; color: rgba(160,216,239,.6); margin-top: 2px; }}

  /* stocks row inside strip */
  .stocks-row {{ display: flex; gap: 20px; align-items: baseline; flex-wrap: wrap; }}
  .stock {{ display: flex; flex-direction: column; }}
  .stock-t {{ font-size: .65rem; color: rgba(0,212,255,.55); letter-spacing: 1px; }}
  .stock-p {{ font-size: .88rem; font-weight: 700; color: #00d4ff; }}
  .stock-c {{ font-size: .7rem; }}
  .pos {{ color: #00ff88; }}
  .neg {{ color: #ff4466; }}

  /* system bar */
  .sys-row {{ display: flex; gap: 18px; }}
  .sys-stat {{ display: flex; flex-direction: column; }}
  .sys-l {{ font-size: .6rem; color: rgba(0,212,255,.45); letter-spacing: 2px; }}
  .sys-v {{ font-size: .88rem; font-weight: 700; color: #00d4ff; }}

  /* close / status footer bar */
  .footer-bar {{
    position: fixed; bottom: 88px; right: 20px;
    display: flex; align-items: center; gap: 16px;
    font-size: .68rem; color: rgba(0,212,255,.4);
  }}
  .dot {{
    width: 6px; height: 6px; background: #00ff88;
    border-radius: 50%; box-shadow: 0 0 6px #00ff88;
    animation: pulse 1.5s infinite;
  }}
  @keyframes pulse {{ 0%,100%{{opacity:1}} 50%{{opacity:.2}} }}
  .close-btn {{
    cursor: pointer; padding: 3px 12px;
    border: 1px solid rgba(0,212,255,.2);
    transition: .2s;
  }}
  .close-btn:hover {{ color: #00d4ff; border-color: #00d4ff; box-shadow: 0 0 10px rgba(0,212,255,.2); }}
</style>
</head>
<body>

<div class="corner tl"></div>
<div class="corner tr"></div>
<div class="corner bl"></div>
<div class="corner br"></div>

<!-- HEADER -->
<div class="header">
  <div class="logo">J.A.R.V.I.S</div>
  <div class="time-block">
    <div class="htime" id="clk">{now}</div>
    <div class="hdate">{date}</div>
  </div>
</div>

<!-- SPHERE -->
<canvas id="sphere" width="480" height="480"></canvas>
<div class="greeting">"{data['greeting']}"</div>

<!-- BOTTOM STATUS BAR -->
<div class="strip">

  <div class="strip-item">
    <div class="strip-label">WEATHER</div>
    <div class="strip-val">{w['temp']}°C &nbsp;<span style="font-size:.75rem;font-weight:400;color:rgba(160,216,239,.6)">{w['condition']}</span></div>
    <div class="strip-sub">{w['city']} &nbsp;·&nbsp; Wind {w['wind']} km/h</div>
  </div>

  <div class="strip-item">
    <div class="strip-label">MARKET</div>
    <div class="stocks-row" id="stocks"></div>
  </div>

  <div class="strip-item">
    <div class="strip-label">SYSTEM</div>
    <div class="sys-row">
      <div class="sys-stat"><div class="sys-l">CPU</div><div class="sys-v">{sy['cpu']}%</div></div>
      <div class="sys-stat"><div class="sys-l">RAM</div><div class="sys-v">{sy['ram_used']}/{sy['ram_total']} GB</div></div>
      <div class="sys-stat"><div class="sys-l">BAT</div><div class="sys-v">{bat_str}{charging}</div></div>
    </div>
  </div>

</div>

<!-- FOOTER CONTROLS -->
<div class="footer-bar">
  <span><span class="dot"></span> ALL SYSTEMS OPERATIONAL</span>
  <span>ESC TO CLOSE</span>
  <span class="close-btn" onclick="closeHud()">[ CLOSE ]</span>
</div>

<script>
// ── Clock ──────────────────────────────────────────────────────
function updateClock() {{
  const n = new Date();
  const h = n.getHours() % 12 || 12;
  const m = String(n.getMinutes()).padStart(2,'0');
  const s = String(n.getSeconds()).padStart(2,'0');
  document.getElementById('clk').textContent =
    h + ':' + m + ':' + s + ' ' + (n.getHours() < 12 ? 'AM' : 'PM');
}}
setInterval(updateClock, 1000);

// ── Stocks ─────────────────────────────────────────────────────
const stocks = {stocks_js};
const sr = document.getElementById('stocks');
stocks.forEach(s => {{
  sr.innerHTML += `<div class="stock">
    <span class="stock-t">${{s.t}}</span>
    <span class="stock-p">${{s.p}}</span>
    <span class="stock-c ${{s.pos ? 'pos' : 'neg'}}">${{s.c}}</span>
  </div>`;
}});

// ── Arc Reactor ─────────────────────────────────────────────────
const canvas = document.getElementById('sphere');
const ctx    = canvas.getContext('2d');
const W = canvas.width, H = canvas.height;
const CX = W / 2, CY = H / 2;

// Per-state: [speedMult, r, g, b, glowIntensity, coreBrightness, pulseSpeed]
const STATE_PARAMS = {{
  sleeping:   [0.25, 0,   212, 255, 0.25, 0.55, 0.0015],
  listening:  [1.0,  0,   212, 255, 0.70, 1.00, 0.004 ],
  thinking:   [0.65, 255, 165,   0, 0.55, 0.85, 0.006 ],
  responding: [2.2,  0,   255, 136, 1.00, 1.10, 0.009 ],
}};

let cur = {{ spd:0.25, r:0, g:212, b:255, glow:0.25, core:0.55, pspd:0.0015 }};
let jarvisState = 'sleeping';

// Rings: radius, lineWidth, dashLen, gapLen, baseAngularSpeed, direction
const RINGS = [
  {{ r:  48, lw: 2.5, dl:  0, gl:  0, spd: 0,      dir:  1, phase: 0 }},
  {{ r:  68, lw: 1.8, dl:  8, gl: 12, spd: 0.020,  dir:  1, phase: 0 }},
  {{ r:  93, lw: 2.0, dl:  5, gl: 20, spd: 0.013,  dir: -1, phase: 0 }},
  {{ r: 122, lw: 1.5, dl: 16, gl: 10, spd: 0.009,  dir:  1, phase: 0 }},
  {{ r: 152, lw: 1.2, dl:  4, gl: 28, spd: 0.006,  dir: -1, phase: 0 }},
  {{ r: 178, lw: 0.8, dl: 28, gl: 18, spd: 0.003,  dir:  1, phase: 0 }},
];

function lerp(a, b, t) {{ return a + (b - a) * t; }}

// Poll state from Python every 250ms
function pollState() {{
  if (window.pywebview && window.pywebview.api) {{
    window.pywebview.api.get_state().then(s => {{ jarvisState = s || 'sleeping'; }}).catch(()=>{{}});
  }}
  setTimeout(pollState, 250);
}}
setTimeout(pollState, 800);

function draw() {{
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
  const col = a => `rgba(${{ri}},${{gi}},${{bi}},${{a.toFixed(3)}})`;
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

  // ── Advance ring phases ───────────────────────────────────────
  RINGS.forEach(ring => {{ ring.phase += ring.spd * cur.spd * ring.dir; }});

  // ── Rings ─────────────────────────────────────────────────────
  RINGS.forEach(ring => {{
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
  }});

  // ── 8 bolt nodes on ring index 2 (r=93) ──────────────────────
  ctx.save();
  ctx.translate(CX, CY);
  ctx.rotate(RINGS[2].phase);
  for (let i = 0; i < 8; i++) {{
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
  }}
  ctx.restore();

  // ── 3 triangular blades between ring 0 and ring 1 ────────────
  ctx.save();
  ctx.translate(CX, CY);
  ctx.rotate(RINGS[1].phase);
  for (let i = 0; i < 3; i++) {{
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
  }}
  ctx.restore();

  // ── 6 spoke connectors between ring 3 and ring 4 ─────────────
  ctx.save();
  ctx.translate(CX, CY);
  ctx.rotate(RINGS[3].phase);
  for (let i = 0; i < 6; i++) {{
    const a = (i / 6) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * 122 * pulse, Math.sin(a) * 122 * pulse);
    ctx.lineTo(Math.cos(a) * 152 * pulse, Math.sin(a) * 152 * pulse);
    ctx.strokeStyle = col(0.35);
    ctx.lineWidth   = 1;
    ctx.stroke();
  }}
  ctx.restore();

  // ── 12 tick marks on innermost ring ──────────────────────────
  for (let i = 0; i < 12; i++) {{
    const a  = (i / 12) * Math.PI * 2;
    const r1 = (i % 3 === 0 ? 28 : 33) * pulse;
    const r2 = 42 * pulse;
    ctx.beginPath();
    ctx.moveTo(CX + Math.cos(a) * r1, CY + Math.sin(a) * r1);
    ctx.lineTo(CX + Math.cos(a) * r2, CY + Math.sin(a) * r2);
    ctx.strokeStyle = col(i % 3 === 0 ? 0.9 : 0.45);
    ctx.lineWidth   = i % 3 === 0 ? 2 : 1;
    ctx.stroke();
  }}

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
  coreCenter.addColorStop(0,   `rgba(255,255,255,${{(cur.core * 0.95).toFixed(3)}})`);
  coreCenter.addColorStop(0.35, col(cur.core));
  coreCenter.addColorStop(1,   col(0.15));
  ctx.beginPath();
  ctx.arc(CX, CY, coreR, 0, Math.PI * 2);
  ctx.fillStyle = coreCenter;
  ctx.fill();

  requestAnimationFrame(draw);
}}
draw();

// ── Close ──────────────────────────────────────────────────────
document.addEventListener('keydown', e => {{ if (e.key === 'Escape') closeHud(); }});
function closeHud() {{ window.pywebview.api.close_hud(); }}
</script>
</body>
</html>"""
