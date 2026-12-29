"""For a holder of the answers: compare an output folder of code/run_all.py with the values the report prints
(test/printed.tsv), by the census match rule: within 4 percent in levels and the same direction, and, for a number of one
or two digits, rounding to the printed whole percent. Both must hold.
Also, with --base-diagnostic, list the base sizes from 100 to 151 that the six rounded shares of a Figure 3.1 bar allow
(arithmetic on printed results; a diagnostic, not a check).

Usage: python3 test/compare_printed.py <output folder>
       python3 test/compare_printed.py --base-diagnostic
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def printed():
    with open(os.path.join(HERE, "printed.tsv"), newline="") as f:
        return {r["key"]: r for r in csv.DictReader(f, delimiter="\t")}


def match(ours, target):
    band = abs(ours - target) <= 0.04 * abs(target)
    rounds = int(ours + 0.5) == int(target)
    return band and rounds


def compatible_bases(pcts, lo=100, hi=151):
    ok = []
    for n in range(lo, hi + 1):
        sets = [[c for c in range(n + 1) if int(100 * c / n + 0.5) == p] for p in pcts]
        reach = {0}
        for s in sets:
            reach = {r + c for r in reach for c in s if r + c <= n}
        if n in reach:
            ok.append(n)
    return ok


def main():
    P = printed()
    if sys.argv[1:] == ["--base-diagnostic"]:
        for key in ("dist_two_years", "dist_now"):
            pcts = [int(x) for x in P[key]["printed_pct"].split(",")]
            print("%s %s: base sizes 100 to 151 that fit: %s" % (key, pcts, compatible_bases(pcts)))
        return
    out = sys.argv[1]
    summ = {}
    for l in open(os.path.join(out, "summary.txt")):
        k, v = l.rsplit(":", 1)
        summ[k.strip()] = float(v)
    ours = {"main_two_years_high": summ["MAIN share high or very high in two years (pct)"],
            "all_now_high": summ["share high or very high now (pct)"]}
    for g in ("entity_type", "sector"):
        with open(os.path.join(out, "by_%s.tsv" % g), newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                for it, col in (("two_years", "high_two_years_pct"), ("now", "high_now_pct")):
                    if r[col] != "":
                        ours["%s:%s:%s" % (g, r["group"], it)] = float(r[col])
    for k, r in P.items():
        if k.startswith("dist_"):
            continue
        t = float(r["printed_pct"])
        if k not in ours:
            print("absent\t%s\tprinted=%s" % (k, r["printed_pct"]))
            continue
        print("%s\t%s\tours=%.2f\tprinted=%s\t%s" % ("MATCH" if match(ours[k], t) else "MISS", k, ours[k], r["printed_pct"], r["place"]))


if __name__ == "__main__":
    main()
