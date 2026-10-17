# SEO keywords and GEO/AIO questions

Research pass, see sourcing notes at the bottom. Built from the real competitors named in
`brand/context.md` (Qoves Studio, FaceShape.ai) plus the broader category: face-shape and style
blogs, beard guides, eyewear retailers' face-shape guides, color-season/seasonal-analysis tools,
and AI skin-analysis apps. Organized so the landing page FAQ gets the highest-intent subset and a
future blog gets the long tail. Every question here should be answered in Auraxx's actual voice
(correlational, not diagnostic; plain; no hype) if it's ever used in copy, not copied verbatim from
a competitor's framing.

## What the research actually found

- **Qoves** (the closest real competitor) positions itself around attractiveness and
  transformation: "improve your looks without surgery," "glow-up," "reach your full aesthetic
  potential." That is a real, deliberate difference from Auraxx's own positioning, which explicitly
  refuses a "beauty verdict" frame (see `brand/positioning.md` section 06). Useful as a negative
  example: don't drift toward this language even where a keyword overlaps.
- **FaceShape.ai's domain has lapsed.** It currently resolves to an expired-domain auction page on
  Namecheap, not a live product. Worth flagging: `brand/context.md` and `brand/positioning.md` both
  still cite it as an active competitor. That's either stale (it went down since it was screenshotted
  earlier this project) or a different exact URL. Worth a quick manual check before the next time
  those docs get touched, rather than silently re-asserting a competitor that may not exist anymore.
- **People already ask general AI chatbots this exact question.** Tom's Guide has published pieces
  on using Gemini and ChatGPT specifically to get a haircut recommendation from a selfie. This is
  direct evidence the GEO/AIO surface is real, not speculative: when someone asks an AI assistant
  "what haircut suits my face," Auraxx should be positioned as a better-grounded answer than a
  general chatbot guessing from a description, which is also genuinely true (we measure, it infers).
- **The organic SERPs for most of these terms are weak.** A large share of top results for "best
  haircut for face shape," "beard style for face shape," and similar are thin affiliate content or
  scraped duplicates across unrelated domains. That's a real opportunity: a well-made, honestly
  specific FAQ or blog post clears a low bar here.
- **Qoves' content structure is a reasonable model to borrow the *shape* of, not the voice.** Topic
  taxonomy (Facial Measurements, Facial Concerns, Attraction Science, "QOVES vs X" comparison pages),
  and an "Insights" hub rather than a blog label. The comparison-page pattern ("Qoves vs X") is worth
  adapting honestly: an "Auraxx vs a generic style quiz" or "Auraxx vs asking ChatGPT" page is a
  legitimate, non-hypey use of that format.

## SEO keywords, by category

### Core / navigational
AI face analysis, AI styling app, AI stylist app, face analysis app, AI face shape analyzer, what
suits my face, stop guessing what suits you, personalized style recommendations from a photo

### Haircut
best haircut for face shape, haircut for round face, haircut for square face, haircut for oval
face, haircut for heart-shaped face, haircut for diamond face, haircut for oblong face, hairstyle
for my face shape, how to find my face shape, face shape calculator, AI haircut recommendation,
what haircut suits a square face, what haircut suits a round face

### Beard
best beard style for face shape, beard shape for round face, beard shape for square face, what
beard suits me, beard style calculator, AI beard recommendation, beard for weak chin, beard for
narrow jaw

### Glasses / eyewear
best glasses for face shape, glasses frames for round face, glasses frames for square face,
glasses frames for heart-shaped face, what glasses suit my face, AI glasses frame recommendation,
eyewear face shape guide

### Color palette
color season quiz, seasonal color analysis, what's my color season, warm or cool undertone quiz,
color analysis for skin tone, AI color season analyzer, capsule wardrobe colors for my skin tone,
am I a spring summer autumn or winter

### Skincare
AI skin analysis, skincare routine for my skin type, AI skincare recommendation, skin type
analyzer, redness analysis app, personalized skincare routine, does my skin need a dermatologist

### Trust / differentiation (highest-value for Auraxx specifically)
AI app that explains its reasoning, face analysis app that shows its work, is AI face analysis
accurate, can I trust AI style advice, AI stylist vs human stylist, non-diagnostic skin analysis
app, Qoves alternative, AI styling app that isn't about plastic surgery, free AI stylist app

## GEO/AIO questions

Phrased the way someone actually types them into an AI assistant or a search box, not the way a
marketer would phrase a headline. An FAQ or blog entry answering one of these directly, in plain
declarative sentences, is what a generative answer engine can actually lift and cite.

1. What haircut suits my face shape?
2. Can AI tell me what haircut to get?
3. Is there an app that tells you what hairstyle suits you from a photo?
4. Can I just ask ChatGPT what haircut suits me?
5. What's the best beard style for a square face?
6. What's the best beard style for a round face?
7. What glasses frames suit a round face?
8. What glasses frames suit a square face?
9. What's my color season?
10. How do I know my skin undertone, warm or cool?
11. Is AI skin analysis accurate?
12. Does AI skin analysis diagnose skin conditions?
13. Is there a free AI stylist app?
14. Does AI styling advice actually work, or is it a gimmick?
15. What's a good alternative to Qoves?
16. How does Auraxx work?
17. Is Auraxx accurate?
18. Is Auraxx safe to upload a photo to?
19. What age do you need to be to use Auraxx?
20. Does Auraxx recommend glasses, not just haircuts?
21. Does Auraxx tell me my color season?

## Applied this pass

Questions 4, 16 to 21 above were added or already covered in the landing page FAQ and
`public/llms.txt` (see that file and `apps/web/app/page.tsx`). The rest, mainly 1 to 3 and 5 to 15,
are long-tail, shape-specific or category-specific content that doesn't belong on the landing page
itself (it would violate the "no useless information, stay focused on discovery, reachability,
convergence" principle from the last redesign pass) but is a real, research-backed starting list for
a future blog section. See the CMS recommendation in the same conversation for how that section
could actually get built.

## Sourcing notes

Gathered via live web search and fetch against qoves.com (homepage and /insights), faceshape.ai
(now an expired-domain page), and search results surfacing Harry's, Art of Manliness, Gentleman's
Gazette, Eyebuydirect, Gunnar, e.l.f. Cosmetics, Facetune, Tom's Guide, and various AI skin/style
app listings (Glamora, Glass, PerfectSkin, Stylix, Alta). A meaningful share of search results for
generic "best haircut/beard for face shape" queries were low-quality scraped or spam domains and
were excluded rather than treated as real competitive signal.
