import { useEffect, useState } from "react";
import { ArrowLeft, ArrowRight, CheckCircle2, FileText, Lightbulb, Sparkles, Target } from "lucide-react";
import { Link, useLocation, useParams } from "react-router-dom";
import { Cell, Pie, PieChart, ResponsiveContainer } from "recharts";
import { fetchSavedAnalysis, getApiError } from "../services/api.js";

function ScoreRing({ score }) {
  const value = Number.isFinite(Number(score)) ? Math.max(0, Math.min(100, Number(score))) : 0;
  const data = [{ value }, { value: 100 - value }];
  return <div className="score-ring-wrap"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={data} dataKey="value" startAngle={90} endAngle={-270} innerRadius="76%" outerRadius="94%" stroke="none"><Cell fill="#7355e8" /><Cell fill="#eeecf5" /></Pie></PieChart></ResponsiveContainer><div className="score-ring-label"><strong>{value}</strong><span>out of 100</span></div></div>;
}

export default function AnalysisPage() {
  const location = useLocation();
  const { analysisId } = useParams();
  const [analysis, setAnalysis] = useState(location.state?.analysis || null);
  const [loading, setLoading] = useState(Boolean(analysisId && !location.state?.analysis));
  const [error, setError] = useState("");

  useEffect(() => {
    if (location.state?.analysis) {
      setAnalysis(location.state.analysis);
      setError("");
      setLoading(false);
      return undefined;
    }
    if (!analysisId) {
      setAnalysis(null);
      setLoading(false);
      return undefined;
    }
    let active = true;
    setLoading(true);
    fetchSavedAnalysis(analysisId)
      .then((data) => { if (active) setAnalysis(data); })
      .catch((requestError) => { if (active) setError(getApiError(requestError)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [analysisId, location.state]);

  if (loading) return <section className="empty-state page-section"><span className="empty-icon"><FileText size={24} /></span><p>Loading your saved analysis...</p></section>;
  if (error) return <section className="empty-state page-section"><span className="empty-icon"><FileText size={24} /></span><span className="eyebrow">ANALYSIS UNAVAILABLE</span><h1>We couldn't load this analysis.</h1><p>{error}</p><Link className="button button-outline" to="/login">Sign in to your account</Link></section>;
  if (!analysis) return <section className="empty-state page-section"><span className="empty-icon"><FileText size={24} /></span><span className="eyebrow">NO ANALYSIS YET</span><h1>Your insights will appear here.</h1><p>Upload a resume to get a real analysis. We never fill this page with sample or made-up results.</p><Link className="button button-dark" to="/upload">Upload my resume <ArrowRight size={16} /></Link></section>;

  const score = analysis.score ?? analysis.resume_score ?? 0;
  const skills = analysis.skills ?? [];
  const education = analysis.education ?? [];
  const experience = analysis.experience ?? [];
  const missingSkills = analysis.missing_skills ?? [];
  const suggestions = analysis.suggestions ?? analysis.improvement_suggestions ?? [];
  const display = (item, keys) => typeof item === "string" ? item : keys.map((key) => item?.[key]).find(Boolean) || JSON.stringify(item);

  return (
    <section className="results-page page-section">
      <Link to="/upload" className="back-link"><ArrowLeft size={15} /> Analyze another resume</Link>
      <div className="results-heading"><div><span className="eyebrow"><Sparkles size={13} /> YOUR RESUME BREAKDOWN</span><h1>Here's what we <span className="serif-accent">found.</span></h1><p>A starting point for your next career move.</p></div><span className="analyzed-badge"><CheckCircle2 size={15} /> Analysis complete</span></div>
      <div className="results-grid">
        <article className="result-card score-card"><div className="result-card-heading"><div><span className="eyebrow">OVERALL SCORE</span><h2>Your resume snapshot</h2></div><span className="metric-icon purple-icon"><Target size={18} /></span></div><div className="score-summary"><ScoreRing score={score} /><div><h3>{analysis.score_label || "A starting point"}</h3><p>{analysis.score_explanation || "Use these insights to decide what to strengthen next."}</p></div></div>{analysis.score_breakdown?.length > 0 && <div className="score-breakdown">{analysis.score_breakdown.map((item) => <div className="score-breakdown-row" key={item.label}><div className="score-breakdown-label"><span>{item.label}</span><b>{item.points}/{item.max_points}</b></div><div className="score-progress"><span style={{ width: `${item.max_points ? Math.min(100, (item.points / item.max_points) * 100) : 0}%` }} /></div><small>{item.explanation}</small></div>)}</div>}</article>
        <article className="result-card"><div className="result-card-heading"><div><span className="eyebrow">WHAT YOU BRING</span><h2>Skills we spotted</h2></div><span className="count-pill">{skills.length} skills</span></div><div className="skill-tags">{skills.map((item) => <span className="skill-tag" key={display(item, ["name", "skill"])}>{display(item, ["name", "skill"])}</span>)}</div>{!skills.length && <p className="empty-inline">No skills were identified in this document.</p>}</article>
        <article className="result-card"><div className="result-card-heading"><div><span className="eyebrow">YOUR BACKGROUND</span><h2>Experience</h2></div><span className="metric-icon blue-icon"><FileText size={18} /></span></div><ul className="detail-list">{experience.map((item, index) => <li key={index}><span className="list-dot" /><span>{display(item, ["title", "role", "description"])}</span></li>)}</ul>{!experience.length && <p className="empty-inline">No experience details were identified.</p>}</article>
        <article className="result-card"><div className="result-card-heading"><div><span className="eyebrow">LEARNING & GROWTH</span><h2>Education</h2></div><span className="metric-icon peach-icon"><Lightbulb size={18} /></span></div><ul className="detail-list">{education.map((item, index) => <li key={index}><span className="list-dot list-dot-peach" /><span>{display(item, ["degree", "institution", "description"])}</span></li>)}</ul>{!education.length && <p className="empty-inline">No education details were identified.</p>}</article>
        <article className="result-card suggestions-card"><div className="result-card-heading"><div><span className="eyebrow">SMALL STEPS, REAL PROGRESS</span><h2>Ways to strengthen your resume</h2></div></div><ul className="suggestion-list">{suggestions.map((item, index) => <li key={index}><span className="suggestion-check"><CheckCircle2 size={16} /></span>{display(item, ["text", "description"])}</li>)}</ul>{!suggestions.length && <p className="empty-inline">Suggestions will appear when provided by the analysis.</p>}</article>
        <article className="result-card missing-card"><div className="result-card-heading"><div><span className="eyebrow">POSSIBLE GROWTH AREAS</span><h2>Skills to explore</h2></div></div><div className="skill-tags">{missingSkills.map((item) => <span className="skill-tag skill-tag-muted" key={display(item, ["name", "skill"])}>{display(item, ["name", "skill"])}</span>)}</div>{!missingSkills.length && <p className="empty-inline">No missing skills were reported.</p>}<Link className="inline-arrow" to="/recommendations">See career matches <ArrowRight size={15} /></Link></article>
      </div>
      <div className="results-next"><span><Sparkles size={17} /> A resume is a starting point, not the whole story.</span><Link className="button button-dark" to="/recommendations" state={{ recommendations: analysis.recommendations }}>Explore career matches <ArrowRight size={16} /></Link></div>
    </section>
  );
}