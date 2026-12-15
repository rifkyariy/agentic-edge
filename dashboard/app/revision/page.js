"use client";
import { useCallback, useState } from "react";
import PageHeader from "../components/PageHeader";
import StatePill from "../components/StatePill";
import { usePoll } from "../lib/usePoll";

// The unattended revision chain on the Jetson (benchmark/revision_runs/run_all.sh):
// what runs now and how far along it is first, then the step list, then the logs
// and per-step results folded away. Polls every 15 s.

const muted = { color: "var(--ink-3)", fontSize: 12 };
const row = { display: "flex", alignItems: "center", gap: 10, padding: "7px 0", borderTop: "1px solid var(--line)" };

function Bar({ label, pct, note }) {
  return (
    <div style={{ margin: "12px 0" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, marginBottom: 5 }}>
        <span style={{ fontWeight: 600 }}>{label}</span><span style={{ fontWeight: 600 }}>{pct}%</span>
      </div>
      <div className="meter" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
        <div className="meter-fill" style={{ width: `${Math.max(0, Math.min(100, pct))}%` }} />
      </div>
      <div style={{ ...muted, marginTop: 4 }}>{note}</div>
    </div>
  );
}

function Fold({ title, open = false, children }) {
  return (
    <details className="card" open={open}>
      <summary style={{ cursor: "pointer", fontWeight: 600 }}>{title}</summary>
      <div style={{ marginTop: 10 }}>{children}</div>
    </details>
  );
}

export default function RevisionPage() {
  const [d, setD] = useState(null);
  const tick = useCallback(async () => {
    const r = await fetch("/api/revision", { cache: "no-store" });
    setD(await r.json());
  }, []);
  usePoll(tick, 15000, { hiddenMs: 120000 });

  const s = d?.ok ? d.data : null;
  const chain = !d ? "loading…" : !d.ok ? "unreachable" : s.chain_alive ? "running"
    : s.stopped ? "stopped" : s.steps.every((x) => x.state !== "queued") ? "finished" : "not started";
  const pill = { running: "running", stopped: "failed", finished: "completed" }[chain] || "queued";
  const doneCount = s ? s.steps.filter((x) => x.state !== "queued" && x.state !== "running").length : 0;

  return (
    <main>
      <PageHeader eyebrow="Jetson Orin Nano" title="Revision runs"
                  sub="The unattended chain of revision steps (benchmark/revision_runs/run_all.sh). It runs outside the job queue, so it is shown here instead.">
        <StatePill state={pill} label={`chain ${chain}`} />
      </PageHeader>

      {d && !d.ok && <section className="card offline"><pre className="err">{d.error}</pre>
        <p className="setup-hint">{d.hint}</p></section>}

      {s && <>
        {/* 1. Where it is now */}
        <section className="card">
          {s.stopped && <p className="setup-hint" style={{ marginTop: 0 }}>{s.stopped}</p>}
          {s.chain && <Bar label={`Whole chain · step ${Math.min(doneCount + 1, s.steps.length)} of ${s.steps.length}`}
            pct={s.chain.pct}
            note={`about ${s.chain.hours_left} h left · finish around ${s.chain.finish} · estimate from planned hours per step`} />}
          {s.current && s.chain?.step_hours != null && <Bar label={`Step now: ${s.current}`} pct={s.chain.step_pct}
            note={`started ${s.chain.step_started} · planned ${s.chain.step_hours} h · estimate, held below 100% until it ends`} />}
          {s.run && <Bar label={`Run now: ${s.run.run}`} pct={s.run.pct}
            note={`${s.run.done}/${s.run.total} questions · ${s.run.elapsed} elapsed · about ${s.run.eta} left · lm-eval's own count`} />}
          {!s.chain && !s.run && <p className="setup-hint">No progress data from the board yet (its status script may be older than this page).</p>}
        </section>

        {/* 2. The steps */}
        <section className="card">
          <h2 style={{ marginTop: 0 }}>Steps</h2>
          {s.steps.map((x, i) => (
            <div key={x.name} style={row}>
              <span style={{ ...muted, width: 22, textAlign: "right" }}>{i + 1}</span>
              <code style={{ flex: 1 }}>{x.name}</code>
              {x.gate && <span style={muted} title="a failure here stops the chain">gate</span>}
              <StatePill state={x.state} label={x.state === "blocked" ? "skipped" : x.state} />
            </div>))}
          <p style={{ ...muted, marginTop: 10 }}>
            Gates stop the chain if they fail. Not in the chain (need a person): 12 meter validation; 22 and 10 power modes.
          </p>
        </section>

        {/* 3. Details, folded */}
        {s.correctness_alive && <Fold title="Correctness run (07) — live log" open>
          <pre className="logview">{s.correctness_log.join("\n")}</pre></Fold>}

        <Fold title={`Chain log${s.current ? ` — now: ${s.current}` : ""}`}>
          <pre className="logview">{s.log.length ? s.log.join("\n") : "run_all.sh has not written a log yet."}</pre>
        </Fold>

        <Fold title={`Results by step folder (${s.folders.length})`}>
          {s.folders.map((f, k) => (
            <details key={f.dir} open={k === 0} style={{ borderTop: "1px solid var(--line)", padding: "8px 0" }}>
              <summary style={{ cursor: "pointer" }}>
                <code>{f.dir.split("/").pop()}</code> <span style={muted}>· {f.runs.length} run{f.runs.length === 1 ? "" : "s"}</span>
              </summary>
              {f.identity.length > 0 && <pre className="logview" style={{ marginTop: 8 }}>{f.identity.join("\n")}</pre>}
              {f.runs.map((r, i) => (
                <div key={i} style={row}>
                  <code style={{ flex: 1 }}>{r.label}</code>
                  <span style={muted}>{r.start} → {r.end}</span>
                  <StatePill state={r.rc === "0" ? "completed" : "failed"} label={`exit ${r.rc}`} />
                </div>))}
              <div style={{ ...muted, marginTop: 6 }}>on the board: <code>{f.dir}</code></div>
            </details>))}
        </Fold>
      </>}
    </main>
  );
}
