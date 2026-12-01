import { useRef, useState } from "react";
import { ArrowRight, Check, FileText, FileUp, LoaderCircle, LockKeyhole, RotateCcw, ShieldCheck, Sparkles, X } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { analyzeResume, getApiError } from "../services/api.js";

const MAX_FILE_SIZE = 5 * 1024 * 1024;
const ALLOWED_EXTENSIONS = [".pdf", ".docx"];

function validateFile(file) {
  const extension = file.name.toLowerCase().slice(file.name.lastIndexOf("."));
  if (!ALLOWED_EXTENSIONS.includes(extension)) return "Choose a PDF or DOCX file.";
  if (file.size > MAX_FILE_SIZE) return "Your file is too large. The limit is 5 MB.";
  if (file.size === 0) return "This file is empty. Choose another resume.";
  return "";
}

function formatSize(bytes) {
  return bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function UploadPage() {
  const inputRef = useRef(null);
  const navigate = useNavigate();
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function acceptFile(candidate) {
    setError("");
    if (!candidate) return;
    const validationError = validateFile(candidate);
    if (validationError) { setFile(null); setError(validationError); return; }
    setFile(candidate);
  }

  async function handleAnalyze() {
    if (!file || busy) return;
    setBusy(true);
    setError("");
    try {
      const analysis = await analyzeResume(file);
      navigate("/analysis", { state: { analysis } });
    } catch (requestError) {
      setError(getApiError(requestError));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="upload-page page-section">
      <div className="upload-heading"><span className="eyebrow"><Sparkles size={13} /> YOUR NEXT STEP STARTS HERE</span><h1>A fresh look at <span className="serif-accent">your resume.</span></h1><p>Upload your resume for a thoughtful breakdown of your skills, strengths, and possible next moves.</p></div>
      <div className="upload-card">
        <div className={`drop-zone ${dragging ? "drop-zone-active" : ""} ${file ? "drop-zone-has-file" : ""}`} onDragOver={(event) => { event.preventDefault(); setDragging(true); }} onDragLeave={() => setDragging(false)} onDrop={(event) => { event.preventDefault(); setDragging(false); acceptFile(event.dataTransfer.files[0]); }} onClick={() => !file && inputRef.current?.click()} onKeyDown={(event) => { if (!file && (event.key === "Enter" || event.key === " ")) inputRef.current?.click(); }} role={!file ? "button" : undefined} tabIndex={!file ? 0 : undefined} aria-label="Choose a PDF or DOCX resume, up to 5 MB">
          <input ref={inputRef} className="visually-hidden" type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" onChange={(event) => acceptFile(event.target.files?.[0])} />
          {file ? <div className="selected-file"><span className="file-icon"><FileText size={22} /></span><span className="file-meta"><b>{file.name}</b><small>{formatSize(file.size)} <span>·</span> Ready to analyze</small></span><span className="file-ready"><Check size={15} /></span><button type="button" className="remove-file" aria-label="Remove selected file" onClick={(event) => { event.stopPropagation(); setFile(null); setError(""); if (inputRef.current) inputRef.current.value = ""; }}><X size={17} /></button></div> : <><span className="upload-icon"><FileUp size={23} /></span><strong>Drop your resume right here</strong><span className="drop-subtitle">or <span className="browse-link">browse files</span> from your device</span><span className="file-types"><span>PDF</span><span>DOCX</span><i /> Up to 5 MB</span></>}
        </div>
        {error && <div role="alert" className="upload-error"><X size={15} /> {error}</div>}
        <div className="upload-consent"><ShieldCheck size={17} /><span>Your resume is handled securely and only used to generate your analysis.</span><LockKeyhole size={15} className="lock-subtle" /></div>
        <button className="button button-dark analyze-button" onClick={handleAnalyze} disabled={!file || busy}>{busy ? <><LoaderCircle size={17} className="spin" /> Analyzing your resume...</> : <>Analyze my resume <ArrowRight size={17} /></>}</button>
        {busy && <p className="processing-note">This can take a little while the first time while the AI model loads.</p>}
      </div>
      <div className="upload-footnote"><RotateCcw size={14} /> No resume yet? You can come back and upload one anytime.</div>
      <div className="upload-steps"><div><span className="step-number">01</span><b>Upload</b><small>PDF or DOCX format</small></div><span className="step-dash" /><div><span className="step-number">02</span><b>Understand</b><small>Skills and strengths</small></div><span className="step-dash" /><div><span className="step-number">03</span><b>Move forward</b><small>Ideas for your next step</small></div></div>
    </section>
  );
}