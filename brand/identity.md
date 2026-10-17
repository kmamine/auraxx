# Visual Identity Brief: Auraxx

## 01. Identity Strategy Statement

Auraxx's visual identity has to earn trust before it earns attention. Every decision should make a visitor feel like they're looking at an instrument that works, not an app trying to impress them: quiet, precise, built by someone who checked their own work before showing it to you. The identity sits deliberately apart from two crowded, low-trust visual languages at once, the glowing blue AI-dashboard aesthetic and the soft, glam beauty-app aesthetic. Where competitors reach for shine, Auraxx reaches for restraint, because restraint is what actually reads as "you can trust this" to someone who's been burned by both of those categories before.

## 02. Logo Direction

**Finalized mark**: Benchmark. A ring with a single transverse tick scribed across its rim, built as constructed paths (`apps/web/components/Mark.tsx`, `apps/web/app/icon.svg`). "Benchmark" is the real surveying term for a fixed, trusted reference point that later measurements are checked against, an exact, unforced match for "every recommendation traces back to a real measurement." It cleared the full testing pass this session: library-collision search, 16/32px legibility, mirror and 180-degree rotation, reversed and one-color versions, and a shelf test against real AI-category logos (it reads distinctly quieter and more geometric than that category's blue-and-hexagon convention). It is paired with the Fraunces wordmark "Auraxx" as a wordmark-led combination mark: the ring is the secondary signal and has to work alone at favicon or app-icon size, while the wordmark carries the brand's full identity and is what most surfaces should lead with. In the nav lockup the mark renders in Moss, the brand's primary accent; inline (beside "Why?", loading states) it renders in `currentColor` to match surrounding text.

**Character**: A precise, deliberate gesture, not a generated one. It implies "someone checked this and it's real," never "an algorithm generated this." Warm-machined, not cold-corporate. The ring also carries a secondary, deliberate reading now that Moss is the brand's primary color: a ring is a complete, resolved form, the same associative territory as a fine ring or a seal, which is exactly the quiet-luxury register the identity is reaching for.

**Style notes**: Geometric construction (exact angles, consistent stroke weights, real optical corrections), built as paths, not live type or raster effects. One deliberately asymmetric detail (the rim tick breaks the circle's otherwise perfect symmetry), so it never tips into sterile or clinical. Constructed, not hand-drawn. Holds up at 16px, in one color, reversed.

**What to avoid**:
- Any face, eye, or literal face-scanning icon, in any form. This is fixed, not a stylistic preference, given the sensitivity of the subject matter.
- A scanning viewfinder, reticle, or corner-bracket frame that implies "scanning a face." The exact visual cliché this brand exists to not use.
- A bold, symmetric geometric X. Tested directly this session (rendered, put in real app-icon, browser-tab, and nav-bar mockups), and it reads unmistakably as a UI "close" button in every one of them. A softer or asymmetric treatment of the brand's own double-x may still be viable; a flat bold X standing alone is not.
- AI-dashboard clichés: blue-dominant color, circuit or neural-node patterns, hexagons, radial symmetry, glow or gradient effects. Confirmed via a real search of a 1,400+-logo library this session: the AI/ML category skews heavily blue, circular, hexagonal, and radially symmetric. Auraxx should read as deliberately quieter and more geometric than that category, never blending into it.
- Beauty-industry clichés: mirrors, flowers or petals, lipstick/makeup icons, pink-and-gold glam color, feminine script type.
- Anything that only makes sense after an explanation. A mark that needs surveying or machining jargon ("benchmark," "witness mark," "registration point") to justify itself to a first-time visitor has failed, even if the underlying metaphor is sound. The mark has to read as "precise and trustworthy" on sight, not after a paragraph of backstory.

**3 Logo References**:
- **Linear**: borrow the restraint. One confident, simple abstract mark, zero ornamentation. Auraxx's voice already draws on Linear for the same reason; the mark should match it.
- **Stripe**: borrow the quiet competence of a wordmark-led system. Stripe doesn't need a loud symbol to be taken seriously. Neither should Auraxx.
- **Headspace**: borrow, selectively, the discipline of exactly one warm, slightly imperfect geometric detail inside an otherwise precise system. Not the color, not the illustration style, just that single lesson: one controlled human touch keeps a precision-coded mark from going cold.

## 03. Color Palette

*(Rebuilt from first principles against the emotional target below, then shipped to `apps/web/app/globals.css`, including a working dark-mode variant. Paper, Ink, and Graphite carry over unchanged; Moss and Gilt are new.)*

**The emotional target**: confidence, trust, relief from the anxious guessing loop, and a quiet, considered sense of being somewhere a little elevated, never a hard sell. Two deliberate constraints shaped every color decision below. First, blue was ruled out even though it's the conventional "trust" color, because it is the single dominant color of the AI-dashboard category this brand exists to not look like. Second, brightness and saturation were ruled out as the route to "confident," since pastel and neon both read as tentative or loud, never as grounded. Depth and saturation (a color pulled down and inward, not up and out) read as confident; that governed every hex choice here.

**Primary color**: Ink `#1C1B19`. Not pure black, a warm near-black that reads as a deliberate choice rather than a default. This is the color of nearly everything that matters in this system: text, the wordmark.

**Primary brand accent**: Moss `#2E4034` (light mode), a deep forest green. Green is the color-psychology substitute for blue's "trust," without the category baggage: it carries natural, grounded, growth connotations, and it is genuinely underused in both the AI category (blue-saturated) and the beauty category (pink-and-gold-saturated), so it differentiates on sight. Used for primary CTAs, links, focus states, and the logo mark. In dark mode it lightens to `#8FB09B` so it still reads against the near-black background.

**Secondary luxury accent**: Gilt `#A9792F` (light mode, `#D9AE5E` in dark mode), a deep, warm gold. Used sparingly, a hairline rule, a small decorative accent, a hover glint, never more than roughly 10% of any composition. This is the one place the identity borrows a classic luxury color-psychology move (gold reads as premium and considered) without tipping into the beauty category's brighter, more metallic "glam gold," since this version stays deep and warm rather than bright and shiny.

**Secondary neutral**: Graphite `#6B6560`, secondary and muted text only.

**Reserved output accents** (unchanged, not brand colors): four muted swatches exist solely to render a user's real, personal color-palette recommendation inside an actual report, never anywhere else: Dusty Blue `#5C7A8A`, Sage `#7A8C6E`, Ochre `#C4934A`, Dusty Rose `#B97A6E`. (Sage and Ochre are deliberately close cousins of Moss and Gilt but stay visually distinct: Moss and Gilt are deeper and more saturated, so the brand's own color and a user's output color are never confusable on screen.)

**Color personality**: Warm-neutral ground, with one confident deep green and one sparing warm gold. Reads as considered and quietly premium, not try-hard, not corporate, not glam.

**Usage rules**: Ink on Paper for text. Moss for anything the brand wants to actively express confidence through (a button, a link, the mark, a key hero accent). Gilt only in small, deliberate touches. Graphite for secondary text only, never a primary action or headline. The four reserved output swatches still appear only where a real recommendation produced them (a color-palette result, a data visualization), never on marketing chrome. That rule is unchanged and still load-bearing: those colors exist to say "this is your real result," and using them decoratively anywhere else would quietly undercut that claim.

**Palette type**: Warm neutral ground (Paper, Ink, Graphite) plus one confident accent (Moss) and one sparing luxury accent (Gilt), with four further colors reserved for product output only. Not a decorative brand palette in the usual sense: every color earns its place against the emotional target above, not against "what looks nice together."

## 04. Typography

*(Locked, self-hosted via `@font-face`. See `apps/web/app/globals.css`.)*

**Primary typeface**: Fraunces, a display serif, used for the wordmark and headlines only. Warm and slightly idiosyncratic rather than a cold geometric sans. This is what keeps a precision-coded brand from reading as clinical or corporate.

**Secondary typeface**: IBM Plex Sans, for body copy and UI. Built for technical products, legible, quietly confident, with no competing personality of its own.

**Type personality**: Warm authority. Headlines (Fraunces) carry the brand's human, confidence-first side. Data values (Plex Mono, below) carry the proof side. Body copy (Plex Sans) is the plain connective tissue between the two.

**Usage hierarchy**:
- Headlines, wordmark: Fraunces
- Body copy, navigation, UI labels: IBM Plex Sans
- Any actual measured value (a chin-width reading, a hex code, a photo count): IBM Plex Mono, never Fraunces or Plex Sans. The monospace is a visual signal that a number is real, not decorative.

**Avoid**: A generic geometric sans as the headline face, which loses the warmth that keeps this brand from feeling cold. Script or handwritten type, a direct beauty-category cliché. Condensed or compressed faces, which read as forced urgency, the wrong register for a calm, unhurried brand.

## 05. Imagery & Photography Style

**Overall aesthetic**: Quiet, natural-light, unposed. Never studio-glam, never high-contrast "aspirational" fashion photography.

**Subject matter**: *(Settled policy from real work this session, not an open question.)* A real client's report is private and is never used in marketing, full stop. Illustrative hero and example imagery instead uses AI-generated photos, not real people, so there's no licensing concern. These are always labeled "Illustrative example" directly in the UI, and never presented in a way that could be mistaken for an actual user's real result. A stylized landmark-overlay treatment (a small, restrained number of dots and lines) may be applied to the visible upper-face area of that illustrative imagery, to gesture at the measurement process without ever claiming to be a real analysis of that specific image.

**Color treatment**: Natural and warm-neutral. Not desaturated to the point of feeling cold, and not oversaturated or glam.

**What to avoid**: A literal face-scanning viewfinder or reticle overlay, the exact cliché this brand exists to reject. Glamour or beauty-editorial lighting and retouching. Generic stock-photo smiling-at-camera energy. Any illustrative image presented ambiguously enough that it could be mistaken for a real client's actual report.

## 06. Iconography & Illustration

**Style**: Abstract, geometric line and shape icons, built with the same construction discipline as the primary mark: exact angles, consistent weights, real optical correction. Not filled glyph icons, not illustrated or cartoon icons.

**Weight**: Medium, consistent across the whole set, matched to the logo mark's own weight so nothing in the system reads heavier or lighter than the brand's own symbol.

**Personality**: Functional first. Icons label and orient; they don't try to charm. Whatever warmth the system has comes from Fraunces and the Paper/Ink palette, not from decorative iconography.

## 07. Design Principles

**Restraint reads as trust**: Every added visual flourish is a small withdrawal from the brand's actual asset, which is quiet precision. When in doubt, remove, don't add.

**Exactly one human detail, never zero, never many**: A perfectly symmetric, perfectly geometric system reads cold. A busy one reads amateur. One deliberate, controlled imperfection per composition is the brand's actual signature, not an accident.

**Color is earned, not decorative**: The four accent colors exist to show a real result, not to make a page look lively. If a color appears on screen and no real recommendation produced it, it shouldn't be there.

**Never visually claim more certainty than the product has**: Any chart, overlay, or before/after must be honestly labeled as illustrative or real. The identity can't imply more confidence than the underlying product actually earned, since that would undercut the one thing the whole brand is built on.

## 08. Brand Expressions

- **Landing page / app**: Paper background, Ink text, Fraunces headlines, Plex Sans body, Plex Mono for any real measured value. Swatch accents appear only inside an actual report. Illustrative hero imagery is clearly labeled as such.
- **Favicon / app icon**: The symbol alone (once finalized), Ink on Paper or Paper on Ink, legible at 16px, no color required.
- **Social preview cards (OG images)**: Wordmark-led, Paper/Ink only, no illustrative hero photo, so a shared link can never be mistaken for a real screenshot out of context.
- **Portfolio / recruiter-facing materials**: Same system, but may show real in-product screenshots (an actual report view), since those are the genuine proof of the product, not marketing imagery, and showing them is the whole point for this audience.
- **Engineering docs (CLAUDE.md, SPEC.md, README)**: No brand system applied at all. Plain markdown, full technical register. This identity governs anything a visitor or user sees; it has no jurisdiction over internal engineering documentation.
