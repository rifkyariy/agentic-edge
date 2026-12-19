"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import {
  Activity, ChevronRight, CircleCheck, CircleDashed, CircleX, Clock, FolderOpen,
  Gauge, ListChecks, LoaderCircle, ShieldCheck, SkipForward, Terminal,
} from "lucide-react";
import PageHeader from "../components/PageHeader";
import StatePill from "../components/StatePill";
import { usePoll } from "../lib/usePoll";

// The unattended revision chain on the Jetson (benchmark/revision_runs/run_all.sh):
// progress first, then the steps (each expandable: what it tests, its tasks,
// the exact command), then the live logs and per-step results. Polls every 15 s.

// What each step is for. The command itself comes from the board (run_all.sh),
// so it cannot drift from what actually runs.
const STEP_INFO = {
  "07-wait": ["Waits for the correctness run (07) to finish: T65 identity with flags off, T04 with one snapshot slot, and top-2 logit dumps on the held-out set.", "T05–T08, T65, T04"],
  "t65-dump-legs": ["Reruns the instrumented engine with -dump and with -dump -top2 on 14 questions. Every reply must match little-gemma byte for byte, and the dumps must be written.", "T65, T05, T06"],
  "t04-reuse-identity": ["Multi-slot prefix reuse: one slot in lm-eval's order, then all 100 s1 questions in a shuffled order with 14 slots, then again with 4 turn checkpoints. Every reply must match.", "T04, T32"],
  "09-heldout-width": ["Chooses the verify width on 56 held-out questions (h1) that are not in the evaluation set: widths none, 2, 3 and 4 on both models.", "T18"],
  "05-ngram-sweep": ["llama.cpp's own n-gram drafting on h1 (E2B): its stock setting and n3m1–n3m4, to find its best configuration.", "T25"],
  "05-ngram-full": ["llama.cpp's n-gram drafting (n3m3) on all 300 questions, both models, clocks not pinned, so the strongest competitor gets an energy number.", "T25, T19"],
  "11-sampled": ["Sampled replies (temperature 0.7, fixed seed) from llama.cpp, E2B, subset s1, to replay drafting acceptance under sampling.", "T12"],
  "06-draft-sweep": ["Gemma 4's trained MTP draft heads through little-gemma's -mtp, widths 2–4 on h1, both models.", "T26, T41"],
  "06-draft-full": ["The draft heads at width 3 on all 300 questions, both models: the trained-drafter baseline, with its memory cost.", "T26, T41"],
  "23-pareto": ["Energy against accuracy on s1: little-gemma and CoPR with the E2B Q8_0 file, and CoPR with the answer budget capped at 512 and 256 tokens.", "T73"],
  "14-full-matrix": ["The clean matrix on frozen code, clocks not pinned, random order: llama.cpp, llama.cpp+n-gram, little-gemma, lookup only, reuse only, CoPR, CoPR with slots — 2 models × 3 subsets (42 runs).", "T14, T17, T19, T62"],
  "15-repeats": ["Two more repeats of little-gemma and CoPR, both models, all subsets (24 runs), for confidence intervals.", "T14"],
  "16-shuffled": ["Requests in a seeded random order: little-gemma, CoPR, and CoPR with 14 slots and turn checkpoints, E2B s1–s3.", "T32"],
  "21-sustained": ["CoPR on E2B with the subsets cycled for 7 hours: thermal drift and throttling under sustained load.", "T23"],
  "20-bfcl-fast-power": ["BFCL, 200 tool-call prompts × 3 engines, with the 50 Hz power sampler: energy per request on short requests.", "T22"],
  "19-ifeval-live": ["IFEval live, 100 prompts × 3 engines, instead of replay only.", "T31"],
};

const STATE_ICON = {
  completed: [CircleCheck, "var(--ok)"], failed: [CircleX, "var(--danger)"],
  running: [LoaderCircle, "var(--cpu)"], blocked: [SkipForward, "var(--warn)"], queued: [CircleDashed, "var(--ink-3)"],
};
const muted = { color: "var(--ink-3)", fontSize: 12 };
const title = { display: "flex", alignItems: "center", gap: 8, margin: 0 };

function Icon({ as: I, color, size = 16, spin }) {
  return <I size={size} color={color} aria-hidden="true" strokeWidth={2}
            style={{ flex: "none", animation: spin ? "spin 1.2s linear infinite" : undefined }} />;
}

function Bar({ icon, label, pct, note }) {
  return (
    <div style={{ margin: "12px 0" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, marginBottom: 5 }}>
        <span style={{ ...title, fontWeight: 600 }}><Icon as={icon} color="var(--ink-2)" size={15} />{label}</span>
        <span style={{ fontWeight: 600 }}>{pct}%</span>
      </div>
      <div className="meter" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
        <div className="meter-fill" style={{ width: `${Math.max(0, Math.min(100, pct))}%` }} />
      </div>
      <div style={{ ...muted, marginTop: 4 }}>{note}</div>
    </div>
  );
}

// A log that keeps the newest line in view (unless you scroll up to read),
// colours what matters, and says when it last changed.
const TONE = [
  [/byte-identical|^PASS|^same\s|rc=0\b| done\b/, "var(--ok)"],
  [/DIFF|^FAIL|FAIL:|Traceback|Error|REFUSED|STOP:|rc=[1-9]|cannot access|No such file/, "var(--danger)"],
  [/WARN|skipped|not reported|exit 4/, "var(--warn)"],
];
function LiveLog({ lines, updated }) {
  const box = useRef(null), follow = useRef(true);
  useEffect(() => {
    const el = box.current;
    if (el && follow.current) el.scrollTop = el.scrollHeight;
  }, [lines]);
  const onScroll = () => {
    const el = box.current;
    follow.current = el.scrollHeight - el.scrollTop - el.clientHeight < 24;
  };
  return (
    <>
      <pre ref={box} onScroll={onScroll} className="logview" style={{ maxHeight: 340 }}>
        {lines.length ? lines.map((l, i) => {
          const tone = TONE.find(([re]) => re.test(l));
          return <div key={i} style={{ color: tone?.[1] }}>{l}</div>;
        }) : "Nothing written yet."}
      </pre>
      <div style={{ ...muted, marginTop: 5 }}>updated {updated} · follows the newest line unless you scroll up</div>
    </>
  );
}

function Fold({ icon, title: t, open = false, children }) {
  return (
    <details className="card" open={open}>
      <summary style={{ cursor: "pointer", fontWeight: 600, listStyle: "none" }}>
        <span style={title}><Icon as={icon} color="var(--ink-2)" />{t}</span>
      </summary>
      <div style={{ marginTop: 10 }}>{children}</div>
    </details>
  );
}

function Step({ x, i }) {
  const [I, color] = STATE_ICON[x.state] || STATE_ICON.queued;
  const [what, tasks] = STEP_INFO[x.name] || ["", ""];
  return (
    <details style={{ borderTop: "1px solid var(--line)" }} open={x.state === "running"}>
      <summary style={{ display: "flex", alignItems: "center", gap: 10, padding: "8px 0", cursor: "pointer", listStyle: "none" }}>
        <Icon as={ChevronRight} color="var(--ink-3)" size={14} />
        <span style={{ ...muted, width: 18, textAlign: "right" }}>{i + 1}</span>
        <Icon as={I} color={color} spin={x.state === "running"} />
        <code style={{ flex: 1 }}>{x.name}</code>
        {x.gate && <span style={{ ...muted, ...title, gap: 4 }} title="a failure here stops the chain">
          <Icon as={ShieldCheck} color="var(--ink-3)" size={13} />gate</span>}
        {x.hours != null && <span style={muted}>{x.hours} h</span>}
        <StatePill state={x.state} label={x.state === "blocked" ? "skipped" : x.state} />
      </summary>
      <div style={{ padding: "0 0 12px 52px", fontSize: 13 }}>
        {what && <p style={{ margin: "0 0 6px" }}>{what}</p>}
        <p style={{ ...muted, margin: "0 0 6px" }}>
          {tasks && <>Tasks: {tasks} · </>}planned {x.hours ?? "?"} h
          {x.gate && " · gate: a failure stops the whole chain"}
        </p>
        {x.cmd && <pre className="logview" style={{ margin: 0 }}>{x.cmd}</pre>}
      </div>
    </details>
  );
}

// One finished run, named for a reader: engine, switches, subset.
function runName(label) {
  const sub = (label.match(/-(h\d|s\d)\b/) || [])[1];
  // another weight file (step 23): its own accuracy group, named in the title
  const quant = (label.match(/-gemma-4-E\dB-it-(\w+)$/i) || [])[1];
  const cap = (label.match(/-cap(\d+)$/) || [])[1];
  const subset = sub && quant ? `${sub} ${quant}` : sub;
  let name = label;
  let m;
  if ((m = label.match(/^(lg|reuse|copr)-mtp-.*-n(\d+)/)))
    name = `${{ lg: "little-gemma", reuse: "little-gemma + prefix reuse", copr: "CoPR" }[m[1]]} + own MTP, ${m[2]} tokens`;
  else if ((m = label.match(/^copr-.*-w(\d+)/))) name = `CoPR, width ${m[1]}`;
  else if (label.startsWith("reuse-")) name = "little-gemma + prefix reuse only";
  else if (label.startsWith("top2-base")) name = "little-gemma, all switches off (top-2 dump)";
  else if (label.startsWith("top2-full")) name = "CoPR (top-2 dump)";
  else if ((m = label.match(/^llama-ngram-.*-(n\d+m\d+)/))) name = `llama.cpp n-gram ${m[1]}`;
  else if ((m = label.match(/^mtp(\d+)-/))) name = `llama.cpp + MTP draft head, ${m[1]} tokens`;
  else if (label.startsWith("llama-ngram-")) name = "llama.cpp n-gram";
  else if (label.startsWith("lookup-")) name = "little-gemma + prompt lookup only";
  else if (label.startsWith("copr-slots-")) name = "CoPR, multi-slot reuse";
  else if (label.startsWith("copr-")) name = "CoPR";
  else if (label.startsWith("lg-")) name = "little-gemma";
  else if (label.startsWith("llama-")) name = "llama.cpp";
  if (quant) name += ` · ${quant} weights`;
  if (cap) name += ` · snapshot cap ${cap}`;
  return { name, subset };
}

// "14-20261218-012711" -> "14 (18 Dec 01:27)": two folders of one step stay apart
function stepName(dir) {
  const f = dir.split("/").pop(), m = f.match(/^(.*)-(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)\d\d$/);
  if (!m) return f;
  const mon = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][+m[3] - 1];
  return `${m[1]} (${+m[4]} ${mon} ${m[5]}:${m[6]})`;
}

function MiniBar({ value, max, color, best, text }) {
  const w = value == null || !max ? 0 : Math.max(4, (100 * value) / max);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8, minWidth: 150 }}>
      <div style={{ flex: 1, height: 8, borderRadius: 4, background: "var(--panel-2)", overflow: "hidden" }}>
        <div style={{ width: `${w}%`, height: "100%", borderRadius: 4, background: color, opacity: best ? 1 : 0.55 }} />
      </div>
      <span style={{ width: 44, textAlign: "right", fontVariantNumeric: "tabular-nums", fontWeight: best ? 600 : 400 }}>{text}</span>
    </div>
  );
}

function Results({ folders }) {
  const rows = folders.flatMap(f => (f.results || []).map(r => ({ ...r, dir: f.dir, step: stepName(f.dir) })));
  if (!rows.length) return null;
  const models = ["e2b", "e4b"].map(m => [m, rows.filter(r => r.label.includes(`-${m}-`))]).filter(([, rs]) => rs.length);
  const cell = { padding: "8px 10px", borderTop: "1px solid var(--line)", verticalAlign: "middle" };
  const head = { ...cell, borderTop: "none", color: "var(--ink-3)", fontWeight: 500, fontSize: 12, textAlign: "left" };
  return (
    <Fold icon={Activity} title={`Results summary (${rows.length} finished run${rows.length === 1 ? "" : "s"})`} open>
      <div style={{ display: "grid", gap: 16 }}>
        {models.map(([m, rs]) => {
          // little-gemma and CoPR must agree exactly (same bytes); llama.cpp is another engine and may differ
          const other = r => /^(llama-|mtp\d)/.test(r.label);
          // per subset: every little-gemma / CoPR run must score the same; other engines may differ
          const subs = [...new Set(rs.map(r => runName(r.label).subset).filter(Boolean))].sort();
          const bySub = subs.map(sb => {
            const lg = [...new Set(rs.filter(r => !other(r) && runName(r.label).subset === sb && r.acc != null).map(r => r.acc))];
            const ot = [...new Set(rs.filter(r => other(r) && runName(r.label).subset === sb && r.acc != null).map(r => r.acc))];
            return { sb, lg, ot };
          }).filter(x => x.lg.length || x.ot.length);
          const agree = bySub.every(x => x.lg.length <= 1);
          const maxT = Math.max(...rs.map(r => r.tok_s || 0)), maxJ = Math.max(...rs.map(r => r.j_tok || 0));
          const bestJ = Math.min(...rs.map(r => r.j_tok ?? Infinity));
          return (
            <section key={m} style={{ border: "1px solid var(--line)", borderRadius: 10, background: "var(--panel)", overflow: "hidden" }}>
              <header style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap", padding: "10px 12px", background: "var(--panel-2)" }}>
                <strong style={{ fontSize: 15 }}>Gemma 4 {m.toUpperCase()}</strong>
                <span style={muted}>{rs.length} run{rs.length === 1 ? "" : "s"}</span>
                <span style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: 12, color: agree ? "var(--ok)" : "var(--warn)" }}>
                  <Icon as={agree ? CircleCheck : CircleX} color={agree ? "var(--ok)" : "var(--warn)"} size={14} />
                  {agree ? "little-gemma & CoPR: same accuracy on every run of each subset" : "little-gemma / CoPR accuracy differs within a subset: check"}</span>
              </header>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6, padding: "8px 12px", borderTop: "1px solid var(--line)" }}>
                {bySub.map(x => (
                  <span key={x.sb} style={{ fontSize: 12, padding: "3px 8px", borderRadius: 6, background: "var(--panel-2)" }}>
                    <strong>{x.sb}</strong>{" "}
                    <span style={{ color: x.lg.length > 1 ? "var(--warn)" : "var(--ink-2)" }}>CoPR family {x.lg.length ? x.lg.join(" / ") + " %" : "–"}</span>
                    {x.ot.length > 0 && <span style={muted}> · llama.cpp {x.ot.join(" / ")} %</span>}
                  </span>))}
              </div>
              <div style={{ overflow: "auto", maxHeight: 420 }}>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                  <thead style={{ position: "sticky", top: 0, zIndex: 1, background: "var(--panel)" }}><tr>
                    <th style={head}>Configuration</th><th style={head}>Decode speed (tok/s)</th>
                    <th style={head}>Energy per token (J) · lower is better</th>
                    <th style={{ ...head, textAlign: "right" }}>Power</th><th style={{ ...head, textAlign: "right" }}>Energy</th>
                    <th style={{ ...head, textAlign: "right" }}>Time</th>
                  </tr></thead>
                  <tbody>{[...rs].sort((a, b) => (b.tok_s || 0) - (a.tok_s || 0)).map(r => {
                    const { name, subset } = runName(r.label);
                    return (
                      <tr key={r.dir + r.label}>
                        <td style={{ ...cell, minWidth: 280 }} title={r.label}>
                          <div style={{ fontWeight: 500 }}>{name}</div>
                          <div style={{ ...muted, marginTop: 2 }}>
                            step {r.step}{subset ? ` · subset ${subset}` : ""}{r.n ? ` · ${r.n} questions` : ""}{r.acc != null ? ` · ${r.acc} % correct` : ""}
                          </div>
                        </td>
                        <td style={cell}><MiniBar value={r.tok_s} max={maxT} color="var(--better)" best={r.tok_s === maxT} text={r.tok_s != null ? r.tok_s.toFixed(2) : "–"} /></td>
                        <td style={cell}><MiniBar value={r.j_tok} max={maxJ} color="var(--power)" best={r.j_tok === bestJ} text={r.j_tok != null ? r.j_tok.toFixed(2) : "–"} /></td>
                        <td style={{ ...cell, textAlign: "right", whiteSpace: "nowrap" }}>{r.w != null ? `${r.w} W` : "–"}</td>
                        <td style={{ ...cell, textAlign: "right", whiteSpace: "nowrap" }}>{r.wh != null ? `${r.wh} Wh` : "–"}</td>
                        <td style={{ ...cell, textAlign: "right", whiteSpace: "nowrap" }}>{r.min != null ? `${r.min} min` : "–"}</td>
                      </tr>);
                  })}</tbody>
                </table>
              </div>
            </section>);
        })}
        <div style={muted}>
          Sorted fastest first; the strongest bar marks the best value in each model. Power is the mean during generation and energy
          the whole run, both module power (INA3221 VDD_IN), not wall power. Every run is listed, failed ones too in the folders below.
        </div>
      </div>
    </Fold>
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
  const updated = d ? new Date(d.ts).toLocaleTimeString() : "—";

  return (
    <main>
      <style>{"@keyframes spin{to{transform:rotate(360deg)}} details>summary::-webkit-details-marker{display:none}"}</style>
      <PageHeader eyebrow="Jetson Orin Nano" title="Revision runs"
                  sub="The unattended chain of revision steps (benchmark/revision_runs/run_all.sh). It runs outside the job queue, so it is shown here instead.">
        <StatePill state={pill} label={`chain ${chain}`} />
      </PageHeader>

      {d && !d.ok && <section className="card offline"><pre className="err">{d.error}</pre>
        <p className="setup-hint">{d.hint}</p></section>}

      {s && <>
        <section className="card">
          <h2 style={title}><Icon as={Gauge} color="var(--ink-2)" />Progress</h2>
          {s.stopped && <p className="setup-hint">{s.stopped}</p>}
          {s.chain && <Bar icon={ListChecks} label={`Whole chain · step ${Math.min(doneCount + 1, s.steps.length)} of ${s.steps.length}`}
            pct={s.chain.pct}
            note={`about ${s.chain.hours_left} h left · finish around ${s.chain.finish} · estimate from planned hours per step`} />}
          {s.current && s.chain?.step_hours != null && <Bar icon={Clock} label={`Step now: ${s.current}`} pct={s.chain.step_pct}
            note={`started ${s.chain.step_started} · planned ${s.chain.step_hours} h · estimate, held below 100% until it ends`} />}
          {s.run && <Bar icon={Activity} label={`Run now: ${s.run.run}`} pct={s.run.pct}
            note={`${s.run.done}/${s.run.total} questions · ${s.run.elapsed} elapsed · about ${s.run.eta} left · lm-eval's own count`} />}
          {s.replay && <Bar icon={Activity} label={`Replay now: ${s.replay.what}`} pct={s.replay.pct ?? 0}
            note={s.replay.same == null
              ? `${s.replay.done}${s.replay.total ? `/${s.replay.total}` : ""} replies written in this leg · compared byte for byte when the leg ends`
              : `${s.replay.done}${s.replay.total ? `/${s.replay.total}` : ""} replies checked in this leg · ${s.replay.same} identical · ${s.replay.diff} different`} />}
          {!s.chain && !s.run && !s.replay && <p className="setup-hint">No progress data from the board yet (its status script may be older than this page).</p>}
        </section>

        <section className="card">
          <h2 style={title}><Icon as={ListChecks} color="var(--ink-2)" />Steps <span style={muted}>· click a step for what it tests and its exact command</span></h2>
          <div style={{ marginTop: 8 }}>{s.steps.map((x, i) => <Step key={x.name} x={x} i={i} />)}</div>
          <p style={{ ...muted, marginTop: 10 }}>Not in the chain (need a person): 12 meter validation; 22 and 10 power modes.</p>
        </section>

        {s.correctness_alive && <Fold icon={Terminal} title="Correctness run (07) — live log" open>
          <LiveLog lines={s.correctness_log} updated={updated} /></Fold>}

        <Fold icon={Terminal} title={`Chain log${s.current ? ` — now: ${s.current}` : ""}`} open={!s.correctness_alive}>
          <LiveLog lines={s.log} updated={updated} />
        </Fold>

        <Results folders={s.folders} />

        <Fold icon={FolderOpen} title={`Results by step folder (${s.folders.length})`}>
          {s.folders.map((f, k) => (
            <details key={f.dir} open={k === 0} style={{ borderTop: "1px solid var(--line)", padding: "8px 0" }}>
              <summary style={{ cursor: "pointer", listStyle: "none" }}>
                <span style={title}><Icon as={FolderOpen} color="var(--ink-3)" size={14} />
                  <code>{f.dir.split("/").pop()}</code><span style={muted}>· {f.runs.length} run{f.runs.length === 1 ? "" : "s"}</span></span>
              </summary>
              {f.identity.length > 0 && <div style={{ marginTop: 8 }}><LiveLog lines={f.identity} updated={updated} /></div>}
              {f.runs.map((r, i) => (
                <div key={i} style={{ display: "flex", alignItems: "center", gap: 10, padding: "7px 0", borderTop: "1px solid var(--line)" }}>
                  <Icon as={r.rc === "0" ? CircleCheck : CircleX} color={r.rc === "0" ? "var(--ok)" : "var(--danger)"} size={14} />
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
