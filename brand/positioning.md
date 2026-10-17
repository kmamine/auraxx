# Brand Positioning: Auraxx

## 01. Category Definition

- **Stated category**: AI-assisted personal styling app
- **Actual category** (what it gets compared against): generic style-quiz apps (Stitch Fix-style), AI glamour/filter/headshot generators, human personal stylists, standalone skin-analysis apps, and the two real photo-grounded competitors, Qoves Studio and FaceShape.ai.
- **Opportunity category**: *Confidence-first styling guidance.* Not "AI beauty app." That category is saturated with low-trust products (filters, flattery), and "AI-powered" is a label everyone claims, not a position. Not "measurement-grounded styling" either, since that names the mechanism, not what the person actually walks away with. The category Auraxx should own is defined by the thing people are actually missing: an answer about their own style they don't have to take on faith.

**Recommendation**: Frame as "the styling advice you don't have to just trust." Confidence is the category, not AI, not data, not measurement. Those are how Auraxx earns the position; they are not the position itself.

## 02. Competitive Landscape Mapping

**Axis 1**: Guesses or flatters, up to gives a real, specific answer
**Axis 2**: A verdict you take on faith, up to reasoning you can check yourself

| Competitor type | Position | Territory owned |
|---|---|---|
| Style-quiz apps (Stitch Fix-style) | Generic, mildly flattering, no reasoning | "Convenient, low-effort, forgettable" |
| AI glamour/filter/headshot apps | Photo-based but flattery-skewed; a pretty output isn't a reason | "Instant, pretty, hollow" |
| Human personal stylists | Can be genuinely specific, but expensive, slow, and inconsistent. Even a good explanation is verbal and unverifiable | "Expert judgment, taken on faith, at a price" |
| Standalone skin-analysis apps | Specific but narrow (skin only), often reads as medical | "Medical-adjacent, narrow scope" |
| Qoves Studio / FaceShape.ai | Genuinely photo-analysis-grounded and specific, the closest real competitors, but verdict-first. They tell you the answer and expect it to be trusted, with no visible reasoning | "Credible-sounding, but still a black box" |

**Unclaimed territory**: specific **and** checkable. Every competitor sits on one axis or the other, never both: generic advice you can't object to, or specific advice you can't verify. No one occupies "specific, and you can see exactly why." That's Auraxx's space.

## 03. Positioning Territory

**The Space**: The place you go to actually trust an answer about what suits you, because you can check it yourself instead of taking someone's word, or something's word, for it.

**The Audience Owned**: People who want a real, specific answer about their own style and refuse to just take it on faith, whether that faith is being asked of them by a quiz, a filter, or an AI score.

**The Competitive Moat**: Being checkable is a structural product decision, not a marketing claim. Every recommendation is architecturally linked to the real measurement that produced it (see `services/pipeline/engine/registry.py`'s automatic `input_measurement_ids` population). A competitor can put "we explain our reasoning" in a press release. They can't bolt it on without rebuilding their entire output model around measurement-to-recommendation pairing instead of a single verdict or score.

## 04. Positioning Statement

**Core**: For people who are done guessing what actually suits them, Auraxx is the AI styling platform that lets you stop taking the answer on faith, because every recommendation comes with the real reason behind it, not just a verdict.

**Strategic (internal)**: Auraxx occupies the "confidence you can check" territory in AI-assisted styling, positioned against both low-specificity guessing (quiz apps, flattery filters) and high-specificity-but-unverifiable verdicts (Qoves, FaceShape.ai, human stylists), by making trust the actual deliverable and traceability the mechanism that earns it.

**Human (public-facing)**: Stop guessing what actually suits you. Auraxx gives you real haircut, beard, color, and skincare advice, and shows you exactly why, so you never have to just take its word for it.

## 05. Positioning Proof Points

1. Every recommendation links back to its source measurement in the product itself. Expand "Why?" and see it yourself. A real, shipped feature, not a claim.
2. Real computer-vision measurement (MediaPipe and OpenCV), calibrated against real photo data. Not a human guessing, and not an "AI-powered" label with nothing behind it.
3. Nothing ships without an action attached. A measurement with no recommendation paired to it doesn't make it into the product (SPEC.md's own core rule).
4. The client always picks the direction, stand out versus blend in, structured versus soft. Auraxx informs, never dictates, so the confidence stays theirs, not the app's opinion of them.
5. Honest about its limits. Gaps like ear shape or an age bracket are marked "not built yet" rather than faked. A fabricated answer is the opposite of something you can trust, so Auraxx doesn't fake one.

## 06. What This Brand Refuses to Be

- Auraxx is not for people who want a quick, flattering filter with nothing behind it.
- Auraxx will never give you a verdict you can't check, no matter how confident it sounds.
- Auraxx does not try to be a medical or dermatology diagnostic tool. Skin findings stay descriptive, never diagnostic.
- Auraxx is not for people who want the app to tell them who to be. It offers options; the client decides.

## 07. Positioning in One Sentence

Auraxx is the styling platform that helps you stop guessing what actually suits you, because you can check the reasoning behind every recommendation yourself.

---

## Red-flag check

- Not generic-applicable-to-any-competitor: "specific and checkable" is a real, structurally-true gap in the competitive map above, not a tagline Qoves or a quiz app could also claim with a straight face.
- Audience is specific, not "everyone who wants quality": people who already distrust being asked to take an answer on faith, wherever that answer comes from.
- Differentiator is not a table stake: "we use AI" and "we're specific" are table stakes in this category now, since Qoves and FaceShape.ai both clear that bar. "You can check the reasoning yourself" is the actual gap, and it's the headline, not a footnote.
- Substantiated: every proof point maps to something actually built and verifiable in the codebase, not aspirational.
- Caution: the mechanism (measurement, traceability, "Why?") is real and necessary, but it is proof, not the pitch. Every public-facing use of this positioning leads with the confidence and trust payoff first; the mechanism appears as the reason to believe it, one layer down, never as the headline. This was gotten backwards in an earlier draft of this document and should not be repeated.
