import { useEffect, useState } from "react";
import { BriefcaseBusiness, FileText, MessageSquare, LogOut, Upload, Send, Trash2, Sparkles, Users, Target } from "lucide-react";
import api from "./api";

function Auth({ onLogin }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });
  async function submit(e) {
    e.preventDefault(); setError(""); setBusy(true);
    try {
      if (mode === "register") {
        await api.post("/auth/register", form);
      }
      const body = new URLSearchParams();
      body.append("username", form.username); body.append("password", form.password);
      const result = await api.post("/auth/login", body, { headers: { "Content-Type": "application/x-www-form-urlencoded" } });
      localStorage.setItem("access_token", result.data.access_token);
      const me = await api.get("/auth/me"); onLogin(me.data);
    } catch (err) { setError(err.response?.data?.detail || "Could not authenticate. Check the API server."); }
    finally { setBusy(false); }
  }
  return <div className="auth-wrap"><div className="auth-card">
    <div className="brand-mark"><Sparkles /></div><p className="eyebrow">CAREER COPILOT</p>
    <h1>{mode === "login" ? "Welcome back" : "Create your account"}</h1>
    <p className="muted">Your AI-powered job search workspace.</p>
    <form onSubmit={submit}>
      <label>Username<input name="username" value={form.username} onChange={update} required minLength="3" /></label>
      {mode === "register" && <label>Email<input type="email" name="email" value={form.email} onChange={update} required /></label>}
      <label>Password<input type="password" name="password" value={form.password} onChange={update} required minLength="8" /></label>
      {error && <div className="error">{error}</div>}
      <button className="primary full" disabled={busy}>{busy ? "Please wait..." : mode === "login" ? "Sign in" : "Create account"}</button>
    </form>
    <button className="link-button" onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}>
      {mode === "login" ? "New here? Create an account" : "Already registered? Sign in"}
    </button>
  </div></div>;
}

export default function App() {
  const [user, setUser] = useState(null);
  const [tab, setTab] = useState("overview");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const [docs, setDocs] = useState([]);
  const [chatInput, setChatInput] = useState("");
  const [chatItems, setChatItems] = useState([{ role: "assistant", text: "Hello! I can help you prepare for interviews, understand job requirements, and work with your uploaded resume." }]);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [job, setJob] = useState("");
  const [resumeText, setResumeText] = useState("");
  const [jobResult, setJobResult] = useState("");
  const [skills, setSkills] = useState("Python, SQL, FastAPI");
  const [jobTitle, setJobTitle] = useState("Junior Python Developer");
  const [interviewResult, setInterviewResult] = useState("");

  useEffect(() => {
    if (localStorage.getItem("access_token")) api.get("/auth/me").then(r => setUser(r.data)).catch(() => localStorage.removeItem("access_token"));
  }, []);
  useEffect(() => { if (user) loadDocs(); }, [user]);
  async function loadDocs() { try { const r = await api.get("/documents"); setDocs(r.data); } catch (e) { setNotice("Could not load documents."); } }
  function logout() { localStorage.removeItem("access_token"); setUser(null); setDocs([]); }
  async function run(action) {
    setBusy(true); setNotice("");
    try { await action(); } catch (e) { setNotice(e.response?.data?.detail || e.message || "Something went wrong."); }
    finally { setBusy(false); }
  }
  async function sendChat(e) {
    e.preventDefault(); if (!chatInput.trim()) return;
    const message = chatInput; setChatInput(""); setChatItems(v => [...v, { role: "user", text: message }]);
    await run(async () => { const r = await api.post("/chat", { message }); setChatItems(v => [...v, { role: "assistant", text: r.data.response }]); });
  }
  async function upload(e) {
    const file = e.target.files?.[0]; if (!file) return;
    await run(async () => { const data = new FormData(); data.append("file", file); await api.post("/documents/upload", data); await loadDocs(); setNotice("Resume uploaded and indexed successfully."); });
    e.target.value = "";
  }
  async function askDoc(e) { e.preventDefault(); await run(async () => { const r = await api.post("/documents/ask", { question }); setAnswer(r.data); }); }
  async function analyzeJob(e) { e.preventDefault(); await run(async () => { const r = await api.post("/jobs/analyze", { job_description: job }); setJobResult(r.data.analysis); }); }
  async function skillGap(e) { e.preventDefault(); await run(async () => { const r = await api.post("/jobs/skill-gap", { resume_text: resumeText, job_description: job }); setJobResult(r.data.analysis); }); }
  async function makeQuestions(e) { e.preventDefault(); await run(async () => { const r = await api.post("/jobs/interview-questions", { job_title: jobTitle, skills: skills.split(",").map(x => x.trim()).filter(Boolean), level: "Fresher" }); setInterviewResult(r.data.questions); }); }
  async function removeDoc(id) { await run(async () => { await api.delete(`/documents/${id}`); await loadDocs(); }); }
  if (!user) return <Auth onLogin={setUser} />;

  const nav = [
    ["overview", "Overview", BriefcaseBusiness], ["chat", "AI Assistant", MessageSquare],
    ["resume", "Resume & RAG", FileText], ["jobs", "Job Analyzer", Target],
    ["interview", "Interview Prep", Sparkles], ...(user.role === "admin" ? [["admin", "Admin", Users]] : [])
  ];
  return <div className="app-shell">
    <aside className="sidebar">
      <div className="logo"><span className="logo-icon"><Sparkles size={18}/></span><span>Career<span className="accent">Pilot</span></span></div>
      <div className="side-label">WORKSPACE</div>
      {nav.map(([id, label, Icon]) => <button key={id} className={`nav-item ${tab === id ? "active" : ""}`} onClick={() => setTab(id)}><Icon size={17}/>{label}</button>)}
      <div className="side-bottom"><div className="avatar">{user.username.slice(0,1).toUpperCase()}</div><div className="user-meta"><b>{user.username}</b><small>{user.role}</small></div><button className="icon-button" title="Sign out" onClick={logout}><LogOut size={17}/></button></div>
    </aside>
    <main className="main">
      <header className="topbar"><div><p className="eyebrow">AI JOB SEARCH ASSISTANT</p><h2>{nav.find(n => n[0] === tab)?.[1]}</h2></div><div className="status-pill"><span/> AI workspace</div></header>
      {notice && <div className="notice" onClick={() => setNotice("")}>{notice} <b>×</b></div>}
      {tab === "overview" && <section>
        <div className="welcome"><div><p className="eyebrow light">YOUR NEXT OPPORTUNITY STARTS HERE</p><h1>Build your career<br/>with confidence.</h1><p>Analyze your resume, understand job requirements, and prepare for interviews with AI.</p><button className="light-button" onClick={() => setTab("resume")}>Analyze my resume <span>→</span></button></div><div className="welcome-art"><div className="orb"><Sparkles size={62}/></div><div className="floating-card">✦ Your career copilot</div></div></div>
        <div className="stat-grid"><div className="stat-card"><FileText/><small>Uploaded documents</small><strong>{docs.length}</strong></div><div className="stat-card"><MessageSquare/><small>AI assistant</small><strong>Ready</strong></div><div className="stat-card"><Target/><small>Career workspace</small><strong>Active</strong></div></div>
        <h3 className="section-title">Explore your tools</h3><div className="feature-grid">
          <Feature icon={<MessageSquare/>} title="AI Career Assistant" text="Get practical career and job-search guidance." onClick={() => setTab("chat")}/>
          <Feature icon={<FileText/>} title="Resume intelligence" text="Upload a PDF and ask questions about its contents." onClick={() => setTab("resume")}/>
          <Feature icon={<Target/>} title="Job description analyzer" text="Extract skills, responsibilities, and ATS keywords." onClick={() => setTab("jobs")}/>
          <Feature icon={<Sparkles/>} title="Interview preparation" text="Generate role-specific practice questions." onClick={() => setTab("interview")}/>
        </div>
      </section>}
      {tab === "chat" && <section className="panel chat-panel"><div className="panel-heading"><div><h3>AI Career Assistant</h3><p className="muted">Ask about careers, skills, projects, and interviews.</p></div><span className="tag">Hugging Face · LangChain</span></div><div className="messages">{chatItems.map((m,i)=><div key={i} className={`message ${m.role}`}><div className="bubble">{m.text}</div></div>)}</div><form className="chat-form" onSubmit={sendChat}><input value={chatInput} onChange={e => setChatInput(e.target.value)} placeholder="Ask your career question..." /><button className="primary" disabled={busy}><Send size={17}/></button></form></section>}
      {tab === "resume" && <section className="two-col"><div className="panel"><h3>Upload your resume</h3><p className="muted">Upload a text-based PDF (max configured size). Your documents are private to your account.</p><label className="upload-box"><Upload size={28}/><b>Choose PDF file</b><span>Click to browse your computer</span><input type="file" accept="application/pdf,.pdf" onChange={upload}/></label><h3 className="subheading">Your documents</h3>{docs.length === 0 ? <p className="muted">No documents uploaded yet.</p> : docs.map(d=><div className="doc-row" key={d.id}><FileText/><span>{d.filename}</span><button className="icon-button danger" onClick={() => removeDoc(d.id)}><Trash2 size={16}/></button></div>)}</div><div className="panel"><h3>Ask your resume</h3><p className="muted">Ask questions grounded in your uploaded documents.</p><form onSubmit={askDoc}><textarea value={question} onChange={e => setQuestion(e.target.value)} placeholder="What technical skills are listed in my resume?" required/><button className="primary" disabled={busy}>Ask my documents</button></form>{answer && <div className="result"><h4>Answer</h4><p>{answer.answer}</p><h4>Retrieved sources</h4>{answer.sources?.map((s,i)=><small key={i}>{s.source} · page {s.page ?? "unknown"}</small>)}</div>}</div></section>}
      {tab === "jobs" && <section className="panel"><h3>Job description analyzer</h3><p className="muted">Paste a job description to identify requirements and compare it with your resume.</p><form onSubmit={analyzeJob}><label>Job description<textarea className="large-area" value={job} onChange={e => setJob(e.target.value)} placeholder="Paste the complete job description..." required minLength="30"/></label><div className="button-row"><button className="primary" disabled={busy}>Analyze job description</button></div></form><hr/><h3>Skill gap analysis</h3><form onSubmit={skillGap}><label>Resume text<textarea value={resumeText} onChange={e => setResumeText(e.target.value)} placeholder="Paste resume text..." required minLength="30"/></label><button className="primary" disabled={busy}>Compare resume with job</button></form>{jobResult && <div className="result"><h4>Analysis</h4><p>{jobResult}</p></div>}</section>}
      {tab === "interview" && <section className="panel narrow"><h3>Interview question generator</h3><p className="muted">Create a focused practice set for your target role.</p><form onSubmit={makeQuestions}><label>Target job title<input value={jobTitle} onChange={e => setJobTitle(e.target.value)} required/></label><label>Skills (comma separated)<input value={skills} onChange={e => setSkills(e.target.value)} required/></label><button className="primary" disabled={busy}>Generate questions</button></form>{interviewResult && <div className="result"><h4>Your practice questions</h4><p>{interviewResult}</p></div>}</section>}
      {tab === "admin" && <AdminPanel />}
    </main>
  </div>;
}

function Feature({icon,title,text,onClick}) { return <button className="feature-card" onClick={onClick}><span className="feature-icon">{icon}</span><b>{title}</b><p>{text}</p><span className="feature-arrow">Explore →</span></button>; }

function AdminPanel() {
  const [users,setUsers] = useState([]); const [error,setError] = useState("");
  async function load() { try { const r=await api.get("/admin/users"); setUsers(r.data); } catch(e) { setError(e.response?.data?.detail || "Unable to load users."); } }
  useEffect(()=>{load();},[]);
  async function toggle(u) { const body=new FormData(); body.append("active", String(!u.is_active)); await api.patch(`/admin/users/${u.id}/active`,body); load(); }
  return <section className="panel"><h3>User administration</h3><p className="muted">Admin-only account status management.</p>{error && <div className="error">{error}</div>}<div className="table-wrap"><table><thead><tr><th>User</th><th>Email</th><th>Role</th><th>Status</th><th>Action</th></tr></thead><tbody>{users.map(u=><tr key={u.id}><td>{u.username}</td><td>{u.email}</td><td>{u.role}</td><td>{u.is_active ? "Active":"Disabled"}</td><td><button className="small-button" disabled={u.role==="admin"} onClick={()=>toggle(u)}>{u.is_active?"Deactivate":"Activate"}</button></td></tr>)}</tbody></table></div></section>;
}
