import type { ReactNode } from "react";
import { Diagram } from "./Diagram";

/** Renders plain or lightly marked-up text as readable blocks: paragraphs,
 *  "#" headings, "-"/"1." lists and ``` code fences (a ```mermaid fence is
 *  drawn as a diagram by Mermaid in strict mode). Text is never parsed as HTML. */
export function Prose({ text }: { text: string }) {
  const out: ReactNode[] = [];
  let para: string[] = [];
  let list: { ordered: boolean; items: string[] } | null = null;
  let code: { lang: string; lines: string[] } | null = null;
  const key = () => out.length;
  const flushPara = () => {
    if (para.length) out.push(<p key={key()}>{para.join("\n")}</p>);
    para = [];
  };
  const flushList = () => {
    if (list) {
      const items = list.items.map((x, i) => <li key={i}>{x}</li>);
      out.push(
        list.ordered ? (
          <ol key={key()}>{items}</ol>
        ) : (
          <ul key={key()}>{items}</ul>
        ),
      );
    }
    list = null;
  };
  for (const line of text.split("\n")) {
    if (code) {
      if (/^```/.test(line)) {
        const body = code.lines.join("\n");
        out.push(
          code.lang === "mermaid" ? (
            <Diagram key={key()} code={body} />
          ) : (
            <figure key={key()} className="code">
              {code.lang && <figcaption>{code.lang}</figcaption>}
              <pre>
                <code>{body}</code>
              </pre>
            </figure>
          ),
        );
        code = null;
      } else code.lines.push(line);
      continue;
    }
    const fence = line.match(/^```\s*(\S*)/);
    const head = line.match(/^#{1,3} (.*)/);
    const item = line.match(/^\s*(?:[-*•]|(\d+)[.)])\s+(.*)/);
    if (fence) {
      flushPara();
      flushList();
      code = { lang: fence[1].toLowerCase(), lines: [] };
    } else if (!line.trim()) {
      flushPara();
      flushList();
    } else if (head) {
      flushPara();
      flushList();
      out.push(<h3 key={key()}>{head[1]}</h3>);
    } else if (item) {
      flushPara();
      const ordered = Boolean(item[1]);
      if (!list || list.ordered !== ordered) {
        flushList();
        list = { ordered, items: [] };
      }
      list.items.push(item[2]);
    } else {
      flushList();
      para.push(line);
    }
  }
  if (code) para.push("```" + code.lang, ...code.lines);
  flushPara();
  flushList();
  return <>{out}</>;
}

// Source text is hard-wrapped mid-sentence; rejoin lines until a sentence ends.
const unwrap = (lines: string[]) =>
  lines.reduce(
    (acc, line, i) =>
      i === 0 ? line : acc + (/[.!?:]$/.test(acc) ? "\n" : " ") + line,
    "",
  );

const LISTED = ["학습 목표", "미리 알아둘 내용"];
const SECTIONS = [...LISTED, "예시"];

/** The learn-mode reference text (built in backend sessions.py) laid out as
 *  a study sheet: English title, sectioned goals and prior knowledge, the
 *  worked example, the summary, then sources. Unknown blocks fall back to Prose. */
export function Material({ text }: { text: string }) {
  const blocks = text.split("\n\n");
  const sources = blocks.filter((b) => b.endsWith(" (링크만)"));
  return (
    <>
      {blocks.map((b, i) => {
        if (sources.includes(b)) return null;
        const [first, ...rest] = b.split("\n");
        if (i === 0 && !rest.length)
          return (
            <p key={i} className="en">
              {b}
            </p>
          );
        if (SECTIONS.includes(first) && rest.length)
          return (
            <section key={i} className="sec">
              <h3>{first}</h3>
              {LISTED.includes(first) ? (
                <ul>
                  {rest.map((x, j) => (
                    <li key={j}>{x}</li>
                  ))}
                </ul>
              ) : (
                <Prose text={unwrap(rest)} />
              )}
            </section>
          );
        return (
          <section key={i} className="sec gist">
            <h3>요약</h3>
            <Prose text={b} />
          </section>
        );
      })}
      {sources.length > 0 && (
        <section className="sec">
          <h3>참고 자료</h3>
          <ul>
            {sources.map((s, i) => (
              <li key={i}>{s.replace(/ \(링크만\)$/, "")} · 링크만</li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
