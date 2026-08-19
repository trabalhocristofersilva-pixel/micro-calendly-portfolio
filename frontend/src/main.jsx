import React, {useEffect, useState} from "react";
import {createRoot} from "react-dom/client";
import "./style.css";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const CSRF = "demo-csrf-token";

async function api(path, options={}) {
  const res = await fetch(API + path, {
    credentials: "include",
    headers: {"Content-Type":"application/json", ...(options.method && options.method !== "GET" ? {"X-CSRF-Token": CSRF} : {})},
    ...options
  });
  const data = await res.json().catch(()=>({}));
  if (!res.ok) throw new Error(data.detail || "Erro");
  return data;
}

function Auth({onAuth}) {
  const [register, setRegister] = useState(true);
  const [form, setForm] = useState({name:"", email:"", password:""});
  const submit = async e => {
    e.preventDefault();
    try {
      const data = await api(register ? "/api/auth/register" : "/api/auth/login", {method:"POST", body:JSON.stringify(form)});
      onAuth(data);
    } catch(e){ alert(e.message); }
  };
  return <div className="card auth"><h1>Micro-Calendly</h1><p>SaaS de agendamentos — portfólio</p>
    <form onSubmit={submit}>
      {register && <input placeholder="Nome" value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/>}
      <input type="email" placeholder="E-mail" value={form.email} onChange={e=>setForm({...form,email:e.target.value})}/>
      <input type="password" placeholder="Senha (mín. 10 caracteres)" value={form.password} onChange={e=>setForm({...form,password:e.target.value})}/>
      <button>{register ? "Criar conta" : "Entrar"}</button>
    </form>
    <button className="link" onClick={()=>setRegister(!register)}>{register ? "Já tenho conta" : "Criar uma conta"}</button>
  </div>
}

function Dashboard({user,onLogout}) {
  const [apps,setApps]=useState([]);
  const load=()=>api("/api/appointments").then(setApps).catch(()=>{});
  useEffect(load,[]);
  const cancel=async id=>{try{await api("/api/appointments/"+id,{method:"DELETE"});load()}catch(e){alert(e.message)}};
  const link=`${location.origin}/book/${user.slug}`;
  return <div className="wrap"><header><div><h1>Olá, {user.name}</h1><p>Seu link público: <a href={link} target="_blank">{link}</a></p></div><button onClick={onLogout}>Sair</button></header>
    <section className="card"><h2>Seus agendamentos</h2>{apps.length===0?<p>Nenhum agendamento ainda.</p>:apps.map(a=><div className="appointment" key={a.id}><div><strong>{new Date(a.start_at).toLocaleString()}</strong><br/>{a.guest_name} · {a.guest_email}<br/><small>{a.status}</small></div>{a.status==="confirmed"&&<button onClick={()=>cancel(a.id)}>Cancelar</button>}</div>)}</section>
  </div>
}

function Booking({slug}) {
  const [profile,setProfile]=useState(null), [form,setForm]=useState({guest_name:"",guest_email:"",start_at:""}), [done,setDone]=useState(null);
  useEffect(()=>api("/api/public/"+slug).then(setProfile).catch(e=>alert(e.message)),[]);
  const submit=async e=>{e.preventDefault();try{const d=await api("/api/public/"+slug+"/appointments",{method:"POST",body:JSON.stringify({...form,start_at:new Date(form.start_at).toISOString()})});setDone(d)}catch(e){alert(e.message)}};
  if(done) return <div className="card auth"><h1>✓ Agendamento confirmado</h1><p>{done.email.message}</p><p>Horário: {new Date(done.appointment.start_at).toLocaleString()}</p><button onClick={()=>setDone(null)}>Fazer outro agendamento</button></div>;
  return <div className="card auth"><h1>Agendar com {profile?.name || "..."}</h1><p>Escolha um horário de 30 minutos.</p><form onSubmit={submit}><input placeholder="Seu nome" value={form.guest_name} onChange={e=>setForm({...form,guest_name:e.target.value})}/><input type="email" placeholder="Seu e-mail" value={form.guest_email} onChange={e=>setForm({...form,guest_email:e.target.value})}/><input type="datetime-local" value={form.start_at} onChange={e=>setForm({...form,start_at:e.target.value})}/><button>Confirmar horário</button></form></div>
}

function App(){
  const parts=location.pathname.split("/").filter(Boolean);
  const [user,setUser]=useState(null), [loading,setLoading]=useState(true);
  useEffect(()=>api("/api/me").then(setUser).catch(()=>{}).finally(()=>setLoading(false)),[]);
  if(parts[0]==="book" && parts[1]) return <Booking slug={parts[1]}/>;
  if(loading) return <div className="card auth">Carregando...</div>;
  if(!user) return <Auth onAuth={setUser}/>;
  return <Dashboard user={user} onLogout={async()=>{await api("/api/auth/logout",{method:"POST"});location.reload()}}/>;
}
createRoot(document.getElementById("root")).render(<App/>);
