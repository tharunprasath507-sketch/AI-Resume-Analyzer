import { useEffect, useState } from "react";
import { ArrowRight, Compass, Lightbulb, LoaderCircle, Sparkles, Target } from "lucide-react";
import { Link, useLocation } from "react-router-dom";
import { fetchRecommendations, getApiError } from "../services/api.js";

export default function RecommendationsPage() {
  const location = useLocation();
  const [roles, setRoles] = useState(location.state?.recommendations || []);
  const [busy, setBusy] = useState(!location.state?.recommendations);
  const [error, setError] = useState("");

  useEffect(() => {
    if (location.state?.recommendations) return undefined;
    let active = true;
    fetchRecommendations()
      .then((data) => { if (active) setRoles(data.roles || []); })
      .catch((requestError) => { if (active) setError(getApiError(requestError)); })
      .finally(() => { if (active) setBusy(false); });
    return () => { active = false; };
  }, [location.state]);

  return (
    <section className="recommendations-page page-section">
      <div className="recommendations-heading"><span className="eyebrow"><Sparkles size={13} /> YOUR NEXT CHAPTER</span><h1>Where could your skills <span className="serif-accent">take you?</span></h1><p>Explore career directions that connect with what you already know—and what you could learn next.</p></div>
      {busy ? <div className="recommendations-empty"><LoaderCircle size={23} className="spin" /><p>Finding your saved career matches...</p></div> : error && !roles.length ? <div className="recommendations-empty"><span className="empty-icon"><Compass size={23} /></span><span className="eyebrow">YOUR CAREER MAP</span><h2>Your saved matches couldn't load.</h2><p>{error}</p><Link to="/login" className="button button-outline">Sign in to your account</Link></div> : roles.length ? <div className="recommendation-grid">{roles.map((role, index) => (
        <article className="recommendation-card" key={role.title || role.role || index}>
          <div className="recommendation-card-top"><span className="role-number">0{index + 1}</span><span className="match-pill"><Target size={14} /> {role.match_percentage ?? role.match ?? "—"}% match</span></div>
          <h2>{role.title || role.role}</h2><p>{role.description || "A potential direction based on your experience."}</p>
          <div className="recommendation-detail"><span className="eyebrow">SKILLS YOU HAVE</span><div className="skill-tags">{(role.matched_skills || []).map((skill) => <span className="skill-tag" key={skill}>{skill}</span>)}</div></div>
          <div className="recommendation-detail"><span className="eyebrow">SKILLS TO EXPLORE</span><div className="skill-tags">{(role.missing_skills || role.skills_to_learn || []).map((skill) => <span className="skill-tag skill-tag-muted" key={skill}>{skill}</span>)}</div></div>
        </article>
      ))}</div> : <div className="recommendations-empty"><span className="empty-icon"><Compass size={23} /></span><span className="eyebrow">YOUR CAREER MAP</span><h2>Your next role starts with your story.</h2><p>Analyze your resume to see career matches based on your real skills and experience. No guesses, just useful directions.</p><Link to="/upload" className="button button-dark">Analyze my resume <ArrowRight size={16} /></Link></div>}
      <div className="learning-note"><span className="learning-note-icon"><Lightbulb size={19} /></span><div><b>Career paths are possibilities, not prescriptions.</b><p>Use these ideas as a starting point for your own research and conversations.</p></div></div>
    </section>
  );
}