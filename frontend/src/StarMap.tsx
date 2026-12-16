import { go, type Row } from "./api";

// Each track is drawn as one constellation: its concepts in study order,
// joined by a hairline. Brightness follows the derived level (L0–L4).
// The map is a pointer shortcut; the list below it is the keyboard path.
const W = 300;
const H = 190;
const COLS = 4;

function hash(s: string) {
  let h = 2166136261;
  for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  return (h >>> 0) / 4294967295;
}

function place(rows: Row[], seed: string) {
  // A seeded walk in study order, fitted to the cell: each track folds into
  // its own constellation, and the shape is stable between visits.
  const n = rows.length;
  let a = hash(seed) * Math.PI * 2;
  let x = 0;
  let y = 0;
  const raw = rows.map((c) => {
    a += (hash(c.id) - 0.5) * 2.2;
    const step = 0.6 + hash(c.id + "s");
    x += Math.cos(a) * step;
    y += Math.sin(a) * step;
    return { c, x, y };
  });
  const xs = raw.map((p) => p.x);
  const ys = raw.map((p) => p.y);
  const [x0, x1, y0, y1] = [
    Math.min(...xs),
    Math.max(...xs),
    Math.min(...ys),
    Math.max(...ys),
  ];
  const k =
    Math.min((W - 60) / (x1 - x0 || 1), (H - 80) / (y1 - y0 || 1)) *
    Math.min(1, n / 6);
  const cx = W / 2 - ((x0 + x1) / 2) * k;
  const cy = (H - 44) / 2 + 6 - ((y0 + y1) / 2) * k;
  return raw.map((p) => ({ c: p.c, x: cx + p.x * k, y: cy + p.y * k }));
}

const level = (c: Row) => Number(String(c.evidence?.level ?? "L0").slice(1));

export function StarMap({ list, query }: { list: Row[]; query: string }) {
  const tracks = Array.from(new Set(list.map((c) => c.track_id))).map((id) => ({
    id,
    title: list.find((c) => c.track_id === id)?.track as string,
    rows: list
      .filter((c) => c.track_id === id)
      .sort((a, b) => a.ordinal - b.ordinal),
  }));
  const q = query.trim().toLowerCase();
  const hit = (c: Row) =>
    !q ||
    [c.title_ko, c.title_en, c.aliases_json, c.user_aliases_json, c.id]
      .join(" ")
      .toLowerCase()
      .includes(q);
  const rowsCount = Math.ceil(tracks.length / COLS);
  return (
    <figure className="starmap">
      <svg
        viewBox={`0 0 ${W * COLS} ${H * rowsCount}`}
        aria-hidden="true"
        focusable="false"
      >
        {tracks.map((t, k) => {
          const ox = (k % COLS) * W;
          const oy = Math.floor(k / COLS) * H;
          const pts = place(t.rows, t.id);
          const studied = t.rows.filter((c) => c.studied).length;
          return (
            <g key={t.id} transform={`translate(${ox} ${oy})`}>
              <rect
                className="cell"
                x="0.5"
                y="0.5"
                width={W - 1}
                height={H - 1}
              />
              <polyline
                className="path"
                pathLength={1}
                style={{ animationDelay: `${0.2 + k * 0.12}s` }}
                points={pts.map((p) => `${p.x},${p.y}`).join(" ")}
              />
              {pts.map(({ c, x, y }, i) => {
                const l = level(c);
                const tw = hash(c.id + "t");
                const r = { P0: 3.6, P1: 2.8 }[c.effective as string] ?? 2.2;
                return (
                  <g
                    key={c.id}
                    className={
                      "star l" +
                      l +
                      (c.studied ? " studied" : "") +
                      (tw < 0.35 ? " tw" : "") +
                      (hit(c) ? "" : " dim")
                    }
                    style={{ animationDelay: `${k * 0.12 + i * 0.05}s` }}
                    onClick={() => go("concept/" + c.id)}
                  >
                    <title>
                      {c.title_ko} · {c.evidence?.level ?? "L0"}
                    </title>
                    {l >= 2 && (
                      <circle className="halo" cx={x} cy={y} r={r * 3} />
                    )}
                    {c.effective === "P0" && (
                      <path
                        className="flare"
                        d={`M${x - r * 2.4} ${y}H${x + r * 2.4}M${x} ${y - r * 2.4}V${y + r * 2.4}`}
                        style={{
                          animationDelay: `${(-tw * 6).toFixed(2)}s`,
                          animationDuration: `${(3 + tw * 4).toFixed(2)}s`,
                        }}
                      />
                    )}
                    <circle
                      className="core"
                      cx={x}
                      cy={y}
                      r={r}
                      style={{
                        animationDelay: `${(-tw * 5).toFixed(2)}s`,
                        animationDuration: `${(2.5 + tw * 3).toFixed(2)}s`,
                      }}
                    />
                    <circle className="hit" cx={x} cy={y} r={11} />
                  </g>
                );
              })}
              <text className="name" x="16" y={H - 18}>
                {t.title}
              </text>
              <text className="count" x={W - 16} y={H - 18} textAnchor="end">
                {studied}/{t.rows.length}
              </text>
            </g>
          );
        })}
      </svg>
      <figcaption>
        <span>
          <i className="key l0" /> 아직 안 봄
        </span>
        <span>
          <i className="key l1 studied" /> 공부함 · L0–L1
        </span>
        <span>
          <i className="key l2 studied" /> L2 독립 설명
        </span>
        <span>
          <i className="key l3 studied" /> L3 적용·전이
        </span>
        <span>
          <i className="key l4 studied" /> L4 설계 추론
        </span>
        <span className="hint">
          별을 누르면 개념 페이지로 가요. 선은 트랙의 학습 순서예요.
        </span>
      </figcaption>
    </figure>
  );
}
