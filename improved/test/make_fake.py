"""Made-up survey export, shaped like the export of the 2019 Global AI in Financial Services Survey as the report
describes it (printed page 21: 151 completed responses, FinTech and Incumbent firms, six main sectors, five headquarters
regions, 33 jurisdictions; partial responses exist because only nine of 55 questions were compulsory).
The six sector names are read from the report PDF (page 21), never typed. Group sizes follow the sample shares of
page 21. The answers are random: no printed result of the report enters this file.
The generator keeps its own record of every firm and writes the true shares for each variant of the switches, by a path
that does not read the export.

Usage: python3 test/make_fake.py <report pdf> <output folder> [seed] [variant]
variant: base (default), dups (three firms answer twice), dk (a 'don't know' code 9 appears).
Writes <output folder>/inputs/survey_export.csv and <output folder>/truth.json.
"""
import csv, json, os, random, sys

import fitz


def sector_names(pdf):
    lines = [l.strip() for l in fitz.open(pdf)[20].get_text().splitlines()]
    i = next(k for k, l in enumerate(lines) if "six main industry sectors" in l or "include the following" in l)
    out = []
    j = i + 1
    while j < len(lines):
        l = lines[j]
        if l.startswith("\u2022"):
            name = l.lstrip("\u2022").strip()
            # a long bullet wraps onto the next line
            if j + 1 < len(lines) and lines[j + 1] and not lines[j + 1].startswith("\u2022") and len(name) > 25:
                name += " " + lines[j + 1]
                j += 1
            out.append(name)
        elif out:
            break
        j += 1
    if len(out) != 6:
        sys.exit("could not read six sector names from page 21: %r" % out)
    return out


def counts(total, shares):
    """Integer group sizes for total firms from percentage shares (largest remainder)."""
    raw = [total * s / 100 for s in shares]
    n = [int(x) for x in raw]
    for k in sorted(range(len(raw)), key=lambda k: raw[k] - n[k], reverse=True)[: total - sum(n)]:
        n[k] += 1
    return n


def main():
    pdf, outdir = sys.argv[1], sys.argv[2]
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    variant = sys.argv[4] if len(sys.argv) > 4 else "base"
    rng = random.Random(seed)
    sectors = sector_names(pdf)  # in the order of the bullet list
    N = 151
    # sample shares of page 21, in the order of the bullet list: Deposits and Lending 40, Investment Management 15, Payments 12,
    # Market Infrastructure and Professional Services 25, Capital Markets 4, Insurance 4
    sec_n = counts(N, [40, 15, 12, 25, 4, 4])
    typ_n = counts(N, [54, 46])
    reg_names = ["Europe", "Asia Pacific", "North America", "Middle East and Africa", "Latin America"]
    reg_n = counts(N, [36, 36, 19, 7, 2])
    countries = {"Europe": ["UK", "Germany", "Switzerland", "France", "Netherlands", "Spain", "Italy", "Sweden", "Ireland", "Luxembourg", "Austria", "Belgium", "Denmark"],
                 "Asia Pacific": ["China", "Singapore", "Hong Kong", "Japan", "India", "Australia", "Indonesia", "Korea", "Malaysia"],
                 "North America": ["US", "Canada"],
                 "Middle East and Africa": ["UAE", "South Africa", "Israel", "Kenya", "Nigeria", "Saudi Arabia", "Egypt"],
                 "Latin America": ["Brazil", "Mexico"]}
    sec = sum(([s] * k for s, k in zip(sectors, sec_n)), [])
    typ = sum(([t] * k for t, k in zip(["FinTech", "Incumbent"], typ_n)), [])
    reg = sum(([g] * k for g, k in zip(reg_names, reg_n)), [])
    rng.shuffle(sec); rng.shuffle(typ); rng.shuffle(reg)

    # random propensities by type and sector (not the report's values)
    lift_t = {t: rng.uniform(-0.8, 0.8) for t in ("FinTech", "Incumbent")}
    lift_s = {s: rng.uniform(-0.8, 0.8) for s in sectors}

    def draw_now(f):
        x = 3.2 - lift_t[f["type"]] - lift_s[f["sector"]] + rng.gauss(0, 1.2)
        return min(6, max(1, int(round(x))))

    def draw_2y(now):
        return max(1, now - rng.choice([0, 0, 1, 1, 1, 2]))

    firms = []
    for i in range(N):
        g = reg[i]
        f = {"firm": "F%04d" % (1000 + i), "type": typ[i], "sector": sec[i], "region": g,
             "country": rng.choice(countries[g]), "status": 1, "w": round(rng.uniform(0.4, 2.5), 3)}
        f["now"] = draw_now(f)
        f["two"] = draw_2y(f["now"])
        if rng.random() < 0.07:
            f["now"] = None
        if rng.random() < 0.08:
            f["two"] = None
        if variant == "dk" and rng.random() < 0.10:
            f["two"] = 9
        firms.append(f)
    # partial responses: not completed, some answered the question, mostly high (so keeping them moves the share)
    partial = []
    for i in range(14):
        g = rng.choice(reg_names)
        p = {"firm": "P%04d" % (5000 + i), "type": rng.choice(["FinTech", "Incumbent"]), "sector": rng.choice(sectors),
             "region": g, "country": rng.choice(countries[g]), "status": 0, "w": round(rng.uniform(0.4, 2.5), 3),
             "now": rng.choice([1, 1, 2, None]), "two": rng.choice([1, 1, 1, 2, None])}
        partial.append(p)
    # duplicates: a second completed response by three firms, with other answers
    dups = []
    if variant == "dups":
        for f in rng.sample(firms, 3):
            d = dict(f)
            d["now"] = 6 if f["now"] != 6 else 5
            d["two"] = 6 if f["two"] != 6 else 5
            dups.append(d)

    rows = firms + partial + dups
    rng.shuffle(rows)
    # the duplicate must come after its first copy for keep_first / keep_last to be defined by row order
    order = {}
    for k, r in enumerate(rows):
        order.setdefault(r["firm"], []).append(k)
    for d in dups:
        a, b = order[d["firm"]]
        if rows[a] is d:
            rows[a], rows[b] = rows[b], rows[a]

    os.makedirs(os.path.join(outdir, "inputs"), exist_ok=True)
    with open(os.path.join(outdir, "inputs", "survey_export.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["RESPONSE_ID", "FIRM_ID", "STATUS", "SUBMITTED", "ENTITY_TYPE", "MAIN_SECTOR", "HQ_REGION", "HQ_COUNTRY",
                    "Q_AI_IMPORTANCE_NOW", "Q_AI_IMPORTANCE_2Y", "WEIGHT"])
        for k, r in enumerate(rows):
            day = 152 + int(120 * k / len(rows))  # June to September 2019
            w.writerow(["R%05d" % (k + 1), r["firm"], r["status"], "2019-%03d" % day, r["type"], r["sector"], r["region"],
                        r["country"], "" if r["now"] is None else r["now"], "" if r["two"] is None else r["two"], r["w"]])

    # truth, from the generator's own record
    def share(fs, key, base="answered", weighted=False, dk="drop"):
        num = den = 0.0
        for f in fs:
            a = f[key]
            if a is None and base == "answered":
                continue
            if a == 9 and dk == "drop":
                continue
            w = f["w"] if weighted else 1.0
            den += w
            num += w if a in (1, 2) else 0.0
        return None if den == 0 else 100 * num / den

    def dist(fs, key):
        ans = [f[key] for f in fs if f[key] is not None and f[key] != 9]
        return {k: 100 * ans.count(k) / len(ans) for k in range(1, 7)}

    first = {f["firm"]: f for f in firms}
    last = dict(first)
    for d in dups:
        last[d["firm"]] = d
    T = {"variant": variant, "seed": seed, "rows_in_file": len(rows), "completed": N + len(dups), "firms": N,
         "answered_two_years": sum(1 for f in firms if f["two"] is not None and f["two"] != 9),
         "answered_now": sum(1 for f in firms if f["now"] is not None),
         "main": share(firms, "two"), "now": share(firms, "now"),
         "main_all_complete": share(firms, "two", base="all_complete"),
         "main_weighted": share(firms, "two", weighted=True),
         "dist_two_years": dist(firms, "two"), "dist_now": dist(firms, "now"),
         "by_entity_type": {t: share([f for f in firms if f["type"] == t], "two") for t in ("FinTech", "Incumbent")},
         "by_sector": {s: share([f for f in firms if f["sector"] == s], "two") for s in sectors},
         "by_region": {g: share([f for f in firms if f["region"] == g], "two") for g in reg_names},
         "by_entity_type_now": {t: share([f for f in firms if f["type"] == t], "now") for t in ("FinTech", "Incumbent")}}
    if variant == "dups":
        T["main_keep_first"] = share(list(first.values()), "two")
        T["main_keep_last"] = share(list(last.values()), "two")
    if variant == "dk":
        T["main_dk_not_high"] = share(firms, "two", dk="count_as_not_high")
        T["answered_two_years_dk_kept"] = sum(1 for f in firms if f["two"] is not None)
    with open(os.path.join(outdir, "truth.json"), "w") as fh:
        json.dump(T, fh, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
