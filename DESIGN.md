---
name: Agent Study Lab
description: A single learner's study workspace, set as an observatory night log.
colors:
  night: "#0a0f24"
  deep: "#070b1b"
  surface: "#10163a"
  raise: "#172050"
  line: "rgba(150, 158, 235, 0.16)"
  line-strong: "rgba(150, 158, 235, 0.32)"
  ink: "#ebe8f6"
  soft-ink: "#b9bbdc"
  faint: "#9194c2"
  gold: "#e4c083"
  gold-strong: "#f0d09a"
  on-gold: "#1c1407"
  violet: "#aeb1ff"
  violet-soft: "rgba(139, 141, 246, 0.14)"
  ok: "#92dfba"
  warn: "#f2c46e"
  bad: "#ffa3a3"
  mock: "#f6ab70"
  star-unseen: "#7f83b8"
  star-studied: "#c7c9ee"
  star-l2: "#f6ead0"
typography:
  display:
    fontFamily: "Noto Serif KR, Batang, serif"
    fontSize: "2rem"
    fontWeight: 600
    lineHeight: 1.35
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Noto Serif KR, Batang, serif"
    fontSize: "1.3rem"
    fontWeight: 600
    lineHeight: 1.35
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Noto Serif KR, Batang, serif"
    fontSize: "1.02rem"
    fontWeight: 600
    lineHeight: 1.35
  body:
    fontFamily: "Pretendard, Noto Sans KR, Malgun Gothic, system-ui, sans-serif"
    fontSize: "15.5px"
    fontWeight: 400
    lineHeight: 1.7
    fontFeature: "tnum"
  label:
    fontFamily: "Pretendard, Noto Sans KR, Malgun Gothic, system-ui, sans-serif"
    fontSize: "0.74rem"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.02em"
  control:
    fontFamily: "Pretendard, Noto Sans KR, Malgun Gothic, system-ui, sans-serif"
    fontSize: "0.92rem"
    fontWeight: 600
    lineHeight: 1.3
rounded:
  kbd: "4px"
  control: "6px"
  panel: "10px"
  pill: "99px"
spacing:
  xs: "6px"
  sm: "10px"
  md: "18px"
  lg: "28px"
  xl: "40px"
components:
  button:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "8px 15px"
  button-hover:
    backgroundColor: "{colors.raise}"
  button-primary:
    backgroundColor: "{colors.gold}"
    textColor: "{colors.on-gold}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "8px 15px"
  button-primary-hover:
    backgroundColor: "{colors.gold-strong}"
  button-pressed:
    backgroundColor: "{colors.violet-soft}"
    textColor: "#ffffff"
  input:
    backgroundColor: "{colors.deep}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "8px 11px"
  input-search:
    backgroundColor: "{colors.deep}"
    rounded: "{rounded.control}"
    padding: "13px 15px"
  nav-item:
    textColor: "{colors.soft-ink}"
    rounded: "{rounded.control}"
    padding: "7px 12px"
  nav-item-current:
    backgroundColor: "{colors.violet-soft}"
    textColor: "{colors.gold-strong}"
  panel:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.panel}"
    padding: "20px 22px"
  provider-badge:
    textColor: "{colors.ok}"
    rounded: "{rounded.pill}"
    padding: "3px 11px"
  level-pill:
    textColor: "{colors.gold}"
    rounded: "{rounded.pill}"
    padding: "2px 12px"
---

# Design System: Agent Study Lab

## Overview

**Creative North Star: "The Observatory Night Log"**

One learner, at a desk, in the evening, keeping a log of what they studied. The world lends the app its palette, its type and one signature move: deep indigo night ground, starlight ink, hairline violet rules, and warm brass-gold reserved for display headings and the next step to take. Layout and controls stay those of a working study tool: a grouped left rail, flat panels on the night ground, plain buttons with labels, and lists ruled by 1px hairlines.

Density is calm rather than packed. Body text runs at 15.5px with a 1.7 line height, numbers are tabular everywhere, and reading columns are capped (76ch for articles, 58ch for the Today focus copy). Depth comes from tone, not shadow: the ground steps from deep (rail, inputs, the star map) to night (page) to surface (panels) to raise (hovered controls).

The signature is the concept constellation map: each track is a constellation, its concepts are stars joined in study order by a hairline, and a star brightens from hollow to filled to gold as its level rises from L0 to L4. Knowledge growing is shown as stars brightening, nowhere else as decoration.

The world explicitly refuses the light admin-dashboard default (white ground, teal buttons, flat link lists) and the sci-fi HUD costume (scanlines, glowing frames, monospace telemetry).

**Key Characteristics:**
- Dark-only: indigo night ground with one faint violet nebula wash at the top right of the page.
- Serif display headings in brass-gold; sans body in starlight ink.
- 1px violet hairlines for every division; panels glow softly only on hover.
- Gold marks the next step; violet marks links, focus and selection state.
- One panel deep: no cards inside cards.

## Colors

A cool indigo night with two lights in it: brass-gold for what to do next, pale violet for where you can go.

### Primary
- **Brass Gold** (gold): Page titles (h1), the primary action fill, the current-nav dot, question and result labels in Study, the level pill, and the 학습 이어가기 resume links. Its hover/emphasis step is **Lamplight Gold** (gold-strong), also used for current-nav text and the brightest stars. Text on gold is **Lampblack** (on-gold).

### Secondary
- **Starlight Violet** (violet): Links, `summary` disclosure toggles, the focus outline, focused-input border and pressed-toggle border. **Violet Haze** (violet-soft) is its tint for hover rows, current nav items, the learner's own messages and status notices.

### Neutral
- **Night** (night): The page ground, under a radial violet wash (`rgba(84, 78, 190, 0.28)` at 88% / -8%).
- **Deep Sky** (deep): The rail, inputs, code blocks and the star map; the darkest step, read as "below" the page.
- **Panel Indigo** (surface): Panels, buttons at rest, the Study context pane, journal and paper sheets.
- **Raised Indigo** (raise): Hovered buttons and selects only.
- **Hairline** (line) and **Strong Hairline** (line-strong): All rules and borders; strong for controls, inputs and kbd.
- **Starlight Ink** (ink), **Soft Ink** (soft-ink), **Faint Ink** (faint): Body text, secondary text (h3, panel headings, context copy, nav items), and metadata (small text, nav group labels, header strip).

### Status
- **Aurora Green** (ok): The provider badge when a real provider is live.
- **Ember** (mock): Mock badge and `role="alert"` messages, on an 8% ember tint with a 40% ember border.
- **Warn Amber** (warn) and **Rose** (bad): Warnings and destructive-action text.

### Star Ramp
- **Unseen Star** (star-unseen) stroke on a deep-sky core, **Studied Star** (star-studied) fill, **Pale L2 Star** (star-l2) fill, then Lamplight Gold for L3 and L4, with a gold halo from L2 up (14%, 26% at L4). The map legend reuses the same steps.

### Named Rules
**The Next Step Rule.** Gold fill belongs to the action that moves the learner forward (학습 시작, 복습 시작). Everything else is an indigo button with a hairline border.

**The Two Lights Rule.** Gold means act or achieved; violet means navigate or focus. Do not swap them, and do not introduce a third accent hue outside the status colors.

## Typography

**Display Font:** Noto Serif KR (with Batang, serif)
**Body Font:** Pretendard (with Noto Sans KR, Malgun Gothic, system-ui, sans-serif)

**Character:** A bookish serif for the log's headings against a clean Korean sans for everything you read and operate. Tabular figures are set at the root so counts, minutes and dates align.

### Hierarchy
- **Display** (600, 2rem, 1.35, -0.01em, gold): The page title, and the recommended concept on Today (1.6rem below 880px).
- **Headline** (600, 1.3rem, 1.35): Section headings, 40px above and 14px below.
- **Title** (600, 1.02rem, soft-ink): Sub-sections; panel headings use 1.05rem soft-ink, Study context headings 1rem gold.
- **Body** (400, 15.5px, 1.7): All reading text; articles at 1.85 line height capped at 76ch.
- **Control** (600, 0.92rem, 1.3): Buttons and selects (selects at 500).
- **Label** (600, 0.74rem, 0.02em, faint): Rail group names (학습, 기록, 지식) and the recent-sessions heading. Message speaker labels use 0.78rem, 600, 0.04em.
- **Metadata** (0.88rem, faint): `small` text under headings and in list lines.

### Named Rules
**The Serif Speaks First Rule.** Serif is for headings and the star-map track names only; body, controls and labels stay sans.

## Layout

A two-column shell: a 232px sticky rail on deep sky with a hairline right border, and a main column capped at 1240px with `clamp(22px, 4vw, 56px)` side padding and 96px bottom padding. A header strip (hairline under it, 30px below) carries the provider badge at the right.

- **Today:** a 1.65fr / 1fr grid (right column min 260px) with an 18px gap; the wide focus panel on the left, stacked panels on the right.
- **Study:** conversation and a 330px sticky context pane side by side, 28px gap; the composer is sticky at the bottom over a gradient fade into night.
- **Reading surfaces** (review, intake, journal) cap at 700-760px.
- **Lists** are hairline-ruled rows (15px vertical padding) rather than cards.

Rhythm runs on 6 / 10 / 18 / 28 / 40px steps. Below 1080px the Study context pane drops under the conversation and stops sticking. Below 880px the shell becomes one column: the rail turns into a horizontally scrolling nav, recent sessions hide, Today stacks, the star map scrolls sideways at a fixed 880px width, and the learner's messages lose their left indent.

## Elevation & Depth

Flat. Surfaces carry no box shadows; depth is tonal (deep sky below the page, panels above it, raise on hover) and drawn with hairline borders. The only glows are light sources inside the world: the 8px gold glow on the current-nav dot, the star halos, and the 3px violet focus ring on inputs.

### Shadow Vocabulary
- **Focus ring** (`box-shadow: 0 0 0 3px rgba(174, 177, 255, 0.18)`): Focused text inputs and textareas, alongside a violet border.
- **Star glint** (`box-shadow: 0 0 8px var(--gold)`): The 5px current-nav dot only.

### Named Rules
**The Lamplight Only Rule.** Light comes from stars and the next step. Panels are translucent over the night sky and glow faintly only on hover; the gold primary carries its own soft glow.

## Shapes

Small, quiet corners: 6px on controls, inputs, nav items and notices; 10px on panels, the star map, Study messages and paper sheets; full pills (99px) for the provider badge and the level pill; 4px on kbd. Borders are 1px hairlines everywhere, with one dashed hairline above grading results. Segmented toggles (the budget 25/50/90분) square off their inner corners and overlap borders by 1px. The Today focus panel carries two faint orbit arcs (a 1px gold and a 1px violet ring) clipped at its top-right corner; the paper sheet carries a gold top border.

## Components

### Buttons
Plain and legible: labelled text, no icons.
- **Shape:** gently rounded (6px).
- **Default:** panel indigo with a strong hairline border, starlight ink, 8px 15px.
- **Primary:** brass-gold fill and border with lampblack text; hover steps to lamplight gold.
- **Hover / Focus:** default hover moves to raised indigo with a 50% violet border; 0.16s transitions on background, border and color. Focus is a 2px violet outline at 3px offset.
- **Pressed toggle:** violet haze fill, violet border, white text (`aria-pressed="true"`).
- **Disabled:** 45% opacity, no hover change.
- **Danger:** rose text on the default button.

### Chips / Pills
- **Provider badge:** hairline-bordered pill with a 7px dot in currentColor; aurora green for a live provider, ember for Mock. Always visible in the header strip.
- **Level pill:** gold text, 40% gold border, beside concept titles.

### Cards / Containers
- **Corner Style:** 10px.
- **Background:** panel indigo on the night ground.
- **Shadow Strategy:** none (see Elevation & Depth).
- **Border:** 1px hairline.
- **Internal Padding:** 20px 22px for panels; 30px 34px for the Today focus panel.

### Inputs / Fields
- **Style:** deep sky fill, strong hairline border, 6px corners, 8px 11px; search and textareas run full width at 13px 15px.
- **Focus:** violet border plus the 3px violet focus ring; caret is gold.
- **Placeholder:** muted violet-grey.

### Navigation
The left rail groups pages under small faint labels (학습, 기록, 지식), with search at the top (showing a Ctrl K kbd), an optional gold-bordered resume link, recent sessions, and 설정 pinned to the foot above a hairline. Items are soft ink at 7px 12px; hover adds violet haze. The current item gets violet haze, lamplight-gold 600 text and a 5px glowing gold dot.

### Notices
- **Status** (`role="status"`): violet haze with a 35% violet border.
- **Alert** (`role="alert"`): ember text on an ember tint.

### Study Conversation
Tutor messages are unboxed rows ruled by hairlines. The learner's own messages sit in violet-haze bubbles indented 12% from the left. Questions are framed in a 40% gold border on a 6% gold tint with a gold speaker label. Grading results sit under a dashed hairline with a gold verdict.

### Constellation Map (signature)
A deep-sky figure of 300x190 cells, four per row, each a track bounded by a hairline. Stars follow a seeded walk in study order, so a track's shape stays the same between visits, and a 0.8px violet polyline joins them. Star radius encodes priority (3.6 / 2.8 / 2.2). Fill encodes level along the star ramp. Hover strokes the star gold, search dims non-matching stars to 14%, and the serif track name and tabular count sit at the cell foot. The map is a pointer shortcut and is hidden from assistive tech; the hairline-ruled concept list below it is the keyboard path.

## Do's and Don'ts

### Do:
- **Do** keep the ground indigo (night / deep / surface / raise) and draw every division as a 1px violet hairline.
- **Do** give gold fill only to the action that moves the learner forward, and use violet for links, focus and pressed state.
- **Do** set headings in Noto Serif KR 600 and everything else in Pretendard with tabular figures.
- **Do** show growth through the star ramp (hollow, studied, pale, gold, gold with halo) wherever level is visualised.
- **Do** pair every pointer-only visual (the star map) with a labelled list or control that reaches the same place by keyboard.
- **Do** keep the provider badge visible, ember for Mock.

### Don't:
- **Don't** use a white or light ground, teal buttons, or flat unstyled link lists (the admin-dashboard default this world replaces).
- **Don't** dress the app as a HUD: no scanlines, glowing frames, monospace telemetry or animated starfields.
- **Don't** nest a bordered panel inside another panel.
- **Don't** put drop shadows under surfaces; glow is light, not depth.
- **Don't** add uppercase or letter-spaced labels above headings; metadata goes under the heading in faint small text.

## Motion

The night sky moves; the work surface stays still enough to read.

- **Sky** (`Sky.tsx`, fixed behind the app, aria-hidden): three seeded dust layers that twinkle and drift slowly, 16 glinting four-point stars, a drifting nebula, and two meteors that cross every 13–17s.
- **Titles:** gold page titles carry a slow light sweep (9s). The recommended concept title glows violet.
- **Rail:** the logo ring turns (40s), the current-item dot pulses, group labels are serif with a small gold four-point star.
- **Today:** two orbits and a small gold planet circle behind the recommended concept; its 학습 시작 breathes a soft glow.
- **Concept map:** constellation lines draw in on load, stars pop in by study order, every star twinkles on its own beat, P0 stars carry a flare, hovering a star grows and lights it gold.
- **Views** rise in over 0.6s when the route changes.
- `prefers-reduced-motion: reduce` turns every animation off and shows the finished state. The e2e suite runs with reduced motion.
- Apart from the one-time 0.6s rise of a view, looping animations never move a clickable control's box (opacity, glow and pseudo-elements only), so pointer targets stay put.
