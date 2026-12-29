"""Plant errors, one at a time, in copies of code/ and check that test/test_all.py fails on each.

Usage: python3 test/plant_errors.py <report pdf>
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "..", "code")

# (name, file, text in the code, replacement)
PLANTS = [
    ("P1 top two widened to the top three (moderate counted)", "run_all.py",
     'top = set(S["C2_top_codes"])', 'top = set(S["C2_top_codes"]) | {3}'),
    ("P2 blanks kept in the base under the default", "run_all.py",
     '        if a is None:\n            if S["C5_base"]', '        if a is None and False:\n            if S["C5_base"]'),
    ("P3 partial responses kept", "run_all.py",
     'done = [r for r in rows if to_int(r[C["status"]]) in keep]', 'done = list(rows)'),
    ("P4 the 'currently' column used for the two-year share", "run_all.py",
     'items = {"now": S["C1_col_now"], "two_years": S["C1_col_two_years"]}',
     'items = {"now": S["C1_col_now"], "two_years": S["C1_col_now"]}'),
    ("P5 groups by entity type taken from the region column", "run_all.py",
     'col = C[g]', 'col = C["region" if g == "entity_type" else g]'),
    ("P6 weights ignored when the weight switch is on", "run_all.py",
     'return float(w)', 'return 1.0'),
    ("P7 duplicate firm rows passed without a stop", "run_all.py",
     'if dups:\n            stop(', 'if False:\n            stop('),
    ("P8 overall share as the plain mean of the entity-type shares", "run_all.py",
     'res["main"] = res["all"]["two_years"]["share"]',
     'res["main"] = sum(v["two_years"]["share"] for v in res["groups"]["entity_type"].values()) / len(res["groups"]["entity_type"])'),
]


def main():
    pdf = sys.argv[1]
    caught = 0
    lines = []
    for name, fname, old, new in PLANTS:
        d = tempfile.mkdtemp(prefix="p3294-")
        cdir = os.path.join(d, "code")
        shutil.copytree(CODE, cdir)
        p = os.path.join(cdir, fname)
        src = open(p).read()
        if src.count(old) != 1:
            sys.exit("plant %s: text found %d times, not once" % (name, src.count(old)))
        open(p, "w").write(src.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, "test_all.py"), pdf, cdir, "--quiet"], capture_output=True, text=True)
        last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()[-200:]
        ok = r.returncode != 0
        caught += ok
        lines.append("%s\t%s\t%s" % ("caught" if ok else "NOT CAUGHT", name, last))
        shutil.rmtree(d)
    print("\n".join(lines))
    print("%d of %d planted errors caught" % (caught, len(PLANTS)))
    sys.exit(0 if caught == len(PLANTS) else 1)


if __name__ == "__main__":
    main()
