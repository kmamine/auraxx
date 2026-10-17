import { Camera, ListChecks, Ruler } from "@phosphor-icons/react/dist/ssr";
import Link from "next/link";

import { AnimatedStat } from "../components/AnimatedStat";
import { HeroAnalysis } from "../components/HeroAnalysis";
import { ScrollReveal } from "../components/ScrollReveal";
import { SiteFooter } from "../components/SiteFooter";

const faqs = [
  {
    q: "What does Auraxx actually do?",
    a: "Auraxx turns a photo into real haircut, beard, glasses, color, and skincare advice, and shows the exact measurement behind every suggestion, so you never have to just take its word for it.",
  },
  {
    q: "Is this a medical diagnosis?",
    a: "No. Skin and health-adjacent findings, like redness or texture, are described in plain language, not diagnosed. If something looks persistent or severe, the report says so and points you to a dermatologist, every time.",
  },
  {
    q: "Why does Auraxx show its reasoning instead of just a verdict?",
    a: "Because a score with no explanation asks you to take it on faith, and that's exactly what leaves people guessing. Every recommendation here traces back to the real measurement that produced it, so you can check it yourself instead of trusting a black box.",
  },
  {
    q: "What happens to my photo after I upload it?",
    a: "It's stored only as long as needed to generate your report, then deleted automatically, along with the facial measurement data extracted from it.",
  },
  {
    q: "Do I need to be 18 or older?",
    a: "Yes, no exceptions. Age is verified when you sign up, and checked again before every analysis.",
  },
  {
    q: "How is this different from other face analysis apps?",
    a: "Most face analysis tools give you a score with no explanation. Every recommendation here is checkable: expand \"Why?\" on any result and see the exact measurement that produced it.",
  },
  {
    q: "Can't I just ask ChatGPT what haircut suits me?",
    a: "You can, and plenty of people do, but a general chatbot is estimating from a description or a single image with no real measurement behind it. Auraxx extracts actual facial landmark geometry from your photo and calibrates its bands against real photos, then shows you the specific measurement each suggestion came from.",
  },
  {
    q: "Does Auraxx recommend glasses frames too, not just haircuts?",
    a: "Yes. Glasses frames are one of the five categories, alongside haircut, beard shape, color palette, and skincare, each traced back to the measurement that produced it.",
  },
  {
    q: "Does Auraxx tell me my color season or skin undertone?",
    a: "Yes. The color palette recommendation is based on your real skin undertone and hair color, not a generic warm or cool guess from a short quiz.",
  },
];

const faqJsonLd = {
  "@context": "https://schema.org",
  "@type": "FAQPage",
  mainEntity: faqs.map((item) => ({
    "@type": "Question",
    name: item.q,
    acceptedAnswer: {
      "@type": "Answer",
      text: item.a,
    },
  })),
};

export default function HomePage() {
  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(faqJsonLd) }}
      />

      <section className="hero">
        <HeroAnalysis>
          <h1>Stop guessing what actually suits you.</h1>
          <p className="lede">
            Upload a photo and get real haircut, beard, glasses, color, and skincare advice, with the reason
            attached.
          </p>
          <div className="ctas">
            <Link href="/signup">
              <button>Sign up free</button>
            </Link>
            <Link href="/login">
              <button className="secondary">Log in</button>
            </Link>
          </div>
        </HeroAnalysis>
      </section>

      <ScrollReveal>
        <section className="section">
          <h2>Two different people, two different answers</h2>
          <p className="lede">Nothing here is a template. What you get always follows what&rsquo;s actually in your photo.</p>
          <div className="example-grid">
            <div className="example-card">
              <div className="photo-frame">
                <img src="/brand/hero-redhead.jpg" alt="Illustrative example, color palette result" />
                <div className="scrim" />
              </div>
              <div className="body">
                <h3>Color palette</h3>
                <p className="muted">Warm-muted, golden autumn, based on skin undertone and hair color.</p>
                <div className="palette-swatches">
                  <div className="sw" style={{ background: "#C4934A" }} />
                  <div className="sw" style={{ background: "#B97A6E" }} />
                  <div className="sw" style={{ background: "#7A8C6E" }} />
                </div>
              </div>
            </div>
            <div className="example-card">
              <div className="photo-frame">
                <img src="/brand/hero-blonde.jpg" alt="Illustrative example, skincare routine result" />
                <div className="scrim" />
              </div>
              <div className="body">
                <h3>Skincare routine</h3>
                <p className="muted">No notable redness or texture detected. A light daily routine is enough.</p>
                <ul>
                  <li>Gentle cleanser, morning and night</li>
                  <li>SPF 30+ daily, reapplied if outdoors</li>
                  <li>Lightweight moisturizer, no exfoliant needed this cycle</li>
                </ul>
              </div>
            </div>
          </div>
          <p style={{ marginTop: "1.5rem" }}>
            <Link href="/example-report">See a full example report &rarr;</Link>
          </p>
        </section>
      </ScrollReveal>

      <ScrollReveal>
        <section className="section">
          <div className="calibration-strip">
            <div className="stat">
              <span className="value">
                <AnimatedStat value={150} />
              </span>
              <span className="label">real photos used to calibrate every measurement</span>
            </div>
            <div className="stat">
              <span className="value">
                <AnimatedStat value={100} suffix="%" />
              </span>
              <span className="label">of recommendations come with a reason you can check</span>
            </div>
            <div className="stat">
              <span className="value">
                <AnimatedStat value={18} suffix="+" />
              </span>
              <span className="label">verified at signup, checked again every time</span>
            </div>
          </div>
        </section>
      </ScrollReveal>

      <ScrollReveal>
        <section className="section">
          <h2>How it works</h2>
          <p className="lede">Three steps. Takes about two minutes.</p>
          <div className="principle-grid">
            <div className="principle">
              <div className="principle-icon">
                <Camera size={26} weight="duotone" />
              </div>
              <h3>Upload a photo</h3>
              <p>A clear, front-facing photo. Add a second angled photo if you want chin and profile measurements too.</p>
            </div>
            <div className="principle">
              <div className="principle-icon">
                <Ruler size={26} weight="duotone" />
              </div>
              <h3>We find what&rsquo;s actually there</h3>
              <p>Real facial landmark geometry and color analysis, not a generic AI guess.</p>
            </div>
            <div className="principle">
              <div className="principle-icon">
                <ListChecks size={26} weight="duotone" />
              </div>
              <h3>Get recommendations you can use</h3>
              <p>Haircut, beard shape, glasses, color palette, skincare. Each one traceable back to the measurement behind it.</p>
            </div>
          </div>
        </section>
      </ScrollReveal>

      <ScrollReveal>
        <section className="section" id="faq">
          <h2>Questions people actually ask</h2>
          <div className="faq-list">
            {faqs.map((item) => (
              <details className="faq-item" key={item.q}>
                <summary>{item.q}</summary>
                <p>{item.a}</p>
              </details>
            ))}
          </div>
        </section>
      </ScrollReveal>

      <ScrollReveal>
        <section className="closing-cta-band">
          <h2>Stop guessing. Start checking.</h2>
          <p className="lede">Upload a photo and see what Auraxx finds, with the reason attached.</p>
          <Link href="/signup">
            <button>Sign up free</button>
          </Link>
        </section>
      </ScrollReveal>

      <SiteFooter />
    </>
  );
}
