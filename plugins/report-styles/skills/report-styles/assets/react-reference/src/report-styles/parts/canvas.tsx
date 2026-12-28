import type { CSSProperties } from "react";
import { Num, type StyleParts } from "../ReportPage";
import { useScale } from "../scale";
import { keep, type KeyFiguresVM, tickText } from "../viewModel";
import { axisLabels, crowded, endLabels, f, Fit, Svg, T, textWidth } from "./svg";

// Canvas: for show, not for decisions. The time card is the main window: one very large light figure (the first KPI
// again, from the view model) above a smooth line chart, AC solid and PY dotted. The structure is a list with thin
// bars, PY a tick on each. Works without a picture; with one (StyleProvider backdrop) the windows let it shine through.

const MONO = 7.4; // px a character at the 12 px label size

export function canvasParts(vm: KeyFiguresVM, { phone }: { phone: boolean }): StyleParts {
  return {
    terms: { py: vm.pyLabel, delta: "Δ" },
    time: {
      sub: `${vm.time.unit} · line ${vm.acLabel} · dotted ${vm.pyLabel} · Δ% below`,
      legend: <Hero vm={vm} />,
      chart: (w) => <CanvasLine vm={vm} w={w} phone={phone} />,
    },
    structure: { sub: `${vm.structure.unit} · bar ${vm.acLabel} · tick ${vm.pyLabel}`, chart: (w) => <CanvasMeters vm={vm} w={w} phone={phone} /> },
  };
}

/** The one large figure. `--n` is its length in characters, so a long value gets smaller instead of leaving its window. */
function Hero({ vm }: { vm: KeyFiguresVM }) {
  const k = vm.kpis[0]!;
  return (
    <div className="cv-hero">
      <div className="cv-figure" style={{ "--n": k.acText.length } as CSSProperties}><Num text={k.acText} k={`${k.key}.ac`} /></div>
      <div className="cv-about">
        <div>{k.label}{k.unit ? `, ${k.unit}` : ""}</div>
        <div>{k.relText ? <Num text={k.relText} k={`${k.key}.rel`} tone={k.relTone} /> : <Num text={k.absText} k={`${k.key}.abs`} tone={k.absTone} />} on {vm.pyLabel}</div>
      </div>
    </div>
  );
}

/** A smooth line through every point that never rises above or falls below the points around it (monotone cubic,
 *  Fritsch–Carlson), so the curve shows no high or low that is not in the data. */
export function smooth(p: [number, number][]): string {
  const n = p.length;
  if (n < 3) return p.map(([x, y], i) => `${i ? "L" : "M"}${f(x)},${f(y)}`).join("");
  const d = p.slice(1).map(([x, y], i) => (y - p[i]![1]) / (x - p[i]![0]));
  const m = p.map((_, i) => {
    const a = d[i - 1], b = d[i];
    if (a == null) return b!;
    if (b == null) return a;
    return a * b <= 0 ? 0 : (2 * a * b) / (a + b); // harmonic mean: flat at every turn, no overshoot
  });
  return p.slice(1).reduce((path, [x, y], i) => {
    const [x0, y0] = p[i]!, h = (x - x0) / 3;
    return `${path}C${f(x0 + h)},${f(y0 + m[i]! * h)} ${f(x - h)},${f(y - m[i + 1]! * h)} ${f(x)},${f(y)}`;
  }, `M${f(p[0]![0])},${f(p[0]![1])}`);
}

function CanvasLine({ vm, w, phone }: { vm: KeyFiguresVM; w: number; phone: boolean }) {
  const m = vm.time.points, n = m.length, ticks = vm.time.ticks, max = ticks[ticks.length - 1]!, last = m[n - 1]!;
  const ax = textWidth(ticks.map(tickText), 24, 80, MONO), top = 8, hh = phone ? 150 : 190;
  const endW = textWidth([last.acText, last.pyText], 40, 120, MONO) + 8;
  const step = (w - ax - 14 - endW) / Math.max(1, n - 1);
  const x = (i: number) => ax + 14 + i * step, y = (v: number) => top + hh - (v / max) * hh;
  const xEnd = x(n - 1), yl = top + hh + 20, yr = yl + 22;
  const ends = endLabels(y(last.ac), y(last.py)), names = axisLabels(m, phone, step, MONO);
  const shown = keep(m.map((d) => d.rel), phone || crowded(step, m.map((d) => d.relText), MONO));
  // the one point that needs attention: the weakest, and only when it is bad
  const i = m.indexOf(vm.time.dip), dip = vm.time.dip.relTone === "bad" && i >= 0 ? vm.time.dip : null;
  return (
    <Svg w={w} h={yr + 8} label={`${vm.time.title}, AC ${vm.acLabel} against PY ${vm.pyLabel}, with Δ%`}>
      {ticks.map((t) => (
        <g key={t}>
          <line className="grid" x1={ax} x2={f(xEnd)} y1={f(y(t))} y2={f(y(t))} />
          <text className="t-dim" x={ax - 8} y={f(y(t) + 4)} textAnchor="end">{tickText(t)}</text>
        </g>
      ))}
      <path className="f-ac" fillOpacity={0.07} d={`${smooth(m.map((d, j) => [x(j), y(d.ac)]))}L${f(xEnd)},${f(y(0))}L${f(x(0))},${f(y(0))}Z`} />
      <path className="axis-py" d={smooth(m.map((d, j) => [x(j), y(d.py)]))} fill="none" strokeWidth={2} strokeLinecap="round" strokeDasharray="0.1 5" />
      <path className="s-ac" d={smooth(m.map((d, j) => [x(j), y(d.ac)]))} fill="none" strokeWidth={2} strokeLinecap="round" />
      <circle className="f-ac" cx={f(xEnd)} cy={f(y(last.ac))} r={3.5} />
      {dip && (
        <>
          <line className="s-bad" x1={f(x(i))} x2={f(x(i))} y1={f(y(dip.ac))} y2={f(y(0))} strokeDasharray="1 4" />
          <circle className="f-bad" cx={f(x(i))} cy={f(y(dip.ac))} r={4} />
        </>
      )}
      <T k={last.key + ".ac"} x={f(xEnd + 10)} y={f(ends.ac)}>{last.acText}</T>
      <T k={last.key + ".py"} className="cv-py" x={f(xEnd + 10)} y={f(ends.py)}>{last.pyText}</T>
      {m.map((d, j) => (
        <g key={d.key}>
          <text className="t-dim" x={f(x(j))} y={yl} textAnchor="middle">{names[j]}</text>
          {shown[j] && <T k={d.key + ".rel"} className={`tone-${d.relTone}`} x={f(x(j))} y={yr} textAnchor="middle">{d.relText}</T>}
        </g>
      ))}
    </Svg>
  );
}

function CanvasMeters({ vm, w, phone }: { vm: KeyFiguresVM; w: number; phone: boolean }) {
  const rs = vm.structure.items, unit = vm.structure.unit, wide = w > 380;
  const relW = textWidth(rs.map((r) => r.relText ?? ""), 50, 90, MONO), valW = textWidth(rs.map((r) => r.acText), 44, 110, MONO);
  const xAc = w - relW - (wide ? valW : 0), name = xAc - valW, head = 24;
  // the rows share the height of the main window beside them; a long list keeps a readable minimum
  const row = phone ? 46 : Math.max(42, Math.min(66, 352 / rs.length));
  const s = useScale([{ unit, min: 0, max: vm.structure.max, availablePx: w - 2 }]).get(unit);
  if (s == null) return null;
  return (
    <Svg w={w} h={f(head + rs.length * row)} label={`${vm.structure.title}, ranked, AC ${vm.acLabel} against PY ${vm.pyLabel}`}>
      <text className="t-dim" x={f(xAc)} y={10} textAnchor="end">{vm.acLabel}</text>
      {wide && <text className="t-dim" x={f(w - relW)} y={10} textAnchor="end">{vm.pyLabel}</text>}
      <text className="t-dim" x={w} y={10} textAnchor="end">Δ%</text>
      {rs.map((r, i) => {
        const y = f(head + i * row + 16), yb = f(y + 10);
        return (
          <g key={r.key}>
            <Fit text={r.name} px={name} perChar={MONO} x={0} y={y} />
            <T k={`item.${r.key}.ac`} x={f(xAc)} y={y} textAnchor="end">{r.acText}</T>
            {wide && <T k={`item.${r.key}.py`} className="t-dim" x={f(w - relW)} y={y} textAnchor="end">{r.pyText}</T>}
            <T k={`item.${r.key}.rel`} className={`tone-${r.relTone}`} x={w} y={y} textAnchor="end">{r.relText}</T>
            <line className="grid" x1={0} x2={w} y1={f(yb + 2.5)} y2={f(yb + 2.5)} />
            <rect className="f-ac" data-u={unit} data-v={r.ac} data-dim="w" x={0} y={yb} width={f(r.ac * s)} height={5} />
            {r.py > 0 && <rect className="cv-tick" x={f(r.py * s - 1)} y={f(yb - 3)} width={2} height={11} />}
          </g>
        );
      })}
    </Svg>
  );
}
