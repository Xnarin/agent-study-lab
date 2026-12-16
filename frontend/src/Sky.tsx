import { useMemo } from "react";

// Seeded so the sky is the same on every visit.
export function rand(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const TINTS = ["#ffffff", "#dfe1ff", "#c9ccff", "#ffeccc", "#b8c4ff"];

function dust(seed: number, count: number, spread: number) {
  const r = rand(seed);
  return Array.from(
    { length: count },
    () =>
      `${Math.round(r() * 2560)}px ${Math.round(r() * 1800)}px 0 ${spread}px ${
        TINTS[Math.floor(r() * TINTS.length)]
      }`,
  ).join(",");
}

/** Decorative night sky behind the app: twinkling dust, a few glinting
 *  stars and an occasional meteor. Hidden from assistive tech. */
export function Sky() {
  const layers = useMemo(
    () => [dust(1, 260, 0), dust(2, 110, 0.5), dust(3, 40, 1)],
    [],
  );
  const glints = useMemo(() => {
    const r = rand(7);
    return Array.from({ length: 16 }, () => ({
      left: `${(r() * 100).toFixed(1)}%`,
      top: `${(r() * 100).toFixed(1)}%`,
      animationDelay: `${(-r() * 8).toFixed(2)}s`,
      animationDuration: `${(3 + r() * 5).toFixed(2)}s`,
    }));
  }, []);
  return (
    <div className="sky" aria-hidden="true">
      {layers.map((shadow, i) => (
        <span key={i} className={"dust d" + i} style={{ boxShadow: shadow }} />
      ))}
      {glints.map((style, i) => (
        <span key={i} className="glint" style={style} />
      ))}
      <span className="meteor m1" />
      <span className="meteor m2" />
    </div>
  );
}
