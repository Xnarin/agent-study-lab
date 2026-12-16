---
name: Agent Study Lab
description: A single learner's study workspace, drawn as an orbit diagram on a near-black sky.
colors:
  night: "#05050c"
  deep: "#020207"
  surface: "rgba(12, 10, 26, 0.84)"
  raise: "#251b3d"
  line: "rgba(225, 222, 255, 0.16)"
  line-strong: "rgba(225, 222, 255, 0.32)"
  ink: "#f3f0fa"
  soft-ink: "#c6c1d8"
  faint: "#9d99b5"
  gold: "#efe7fb"
  gold-strong: "#ffffff"
  on-gold: "#170b20"
  magenta: "#d66cff"
  violet: "#dba4ff"
  violet-soft: "rgba(190, 100, 255, 0.14)"
  star-unseen: "#d2cfe2"
  star-l2: "#f2c4ff"
  planet-rose: "#f6d3f0"
  ok: "#92dfba"
  warn: "#f2c46e"
  bad: "#ffa3a3"
  mock: "#f6ab70"
typography:
  display:
    fontFamily: "Noto Serif KR, Batang, serif"
    fontSize: "2rem"
    fontWeight: 600
    lineHeight: 1.35
    letterSpacing: "-0.01em"
  feature:
    fontFamily: "Noto Serif KR, Batang, serif"
    fontSize: "2.1rem"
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
  nav:
    fontFamily: "Pretendard, Noto Sans KR, Malgun Gothic, system-ui, sans-serif"
    fontSize: "0.97rem"
    fontWeight: 500
    letterSpacing: "-0.01em"
  control:
    fontFamily: "Pretendard, Noto Sans KR, Malgun Gothic, system-ui, sans-serif"
    fontSize: "0.92rem"
    fontWeight: 600
    lineHeight: 1.3
  label:
    fontFamily: "Noto Serif KR, Batang, serif"
    fontSize: "0.82rem"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.04em"
  data:
    fontFamily: "Consolas, Cascadia Mono, monospace"
    fontSize: "0.78rem"
    fontWeight: 400
    letterSpacing: "0.08em"
rounded:
  kbd: "4px"
  control: "6px"
  sheet: "10px"
  panel: "12px"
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
    textColor: "{colors.gold-strong}"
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
    typography: "{typography.nav}"
    rounded: "{rounded.control}"
    padding: "8px 12px"
  nav-item-current:
    textColor: "{colors.gold-strong}"
  panel:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.panel}"
    padding: "20px 22px"
  panel-focus:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.panel}"
    padding: "30px 34px 28px"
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

**Creative North Star: "The Orbit Diagram"**

One learner's study log drawn as a plate from an orbit diagram: a near-black sky, pearl-white ink and fine orbit lines, with a single magenta light picked out among them. The world supplies the palette, the type and the background; layout and controls stay those of a working study tool: a grouped left rail, translucent panels over the sky, plain labelled buttons, and lists ruled by 1px hairlines.

Density is calm rather than packed. Body text runs at 15.5px with a 1.7 line height, numbers are tabular everywhere, and reading columns are capped (76ch for articles, 58ch for the Today focus copy). Depth comes from tone and light, never from dark shadow: the ground steps from deep (rail, inputs, star map) to night (page) to translucent surface (panels) to raise (hovered controls), and lit things glow faintly magenta.

Two diagrams carry the world. Behind every page a slow ribbon of concentric orbit lines sweeps across the right of the viewport with one lit magenta arc; on Today a tilted planetary system turns inside the focus panel. The concept map is the third: each track is a constellation whose stars brighten from hollow to white to magenta as their level rises from L0 to L4.

The world refuses the light admin-dashboard default (white ground, teal buttons, flat link lists) and the sci-fi HUD costume (scanlines, bracketed frames, grid overlays).

**Key Characteristics:**
- Dark-only: near-black ground under a violet-magenta nebula wash at the top right.
- Serif headings in pearl; Pretendard body in pearl ink; Consolas only for small data values.
- 1px pearl hairlines for every division; panels are translucent and glow faintly on hover.
- Pearl fill marks the next step; magenta is the one lit color; lilac marks links, focus and selection state.
- Orbit lines, planets and dust are background only, hidden from assistive tech and never interactive.
- One panel deep: no cards inside cards.

## Colors

A near-black sky with pearl-white ink and one saturated light, magenta, used as points and a single arc.

The CSS variables keep their earlier names: `--gold` now holds Pearl and `--violet` holds Lilac. Token keys below follow the variables.

### Primary
- **Pearl** (gold): Page titles (h1), the primary action fill, Study context headings, the question label and grading verdict, the level pill text and the resume link. Its emphasis step is **White** (gold-strong): current-nav text, studied stars, the primary hover sheen. Text on pearl is **Plum Black** (on-gold).

### Secondary
- **Magenta** (magenta): The one lit color. The current-nav dot, the logo's centre dot, the ringed planet before each rail group label and its fading rule, L3 and L4 stars, the lit arc in the ribbon, every fourth ribbon planet and the largest planet on Today, text selection (32%) and the caret. Magenta tints (16 to 55%) border the focus panel, resume link, level pill, question frame and paper sheet.
- **Lilac** (violet): The readable form of magenta for text and state. Links, `summary` toggles, the focus outline, focused-input border and pressed-toggle border. **Lilac Haze** (violet-soft) fills hover rows, pressed toggles, the learner's own messages and status notices.

### Neutral
- **Night** (night): The page ground, under a radial wash (`rgba(110, 40, 190, 0.28)` at 88% / -8%).
- **Deep Sky** (deep): Inputs and code blocks; the rail and star map use near-transparent forms of it.
- **Translucent Panel** (surface): Panels, buttons at rest, the Study context pane, journal and paper sheets. At 84% opacity the sky shows faintly through.
- **Raised Plum** (raise): Hovered buttons and selects only.
- **Hairline** (line) and **Strong Hairline** (line-strong): All rules and borders; strong for controls, inputs and kbd.
- **Pearl Ink** (ink), **Soft Ink** (soft-ink), **Faint Ink** (faint): Body text; secondary text (h3, panel headings, context copy, nav items); metadata (small text, the header strip, the Julian date, map counts).

### Status
- **Aurora Green** (ok): The provider badge when a real provider is live.
- **Ember** (mock): Mock badge and `role="alert"` messages, on an 8% ember tint with a 40% ember border.
- **Warn Amber** (warn) and **Rose** (bad): Warnings and destructive-action text.

### Star and Planet Ramp
- **Unseen Star** (star-unseen) stroke on an 18% pearl core, then White for studied stars (L0 to L1), **Orchid** (star-l2) for L2, Magenta for L3 and L4, with a magenta halo from L2 up (14%, 26% at L4). The map legend reuses the same steps.
- **Planet Rose** (planet-rose): Every fifth ribbon planet and the ringed outer planet on Today.

### Named Rules
**The Next Step Rule.** Pearl fill belongs to the action that moves the learner forward (학습 시작, 학습 종료, 보내기). Everything else is a translucent button with a hairline border.

**The One Light Rule.** Magenta is the only saturated hue. It appears as small points of light, thin tinted borders and the one lit arc, never as a fill on a surface or a button. Status colors are the only other hues.

## Typography

**Display Font:** Noto Serif KR (with Batang, serif)
**Body Font:** Pretendard (with Noto Sans KR, Malgun Gothic, system-ui, sans-serif)
**Label/Mono Font:** Consolas (with Cascadia Mono, monospace)

**Character:** A bookish serif for headings and the rail's group labels, a clean Korean sans for everything you read and operate, and a small spaced mono for the few values that read like an observation log entry. Tabular figures are set at the root.

### Hierarchy
- **Display** (600, 2rem, 1.35, -0.01em, pearl): Page titles. The rail logo uses the same face at 1.12rem.
- **Feature** (600, 2.1rem, 1.35, white with a 24px lilac text glow): The recommended concept in the Today focus panel only (1.6rem below 880px).
- **Headline** (600, 1.3rem, 1.35): Section headings, 40px above and 14px below.
- **Title** (600, 1.02rem, soft ink): Sub-sections; panel headings use 1.05rem soft ink, Study context headings 1rem pearl.
- **Body** (400, 15.5px, 1.7): All reading text; articles at 1.85 line height capped at 76ch.
- **Nav** (500, 0.97rem, -0.01em, soft ink): Rail items; 700 white when current.
- **Control** (600, 0.92rem, 1.3): Buttons and selects (selects at 500).
- **Label** (serif 600, 0.82rem, 0.04em, pale lavender `#d8cdee`): Rail group names (학습, 기록, 지식); the recent-sessions heading uses 0.02em in faint ink. Message speaker labels are sans 0.78rem, 600, 0.04em.
- **Data** (mono 400, 0.78rem, 0.08em, faint): The Julian date line under the Today title (JD 2461391 · 2026-12-16); star-map counts at 11px.
- **Metadata** (0.88rem, faint): `small` text under headings and in list lines.

### Named Rules
**The Serif Speaks First Rule.** Serif is for headings, the rail logo and group labels, and the star-map track names. Body, controls, nav items and message labels stay sans.

**The Log Entry Rule.** Mono is reserved for short numeric data values (dates, counts) set small and faint under or beside what they describe. Never for prose, buttons or headings.

## Layout

A two-column shell: a 232px sticky rail with a hairline right border, translucent over the sky (`rgba(6, 6, 14, 0.82)` to `rgba(3, 3, 9, 0.9)` with an 8px backdrop blur), and a main column capped at 1240px (960px on a concept page) with `clamp(22px, 4vw, 56px)` side padding, 18px top and 96px bottom. A header strip (hairline under it, 30px below) carries the provider badge at the right.

- **Today:** title row with the Julian date under the h1 and the 25/50/90분 toggle at the right; then a 1.65fr / 1fr grid (right column min 260px) with an 18px gap. The focus panel's text is capped at 60% of its width so the planetary system has the right side.
- **Study:** conversation and a 330px sticky context pane side by side, 28px gap; the composer is sticky at the bottom over a gradient fade into night.
- **Reading surfaces** (review, intake, journal) cap at 700 to 760px.
- **Lists** are hairline-ruled rows (15px vertical padding) rather than cards.
- **Background layers:** the sky and the ribbon are fixed, full-viewport and behind everything (z 0); all shell content sits at z 1. The ribbon's centre sits off the right edge so its arcs sweep down the right two thirds of the page.

Rhythm runs on 6 / 10 / 18 / 28 / 40px steps. Below 1080px the Study context pane drops under the conversation and stops sticking. Below 880px the shell becomes one column: the rail turns into a horizontally scrolling nav, recent sessions hide, Today stacks, the focus panel's text takes full width over the system at 40% opacity, the star map scrolls sideways at a fixed 880px width, and the learner's messages lose their left indent.

## Elevation & Depth

Tonal, with light instead of shadow. No dark drop shadows anywhere. Depth is the step from deep sky to translucent panel to raised plum, drawn with hairline borders. Elevation that matters is expressed as glow: soft, magenta-tinted and ambient, on the next-step button, the focus panel, hovered panels, the level pill and the light sources of the world (nav dot, sun, planets, stars).

### Shadow Vocabulary
- **Focus ring** (`box-shadow: 0 0 0 3px rgba(222, 160, 255, 0.18)`): Focused text inputs and textareas, alongside a lilac border.
- **Next-step glow** (`box-shadow: 0 0 18px rgba(214, 108, 255, 0.25)`; hover `0 0 28px rgba(236, 160, 255, 0.5)`): The pearl primary button.
- **Focus panel glow** (`box-shadow: 0 0 40px rgba(170, 80, 255, 0.12)`): The Today focus panel at rest.
- **Hover glow** (`box-shadow: 0 0 34px rgba(170, 80, 255, 0.18)`): Panels and the focus panel on hover, with a 40% magenta border.
- **Pill glow** (`box-shadow: 0 0 14px rgba(214, 108, 255, 0.25)`): The level pill.
- **Point light** (`box-shadow: 0 0 8px var(--magenta)`): The 5px current-nav dot and the rail group planets.
- **Sky well** (`box-shadow: inset 0 0 60px rgba(140, 70, 220, 0.08)`): The star map frame.

### Named Rules
**The Lamplight Only Rule.** Light comes from things that shine: stars, planets, the next step. Glows are magenta-tinted and soft; a surface never casts a dark shadow.

## Shapes

Small, quiet corners: 6px on controls, inputs, nav items and notices; 10px on Study messages, the context pane, the resume link, journal and paper sheets; 12px on panels, the focus panel and the star map; full pills (99px) for the provider badge and level pill; 4px on kbd. Borders are 1px hairlines everywhere, with one dashed hairline above grading results; the paper sheet's top border is 55% magenta. Segmented toggles (25/50/90분) square off their inner corners and overlap borders by 1px.

The world's own geometry is the circle and the ellipse: concentric orbit circles in the ribbon, ellipses squashed to 0.36 for the planetary system, round planets with an optional thin ring, and four-point glint stars made of two crossed 26px gradient lines. Rail group labels lead with a 5px ringed planet and trail a 1px magenta rule that fades out.

## Components

### Buttons
Plain and legible: labelled text, no icons.
- **Shape:** gently rounded (6px).
- **Default:** translucent panel fill, strong hairline border, pearl ink, 8px 15px.
- **Primary:** pearl fill with a white sheen band (110deg gradient at 260% width), pearl border, plum-black text, next-step glow. On hover the sheen slides across over 0.9s and the glow grows.
- **Hover / Focus:** default hover moves to raised plum with a 50% lilac border; 0.16s transitions on background, border and color. Focus is a 2px lilac outline at 3px offset.
- **Pressed toggle:** lilac haze fill, lilac border, white text (`aria-pressed="true"`).
- **Disabled:** 45% opacity, no hover change.
- **Danger:** rose text on the default button.

### Chips / Pills
- **Provider badge:** hairline-bordered pill with a 7px dot in currentColor; aurora green for a live provider, ember for Mock. Always visible in the header strip.
- **Level pill:** pearl text, 40% magenta border, pill glow, beside concept titles.

### Cards / Containers
- **Corner Style:** 12px for panels, 10px for sheets.
- **Background:** translucent panel over the sky.
- **Shadow Strategy:** glow only on hover (see Elevation & Depth).
- **Border:** 1px hairline; 40% magenta on hover with a 0.3s transition.
- **Internal Padding:** 20px 22px for panels; 30px 34px 28px for the Today focus panel (20px below 880px).

### Inputs / Fields
- **Style:** deep sky fill, strong hairline border, 6px corners, 8px 11px; search and textareas run full width at 13px 15px. The composer textarea uses the panel fill.
- **Focus:** lilac border plus the focus ring; the caret is magenta.
- **Placeholder:** muted lavender-grey (`#827e9b`).

### Navigation
The left rail opens with the logo (a 22px dashed pearl ring around a magenta dot, beside the serif name), then search (with a Ctrl K kbd), an optional resume link with a magenta-tinted border, pages grouped under serif labels (학습, 기록, 지식), recent sessions, and 설정 pinned to the foot above a hairline. Items are soft ink at 8px 12px; hover fades in a lilac gradient from the left edge and turns the text white. The current item gets a magenta-to-transparent gradient, 700 white text and a 5px glowing magenta dot.

### Notices
- **Status** (`role="status"`): lilac haze with a 35% lilac border.
- **Alert** (`role="alert"`): ember text on an ember tint.

### Study Conversation
Tutor messages are unboxed rows ruled by hairlines. The learner's own messages sit in lilac-haze bubbles with a 22% lilac border, indented 12% from the left. Questions are framed in a 40% magenta border on a 6% magenta tint with a pearl speaker label. Grading results sit under a dashed hairline with a pearl verdict.

### Today Focus Panel (signature)
The one featured surface. Translucent panel with a magenta radial wash in its top-right corner, a 22% magenta border and the focus panel glow. Inside it, anchored off the right edge, the planetary system: a white sun with a magenta halo, seven thin elliptical orbits (white at 26%, squashed to 0.36), two stray ellipses at 12%, and five planets travelling their orbits with short white trails; the third is magenta and the outermost is planet rose with a thin ring. The whole system is tilted -16deg, scaled to 0.82 and sits behind the text (z -1).

### Orbit Ribbon (signature)
A fixed background band of 48 concentric orbit circles split across three layers, each line 0.7px white at 5 to 22% opacity, about half of them broken into long dashes. One layer carries the lit arc: a 760-unit magenta stroke at 1.6px over a 9px, 16% magenta bloom. Another carries a dotted inner ring and a brighter rim. The third carries 14 small planets (white, magenta, planet rose), a quarter of them ringed. The ribbon runs at full strength on Today, 진행도 and 개념 지도 and dims to 38% on every other page, fading over 0.6s.

### Constellation Map (signature)
A deep-sky figure of 300x190 cells, four per row, each a track bounded by a hairline, over a faint violet radial wash and the sky well. Stars follow a seeded walk in study order, so a track's shape stays the same between visits, and a 0.8px lilac polyline at 38% joins them. Star radius encodes priority (3.6 / 2.8 / 2.2). Fill encodes level along the star ramp; P0 stars carry a four-point flare. Hover lights a star white with a magenta stroke, search dims non-matching stars to 14%, and the serif track name and mono count sit at the cell foot. The map is a pointer shortcut and is hidden from assistive tech; the hairline-ruled concept list below it is the keyboard path.

## Do's and Don'ts

### Do:
- **Do** keep the ground near-black (night / deep / translucent surface / raise) and draw every division as a 1px pearl hairline.
- **Do** give pearl fill only to the action that moves the learner forward, and use lilac for links, focus and pressed state.
- **Do** keep magenta to points of light, thin tinted borders and the one lit arc.
- **Do** set headings in Noto Serif KR 600, everything you read or operate in Pretendard with tabular figures, and short data values in small faint Consolas.
- **Do** show growth through the star ramp (hollow, white, orchid, magenta, magenta with halo) wherever level is visualised.
- **Do** keep orbit diagrams, planets and dust behind content, `aria-hidden` and pointer-transparent, and dim the ribbon on reading pages.
- **Do** pair every pointer-only visual (the star map) with a labelled list or control that reaches the same place by keyboard.
- **Do** keep the provider badge visible, ember for Mock.

### Don't:
- **Don't** use a white or light ground, teal buttons, or flat unstyled link lists (the admin-dashboard default this world replaces).
- **Don't** dress the app as a sci-fi HUD: no scanlines, bracketed or corner-ticked frames, grid overlays or mono body text.
- **Don't** nest a bordered panel inside another panel.
- **Don't** put dark drop shadows under surfaces; glow is light, not depth.
- **Don't** fill a surface or a button with magenta.
- **Don't** add uppercase or letter-spaced labels above headings; metadata goes under the heading in faint small text.

## Motion

The sky moves; the work surface stays still enough to read.

- **Sky** (`Sky.tsx`, fixed behind the app, aria-hidden): three seeded dust layers (260, 110 and 40 points in pale blue-white and warm tints), the two larger layers twinkling on 4.2s and 5.4s cycles; 16 four-point glints that swell and fade over 3 to 8s; a three-part violet-magenta nebula drifting over 60s; two meteors that streak down-left once every 13s and 17s.
- **Ribbon** (`Orbits.tsx` Ribbon, fixed, aria-hidden): the three orbit layers turn at different speeds (420s, 300s reversed, 540s), so the lit arc and the planets travel slowly against the lines. Opacity changes between full and 38% fade over 0.6s on route change.
- **Titles:** the recommended concept on Today carries a static lilac text glow; no other heading animates as a system pattern.
- **Rail:** the logo ring turns (40s) while its magenta dot breathes (3.2s); the current-item dot pulses (2.4s); hover backgrounds fade in over 0.25s.
- **Today** (`Orbits.tsx` System): five planets travel their elliptical orbits at 7s to 38s periods, each followed by a 12% trail; the sun is still. 학습 시작 breathes its glow (3s).
- **Concept map:** constellation lines draw in on load (2.8s, staggered per track), stars pop in by study order with a slight overshoot (0.7s), about a third of the stars twinkle on their own beat, P0 flares glint, and hovering a star scales its core 2x and lights it.
- **Views** rise in over 0.6s when the route changes, the first blocks staggered by 0.06s.
- `prefers-reduced-motion: reduce` turns every animation and transition off, hides the meteors and shows constellation lines fully drawn. The e2e suite runs with reduced motion.
- Apart from the one-time 0.6s rise of a view, looping animations never move a clickable control's box (opacity, glow, background position and decorative layers only), so pointer targets stay put. Star hover scales only the visible core; the 11px hit circle stays fixed.

## Reading Surfaces

Where the learner has to read and think, the sky steps back.

- **Study sheet** (`.message.reference`): an almost opaque panel (rgba(10,9,22,.94), 14px radius) over the dimmed ribbon. The learn-mode reference is laid out by `Material` (Prose.tsx): the English title in serif italic, then 학습 목표 / 미리 알아둘 내용 as magenta-dot lists, 예시 as rejoined paragraphs, the summary in a magenta-tinted box (요약), and sources last.
- **Prose** (`.prose`): 1.02rem / 1.9, `word-break: keep-all` so Korean words never split, 72ch measure. `#` lines become headings, `-`/`1.` lines lists, and ``` fences code blocks; a ```mermaid fence is drawn as a diagram (Diagram.tsx: Mermaid in strict mode, plain SVG text, dark lilac nodes with magenta borders on a faint violet glow), with its source folded under "다이어그램 코드"; if it cannot be drawn the source stays visible with a short note. Mermaid loads only when a diagram appears. Text is never parsed as HTML.
- **Section headings** (h3 everywhere): serif in pale lilac, led by a short magenta stroke.
- **Concept facts:** goals carry a ring that fills magenta once independently confirmed (with screen-reader text); misconceptions are small cards, "오해" struck through in faint ink and "바로잡기" in full ink.
- **Forms:** fields are faint glass (4% white, 20% lilac border, 8px radius); multi-selects are framed lists whose chosen rows glow magenta; single selects use the browser's customizable select (`appearance: base-select`) so the open menu matches the app, falling back to the native menu elsewhere.
- **Rail labels** are quiet serif words with a hairline, no dot, so the only dot in the rail marks where you are.
- **Hierarchy over glare:** reading body is #d9d4e8 at 1.8 line height; section headings are 1.22rem, bold, near-white, with the magenta stroke hanging in the margin so heading, paragraph and sheet edge share one left line.
- **Concept page** sits on the same near-opaque sheet as the study material, so orbit lines and stars never cross the text. Next and related concepts have their own section (이어서 볼 개념). Level codes are set in mono (L0, not "LO").
- **Composer:** one compact bar that grows when you write and stays grown while it holds text; question tools on the left, 보내기 on the right. 보내기 is the only filled button on the study screen. New messages and the live reply scroll to just above the composer.
- **Side panel:** 340–380px on a 94% surface; provenance and 자료 관리 are quiet meta text; 세션 삭제 sits apart at the foot.

