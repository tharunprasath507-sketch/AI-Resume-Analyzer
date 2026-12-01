import { useState } from "react";
import { ArrowLeft, ArrowRight, BriefcaseBusiness, Eye, EyeOff, LockKeyhole, Mail, Sparkles } from "lucide-react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { authenticate, getApiError } from "../services/api.js";

export default function AuthPage() {
  const isRegister = useLocation().pathname === "/register";
  const navigate = useNavigate();
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const name = String(form.get("name") || "").trim();
    const email = String(form.get("email") || "").trim();
    const password = String(form.get("password") || "");
    if (isRegister && password.length < 8) { setError("Use at least 8 characters for your password."); return; }
    setBusy(true);
    setError("");
    try {
      await authenticate({ ...(isRegister ? { name } : {}), email, password }, isRegister ? "register" : "login");
      navigate("/dashboard");
    } catch (requestError) {
      setError(getApiError(requestError));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="auth-page"><div className="auth-backdrop" /><div className="auth-card">
      <Link to="/" className="back-link"><ArrowLeft size={15} /> Back home</Link>
      <div className="auth-mark"><BriefcaseBusiness size={21} /></div>
      <span className="eyebrow">{isRegister ? "A FRESH START" : "WELCOME BACK"}</span>
      <h1>{isRegister ? "Make room for what's next." : "Good to see you again."}</h1>
      <p className="auth-subtitle">{isRegister ? "Create your account to keep your career journey in one place." : "Sign in to pick up where you left off."}</p>
      <form className="auth-form" onSubmit={handleSubmit}>
        {isRegister && <label className="field-label">Your name<div className="input-wrap"><input name="name" autoComplete="name" placeholder="Jordan Lee" required maxLength={100} /></div></label>}
        <label className="field-label">Email address<div className="input-wrap"><Mail size={17} /><input type="email" name="email" autoComplete="email" placeholder="you@example.com" required /></div></label>
        <label className="field-label">Password<div className="input-wrap"><LockKeyhole size={17} /><input type={showPassword ? "text" : "password"} name="password" autoComplete={isRegister ? "new-password" : "current-password"} placeholder={isRegister ? "At least 8 characters" : "Enter your password"} required minLength={isRegister ? 8 : undefined} /><button type="button" className="password-toggle" onClick={() => setShowPassword((show) => !show)} aria-label={showPassword ? "Hide password" : "Show password"}>{showPassword ? <EyeOff size={17} /> : <Eye size={17} />}</button></div></label>
        {error && <div role="alert" className="form-error">{error}</div>}
        <button className="button button-dark auth-submit" disabled={busy}>{busy ? "One moment..." : isRegister ? "Create my account" : "Sign in"} {!busy && <ArrowRight size={16} />}</button>
      </form>
      <div className="auth-divider"><span /> or <span /></div>
      <p className="auth-switch">{isRegister ? "Already have an account?" : "New to Careerly?"} <Link to={isRegister ? "/login" : "/register"}>{isRegister ? "Log in" : "Create an account"}</Link></p>
      <div className="auth-privacy"><Sparkles size={14} /> Your password is sent securely to the Careerly service.</div>
    </div><div className="auth-side-note"><span>“</span>Clarity is a career advantage.</div></section>
  );
}