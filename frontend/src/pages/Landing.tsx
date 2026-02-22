import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'

/* ------------------------------------------------------------------ */
/*  Scroll reveal                                                      */
/* ------------------------------------------------------------------ */
function useReveal() {
  const ref = useRef<HTMLDivElement>(null)
  const [visible, setVisible] = useState(false)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const obs = new IntersectionObserver(
      ([e]) => { if (e.isIntersecting) { setVisible(true); obs.disconnect() } },
      { threshold: 0.12 },
    )
    obs.observe(el)
    return () => obs.disconnect()
  }, [])
  return { ref, visible }
}

function Reveal({ children, className = '', delay = 0 }: { children: React.ReactNode; className?: string; delay?: number }) {
  const { ref, visible } = useReveal()
  return (
    <div
      ref={ref}
      className={className}
      style={{
        transition: `opacity 0.7s ease ${delay}ms, transform 0.7s ease ${delay}ms`,
        opacity: visible ? 1 : 0,
        transform: visible ? 'translateY(0)' : 'translateY(24px)',
      }}
    >
      {children}
    </div>
  )
}

/* ------------------------------------------------------------------ */
/*  FAQ                                                                */
/* ------------------------------------------------------------------ */
function FAQ({ q, a }: { q: string; a: string }) {
  const [open, setOpen] = useState(false)
  return (
    <div
      className="border-b border-black/8 last:border-0"
      onClick={() => setOpen(!open)}
      role="button"
      tabIndex={0}
      onKeyDown={e => e.key === 'Enter' && setOpen(!open)}
    >
      <div className="flex justify-between items-center py-5 cursor-pointer group">
        <span className="text-[#1a1a1a] font-medium pr-4 text-[15px]">{q}</span>
        <span
          className="text-black/30 text-xl shrink-0 transition-transform duration-300 select-none"
          style={{ transform: open ? 'rotate(45deg)' : 'rotate(0deg)' }}
        >+</span>
      </div>
      <div
        className="overflow-hidden transition-all duration-300"
        style={{ maxHeight: open ? '200px' : '0', opacity: open ? 1 : 0 }}
      >
        <p className="pb-5 text-black/50 text-[14px] leading-relaxed">{a}</p>
      </div>
    </div>
  )
}

/* ------------------------------------------------------------------ */
/*  Animated agent cubes                                               */
/* ------------------------------------------------------------------ */
const AGENTS = [
  { name: 'Plan', letter: 'P' },
  { name: 'Research', letter: 'R' },
  { name: 'Resume', letter: 'Re' },
  { name: 'Letter', letter: 'CL' },
  { name: 'Answer', letter: 'A' },
  { name: 'Synth', letter: 'S' },
]

function AgentCubes() {
  const [active, setActive] = useState(0)
  useEffect(() => {
    const t = setInterval(() => setActive(i => (i + 1) % AGENTS.length), 2000)
    return () => clearInterval(t)
  }, [])

  return (
    <div className="flex items-end justify-center gap-3 sm:gap-4 mb-14">
      {AGENTS.map((a, i) => {
        const isActive = i === active
        return (
          <div key={a.name} className="flex flex-col items-center">
            <div
              className="relative transition-all duration-500"
              style={{
                width: 52,
                height: 52,
                transform: isActive ? 'translateY(-8px) scale(1.1)' : 'translateY(0) scale(1)',
              }}
            >
              <div
                className="absolute inset-0 rounded-lg flex items-center justify-center font-bold text-sm transition-all duration-500"
                style={{
                  background: isActive ? '#E8503A' : '#f5f5f5',
                  color: isActive ? 'white' : '#999',
                  boxShadow: isActive
                    ? '4px 4px 0px #c4382a, 8px 8px 20px rgba(232,80,58,0.2)'
                    : '3px 3px 0px #e5e5e5',
                }}
              >
                {a.letter}
              </div>
            </div>
            <span
              className="mt-3 text-[11px] font-medium tracking-wide uppercase transition-colors duration-300"
              style={{ color: isActive ? '#E8503A' : '#bbb' }}
            >
              {a.name}
            </span>
          </div>
        )
      })}
    </div>
  )
}

/* ================================================================== */
/*  Landing page                                                       */
/* ================================================================== */
export default function Landing() {
  const [scrolled, setScrolled] = useState(false)
  useEffect(() => {
    const h = () => setScrolled(window.scrollY > 40)
    window.addEventListener('scroll', h, { passive: true })
    return () => window.removeEventListener('scroll', h)
  }, [])

  const accent = '#E8503A'

  return (
    <div
      className="min-h-screen"
      style={{
        fontFamily: "'DM Sans', sans-serif",
        background: '#fafafa',
        color: '#1a1a1a',
      }}
    >
      {/* Grid texture */}
      <div className="fixed inset-0 pointer-events-none z-0" style={{
        backgroundImage: 'linear-gradient(rgba(0,0,0,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(0,0,0,0.03) 1px, transparent 1px)',
        backgroundSize: '120px 120px',
      }} />

      {/* Nav */}
      <nav
        className="fixed top-0 inset-x-0 z-50 transition-all duration-300 px-6 md:px-10 lg:px-16"
        style={{
          background: scrolled ? 'rgba(250,250,250,0.9)' : 'transparent',
          backdropFilter: scrolled ? 'blur(12px)' : 'none',
          borderBottom: scrolled ? '1px solid rgba(0,0,0,0.06)' : '1px solid transparent',
        }}
      >
        <div className="max-w-6xl mx-auto flex items-center justify-between h-16">
          <div className="flex items-center gap-3">
            <div
              className="w-8 h-8 rounded flex items-center justify-center text-xs font-bold text-white"
              style={{ background: accent }}
            >A</div>
            <span className="text-[15px] font-semibold tracking-tight" style={{ fontFamily: "'Syne', sans-serif" }}>
              Aperio
            </span>
          </div>
          <div className="hidden md:flex items-center gap-8 text-[13px] text-black/50">
            <a href="#features" className="hover:text-black transition-colors">Features</a>
            <a href="#how-it-works" className="hover:text-black transition-colors">How it works</a>
            <a href="#faq" className="hover:text-black transition-colors">FAQ</a>
          </div>
          <Link
            to="/dashboard"
            className="text-[13px] font-medium px-5 py-2 rounded text-white transition-colors hover:opacity-90"
            style={{ background: accent }}
          >
            Open App
          </Link>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative pt-36 pb-16 md:pt-48 md:pb-24 px-6 md:px-10 lg:px-16 text-center">
        <div className="max-w-4xl mx-auto relative z-10">
          <Reveal>
            <div className="flex justify-center mb-12">
              <span className="inline-flex items-center gap-2.5 text-[13px] px-5 py-2.5 rounded-full border border-black/8 bg-white text-black/60 shadow-sm">
                <span
                  className="w-5 h-5 rounded flex items-center justify-center text-[9px] font-bold text-white"
                  style={{ background: accent }}
                >A</span>
                Now with parallel agent execution
                <span className="text-black/30 ml-1">&rsaquo;</span>
              </span>
            </div>
          </Reveal>

          <Reveal delay={100}>
            <AgentCubes />
          </Reveal>

          <Reveal delay={200}>
            <h1
              className="font-bold tracking-tight leading-[1.08] mb-6"
              style={{
                fontFamily: "'Syne', sans-serif",
                fontSize: 'clamp(2.75rem, 7vw, 5.5rem)',
                letterSpacing: '-0.03em',
              }}
            >
              We help you<br />land the job.
            </h1>
          </Reveal>

          <Reveal delay={300}>
            <p className="text-black/45 max-w-xl mx-auto mb-10 text-lg md:text-[20px] leading-relaxed">
              Autonomously tailor, review, and submit job applications with six AI agents working in concert.
            </p>
          </Reveal>

          <Reveal delay={400}>
            <div className="flex justify-center gap-4 mb-5">
              <Link
                to="/dashboard"
                className="px-8 py-4 rounded text-white font-semibold text-[15px] transition-all hover:opacity-90 hover:-translate-y-0.5"
                style={{ background: accent }}
              >
                Try for free
              </Link>
              <a
                href="#how-it-works"
                className="px-8 py-4 rounded border border-black/15 text-[15px] font-medium text-black/70 hover:border-black/30 hover:text-black transition-all"
              >
                See how it works
              </a>
            </div>
            <p className="text-[13px] text-black/35">No account required. Runs locally on your machine.</p>
          </Reveal>
        </div>
      </section>

      {/* Problem */}
      <section className="relative z-10 px-6 md:px-10 lg:px-16 py-24 md:py-32">
        <div className="max-w-5xl mx-auto">
          <Reveal>
            <p className="text-[12px] font-semibold tracking-[0.2em] uppercase mb-4" style={{ color: accent }}>The problem</p>
            <h2
              className="font-bold mb-16 leading-tight"
              style={{ fontFamily: "'Syne', sans-serif", fontSize: 'clamp(1.75rem, 3.5vw, 2.75rem)', letterSpacing: '-0.02em' }}
            >
              Applying for jobs is broken.
            </h2>
          </Reveal>
          <div className="grid md:grid-cols-3 gap-8 md:gap-12">
            {[
              { num: '45m', label: 'per application', desc: 'Tailoring resumes, writing cover letters, filling the same forms. Your time goes to applying, not preparing.' },
              { num: '70%', label: 'filtered by ATS', desc: 'Generic resumes get caught by automated filters before a human ever sees your name.' },
              { num: '50+', label: 'apps to one offer', desc: 'After dozens of applications, quality drops. The best opportunities get your worst effort.' },
            ].map((p, i) => (
              <Reveal key={p.num} delay={i * 100}>
                <div>
                  <span className="block text-4xl font-bold mb-1" style={{ fontFamily: "'Syne', sans-serif", color: accent }}>{p.num}</span>
                  <span className="block text-[13px] text-black/40 mb-4 uppercase tracking-wide font-medium">{p.label}</span>
                  <p className="text-[14px] text-black/50 leading-relaxed">{p.desc}</p>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="relative z-10 px-6 md:px-10 lg:px-16 py-24 md:py-32 bg-white">
        <div className="max-w-5xl mx-auto">
          <Reveal>
            <p className="text-[12px] font-semibold tracking-[0.2em] uppercase mb-4" style={{ color: accent }}>Features</p>
            <h2
              className="font-bold mb-16 leading-tight"
              style={{ fontFamily: "'Syne', sans-serif", fontSize: 'clamp(1.75rem, 3.5vw, 2.75rem)', letterSpacing: '-0.02em' }}
            >
              Six agents. One click.
            </h2>
          </Reveal>
          <div className="grid md:grid-cols-2 gap-x-16 gap-y-14">
            {[
              { title: 'AI-tailored materials', desc: 'Every resume, cover letter, and screening answer is custom-built for the specific role, company, and job description.' },
              { title: 'Confidence-gated review', desc: 'Nothing ships without your approval. Low-confidence fields are flagged so you know exactly where to intervene.' },
              { title: 'Autonomous ATS navigation', desc: 'Playwright-powered automation fills forms, uploads docs, and submits across Workday, Greenhouse, Lever, and more.' },
              { title: 'Live application tracking', desc: 'Background agents poll candidate portals and update your dashboard with real-time status changes.' },
            ].map((f, i) => (
              <Reveal key={f.title} delay={i * 80}>
                <div className="group">
                  <div className="flex items-start gap-4">
                    <div
                      className="w-2 h-2 rounded-full mt-2.5 shrink-0 transition-transform duration-300 group-hover:scale-150"
                      style={{ background: accent }}
                    />
                    <div>
                      <h3 className="font-semibold text-[16px] mb-2">{f.title}</h3>
                      <p className="text-[14px] text-black/45 leading-relaxed">{f.desc}</p>
                    </div>
                  </div>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="relative z-10 px-6 md:px-10 lg:px-16 py-24 md:py-32">
        <div className="max-w-5xl mx-auto">
          <Reveal>
            <p className="text-[12px] font-semibold tracking-[0.2em] uppercase mb-4" style={{ color: accent }}>How it works</p>
            <h2
              className="font-bold mb-16 leading-tight"
              style={{ fontFamily: "'Syne', sans-serif", fontSize: 'clamp(1.75rem, 3.5vw, 2.75rem)', letterSpacing: '-0.02em' }}
            >
              Three steps. Two minutes.
            </h2>
          </Reveal>
          <div className="grid md:grid-cols-3 gap-12">
            {[
              { step: '1', title: 'Paste the URL', desc: 'Drop any job posting link. The Planning Agent analyzes the description, requirements, and company.' },
              { step: '2', title: 'Review the output', desc: 'Three agents run in parallel. Synthesis assembles everything with confidence scores. You review and edit.' },
              { step: '3', title: 'Approve & submit', desc: 'Hit submit. Aperio navigates the ATS, fills every field, uploads your docs, and applies.' },
            ].map((s, i) => (
              <Reveal key={s.step} delay={i * 120}>
                <div>
                  <span
                    className="inline-flex items-center justify-center w-10 h-10 rounded-full text-[14px] font-bold mb-5 border-2"
                    style={{ borderColor: accent, color: accent }}
                  >{s.step}</span>
                  <h3 className="font-semibold text-[16px] mb-2">{s.title}</h3>
                  <p className="text-[14px] text-black/45 leading-relaxed">{s.desc}</p>
                </div>
              </Reveal>
            ))}
          </div>
          <Reveal delay={400}>
            <p className="text-[14px] text-black/35 mt-14 text-center">
              That's it. Your application is live — and Aperio starts tracking it automatically.
            </p>
          </Reveal>
        </div>
      </section>

      {/* Testimonials */}
      <section className="relative z-10 px-6 md:px-10 lg:px-16 py-24 md:py-32 bg-white">
        <div className="max-w-4xl mx-auto">
          <div className="grid md:grid-cols-2 gap-8">
            {[
              { quote: 'Went from 45 minutes per application to under 2. The confidence scoring means I know exactly what to fix.', name: 'Sarah Chen', role: 'Software Engineer' },
              { quote: '30 applications in one weekend. 8 first-round interviews. Every single one was tailored to the role.', name: 'Marcus Rivera', role: 'Product Manager' },
            ].map((t, i) => (
              <Reveal key={t.name} delay={i * 100}>
                <div className="border border-black/6 rounded-lg p-8">
                  <p className="text-[15px] text-black/70 leading-relaxed mb-6">"{t.quote}"</p>
                  <div className="flex items-center gap-3">
                    <div
                      className="w-8 h-8 rounded-full flex items-center justify-center text-[11px] font-bold text-white"
                      style={{ background: accent }}
                    >{t.name[0]}</div>
                    <div>
                      <span className="font-medium text-[13px]">{t.name}</span>
                      <span className="text-black/35 text-[13px] ml-2">{t.role}</span>
                    </div>
                  </div>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section id="faq" className="relative z-10 px-6 md:px-10 lg:px-16 py-24 md:py-32">
        <div className="max-w-2xl mx-auto">
          <Reveal>
            <p className="text-[12px] font-semibold tracking-[0.2em] uppercase mb-4" style={{ color: accent }}>FAQ</p>
            <h2
              className="font-bold mb-12 leading-tight"
              style={{ fontFamily: "'Syne', sans-serif", fontSize: 'clamp(1.75rem, 3.5vw, 2.75rem)', letterSpacing: '-0.02em' }}
            >
              Common questions.
            </h2>
          </Reveal>
          <Reveal delay={100}>
            <div>
              <FAQ q="Does Aperio actually submit applications?" a="Yes. The ATS Navigator uses Playwright to fill forms, upload documents, and submit on Workday, Greenhouse, Lever, and more. You always review and approve first." />
              <FAQ q="What if the AI gets something wrong?" a="Every field gets a confidence score. Low-confidence fields are flagged red and require your input before submission. You're always the final checkpoint." />
              <FAQ q="Is my data stored locally?" a="Completely. Aperio runs as a local server on your machine. Your data never leaves your computer. The only external calls are to the LLM API." />
              <FAQ q="Which ATS platforms are supported?" a="Workday, Greenhouse, Lever, and a generic adapter for standard web forms. More adapters are added continuously." />
              <FAQ q="Do I need an API key?" a="Yes, you'll need an OpenAI API key for the AI agents. Set it in the Settings page after launching." />
            </div>
          </Reveal>
        </div>
      </section>

      {/* Final CTA */}
      <section className="relative z-10 px-6 md:px-10 lg:px-16 py-24 md:py-32 bg-white text-center">
        <div className="max-w-3xl mx-auto">
          <Reveal>
            <h2
              className="font-bold mb-6 leading-tight"
              style={{ fontFamily: "'Syne', sans-serif", fontSize: 'clamp(2rem, 4.5vw, 3.5rem)', letterSpacing: '-0.03em' }}
            >
              Stop applying manually.
            </h2>
            <p className="text-black/40 mb-10 text-lg">
              Set up your profile once. Let Aperio handle the rest.
            </p>
            <div className="flex justify-center gap-4 mb-4">
              <Link
                to="/dashboard"
                className="px-10 py-4 rounded text-white font-semibold text-[15px] transition-all hover:opacity-90 hover:-translate-y-0.5"
                style={{ background: accent }}
              >
                Get started free
              </Link>
            </div>
            <p className="text-[13px] text-black/30">Runs locally. No account needed. Your data stays yours.</p>
          </Reveal>
        </div>
      </section>

      {/* Footer */}
      <footer className="relative z-10 px-6 md:px-10 lg:px-16 py-8 border-t border-black/6">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2.5">
            <div
              className="w-6 h-6 rounded flex items-center justify-center text-[9px] font-bold text-white"
              style={{ background: accent }}
            >A</div>
            <span className="text-[13px] font-semibold tracking-tight" style={{ fontFamily: "'Syne', sans-serif" }}>Aperio</span>
          </div>
          <span className="text-[12px] text-black/30">
            Built with FastAPI, LangGraph & React.
          </span>
        </div>
      </footer>
    </div>
  )
}
