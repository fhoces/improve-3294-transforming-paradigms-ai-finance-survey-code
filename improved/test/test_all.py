"""Checks of code/run_all.py on made-up exports (test/make_fake.py), against the generator's own true shares.

Usage: python3 test/test_all.py <report pdf> [<code folder>] [--quiet]
Writes test results to stdout; exit 1 if any check fails. Made-up files go in a fresh temporary folder.
"""
import csv, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOL = 0.0001  # outputs are written with four decimals

results = []


def check(name, got, want):
    if isinstance(want, str) or isinstance(got, str):
        ok = got == want
    elif got is None or want is None:
        ok = got is None and want is None
    else:
        ok = abs(got - want) <= TOL
    results.append((ok, name, got, want))


def run(code_dir, inputs, out, settings=None):
    cmd = [sys.executable, os.path.join(code_dir, "run_all.py"), inputs, out]
    if settings:
        cmd += ["--settings", settings]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def read_summary(out):
    d = {}
    for l in open(os.path.join(out, "summary.txt")):
        k, v = l.rsplit(":", 1)
        d[k.strip()] = float(v)
    return d


def num(v):
    return None if v == "" else float(v)


def read_tsv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def settings_with(code_dir, tmp, name, **kw):
    S = json.load(open(os.path.join(code_dir, "settings.json")))
    for k, v in kw.items():
        if k == "columns":
            S["columns"].update(v)
        else:
            S[k] = v
    p = os.path.join(tmp, name + ".json")
    json.dump(S, open(p, "w"))
    return p


def main():
    args = [a for a in sys.argv[1:] if a != "--quiet"]
    quiet = "--quiet" in sys.argv
    pdf = args[0]
    code_dir = os.path.abspath(args[1]) if len(args) > 1 else os.path.join(HERE, "..", "code")
    tmp = tempfile.mkdtemp(prefix="t3294-")

    def fake(seed, variant):
        d = os.path.join(tmp, "%s-%d" % (variant, seed))
        subprocess.run([sys.executable, os.path.join(HERE, "make_fake.py"), pdf, d, str(seed), variant], check=True)
        return d, json.load(open(os.path.join(d, "truth.json")))

    for seed in (1, 2, 3):
        d, T = fake(seed, "base")
        tag = "seed %d: " % seed
        out = os.path.join(d, "out")
        rc, msg = run(code_dir, os.path.join(d, "inputs"), out)
        if rc != 0:
            results.append((False, tag + "default run", msg.strip()[-200:], "exit 0"))
            continue
        s = read_summary(out)
        for k in ("rows_in_file", "completed", "firms", "answered_two_years", "answered_now"):
            check(tag + "count " + k, s[k], T[k])
        check(tag + "MAIN share in two years", s["MAIN share high or very high in two years (pct)"], T["main"])
        check(tag + "share now", s["share high or very high now (pct)"], T["now"])
        for r in read_tsv(os.path.join(out, "distribution.tsv")):
            key = "dist_two_years" if r["item"] == "two_years" else "dist_now"
            check(tag + "%s code %s" % (key, r["code"]), num(r["share_pct"]), T[key][r["code"]])
        for g in ("entity_type", "sector", "region"):
            for r in read_tsv(os.path.join(out, "by_%s.tsv" % g)):
                check(tag + "by %s %s, two years" % (g, r["group"]), num(r["high_two_years_pct"]), T["by_" + g].get(r["group"], "no such group"))
        for r in read_tsv(os.path.join(out, "by_entity_type.tsv")):
            check(tag + "by entity_type %s, now" % r["group"], num(r["high_now_pct"]), T["by_entity_type_now"].get(r["group"], "no such group"))
        # switches
        o2 = os.path.join(d, "out-all-complete")
        rc, msg = run(code_dir, os.path.join(d, "inputs"), o2, settings_with(code_dir, tmp, "c5-%d" % seed, C5_base="all_complete"))
        check(tag + "C5 all_complete base", read_summary(o2)["MAIN share high or very high in two years (pct)"] if rc == 0 else None, T["main_all_complete"])
        o3 = os.path.join(d, "out-weights")
        rc, msg = run(code_dir, os.path.join(d, "inputs"), o3, settings_with(code_dir, tmp, "c7-%d" % seed, C7_weights="column"))
        check(tag + "C7 weights column", read_summary(o3)["MAIN share high or very high in two years (pct)"] if rc == 0 else None, T["main_weighted"])
        o4 = os.path.join(d, "out-sum-rounded")
        rc, msg = run(code_dir, os.path.join(d, "inputs"), o4, settings_with(code_dir, tmp, "c9-%d" % seed, C9_main_share="sum_of_rounded"))
        want = float(sum(int(T["dist_two_years"][k] + 0.5) for k in ("1", "2")))
        check(tag + "C9 sum_of_rounded", read_summary(o4)["MAIN share high or very high in two years (pct)"] if rc == 0 else None, want)
        # a missing column must stop the run
        o5 = os.path.join(d, "out-missing")
        rc, msg = run(code_dir, os.path.join(d, "inputs"), o5, settings_with(code_dir, tmp, "miss-%d" % seed, C1_col_two_years="Q_NOT_THERE"))
        check(tag + "missing question column stops", "stop" if rc != 0 and "STOP" in msg else "ran", "stop")

    # duplicate firms
    d, T = fake(4, "dups")
    rc, msg = run(code_dir, os.path.join(d, "inputs"), os.path.join(d, "out"))
    check("dups: default stops on repeated firm ids", "stop" if rc != 0 and "repeat" in msg else "ran", "stop")
    for rule, key in (("keep_first", "main_keep_first"), ("keep_last", "main_keep_last")):
        o = os.path.join(d, "out-" + rule)
        rc, msg = run(code_dir, os.path.join(d, "inputs"), o, settings_with(code_dir, tmp, rule, C4_duplicates=rule))
        check("dups: C4 " + rule, read_summary(o)["MAIN share high or very high in two years (pct)"] if rc == 0 else None, T[key])
        if rc == 0:
            check("dups: C4 %s firms" % rule, read_summary(o)["firms"], T["firms"])

    # 'don't know' code
    d, T = fake(5, "dk")
    rc, msg = run(code_dir, os.path.join(d, "inputs"), os.path.join(d, "out"))
    check("dk: code 9 off the scale stops by default", "stop" if rc != 0 and "not on the scale" in msg else "ran", "stop")
    o = os.path.join(d, "out-drop")
    rc, msg = run(code_dir, os.path.join(d, "inputs"), o, settings_with(code_dir, tmp, "dk-drop", C6_dont_know_codes=[9]))
    check("dk: C6 drop", read_summary(o)["MAIN share high or very high in two years (pct)"] if rc == 0 else None, T["main"])
    if rc == 0:
        check("dk: C6 drop, answered count", read_summary(o)["answered_two_years"], T["answered_two_years"])
    o = os.path.join(d, "out-nothigh")
    rc, msg = run(code_dir, os.path.join(d, "inputs"), o, settings_with(code_dir, tmp, "dk-nh", C6_dont_know_codes=[9], C6_dont_know="count_as_not_high"))
    check("dk: C6 count_as_not_high", read_summary(o)["MAIN share high or very high in two years (pct)"] if rc == 0 else None, T["main_dk_not_high"])

    bad = [r for r in results if not r[0]]
    for ok, name, got, want in results:
        if not quiet or not ok:
            print("%s\t%s\tours=%s\ttrue=%s" % ("passed" if ok else "FAILED", name, got, want))
    print("%d checks, %d failed" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
