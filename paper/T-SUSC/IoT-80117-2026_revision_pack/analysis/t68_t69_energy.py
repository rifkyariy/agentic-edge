"""T68 + T69: energy predictor and idle/duty-cycle model, from the archived Jetson runs only.

T68  E_CoPR / E_base = (P_CoPR / P_base) / S, with S from Eq. (1) on logged m, a, c.
     m, a, c come from the engine's own ngram/turn lines of the width-sweep runs
     (live logs, not the text replay, whose token cache is not on this machine).
T69  E_day(N) = P_idle * (86400 - N * t_req) + N * E_req, per engine, from the
     main MMLU-Pro runs (work-window energy, idle floor before each run).

Writes results/t68_predictor.csv, results/t69_dutycycle.csv,
results/energy_macros.tex (\\newcommand per number) and results/t69_fig.tex (pgfplots).
Run: python3 analysis/t68_t69_energy.py   (no arguments, stdlib only)
"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "benchmark"))
import paper_tables as pt  # the manuscript's own loaders and pooling rules

OUT = os.path.join(HERE, "..", "results")
os.makedirs(OUT, exist_ok=True)
MAC = []
def mac(name, val, nd):
    MAC.append("\\newcommand{\\%s}{%.*f}" % (name, nd, val))

# ------------------------------------------------------------------ T68
def sweep_full(name):
    s = pt.sweep(name)
    path = os.path.join(pt.RUNS, name)
    out = rounds = extra = 0
    import gzip
    with gzip.open(os.path.join(path, "engine.log.gz"), "rt", errors="replace") as fh:
        for line in fh:
            m = pt._TURN.match(line)
            if m: out += int(m.group(1))
            m = pt._NGRAM.match(line)
            if m: rounds += int(m.group(1)); extra += int(m.group(2))
    s["steps"] = out - extra            # every step emits one token of its own
    s["m"] = rounds / s["steps"] if rounds else 0.0
    s["a"] = extra / rounds if rounds else 0.0
    s["gen_w"] = pt.summary(path)["power"]["work_mean_w"]  # sweep runs log no per-generation mean; work-window mean instead
    return s

rows68 = []
for model in ("e2b", "e4b"):
    base = sweep_full("ae-sweep-%s-b0" % model)
    plain_ms = 1000 / base["decode"]
    for b in (2, 3, 4):
        r = sweep_full("ae-sweep-%s-b%d" % (model, b))
        c = r["verify_ms"] / plain_ms
        S_pred = (1 + r["m"] * r["a"]) / (1 + r["m"] * (c - 1))
        S_meas = r["decode"] / base["decode"]
        p_ratio = r["gen_w"] / base["gen_w"]
        rows68.append(dict(model=model, width=b, m=r["m"], a=r["a"], c=c,
                           S_pred=S_pred, S_meas=S_meas, P_ratio=p_ratio,
                           E_pred_equalP=1 / S_pred, E_pred=p_ratio / S_pred,
                           E_meas=r["j_tok"] / base["j_tok"]))
for r in rows68:
    assert 0 < r["m"] < 1 and r["c"] > 1 and r["E_meas"] > 0
with open(os.path.join(OUT, "t68_predictor.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows68[0])); w.writeheader()
    for r in rows68: w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
err = max(abs(r["E_pred"] - r["E_meas"]) for r in rows68)
mac("PredEmaxErr", err, 3)
for r in rows68:
    tag = {"e2b": "Etwo", "e4b": "Efour"}[r["model"]] + "B" + "ABC"[r["width"] - 2]
    for k in ("S_pred", "S_meas", "E_pred", "E_meas", "P_ratio"):
        mac("Pr%s%s" % (tag, k.replace("_", "")), r[k], 3)

# main runs: CoPR vs little-gemma, predicted with the width-3 sweep's S
for model in ("e2b", "e4b"):
    lg, ae = pt.pooled(pt.ROW["little-gemma"], model), pt.pooled(pt.ROW["CoPR"], model)
    S = [r for r in rows68 if r["model"] == model and r["width"] == 3][0]["S_pred"]
    tag = {"e2b": "Etwo", "e4b": "Efour"}[model]
    mac("Pr%sMainPred" % tag, (ae["gen_w"] / lg["gen_w"]) / S, 3)
    mac("Pr%sMainMeas" % tag, ae["j_tok"] / lg["j_tok"], 3)

# ------------------------------------------------------------------ T69
ENG = ("llama.cpp", "little-gemma", "CoPR")
rows69, per = [], {}
for model in ("e2b", "e4b"):
    for eng in ENG:
        ss = [pt.summary(pt.run_dir(pt.ROW[eng], model, s)) for s in pt.SUBSETS]
        n = sum(s["tokens"]["requests"] for s in ss)
        work = sum(s["work_s"] for s in ss)
        e_req = sum(s["power"]["energy_j"] for s in ss) / n
        e_dyn = sum(s["power"]["energy_above_idle_j"] for s in ss) / n
        p_idle = sum(s["power"]["idle_w"] for s in ss) / len(ss)
        per[(model, eng)] = dict(t_req=work / n, e_req=e_req, e_dyn=e_dyn, p_idle=p_idle)
        tag = {"e2b": "Etwo", "e4b": "Efour"}[model] + {"llama.cpp": "L", "little-gemma": "G", "CoPR": "A"}[eng]
        mac("Dc%sEreq" % tag, e_req, 0); mac("Dc%sEdyn" % tag, e_dyn, 0)
        mac("Dc%sTreq" % tag, work / n, 1); mac("Dc%sPidle" % tag, p_idle, 2)

def e_day(d, N):
    busy = min(N * d["t_req"], 86400.0)
    return d["p_idle"] * (86400.0 - busy) + N * d["e_req"]

for model in ("e2b", "e4b"):
    g, a = per[(model, "little-gemma")], per[(model, "CoPR")]
    nmax = int(86400 / g["t_req"])        # little-gemma saturated: the busiest day both can serve
    for N in sorted({1, 10, 30, 100, 300, 1000, nmax} | {k * 100 for k in range(1, nmax // 100 + 1)}):
        if N > nmax: continue
        eg, ea = e_day(g, N), e_day(a, N)
        rows69.append(dict(model=model, requests_per_day=N, E_day_lg_kJ=eg / 1e3,
                           E_day_copr_kJ=ea / 1e3, saving_pct=100 * (1 - ea / eg)))
    tag = {"e2b": "Etwo", "e4b": "Efour"}[model]
    mac("Dc%sNmax" % tag, nmax, 0)
    mac("Dc%sSaveMax" % tag, 100 * (1 - e_day(a, nmax) / e_day(g, nmax)), 1)
    mac("Dc%sSaveHundred" % tag, 100 * (1 - e_day(a, 100) / e_day(g, 100)), 1)
    mac("Dc%sIdleDay" % tag, g["p_idle"] * 86400 / 1e3, 0)
for r in rows69:
    assert -1 < r["saving_pct"] < 100
with open(os.path.join(OUT, "t69_dutycycle.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows69[0])); w.writeheader()
    for r in rows69: w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})

with open(os.path.join(OUT, "energy_macros.tex"), "w") as f:
    f.write("% generated by analysis/t68_t69_energy.py -- do not edit\n" + "\n".join(MAC) + "\n")

# pgfplots figure, IEEE column width. Palette: dataviz reference slots 1-2
# (#257de0 blue, #f47230 orange; validated: CVD dE 26.6, normal 35.2). Orange is
# under 3:1 on white, so both lines are direct-labelled and E4B is also dashed.
with open(os.path.join(OUT, "t69_fig.tex"), "w") as f:
    f.write("% generated by analysis/t68_t69_energy.py -- do not edit\n")
    f.write("\\definecolor{serA}{HTML}{257DE0}\\definecolor{serB}{HTML}{F47230}\\definecolor{gridc}{HTML}{E3E3E3}\n")
    f.write("\\begin{tikzpicture}\n\\begin{semilogxaxis}[width=\\columnwidth,height=4.6cm,"
            "xmin=1,xmax=4000,ymin=0,ymax=14,axis lines*=left,axis line style={gray},"
            "xtick={1,10,100,1000},xticklabels={1,10,100,1\\,000},log ticks with fixed point,"
            "minor xtick={},ytick={0,4,8,12},yticklabel={\\pgfmathprintnumber{\\tick}\\,\\%},"
            "ymajorgrids,major grid style={gridc,line width=0.4pt},tick style={draw=none},"
            "xlabel={Requests per day},ylabel={Daily energy saved},"
            "tick label style={font=\\footnotesize},label style={font=\\footnotesize},"
            "clip=false]\n")
    for model, color, dash, lab in (("e2b", "serA", "solid", "E2B"), ("e4b", "serB", "dashed", "E4B")):
        pts = [r for r in rows69 if r["model"] == model]
        coords = " ".join("(%d,%.3f)" % (r["requests_per_day"], r["saving_pct"]) for r in pts)
        last = pts[-1]
        f.write("\\addplot[%s,%s,line width=1.1pt] coordinates {%s};\n" % (color, dash, coords))
        f.write("\\addplot[only marks,mark=*,mark size=1.6pt,%s,mark options={draw=white,line width=0.6pt}] "
                "coordinates {(%d,%.3f)};\n" % (color, last["requests_per_day"], last["saving_pct"]))
        # E4B ends higher: label it above-left of its end; E2B below-right of the curve, inside the axes
        x, y = last["requests_per_day"], last["saving_pct"]
        if model == "e4b":
            f.write("\\node[anchor=south east,font=\\footnotesize] at (axis cs:%.1f,%.3f) {%s: %.1f\\,\\%%};\n"
                    % (x / 1.15, y + 0.4, lab, y))
        else:   # below the blue curve, with a leader up to its end dot
            f.write("\\draw[gray,line width=0.3pt] (axis cs:%d,3.1) -- (axis cs:%d,%.3f);\n" % (x, x, y - 0.5))
            f.write("\\node[anchor=north east,font=\\footnotesize,inner sep=1pt] at (axis cs:%d,3.0) {%s: %.1f\\,\\%%};\n"
                    % (x, lab, y))
    for model, color in (("e2b", "serA"), ("e4b", "serB")):
        r = [x for x in rows69 if x["model"] == model and x["requests_per_day"] == 100][0]
        f.write("\\addplot[only marks,mark=*,mark size=1.3pt,%s,mark options={draw=white,line width=0.5pt}] "
                "coordinates {(100,%.3f)};\n" % (color, r["saving_pct"]))
    r2 = [x for x in rows69 if x["model"] == "e2b" and x["requests_per_day"] == 100][0]["saving_pct"]
    r4 = [x for x in rows69 if x["model"] == "e4b" and x["requests_per_day"] == 100][0]["saving_pct"]
    f.write("\\node[anchor=west,font=\\scriptsize,align=left] at (axis cs:1.3,9.5) "
            "{Dots: 100 requests/day saves %.1f\\,\\%% (E2B)\\\\[-1pt]and %.1f\\,\\%% (E4B): idle power dominates.\\\\[-1pt]"
            "Line ends: the board busy all day.};\n" % (r2, r4))
    f.write("\\end{semilogxaxis}\n\\end{tikzpicture}\n")
print("\n".join(MAC))
