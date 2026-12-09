# SkillFit — Design Handoff Spec

Reference files: `skillfit-landing.html`, `skillfit-analysis.html` (working HTML/CSS/JS mockups — open them directly in a browser).

---

## 1. Brand identity

### Color palette

| Color | Hex | Role |
|---|---|---|
| Dark green | `#173404` | Hero background, dark text on light-green fills |
| Strong green | `#3B6D11` | "Strong" match status text |
| Mid green | `#639922` | "Partial" match status text |
| Primary green | `#97C459` | Ring "matched" segment, Run analysis button, priority badges |
| Light green | `#C0DD97` | Active tab pill background |
| Lime | `#CFE87E` | Wordmark text (on dark bg), hero CTA button |
| Orange | `#EF9F27` | Ring "gaps" segment |
| Dark amber | `#633806` | Gap areas icon + tile back-text |
| Cream | `#FAEEDA` | Gap areas tile background |
| Grey | `#5F5E5A` | Ring "unclear/needs detail" segment |
| Pink | `#F8CEDD` | Hero visual panel, Match score tile background |
| Dark pink | `#5b3a44` | Match score tile back-text |
| Yellow-green | `#E9E77E` | Learning areas tile background |
| Dark olive | `#5b5a30` | Learning areas icon + tile back-text |
| Mint | `#DFF7EC` | Strengths tile background |
| Dark teal | `#085041` | Strengths icon + tile back-text |
| Near-black | `#1B1B1B` | Button text, primary text on light surfaces |
| Off-white | `#FDF0EA` | Body text on dark green hero |
| Muted grey | `#9a9a94` | Subhead text on dark hero |
| Page bg | `#f5f4ee` | Outer page background |
| Card surface | `#f2f0ea` | Section/card backgrounds (analysis screen) |
| Border | `#e6e4dd` | Hairline borders |
| Muted text | `#6b6a63` | Secondary/inactive nav & tab text |
| Placeholder | `#a3a19a` | Input placeholder text, muted icons |

**Rule of thumb used throughout:** every tile/section that has a light color fill also has one dedicated *dark ink* shade from the same hue family, used for both its icon and its text — never plain black on a colored background.

### Typography
- Font stack: system default (`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`)
- Wordmark "SkillFit": italic, weight 500, 17–20px depending on context, lime or near-black depending on background
- Hero headline: 28px, weight 500, line-height 1.28
- Hero subhead: 13px, muted grey
- Section heading ("What you'll see"): 19px, weight 500
- Tile title: 12px, weight 500
- Tile back-face description: 11px
- General body/labels: 13–15px, weight 400/500

### Logo mark
Ring icon reused everywhere — but in **two distinct versions**:
- **Data version** (thicker stroke, 3-color: green/orange/grey) — used only where it represents real proportions (hero illustration, Match score tile, analysis screen score card).
- **Logo version** (thin stroke, single lime green, wider gaps between segments) — used next to the "SkillFit" wordmark in nav bars. Deliberately kept as a *broken* ring (not closed into a circle) as a "still building" visual metaphor.

### Corner radii
22px (hero/large panels) → 18px (tiles) → 16px (cards) → 14px (sub-cards) → 8px (buttons/inputs) → 50% (circles/badges). Rounded throughout — no sharp corners anywhere (deliberately evaluated and rejected in favor of consistency with the circular ring motif).

---

## 2. Landing page

- **Hero**: two-panel layout. Left = dark green panel with wordmark, headline, subhead, CTA button. Right = pink panel with decorative (wordless) ring illustration + subtle dot-grid accent.
  - Headline: *"Know exactly where you stand for a role — before you apply"*
  - Subhead: *"Paste your skills and a job description. We'll break down your fit, so you know exactly what to work on."*
  - CTA: *"Start free analysis"*
- **"What you'll see" section**: heading + one-line subhead, then a 4-tile grid, each tile:
  - White circular icon badge (54px) containing either the ring (Match score) or a flat SVG icon (Strengths = star, Learning areas = book, Gap areas = puzzle piece)
  - Tile flips on hover/focus to reveal a one-line description on the back, same background color
  - Tile copy: "How well you match the role you're aiming for." / "Skills where you're already ahead." / "Skills worth building to strengthen your profile." / "Key skills you're missing for this role."

---

## 3. Analysis screen

- **Top bar**: logo lockup (thin ring + italic "SkillFit") left, nav pills (New analysis / History / Settings) right
- **Input row**: two fields, "Skills & experience" and "Job description" — both auto-expanding textareas with a manual maximize toggle (compact ≈90px, expanded ≈260px)
- **Run analysis button**: centered, ~40% width (not full-width — sized to action, not stretched)
- **Results row**: compact score card (ring + "Partial fit" label, centered both axes) on the left; Matches/Gaps/Needs detail card (the primary content) on the right, with a 2-column item grid and an info-icon tooltip on the "Needs detail" tab explaining what that category means
- **Learning priorities**: full-width card below, numbered items in a 2-column grid, uniform green badges (not color-coded — color coding was considered and rejected as unintentional-looking without a defined meaning)

---

## 4. Interaction patterns (as built in the HTML)

| Pattern | How it works | Where |
|---|---|---|
| Flip tiles | CSS 3D transform, triggers on `:hover` and `:focus-within` | Landing page tiles |
| Auto-grow textarea | JS `oninput` resizes height to content, capped at a max | Both input fields |
| Manual expand | Button toggles textarea between compact/tall max-height | Both input fields |
| Info tooltip | CSS-only hover/focus-reveal bubble | "Needs detail" tab |

---

## 5. Known gaps — not yet solved, by design (needs real code, not mockup)

1. **Touch devices can't trigger hover states.** Flip tiles and the info tooltip both rely on `:hover`. Tiles now also respond to `:focus-within` (keyboard-accessible), but there's no tap-to-reveal behavior for touch, and the tooltip has no fallback at all yet.
2. **Screen readers may not get the flip-tile descriptions.** `backface-visibility: hidden` is a visual trick, not a semantic one — assistive tech may announce both faces or neither. Needs a proper `sr-only` text block or `aria-live` region.
3. **No empty state.** The mockup always shows a completed 8/13 result. A first-time visitor with no analysis run yet should see a placeholder, not a populated results section.
4. **Tabs are visual only.** "Matches / Gaps / Needs detail" don't actually swap content — needs real state (JS or server-rendered).
5. **No backend wiring.** "Run analysis" doesn't call anything — needs to POST to the skill-gap-analyzer backend (Python/Gemini API) and render the real response.
6. **Responsive design is basic.** One breakpoint (~700–800px) collapses grids to single/double column. No dedicated tablet-width treatment.

---

## 6. How to build this with Claude Code

**Setup**
1. Open Claude Code in your Flask project's root directory.
2. Copy `skillfit-landing.html`, `skillfit-analysis.html`, and this spec file into the project (e.g. a `/design-reference/` folder) so Claude Code can read them directly.

**Suggested build order — copy/paste prompts to get started at each stage:**

1. *Convert to templates:*
   > "Read design-reference/skillfit-landing.html and skillfit-analysis.html. Convert them into Flask Jinja2 templates with a shared base.html, keeping all the CSS and structure exactly as built. Extract shared components (nav bar, buttons) into includes."

2. *Wire the backend:*
   > "Connect the 'Run analysis' button on the analysis screen to POST the skills and job description fields to [your skill-gap-analyzer endpoint], and render the real match/gap/needs-detail results in place of the static mock data."

3. *Fix the tabs:*
   > "Make the Matches/Gaps/Needs detail tabs functional — clicking each should swap the item grid to show that category's real data, matching the visual style already built."

4. *Add the empty state:*
   > "Before an analysis has been run, show a placeholder in place of the score card / matches / learning priorities section — a faded ring icon with the text 'Run an analysis to see your results here.'"

5. *Fix accessibility gaps:*
   > "The flip tiles on the landing page rely on CSS hover/focus-within, which doesn't work on touch and may not expose the back-face text to screen readers. Add a visually-hidden (sr-only) version of each tile's description that's always available to assistive tech, and make the tiles tap-to-flip on touch devices. Do the same tap-fallback for the info tooltip on the Needs detail tab."

6. *Responsive pass:*
   > "Add a tablet breakpoint (600–900px) where the score card and Matches/Gaps card stack instead of sitting side by side, before it collapses further to the existing mobile layout."

Work through these one at a time rather than all at once — each is independently testable, and it keeps Claude Code's changes reviewable.
