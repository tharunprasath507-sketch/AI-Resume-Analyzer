import { useEffect, useState } from "react";
import { Activity, ArrowRight, BriefcaseBusiness, Clock3, FileText, LoaderCircle, LogOut, Sparkles, Upload } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { fetchAnalysisHistory, fetchCurrentUser, getApiError, logout } from "../services/api.js";

export default function DashboardPage() {
  const [history, setHistory] = useState([]);
  const [user, setUser] = useState(null);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [logoutError, setLogoutError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    let active = true;
    fetchCurrentUser()
      .then((data) => { if (active) setUser(data); })
      .catch(() => { if (active) setUser(null); });
    fetchAnalysisHistory()
      .then((data) => { if (active) setHistory(Array.isArray(data) ? data : data.items || data.history || []); })
      .catch((requestError) => { if (active) setError(getApiError(requestError)); })
      .finally(() => { if (active) setBusy(false); });
    return () => { active = false; };
  }, []);

  async function handleLogout() {
    setLogoutError("");
    try {
      await logout();
      navigate("/login");
    } catch (requestError) {
      setLogoutError(getApiError(requestError));
    }
  }

  return (
    <section className="dashboard-page page-section">
      <div className="dashboard-greeting"><div><span className="eyebrow"><Sparkles size={13} /> YOUR WORKSPACE</span><h1>{user ? <>Welcome, <span className="serif-accent">{user.name.split(" ")[0]}.</span></> : <>A little more <span className="serif-accent">clarity.</span></>}</h1><p>Keep your resume insights and next steps together.</p></div><div className="dashboard-actions"><Link className="button button-dark" to="/upload"><Upload size={16} /> Analyze a resume</Link>{user && <button className="button button-outline" onClick={handleLogout}><LogOut size={15} /> Log out</button>}</div></div>
      {logoutError && <p role="alert" className="form-error">{logoutError}</p>}
      <div className="dashboard-stats">
        <article className="dashboard-stat-card"><span className="stat-icon stat-violet"><FileText size={18} /></span><span className="eyebrow">RESUME ANALYSES</span><strong>{busy ? "—" : history.length}</strong><small>Saved in your workspace</small></article>
        <article className="dashboard-stat-card"><span className="stat-icon stat-blue"><Activity size={18} /></span><span className="eyebrow">YOUR RECENT PROGRESS</span><strong>{history.length ? "In motion" : "Just beginning"}</strong><small>{history.length ? "Keep building on your insights" : "Your first insight is one upload away"}</small></article>
        <article className="dashboard-stat-card"><span className="stat-icon stat-peach"><BriefcaseBusiness size={18} /></span><span className="eyebrow">CAREER MATCHES</span><strong>{history.length ? "Explore" : "—"}</strong><small>Find roles that fit your skills</small></article>
      </div>
      <div className="history-card"><div className="history-header"><div><span className="eyebrow">YOUR JOURNEY</span><h2>Recent resume analyses</h2></div><Link className="inline-arrow" to="/upload">New analysis <ArrowRight size={15} /></Link></div>
        {busy ? <div className="history-loading"><LoaderCircle className="spin" size={18} /> Loading your history...</div> : error ? <div className="history-empty"><span className="empty-icon"><Clock3 size={22} /></span><h3>Your history couldn't load.</h3><p>{error}</p><button className="button button-outline" onClick={() => window.location.reload()}>Try again</button></div> : history.length ? <div className="history-list">{history.map((item, index) => <Link className="history-row" to={`/analysis/${item.id}`} key={item.id || index}><span className="history-file-icon"><FileText size={18} /></span><span className="history-file-name">{item.filename || item.file_name || "Resume analysis"}</span><span className="history-date">{item.created_at ? new Date(item.created_at).toLocaleDateString() : "Recently analyzed"}</span><span className="history-score">{item.score ?? item.resume_score ?? "—"}<small> / 100</small></span></Link>)}</div> : <div className="history-empty"><span className="empty-icon"><FileText size={22} /></span><h3>Your next step starts with one upload.</h3><p>Once you analyze a resume, your past insights will be easy to find here.</p><Link className="button button-outline" to="/upload">Upload your resume <ArrowRight size={15} /></Link></div>}
      </div>
    </section>
  );
}