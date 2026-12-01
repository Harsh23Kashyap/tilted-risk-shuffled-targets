import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type SettingId = "gaussian" | "shuffle";
interface Entry { field: string; label: string; value: string; claim: string; source: Record<string, unknown>; raw?: number }
interface Setting {
  id: SettingId; name: string; how: string; mean_rmse: Entry[];
  term_minus_l1: { mean: Entry; low: Entry; high: Entry };
  worse_splits: Entry; splits: Entry; weight_share: Entry;
}
interface Compare { shrink: Entry; shrink_low: Entry; shrink_high: Entry; splits_above: Entry; uniform_share: Entry; corrupted_rows: Entry; train_rows: Entry }
type SiteData = StudyData & { settings: Setting[]; compare: Compare; noise: number };
interface Prefs { setting: SettingId; compare: boolean }

const PREFS_KEY = "term-plausible-errors-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const fig = (e: Entry) => `<span class="fig">${esc(e.value)}</span>`;
const SHORT: Record<SettingId, string> = { gaussian: "N(5, 5) replacement", shuffle: "Shuffled targets" };

function checkShape(data: StudyData): SiteData {
  const d = data as SiteData;
  if (!Array.isArray(d.settings) || d.settings.length !== 2 || !d.compare) throw new Error("unexpected data shape");
  return d;
}

function evidenceList(s: Setting, c: Compare): string {
  const t = s.term_minus_l1;
  const rows = [
    ["TERM minus L1 test RMSE", `${fig(t.mean)} (95% interval ${fig(t.low)} to ${fig(t.high)})`, "C5"],
    ["Splits where TERM is worse than L1", `${fig(s.worse_splits)} of ${fig(s.splits)}`, "C6"],
    [`TERM's weight on the ${fig(c.corrupted_rows)} corrupted rows`, `${fig(s.weight_share)} of the total; uniform weights would give ${fig(c.uniform_share)}`, "C4"],
    ...s.mean_rmse.map((m) => [`${esc(m.label)} mean test RMSE`, fig(m), "C7"]),
  ];
  return rows.map(([k, v, cid]) => `<dt>${k}</dt><dd>${v} <span class="claim">${cid}</span></dd>`).join("");
}

function compareTable(g: Setting, s: Setting, c: Compare): string {
  const cell = (x: Setting) => ({
    gap: `${fig(x.term_minus_l1.mean)}<br><span class="sub">${fig(x.term_minus_l1.low)} to ${fig(x.term_minus_l1.high)}</span>`,
    worse: `${fig(x.worse_splits)} of ${fig(x.splits)}`,
    share: fig(x.weight_share),
  });
  const a = cell(g), b = cell(s);
  const methodRows = g.mean_rmse.map((m, i) => `<tr><th scope="row">${esc(m.label)} mean test RMSE</th><td>${fig(m)}</td><td>${fig(s.mean_rmse[i])}</td></tr>`).join("");
  return `
    <p class="tag">Setting: both corruptions, 40% corruption, ${esc(g.splits.value)} evaluation splits</p>
    <h3 id="compare-title">The two corruptions side by side</h3>
    <div class="scroll-region" role="region" aria-labelledby="compare-title" tabindex="0">
      <table>
        <thead><tr><th scope="col">Measure</th><th scope="col">${SHORT.gaussian} (paper)</th><th scope="col">${SHORT.shuffle} (our study)</th></tr></thead>
        <tbody>
          <tr><th scope="row">TERM minus L1 test RMSE, 95% interval</th><td>${a.gap}</td><td>${b.gap}</td></tr>
          <tr><th scope="row">Splits where TERM is worse than L1</th><td>${a.worse}</td><td>${b.worse}</td></tr>
          <tr><th scope="row">TERM's weight on the corrupted rows</th><td>${a.share}</td><td>${b.share}</td></tr>
          ${methodRows}
        </tbody>
      </table>
    </div>
    <p id="shrink-line">From the first column to the second, TERM's edge over L1 shrank by a mean of ${fig(c.shrink)} (95% t interval ${fig(c.shrink_low)} to ${fig(c.shrink_high)}), and the shrink was above <span class="fig">0.01</span> on ${fig(c.splits_above)} of ${fig(g.splits)} splits. <span class="claim">C1</span> <span class="claim">C3</span></p>`;
}

const CHART = { left: 210, right: 430, top: 56, bottom: 300, lo: 1.05, hi: 1.4 };
const yOf = (v: number) => CHART.top + ((CHART.hi - v) / (CHART.hi - CHART.lo)) * (CHART.bottom - CHART.top);

function dodge(items: { y: number }[], gap = 18): void {
  items.sort((p, q) => p.y - q.y);
  for (let i = 1; i < items.length; i++) if (items[i].y - items[i - 1].y < gap) items[i].y = items[i - 1].y + gap;
  const over = items[items.length - 1].y - (CHART.bottom + 8);
  if (over > 0) items.forEach((it) => (it.y -= over));
}

function chart(g: Setting, s: Setting): string {
  const keys = [["term", "TERM", "line-term"], ["l1", "L1", "line-l1"], ["genie", "Genie ERM", "line-genie"]] as const;
  const pick = (x: Setting, k: string) => x.mean_rmse.find((m) => m.field.endsWith(`.${k}`))!;
  const lines = keys.map(([k, name, cls]) => ({ name, cls, a: pick(g, k), b: pick(s, k) }));
  const leftLabels = lines.map((l) => ({ y: yOf(l.a.raw!), l }));
  const rightLabels = lines.map((l) => ({ y: yOf(l.b.raw!), l }));
  dodge(leftLabels);
  dodge(rightLabels);
  const paths = lines.map((l) => `<line class="${l.cls}" x1="${CHART.left}" y1="${yOf(l.a.raw!).toFixed(1)}" x2="${CHART.right}" y2="${yOf(l.b.raw!).toFixed(1)}"/>` +
    `<circle class="dot ${l.cls}" cx="${CHART.left}" cy="${yOf(l.a.raw!).toFixed(1)}" r="5"/><circle class="dot ${l.cls}" cx="${CHART.right}" cy="${yOf(l.b.raw!).toFixed(1)}" r="5"/>`).join("");
  const lt = leftLabels.map(({ y, l }) => `<text class="lab ${l.cls}" x="${CHART.left - 16}" y="${(y + 5).toFixed(1)}" text-anchor="end">${l.name} <tspan class="num">${esc(l.a.value)}</tspan></text>`).join("");
  const rt = rightLabels.map(({ y, l }) => `<text class="lab ${l.cls}" x="${CHART.right + 16}" y="${(y + 5).toFixed(1)}"><tspan class="num">${esc(l.b.value)}</tspan> ${l.name}</text>`).join("");
  const desc = `Slope chart. Under N(5, 5) replacement the mean test RMSE is ${lines.map((l) => `${l.name} ${l.a.value}`).join(", ")}; under shuffled targets it is ${lines.map((l) => `${l.name} ${l.b.value}`).join(", ")}. TERM's line rises and L1's falls, so the two cross.`;
  return `<svg viewBox="0 0 640 330" role="img" aria-labelledby="chart-title chart-desc">
    <title id="chart-title">Mean test RMSE by corruption, 40% corruption</title><desc id="chart-desc">${esc(desc)}</desc>
    <rect class="band" data-col="gaussian" x="${CHART.left - 44}" y="16" width="88" height="300" rx="6"/>
    <rect class="band" data-col="shuffle" x="${CHART.right - 44}" y="16" width="88" height="300" rx="6"/>
    <text class="col" data-col="gaussian" x="${CHART.left}" y="38" text-anchor="middle">${SHORT.gaussian}</text>
    <text class="col" data-col="shuffle" x="${CHART.right}" y="38" text-anchor="middle">${SHORT.shuffle}</text>
    <line class="axis" x1="${CHART.left}" y1="${CHART.top - 6}" x2="${CHART.left}" y2="${CHART.bottom + 10}"/>
    <line class="axis" x1="${CHART.right}" y1="${CHART.top - 6}" x2="${CHART.right}" y2="${CHART.bottom + 10}"/>
    ${paths}${lt}${rt}
  </svg>`;
}

function render(raw: StudyData): void {
  const data = checkShape(raw);
  const [g, s] = (["gaussian", "shuffle"] as const).map((id) => data.settings.find((x) => x.id === id)!);
  const c = data.compare;
  const erm = g.mean_rmse.find((m) => m.field.endsWith(".erm"))!;
  const prefs = readPrefs<Prefs>(PREFS_KEY, { setting: "gaussian", compare: false });
  let current: SettingId = prefs.setting === "shuffle" ? "shuffle" : "gaussian";
  let comparing = prefs.compare === true;

  app.innerHTML = `
    <div class="controls">
      <fieldset class="segmented">
        <legend>Corruption applied to 40% of training targets</legend>
        <label><input type="radio" name="setting" value="gaussian" id="setting-gaussian"> ${SHORT.gaussian}, the paper's</label>
        <label><input type="radio" name="setting" value="shuffle" id="setting-shuffle"> ${SHORT.shuffle}, our study</label>
      </fieldset>
      <label class="check"><input type="checkbox" id="compare"> Put the other corruption beside it</label>
    </div>
    <div class="inspect-grid">
      <article class="evidence" aria-labelledby="inspect-title">
        <p class="tag" id="inspect-tag"></p>
        <h3 id="inspect-title"></h3>
        <p class="how" id="inspect-how"></p>
        <dl class="pair-list" id="evidence-list"></dl>
      </article>
      <figure class="chart">
        <div class="scroll-region" role="region" aria-label="Chart: mean test RMSE by corruption" tabindex="0">${chart(g, s)}</div>
        <figcaption>Mean test RMSE over ${fig(g.splits)} evaluation splits at 40% corruption; lower is better. ERM is left out because its N(5, 5) value of ${fig(erm)} would flatten the other lines; it is in the evidence list. <span class="claim">C7</span></figcaption>
      </figure>
    </div>
    <div id="compare-panel" class="compare" hidden>${compareTable(g, s, c)}</div>
    <div class="toolbar">
      <div class="play" id="play-group">
        <button id="play" type="button">Play the walk-through</button>
        <button id="pause" type="button" disabled>Pause</button>
        <p id="playstate" class="muted" role="status">Not playing</p>
      </div>
      <div class="export">
        <button id="export" type="button" class="primary">Download evidence card</button>
        <p id="export-status" class="muted" role="status"></p>
      </div>
    </div>`;

  const radios = [...app.querySelectorAll<HTMLInputElement>("input[name=setting]")];
  const compareBox = app.querySelector<HTMLInputElement>("#compare")!;
  const panel = app.querySelector<HTMLElement>("#compare-panel")!;
  const svg = app.querySelector<SVGSVGElement>("svg")!;

  function show(save: boolean): void {
    const sel = current === "gaussian" ? g : s;
    radios.forEach((r) => (r.checked = r.value === current));
    compareBox.checked = comparing;
    app.querySelector("#inspect-tag")!.textContent = `Setting: ${SHORT[current]}, 40% corruption, ${sel.splits.value} evaluation splits`;
    app.querySelector("#inspect-title")!.textContent = `${SHORT[current]} at 40% corruption`;
    app.querySelector("#inspect-how")!.textContent = `${sel.how[0].toUpperCase()}${sel.how.slice(1)}.`;
    app.querySelector("#evidence-list")!.innerHTML = evidenceList(sel, c);
    panel.hidden = !comparing;
    svg.querySelectorAll<SVGElement>("[data-col]").forEach((el) => el.classList.toggle("on", comparing || el.dataset.col === current));
    if (save) writePrefs(PREFS_KEY, { setting: current, compare: comparing });
  }

  radios.forEach((r) => r.addEventListener("change", () => { current = r.value as SettingId; show(true); }));
  compareBox.addEventListener("change", () => { comparing = compareBox.checked; show(true); });

  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const steps: [SettingId, boolean][] = [["gaussian", false], ["shuffle", false], ["shuffle", true]];
  let finished = false;
  const playback = new Playback(steps.length, 1600, (i) => { [current, comparing] = steps[i]; show(false); }, (state) => {
    finished = state === "done";
    playState.textContent = state === "playing" ? "Playing" : state === "paused" ? "Playback paused" : "Playback finished";
    playBtn.disabled = state === "playing";
    pauseBtn.disabled = state !== "playing";
    playBtn.textContent = state === "paused" ? "Resume" : "Play the walk-through";
  });
  playBtn.addEventListener("click", () => {
    if (finished) { finished = false; playback.reset(); }
    playback.play();
  });
  pauseBtn.addEventListener("click", () => playback.pause());
  const applyMotion = () => {
    app.querySelector<HTMLElement>("#play-group")!.hidden = reducedMotion.matches;
    if (reducedMotion.matches) playback.pause();
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();

  app.querySelector("#export")!.addEventListener("click", () => {
    const chosen = comparing ? [g, s] : [current === "gaussian" ? g : s];
    const values: Entry[] = chosen.flatMap((x) => [x.term_minus_l1.mean, x.term_minus_l1.low, x.term_minus_l1.high, x.worse_splits, x.splits, x.weight_share, ...x.mean_rmse]);
    values.push(c.uniform_share, c.corrupted_rows, c.train_rows);
    if (comparing) values.push(c.shrink, c.shrink_low, c.shrink_high, c.splits_above);
    const claimIds = [...new Set(values.map((v) => v.claim))].sort();
    const filename = `term-evidence-${chosen.map((x) => x.id).join("-and-")}.json`;
    downloadJson(filename, { settings: chosen.map((x) => x.id), noise: data.noise, values }, data, claimIds);
    app.querySelector("#export-status")!.textContent = `Saved ${filename}`;
  });

  show(false);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    app.hidden = true;
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
