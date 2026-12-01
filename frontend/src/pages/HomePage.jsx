import { ArrowDown, ArrowRight, ArrowUpRight, BarChart3, Check, FileSearch2, Fingerprint, Sparkles, Target, WandSparkles } from "lucide-react";
import { Link } from "react-router-dom";
import SectionHeading from "../components/SectionHeading.jsx";

const features = [
  { icon: FileSearch2, title: "Know what stands out", text: "See the skills and experience your resume communicates, clearly organized and easy to act on.", color: "lavender" },
  { icon: Target, title: "Find your next role", text: "Explore career paths matched to your experience, with the skills that can help you get there.", color: "peach" },
  { icon: BarChart3, title: "Improve with a plan", text: "Get a transparent resume score and practical, specific ideas for your next revision.", color: "mint" },
];

function ProductPreview() {
  return (
    <div className="preview-shell" aria-label="Illustration of the Careerly resume dashboard">
      <div className="preview-window">
        <div className="preview-topbar"><div className="window-dots"><i /><i /><i /></div><span>your career snapshot</span><span className="preview-status"><span /> Ready</span></div>
        <div className="preview-content">
          <div className="preview-greeting"><div><span className="preview-kicker">YOUR CAREER SNAPSHOT</span><h3>A clearer way forward.</h3></div><div className="avatar">J</div></div>
          <div className="preview-stats">
            <div className="preview-stat"><span>Resume score</span><strong>—<small> / 100</small></strong><div className="preview-line"><i /></div></div>
            <div className="preview-stat"><span>Skills identified</span><strong>—</strong><small>From your resume</small></div>
          </div>
          <div className="preview-lower">
            <div className="preview-card"><div className="preview-card-title">Career matches <ArrowUpRight size={15} /></div>
              <div className="role-line"><span className="role-icon role-purple">✳</span><div><b>Explore a role</b><small>Based on your skills</small></div><span className="role-dash">—</span></div>
              <div className="role-line"><span className="role-icon role-blue">⌘</span><div><b>Discover your fit</b><small>Find your next step</small></div><span className="role-dash">—</span></div>
            </div>
            <div className="preview-card skill-card"><div className="preview-card-title">Your strengths</div><div className="skill-placeholder"><Sparkles size={19} /><span>See your skills<br />at a glance</span></div></div>
          </div>
        </div>
      </div>
      <div className="floating-note"><span className="floating-icon"><Fingerprint size={16} /></span><span><b>Private by design</b><small>Your data stays yours</small></span><Check size={16} className="floating-check" /></div>
      <div className="preview-glow" />
    </div>
  );
}

export default function HomePage() {
  return (
    <>
      <section className="hero">
        <div className="hero-inner">
          <div className="hero-copy">
            <div className="hero-tag"><span className="tag-spark"><Sparkles size={14} /></span> A smarter start to your next chapter</div>
            <h1>Your experience.<br />Seen <span className="serif-accent">clearly.</span></h1>
            <p className="hero-description">Make your resume work harder. Get thoughtful, AI-powered insights into your skills, your strengths, and where you could go next.</p>
            <div className="hero-actions"><Link to="/upload" className="button button-dark">Analyze my resume <ArrowRight size={17} /></Link><a href="#how-it-works" className="text-link">See how it works <ArrowDown size={15} /></a></div>
            <div className="hero-trust"><span className="trust-check"><Check size={12} /></span> Free to explore <span className="trust-separator">·</span> No paid AI APIs <span className="trust-separator">·</span> Your data stays yours</div>
          </div>
          <ProductPreview />
        </div>
        <div className="hero-bottom"><span>MADE FOR YOUR NEXT MOVE</span><div className="hero-bottom-line" /><span className="hero-bottom-note">Less guessing. More direction.</span></div>
      </section>
      <section className="features-section" id="how-it-works">
        <div className="content-width">
          <SectionHeading centered eyebrow="A LITTLE MORE CLARITY" title={<>Your resume, with a <span className="serif-accent">fresh perspective.</span></>} description="A practical toolkit to understand your resume today and make your next move with confidence." />
          <div className="feature-grid">{features.map(({ icon: Icon, title, text, color }, index) => (
            <article className="feature-card" key={title}><div className={`feature-icon ${color}`}><Icon size={21} /></div><span className="feature-number">0{index + 1}</span><h3>{title}</h3><p>{text}</p><Link to="/upload" className="feature-link">Explore <ArrowUpRight size={15} /></Link></article>
          ))}</div>
        </div>
      </section>
      <section className="privacy-section">
        <div className="privacy-inner"><div className="privacy-icon"><WandSparkles size={22} /></div><div><span className="eyebrow">YOUR CAREER, YOUR CALL</span><h2>Helpful insight. <span className="serif-accent">No black box.</span></h2></div><p>Every score and suggestion is designed to be understandable and useful. Your resume deserves more than a mystery number.</p><Link to="/upload" className="button button-light">Take a look <ArrowRight size={16} /></Link></div>
      </section>
    </>
  );
}