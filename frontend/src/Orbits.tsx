import { useMemo, type CSSProperties } from "react";
import { rand } from "./Sky";

const C = 800; // centre of the 1600-unit ribbon canvas

/** A wide ribbon of orbit lines sweeping across the background, in three
 *  layers that turn at different speeds. Decorative and hidden. */
export function Ribbon() {
  const layers = useMemo(() => {
    const r = rand(21);
    const out: { r: number; o: number; dash?: string }[][] = [[], [], []];
    for (let i = 0; i < 48; i++)
      out[i % 3].push({
        r: 560 + i * 4.6 + r() * 2,
        o: 0.05 + r() * 0.17,
        dash:
          r() < 0.5
            ? `${Math.round(90 + r() * 520)} ${Math.round(20 + r() * 220)}`
            : undefined,
      });
    return out;
  }, []);
  const dots = useMemo(() => {
    const r = rand(5);
    return Array.from({ length: 14 }, (_, i) => {
      const a = Math.PI * (0.62 + r() * 0.78);
      const rr = 520 + r() * 300;
      return {
        x: C + Math.cos(a) * rr,
        y: C + Math.sin(a) * rr,
        s: 1 + r() * 1.8,
        k: i % 4 === 0 ? "m" : i % 5 === 0 ? "p" : "w",
        ring: r() < 0.25,
      };
    });
  }, []);
  return (
    <div className="ribbon" aria-hidden="true">
      {layers.map((arcs, k) => (
        <svg key={k} className={"band b" + k} viewBox="0 0 1600 1600">
          {arcs.map((a, i) => (
            <circle
              key={i}
              cx={C}
              cy={C}
              r={a.r}
              strokeOpacity={a.o}
              strokeDasharray={a.dash}
            />
          ))}
          {k === 1 && (
            <>
              <circle
                className="lit wide"
                cx={C}
                cy={C}
                r={652}
                strokeDasharray="760 3337"
              />
              <circle
                className="lit"
                cx={C}
                cy={C}
                r={652}
                strokeDasharray="760 3337"
              />
            </>
          )}
          {k === 2 && (
            <>
              <circle className="dotted" cx={C} cy={C} r={500} />
              <circle className="rim" cx={C} cy={C} r={792} />
            </>
          )}
          {k === 0 &&
            dots.map((d, i) => (
              <g key={i} className={"body " + d.k}>
                {d.ring && (
                  <circle className="halo" cx={d.x} cy={d.y} r={d.s * 3} />
                )}
                <circle cx={d.x} cy={d.y} r={d.s} />
              </g>
            ))}
        </svg>
      ))}
    </div>
  );
}

const ORBITS = [
  { rx: 40, t: 0 },
  { rx: 66, t: 7 },
  { rx: 96, t: 0 },
  { rx: 128, t: 15 },
  { rx: 164, t: 23 },
  { rx: 204, t: 0 },
  { rx: 248, t: 38 },
];
const S = 300; // centre of the 600-unit system box
const SQUASH = 0.36;

/** A tilted planetary system: thin elliptical orbits, a sun, and planets
 *  that travel their orbits with a short trail. Decorative and hidden. */
export function System() {
  return (
    <div className="system" aria-hidden="true">
      <svg viewBox="0 0 600 600">
        <ellipse
          className="stray"
          cx={S}
          cy={S}
          rx={270}
          ry={70}
          transform={`rotate(24 ${S} ${S})`}
        />
        <ellipse
          className="stray"
          cx={S}
          cy={S}
          rx={236}
          ry={150}
          transform={`rotate(-8 ${S} ${S})`}
        />
        {ORBITS.map((o, i) => (
          <ellipse
            key={i}
            className="orbit"
            cx={S}
            cy={S}
            rx={o.rx}
            ry={o.rx * SQUASH}
          />
        ))}
        {ORBITS.map(
          (o, i) =>
            o.t > 0 && (
              <ellipse
                key={"t" + i}
                className="trail"
                cx={S}
                cy={S}
                rx={o.rx}
                ry={o.rx * SQUASH}
                pathLength={100}
                style={{
                  animationDuration: `${o.t}s`,
                  animationDelay: `${-i * 3.1}s`,
                }}
              />
            ),
        )}
        <circle className="sun" cx={S} cy={S} r={5} />
      </svg>
      {ORBITS.map((o, i) => {
        if (!o.t) return null;
        const ry = o.rx * SQUASH;
        const path = `path("M ${S + o.rx} ${S} A ${o.rx} ${ry} 0 1 1 ${S - o.rx} ${S} A ${o.rx} ${ry} 0 1 1 ${S + o.rx} ${S}")`;
        const style: CSSProperties = {
          offsetPath: path,
          animationDuration: `${o.t}s`,
          animationDelay: `${-i * 3.1}s`,
        };
        return <span key={i} className={"planet p" + i} style={style} />;
      })}
    </div>
  );
}
