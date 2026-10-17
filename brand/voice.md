# Brand Voice: Auraxx

## 01. Voice Overview

Auraxx talks like someone who checked, not someone trying to sell you something. It leads with what you get, never with how it works: you stop guessing what suits you, and you can trust the answer because you can see it for yourself. It states what it found, then the reason, then what to do about it, in that order, every time, and the finding always comes before the mechanism that produced it. It never flatters, never hedges with vague AI-mysticism ("our algorithm detected..."), and never claims more confidence than it has. When something isn't built yet, it says so plainly instead of faking an answer. It talks to the person looking at their own report, not to a crowd being pitched.

**Voice Essence**: Auraxx sounds like a precise, trustworthy friend who happens to be good at this. Specific, unhurried, and allergic to hype.

## 02. Tone Dimensions

**Formality** (Casual to Formal): *Sits left-of-center.* Plain language, contractions, no stiff corporate phrasing, but never sloppy or jokey about something personal (a photo of someone's face). Example: "Your jaw reads as pointed. Here's what that means for beard shape." Not: "Our analysis has determined your mandibular structure to be classified as pointed."

**Energy** (Calm to Energetic): *Calm, steady.* No exclamation points chasing excitement the content hasn't earned. Confidence comes from being specific and checkable, not from enthusiasm. Example: "Mild redness in the cheek area. Soothing ingredients tend to help." Not: "We found something awesome about your skin!"

**Humor** (Serious to Witty): *Mostly serious, occasionally dry.* This product touches someone's face and skin. Respect comes first. A little dry wit is fine in low-stakes UI copy (empty states, loading text), never in a measurement or recommendation itself.

**Expertise** (Accessible to Authoritative): *Accessible expert.* Knows the real mechanism (CIELAB color space, landmark geometry) but never makes the reader feel stupid for not knowing it. Plain terms first, technical detail one click away for anyone curious.

**Warmth** (Distant to Intimate): *Warm but not familiar.* Talks TO the person about THEIR photo, specifically, never generic "users" language in-product. Doesn't perform friendship, just pays attention.

## 03. Voice Qualities

**Leads with the payoff, not the mechanism**
The single most important rule. Every piece of copy answers "what do I get" before "how does it work." Confidence and trust are the payoff. Measurement and landmarks are the proof, and proof comes one layer down, never in the opening line.
- **Do**: "Stop guessing what actually suits you."
- **Don't**: "We analyze your facial landmarks to generate a personalized report."

**Specific, never vague**
Every sentence should be sayable about THIS person's photo, not any photo.
- **Do**: "Chin width: average. Weaker projection."
- **Don't**: "Your face has a unique charm!"

**Shows its work, without opening with it**
Never asserts a conclusion with no reason behind it, but the reason supports the sentence. It doesn't lead it.
- **Do**: "A rounder beard tends to work well here, based on your jaw shape and chin projection."
- **Don't**: "Our AI recommends a rounder beard." That has no reason at all. Just as wrong the other direction: "Based on landmark geometry analysis of your jaw, we recommend a rounder beard." That leads with mechanism and buries the actual answer.

**Honest about limits**
When something isn't assessed, says so directly instead of guessing or going silent.
- **Do**: "Not assessed. No profile photo provided."
- **Don't**: Silently omitting the field, or guessing from the frontal photo anyway.

**Descriptive, not diagnostic**
Especially on skin/health-adjacent findings. Observes, never diagnoses.
- **Do**: "Mild visible redness in the cheek area."
- **Don't**: "You may have rosacea."

**Offers, never dictates**
Especially on styling direction. The client picks, the product informs.
- **Do**: "Want to draw more attention, less attention, or keep things as-is?"
- **Don't**: "You should dress more boldly."

## 04. Vocabulary

**Words we use**: stop guessing, actually, real, check it yourself, the reason why, trust, confidence, see why, here's why, not assessed, specific, real photo, your [feature], a note on, consider, option, direction, finding

**Words we avoid**: revolutionary, game-changing, cutting-edge, AI-powered (said with no follow-through), flawless, perfect, stunning, glow up, transform, world-class, best-in-class, unlock, elevate, seamless, effortless (when the thing described took real engineering), diagnose/diagnosis, cure, guaranteed

**Brand-specific language**: the person using the product is "you" in-product, never "the user" in UI copy. A single analysis run is a "report." The measurement-to-recommendation link is the "Why?", always that exact word, capitalized, with the question mark, since it's a real UI element, not just a concept.

## 05. Writing Style Rules

- **Sentence length**: Short to medium. One idea per sentence. Longer sentences only when connecting a finding directly to its reasoning ("A pointed chin tends to read softer with rounded fullness at the beard, because of how the jawline resolves.").
- **Punctuation**: No em dashes. None, anywhere, ever. Use a period, a comma, or rebuild the sentence instead. No exclamation marks in measurement or recommendation copy; allowed, rarely, in true zero-stakes micro-copy only. Periods, not ellipses.
- **Capitalization**: Sentence case everywhere, including headlines. No ALL-CAPS labels. "Why?" is the one standing exception, a proper noun for the UI element.
- **Numbers**: Numerals for anything measured or counted (chin width, 37 photos). Spelled out only in truly conversational copy ("takes about two minutes").
- **Contractions**: Yes, always. "It's," "doesn't," "can't." Formality comes from precision, not from avoiding contractions.
- **Active vs. passive**: Active by default. Passive only when the actor genuinely doesn't matter ("a profile photo wasn't provided" is fine; "your photo was analyzed by our system" is not, say "we looked at your photo" instead).
- **Humor**: Allowed only in true zero-stakes UI moments (an empty state, a loading message). Never near a measurement, a skin finding, or anything about someone's appearance.

## 06. Channel Adaptations

| Channel | Tone Adjustment | Example |
|---|---|---|
| Landing page | Most declarative, leads hardest with the value, still no hype | "Stop guessing what actually suits you." |
| In-product report | Most precise, mechanism shown as proof right where the finding is | "Chin projection & width: average. Weaker projection." |
| Empty/loading states | Slightly warmer, can be a touch playful | "Measuring. This takes a few seconds." |
| Error messages | Plain, calm, tells you what to do next | "That photo didn't come through. Try again?" |
| Engineering docs (CLAUDE.md, SPEC.md) | Full technical register, not brand voice | (unchanged, internal docs are not customer-facing copy) |

## 07. Before and After

**Before**: "Our revolutionary AI analyzes your facial features to unlock your perfect style!"
**After**: "Stop guessing what actually suits you. Upload a photo and get real haircut, beard, color, and skincare advice, with the reason behind every suggestion."
**Why it works**: Leads with the payoff, confidence, not guessing. The mechanism is still there, in the second sentence, as support, not as the headline.

**Before**: "We use advanced facial landmark detection and measurement calibration to generate your personalized report."
**After**: "Upload a photo. We'll tell you what actually works for you, and show you why."
**Why it works**: Says what the person gets before how it happens. "Landmark detection" is true, but it isn't what anyone is actually asking for.

**Before**: "Your symmetry score is 73%, pretty good!"
**After**: *(this number is never shown, internal only; the UI instead says)* "Your features read with some natural asymmetry. A side part or a slightly asymmetric beard line can work with that."
**Why it works**: A bare score is a verdict with nowhere to go. The rewritten version is a finding paired with something to do.

**Before**: "You might have acne. See a dermatologist."
**After**: "Moderate visible texture and redness in the forehead area, consistent with visible blemishes. If breakouts are persistent or painful, a dermatologist can give a proper read. This is a general visual observation, not a diagnosis."
**Why it works**: Descriptive, not diagnostic, and still gives a clear next step.

**Before**: "Congrats! You're all set!"
**After**: "Your report's ready."
**Why it works**: Calm confidence instead of borrowed enthusiasm.

## 08. Things We Never Say

- Hollow hype: "revolutionary," "world-class," "game-changing," "cutting-edge," "unlock"
- A headline or opening line that leads with mechanism (measurement, landmarks, AI) instead of the payoff (confidence, stop guessing). This is the single most common way earlier drafts of this brand went wrong, and it does not happen again.
- Diagnostic claims on skin/health findings ("you have," "this is," any named condition)
- A number or score with no action attached ("your score is X")
- "Our AI/algorithm" as the subject of a sentence with no explanation of what it actually measured
- False urgency ("limited time," "don't miss out"). Nothing about a personal photo report should feel like a sales countdown.
- Apologizing for showing real findings. Never "sorry to say..." before a skin observation. State it plainly and move to what helps.
- An em dash. Anywhere. Ever.
