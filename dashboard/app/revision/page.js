"use client";
import { useCallback, useState } from "react";
import PageHeader from "../components/PageHeader";
import StatePill from "../components/StatePill";
import { usePoll } from "../lib/usePoll";

// The unattended revision chain on the Jetson: which step runs, what it
// printed, and what each finished step recorded. Polls every 15 s.
function Bar({ label, pct, note }) {
  return (
    <div style={{ margin: "10px 0 14px" }}>
      <p style={{ margin: "0 0 5px", fontWeight: 600 }}>{label} <span style={{ fontWeight: 400 }}>— {pct}%</span></p>
      <div className="meter" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
        <div className="meter-fill" style={{ width: `${Math.max(0, Math.min(100, pct))}%` }} />
      </div>
      <p className="setup-hint" style={{ margin: "5px 0 0" }}>{note}</p>
    </div>
  );
}

export default function RevisionPage() {
  const [d, setD] = useState(null);
  const tick = useCallback(async () => {
    const r = await fetch("/api/revision", { cache: "no-store" });
    setD(await r.json());
  }, []);
  usePoll(tick, 15000, { hiddenMs: 120000 });

  const s = d?.data;
  const chain = !d ? "loading…" : !d.ok ? "unreachable" : s.chain_alive ? "running"
    : s.stopped ? "stopped" : s.steps.every((x) => x.state !== "queued") ? "finished" : "not started";
  const pill = { running: "running", stopped: "failed", finished: "completed" }[chain] || "queued";

  return (
    <main>
      <PageHeader eyebrow="Jetson Orin Nano" title="Revision runs"
                  sub="The unattended chain of revision steps (benchmark/revision_runs/run_all.sh). It runs outside the job queue, so it is shown here instead.">
        <StatePill state={pill} label={`chain ${chain}`} />
      </PageHeader>
      {d && !d.ok && <section className="card offline"><pre className="err">{d.error}</pre>
        <p className="setup-hint">{d.hint}</p></section>}
      {s && <>
        {s.stopped && <section className="card"><p className="setup-hint">{s.stopped}</p></section>}
        <section className="card">
          <h2>Progress</h2>
          {s.run && <Bar label={`Now: ${s.run.run}`} pct={s.run.pct}
            note={`${s.run.done}/${s.run.total} questions · ${s.run.elapsed} elapsed · about ${s.run.eta} left (lm-eval's count)`} />}
          {s.current && s.chain?.step_hours != null && <Bar label={`Step: ${s.current}`} pct={s.chain.step_pct}
            note={`started ${s.chain.step_started} · planned ${s.chain.step_hours} h (estimate)`} />}
          {s.chain && <Bar label="Whole chain" pct={s.chain.pct}
            note={`about ${s.chain.hours_left} h left · finish around ${s.chain.finish} (estimate from planned hours per step)`} />}
          {!s.chain && !s.run && <p className="setup-hint">No progress data from the board yet (its status script may be older than this page).</p>}
        </section>
        <section className="card">
          <h2>Steps</h2>
          <table className="history-table"><thead><tr><th>Step</th><th>State</th><th /></tr></thead><tbody>
            {s.steps.map((x) => (
              <tr key={x.name}><td><code>{x.name}</code></td>
                <td><StatePill state={x.state} label={x.state === "blocked" ? "skipped" : x.state} /></td>
                <td>{x.gate ? "gate: a failure stops the chain" : ""}</td></tr>))}
          </tbody></table>
          <p className="setup-hint">Not in the chain (need a person): 12 meter validation, 22 and 10 power modes.</p>
        </section>
        {s.correctness_alive && <section className="card">
          <h2>Correctness run (07), live</h2><pre className="logview">{s.correctness_log.join("\n")}</pre></section>}
        <section className="card">
          <h2>Chain log{s.current ? ` — now: ${s.current}` : ""}</h2>
          <pre className="logview">{s.log.length ? s.log.join("\n") : "run_all.sh has not written a log yet."}</pre>
        </section>
        <section className="card">
          <h2>Results by step folder</h2>
          {s.folders.map((f) => (
            <details key={f.dir} open={f === s.folders[0]}>
              <summary><code>{f.dir.split("/").pop()}</code> · {f.runs.length} run{f.runs.length === 1 ? "" : "s"}</summary>
              {f.identity.length > 0 && <pre className="logview">{f.identity.join("\n")}</pre>}
              {f.runs.length > 0 && <table className="history-table"><thead><tr><th>Run</th><th>Start</th><th>End</th><th>Exit</th></tr></thead>
                <tbody>{f.runs.map((r, i) => (
                  <tr key={i}><td><code>{r.label}</code></td><td>{r.start}</td><td>{r.end}</td>
                    <td><StatePill state={r.rc === "0" ? "completed" : "failed"} label={r.rc} /></td></tr>))}</tbody></table>}
              <p className="setup-hint">on the board: <code>{f.dir}</code></p>
            </details>))}
        </section>
      </>}
    </main>
  );
}
