---
version: 1
slug: "frontend-src-main-tsx"
primary_target: "frontend/src/main.tsx"
related_targets: ["frontend/src/style.css"]
---

Scope: the whole Agent Study Lab app shell and its screens (Operate mode). One learner, daily, desktop, evenings at a desk.
Task: start or resume study in 1–2 clicks, talk and answer in Study, review cards, read records. Constraints: Korean UI, keyboard and labelled controls (Playwright role/name selectors), Mock/provider badge always visible, no control that does nothing.

## Direction contract
THESIS: An observatory night log. Refuses the light admin-dashboard default (white ground, teal buttons, flat link lists) and the HUD costume; the world lends only palette, type, density and one signature move.
OWN-WORLD: deep indigo night ground (#0b1026 → #141a3c), starlight ink, hairline violet grid lines, warm brass-gold for display headings and the single primary action, violet for links and focus. Noto Serif KR display, Noto Sans KR body, tabular figures. Thin 1px rules, small radius, no cards-in-cards.
STORY: the learner sees tonight's target and due reviews at once, studies with the material and conversation side by side, and sees knowledge grow as stars brighten.
FIRST VIEWPORT: grouped left rail (학습/기록/지식, 설정 at foot, search at top). Today: serif greeting + budget toggle; left wide panel = recommended concept with 학습 시작 in gold; right column = due reviews count with 복습 시작, today's TIL state with 오늘 마치기; recent sessions below.
FORM: user-pinned direction (references), Operate rules applied; signature move = the concept constellation map: each track a constellation, concepts as stars along the study order, brightness = level L0–L4, studied stars filled. seed: none (unavailable)
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
