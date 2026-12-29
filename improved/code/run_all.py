"""From a respondent export of the 2019 Global AI in Financial Services Survey to the share of firms that rate AI of
'high' or 'very high' importance to their business, now and in two years (report, Figure 3.1, printed page 40), by entity
type (Figure 3.2, page 41) and by main sector (Figure 3.3, page 42).

Usage: python3 code/run_all.py <inputs folder> [<output folder>] [--settings <file>]
The inputs folder holds the survey export named in settings.json (CSV, one header row of column names).
Every open choice is a switch in settings.json; out/choices.tsv gives its place in the report.
Our code, never run on the authors' data: the answers are not public.
"""
import csv
import json
import os
import sys


def stop(msg):
    sys.exit("STOP: " + msg)


def to_int(v):
    v = (v or "").strip()
    if v == "":
        return None
    try:
        return int(float(v))
    except ValueError:
        stop("value %r is not a number" % v)


def read_export(path):
    if not os.path.exists(path):
        stop("survey export not found: " + path)
    with open(path, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        rows = list(rd)
        names = rd.fieldnames or []
    if not rows:
        stop("survey export has no data rows")
    return names, rows


def select_firms(rows, names, S):
    """Steps a and b: completed responses (C3), one row per firm (C4)."""
    C = S["columns"]
    need = [C[k] for k in ("response_id", "firm_id", "status", "entity_type", "sector", "region")]
    need += [S["C1_col_now"], S["C1_col_two_years"]]
    if S["C7_weights"] == "column":
        need.append(C["weight"])
    for c in need:
        if c not in names:
            stop("column %s missing from the export" % c)
    flow = {"rows_in_file": len(rows)}
    keep = set(S["C3_complete_codes"])
    done = [r for r in rows if to_int(r[C["status"]]) in keep]
    flow["completed"] = len(done)
    seen = {}
    for r in done:
        seen.setdefault(r[C["firm_id"]], []).append(r)
    dups = {k: v for k, v in seen.items() if len(v) > 1}
    rule = S["C4_duplicates"]
    if rule == "stop_if_duplicates":
        if dups:
            stop("%d firm ids repeat among completed responses (first: %s); set C4_duplicates" % (len(dups), sorted(dups)[0]))
        firms = done
    elif rule in ("keep_first", "keep_last"):
        firms = [v[0] if rule == "keep_first" else v[-1] for v in seen.values()]
    else:
        stop("unknown C4_duplicates")
    flow["firms"] = len(firms)
    return firms, flow


def code_of(r, col, S):
    a = to_int(r[col])
    if a is None:
        return None
    if str(a) not in S["C2_scale"] and a not in S["C6_dont_know_codes"]:
        stop("answer code %s of response %s in %s is not on the scale in settings" % (a, r[S["columns"]["response_id"]], col))
    return a


def weight_of(r, S):
    if S["C7_weights"] == "none":
        return 1.0
    if S["C7_weights"] == "column":
        w = (r[S["columns"]["weight"]] or "").strip()
        if w == "":
            stop("blank weight for response %s" % r[S["columns"]["response_id"]])
        return float(w)
    stop("unknown C7_weights")


def tally(firms, col, S):
    """One item (one column): base, weighted counts by scale point, share 'high' or 'very high' (C2, C5, C6, C7)."""
    top = set(S["C2_top_codes"])
    dk = set(S["C6_dont_know_codes"])
    by = {int(k): 0.0 for k in S["C2_scale"]}
    base = 0.0
    n = 0
    hi = 0.0
    for r in firms:
        a = code_of(r, col, S)
        if a is None:
            if S["C5_base"] == "answered":
                continue
            if S["C5_base"] != "all_complete":
                stop("unknown C5_base")
        elif a in dk:
            if S["C6_dont_know"] == "drop":
                continue
            if S["C6_dont_know"] != "count_as_not_high":
                stop("unknown C6_dont_know")
        w = weight_of(r, S)
        n += 1
        base += w
        if a in by:
            by[a] += w
        if a in top:
            hi += w
    if n == 0:
        return {"n": 0, "base": 0.0, "share": None, "dist": {k: None for k in by}}
    return {"n": n, "base": base, "share": 100 * hi / base, "dist": {k: 100 * v / base for k, v in by.items()}}


def round_half_up(x):
    return None if x is None else int(x + 0.5)


def compute(inputs, S):
    names, rows = read_export(os.path.join(inputs, S["export_csv"]))
    firms, flow = select_firms(rows, names, S)
    C = S["columns"]
    items = {"now": S["C1_col_now"], "two_years": S["C1_col_two_years"]}
    res = {"flow": flow, "all": {}, "groups": {}}
    for it, col in items.items():
        res["all"][it] = tally(firms, col, S)
    flow["answered_two_years"] = res["all"]["two_years"]["n"]
    flow["answered_now"] = res["all"]["now"]["n"]
    for g in ("entity_type", "sector", "region"):
        col = C[g]
        labels = sorted(set(r[col] for r in firms))
        res["groups"][g] = {}
        for lab in labels:
            sub = [r for r in firms if r[col] == lab]
            res["groups"][g][lab] = {it: tally(sub, col, S) for it, col in items.items()}
    if S["C9_main_share"] == "pooled":
        res["main"] = res["all"]["two_years"]["share"]
    elif S["C9_main_share"] == "sum_of_rounded":
        d = res["all"]["two_years"]["dist"]
        res["main"] = float(sum(round_half_up(d[k]) for k in S["C2_top_codes"]))
    else:
        stop("unknown C9_main_share")
    return res


def fmt(x):
    return "" if x is None else "%.4f" % x


def write_outputs(res, S, out):
    os.makedirs(out, exist_ok=True)
    scale = {int(k): v for k, v in S["C2_scale"].items()}
    with open(os.path.join(out, "distribution.tsv"), "w") as f:
        f.write("item\tbase_n\tcode\tanswer\tshare_pct\tshare_rounded\n")
        for it in ("now", "two_years"):
            t = res["all"][it]
            for k in sorted(scale):
                f.write("%s\t%d\t%d\t%s\t%s\t%s\n" % (it, t["n"], k, scale[k], fmt(t["dist"][k]), round_half_up(t["dist"][k])))
    shown = set(S["C8_sectors_shown"])
    notes = {"entity_type": "Figure 3.2, page 41", "sector": "Figure 3.3, page 42", "region": "not printed in the report"}
    for g in ("entity_type", "sector", "region"):
        with open(os.path.join(out, "by_%s.tsv" % g), "w") as f:
            f.write("group\tin_report\tbase_now\thigh_now_pct\tbase_two_years\thigh_two_years_pct\thigh_two_years_rounded\n")
            for lab, v in res["groups"][g].items():
                inrep = notes[g] if g != "sector" else (notes[g] if lab in shown else "not shown in Figure 3.3")
                f.write("%s\t%s\t%d\t%s\t%d\t%s\t%s\n" % (lab, inrep, v["now"]["n"], fmt(v["now"]["share"]),
                        v["two_years"]["n"], fmt(v["two_years"]["share"]), round_half_up(v["two_years"]["share"])))
    with open(os.path.join(out, "summary.txt"), "w") as f:
        for k, v in res["flow"].items():
            f.write("%s: %d\n" % (k, v))
        f.write("share high or very high now (pct): %s\n" % fmt(res["all"]["now"]["share"]))
        f.write("MAIN share high or very high in two years (pct): %s\n" % fmt(res["main"]))
        f.write("MAIN rounded to a whole percent: %s\n" % round_half_up(res["main"]))


def main():
    args = sys.argv[1:]
    here = os.path.dirname(os.path.abspath(__file__))
    sfile = os.path.join(here, "settings.json")
    if "--settings" in args:
        i = args.index("--settings")
        sfile = args[i + 1]
        del args[i:i + 2]
    if not args:
        stop("usage: python3 code/run_all.py <inputs folder> [<output folder>] [--settings <file>]")
    inputs = args[0]
    out = args[1] if len(args) > 1 else os.path.join(here, "..", "out", "run")
    with open(sfile) as f:
        S = json.load(f)
    res = compute(inputs, S)
    write_outputs(res, S, out)
    print(open(os.path.join(out, "summary.txt")).read(), end="")


if __name__ == "__main__":
    main()
