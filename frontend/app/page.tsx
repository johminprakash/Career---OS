"use client";
import { useEffect, useState } from "react";
const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Page() {
  const [quiz, setQuiz] = useState<any>(null);
  const [me, setMe] = useState<any>(null);
  const [form, setForm] = useState({ name: "", daily_hours: 2, deadline: "" });
  const [answers, setAnswers] = useState<Record<string, string[]>>({});
  const [check, setCheck] = useState("");
  const [error, setError] = useState("");

  async function call(path: string, body?: object, method = body ? "POST" : "GET") {
    setError("");
    try {
      const r = await fetch(API + path, { method, headers: { "Content-Type": "application/json" },
        body: body && JSON.stringify(body) });
      if (!r.ok) throw new Error();
      return await r.json();
    } catch { setError("That did not work. Check your entries and that the API is running."); }
  }
  const update = (d: any) => { if (d) { setMe(d); localStorage.setItem("sid", d.id); } };

  useEffect(() => {
    call("/quiz").then(setQuiz);
    const id = localStorage.getItem("sid");
    if (id) call(`/students/${id}`).then(update);
  }, []);

  function questions(skill: string, set: "baseline" | "recheck", key: string) {
    return quiz[skill][set].map((q: any, i: number) => (
      <label key={key + i}>{q.q}<br />
        <select value={answers[key]?.[i] || ""} onChange={e => {
          const a = [...(answers[key] || ["", ""])]; a[i] = e.target.value;
          setAnswers({ ...answers, [key]: a });
        }}>
          <option value="">I don’t know</option>
          {q.options.map((o: string) => <option key={o}>{o}</option>)}
        </select>
      </label>));
  }

  if (!quiz) return <main><h1>Career---OS</h1><p>{error || "Loading"}</p></main>;
  if (!me) return (
    <main><h1>Find your starting point</h1>
      <label>Name <input value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} /></label>
      <label>Study hours per day <input type="number" min="0.5" max="8" step="0.5" value={form.daily_hours}
        onChange={e => setForm({ ...form, daily_hours: Number(e.target.value) })} /></label>
      <label>Placement date <input type="date" value={form.deadline}
        onChange={e => setForm({ ...form, deadline: e.target.value })} /></label>
      {Object.keys(quiz).map(k => <section key={k}><h2>{quiz[k].name}</h2>{questions(k, "baseline", k)}</section>)}
      <p>{error}</p>
      <button onClick={() => call("/students", { ...form, answers }).then(update)}>Build my plan</button>
    </main>);

  return (
    <main><h1>{me.name}’s plan</h1>
      <p>Expected finish: {me.finish}</p>
      {me.notes.map((n: string) => <p key={n} className="delayed">{n}</p>)}
      <h2>This week</h2>
      {Object.entries(me.week).map(([day, items]: any) => <section key={day}><b>{day}</b>
        {items.map((i: any) => <div key={i.id}>{i.title}, {i.hours} h</div>)}</section>)}
      <h2>Roadmap</h2>
      {me.tasks.map((t: any) => <p key={t.id} className={t.state}>{t.title} ({t.state}){" "}
        {(t.state === "ready" || t.state === "delayed") &&
          <button onClick={() => call(`/students/${me.id}/tasks/${t.id}/done`, undefined, "POST").then(update)}>Mark done</button>}</p>)}
      <h2>Skill progress</h2>
      {Object.entries(me.scores).map(([k, v]: any) => <p key={k}>{quiz[k].name}: {v.map((s: number) => `${s * 100}%`).join(", then ")}{" "}
        <button onClick={() => { setCheck(k); setAnswers({}); }}>Test again</button></p>)}
      {check && <section>{questions(check, "recheck", "re")}
        <button onClick={() => call(`/students/${me.id}/recheck/${check}`, { answers: answers.re || [] })
          .then(d => { update(d); setCheck(""); })}>Submit test</button></section>}
      <p>{error}</p>
    </main>);
}
