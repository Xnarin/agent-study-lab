import { useEffect, useRef, useState } from "react";

type Mermaid = (typeof import("mermaid"))["default"];
let loading: Promise<Mermaid> | undefined;
let seq = 0;

// Loaded on first use so pages without diagrams never pay for it.
function load() {
  loading ??= import("mermaid").then(({ default: m }) => {
    m.initialize({
      startOnLoad: false,
      securityLevel: "strict", // labels sanitized, no click handlers or scripts
      htmlLabels: false, // plain SVG text, no HTML inside the diagram
      theme: "base",
      fontFamily: '"Pretendard", "Noto Sans KR", "Malgun Gothic", sans-serif',
      themeVariables: {
        darkMode: true,
        background: "transparent",
        fontSize: "15.5px", // = the page font, which Mermaid measures labels in
        primaryColor: "#1b1533",
        primaryTextColor: "#f3f0fa",
        primaryBorderColor: "#d66cff",
        secondaryColor: "#15122a",
        secondaryTextColor: "#f3f0fa",
        secondaryBorderColor: "#8c80b8",
        tertiaryColor: "#100e20",
        tertiaryTextColor: "#f3f0fa",
        tertiaryBorderColor: "#5d5580",
        lineColor: "#c9b8e8",
        textColor: "#e8e4f3",
        mainBkg: "#1b1533",
        nodeBorder: "#d66cff",
        clusterBkg: "rgba(214, 108, 255, 0.06)",
        clusterBorder: "rgba(214, 108, 255, 0.35)",
        edgeLabelBackground: "#0e0c1e",
        noteBkgColor: "#241a3a",
        noteTextColor: "#f3f0fa",
        noteBorderColor: "#8c80b8",
        actorBkg: "#1b1533",
        actorBorder: "#d66cff",
        actorTextColor: "#f3f0fa",
        signalColor: "#c9b8e8",
        signalTextColor: "#e8e4f3",
      },
    });
    return m;
  });
  return loading;
}

// ponytail: while drawing, Mermaid briefly inserts its own <style> and
// style="" into the page; CSP blocks those (console noise, harmless: labels
// are measured in the page font). The finished SVG is restyled by adopt().
// Silence it only by rendering in a separately served frame, if it matters.

/** Turns Mermaid's SVG string into nodes for this page. The page's CSP
 *  forbids inline <style> and style="" attributes, so diagram CSS goes in
 *  through the CSSOM (an adopted stylesheet, element.style), which CSP
 *  allows. Scripts, event handlers and javascript: links are dropped. */
function adopt(svgText: string, box: HTMLElement) {
  const doc = new DOMParser().parseFromString(svgText, "image/svg+xml");
  const svg = doc.documentElement;
  if (svg.nodeName !== "svg") throw new Error("not an svg");
  const sheets: CSSStyleSheet[] = [];
  for (const s of Array.from(svg.querySelectorAll("style"))) {
    const sheet = new CSSStyleSheet();
    sheet.replaceSync(s.textContent ?? "");
    sheets.push(sheet);
    s.remove();
  }
  svg.querySelectorAll("script").forEach((s) => s.remove());
  const inline: [Element, string][] = [];
  for (const el of [svg, ...Array.from(svg.querySelectorAll("*"))]) {
    for (const a of Array.from(el.attributes)) {
      const v = a.value.trim().toLowerCase();
      if (a.name.startsWith("on") || v.startsWith("javascript:"))
        el.removeAttribute(a.name);
    }
    const style = el.getAttribute("style");
    if (style) {
      el.removeAttribute("style");
      inline.push([el, style]);
    }
  }
  svg.removeAttribute("width");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "다이어그램");
  const live = document.importNode(svg, true) as unknown as SVGSVGElement;
  // walk both trees in the same order to restore inline styles via CSSOM
  const from = [svg, ...Array.from(svg.querySelectorAll("*"))];
  const to = [live, ...Array.from(live.querySelectorAll("*"))];
  for (const [el, style] of inline) {
    const target = to[from.indexOf(el)] as HTMLElement | undefined;
    if (target) target.style.cssText = style;
  }
  box.replaceChildren(live);
  document.adoptedStyleSheets = [...document.adoptedStyleSheets, ...sheets];
  return () => {
    document.adoptedStyleSheets = document.adoptedStyleSheets.filter(
      (s) => !sheets.includes(s),
    );
  };
}

/** A ```mermaid block drawn as a diagram, with its source one click away.
 *  If it cannot be drawn, the source stays visible with a short note. */
export function Diagram({ code }: { code: string }) {
  const box = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<"wait" | "ok" | "bad">("wait");
  useEffect(() => {
    let cleanup = () => {};
    let alive = true;
    load()
      .then((m) => m.render("mmd-" + ++seq, code))
      .then(({ svg }) => {
        if (!alive || !box.current) return;
        cleanup = adopt(svg, box.current);
        setState("ok");
      })
      .catch(() => alive && setState("bad"));
    return () => {
      alive = false;
      cleanup();
      // mermaid leaves a measuring node behind when a render fails
      document.querySelectorAll('[id^="dmmd-"]').forEach((n) => n.remove());
    };
  }, [code]);
  return (
    <figure className="code diagram">
      <figcaption>
        다이어그램
        {state === "bad" && " · 그릴 수 없어 코드로 보여 줘요"}
      </figcaption>
      <div className="chart" ref={box} hidden={state !== "ok"} />
      {state === "ok" ? (
        <details>
          <summary>다이어그램 코드</summary>
          <pre>
            <code>{code}</code>
          </pre>
        </details>
      ) : (
        <pre>
          <code>{code}</code>
        </pre>
      )}
    </figure>
  );
}
