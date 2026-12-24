"""Six sourcing checks that need exact math. Python standard library only.

  python3 sourcing.py quotes    examples/quotes.csv --qty 500 --rev B --fx CNY=7.10
  python3 sourcing.py variance  examples/receipts.csv
  python3 sourcing.py shortages examples/shortages.csv --today 2027-01-04
  python3 sourcing.py savings   examples/savings.csv
  python3 sourcing.py forecast  examples/forecast.csv --weeks 26
  python3 sourcing.py suppliers examples/supplier_issues.csv --today 2027-01-18

All prices are reported in US dollars. A blank cell is reported as a question, never filled with a guess.
"""
import argparse, csv, re
from datetime import date, timedelta


def read(path):
    with open(path, newline="") as f:
        return [{k.strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def num(text):
    """'$1,200.50' -> 1200.5, blank -> None. Anything else unreadable stops the run."""
    text = text.replace("$", "").replace(",", "").strip()
    return float(text) if text else None


def money(x, digits=0):
    return "" if x is None else f"{'-' if x < 0 else ''}${abs(x):,.{digits}f}"


def table(headers, rows):
    rows = [[str(c) for c in r] for r in rows]
    widths = [max(len(r[i]) for r in [headers] + rows) for i in range(len(headers))]
    line = lambda r: "  ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip()
    return "\n".join([line(headers), line(["-" * w for w in widths])] + [line(r) for r in rows])


def report(headers, rows, notes, title="Check before you decide:"):
    return table(headers, rows) + ("\n\n" + title + "\n" + "\n".join(f"- {n}" for n in notes) if notes else "")


# ---------------------------------------------------------------- quotes

def supplier_key(name):
    """'Fir Tool & Die' and 'Fir Tool and Die, Inc.' are one supplier."""
    words = re.sub(r"[^a-z0-9 ]", " ", name.lower().replace("&", " and ")).split()
    return " ".join(w for w in words if w not in {"inc", "llc", "ltd", "co", "corp", "company"})


def weeks(text):
    """Lead time in weeks. '30 business days' is 6 weeks, '28 days' is 4."""
    m = re.fullmatch(r"([\d.]+)\s*(business days?|days?|weeks?)", text.lower())
    if not m:
        return None
    n, unit = float(m[1]), m[2]
    return n / 5 if unit.startswith("business") else n / 7 if unit.startswith("day") else n


def compare_quotes(rows, qty, rev=None, fx=None):
    """Latest quote per supplier, at the price for this quantity, as first-year cost."""
    fx, notes, groups, out = fx or {}, [], {}, []
    for r in rows:
        groups.setdefault(supplier_key(r["supplier"]), []).append(r)
    for quotes in groups.values():
        name = quotes[0]["supplier"]
        spellings = sorted({q["supplier"] for q in quotes})
        if len(spellings) > 1:
            notes.append(f"Counted as one supplier: {' / '.join(spellings)} (confirm they are the same company).")
        if rev:
            old = [q for q in quotes if q["drawing_rev"] != rev]
            quotes = [q for q in quotes if q["drawing_rev"] == rev]
            if not quotes:
                notes.append(f"{name}: quoted drawing revision {old[0]['drawing_rev'] or '(not given)'}, not {rev}. Left out; ask for a new quote.")
                continue
        newest = max(q["quote_date"] for q in quotes)
        if any(q["quote_date"] < newest for q in quotes):
            notes.append(f"{name}: used the {newest} quote, not the older one.")
        quotes = [q for q in quotes if q["quote_date"] == newest]
        fits = [q for q in quotes if (num(q["min_qty"]) or 0) <= qty]
        if not fits:
            low = min(num(q["min_qty"]) for q in quotes)
            notes.append(f"{name}: smallest order is {low:,.0f}, above the {qty:,} needed. Left out; ask for a price at {qty:,}.")
            continue
        q = max(fits, key=lambda q: num(q["min_qty"]) or 0)
        cur = q["currency"] or "USD"
        if cur != "USD" and cur not in fx:
            raise SystemExit(f"{name} quoted in {cur}. Add the rate, for example --fx {cur}=7.10 ({cur} per 1 USD).")
        rate = 1 if cur == "USD" else fx[cur]
        price = num(q["price"])
        if price is None:
            notes.append(f"{name}: no price given. Left out.")
            continue
        piece = price / rate / (num(q["price_per"]) or 1)
        freight, duty, tooling = num(q["freight_each_usd"]), num(q["duty_pct"]), num(q["tooling_usd"])
        missing = [label for label, v in [("freight", freight), ("duty", duty), ("tooling", tooling), ("lead time", weeks(q["lead_time"]))] if v is None]
        if missing:
            notes.append(f"{name}: did not give {', '.join(missing)}. Ask before choosing.")
        landed = piece * (1 + (duty or 0) / 100) + (freight or 0)
        out.append({"supplier": name, "piece": piece, "landed": landed, "tooling": tooling or 0,
                    "year1": landed * qty + (tooling or 0), "weeks": weeks(q["lead_time"]),
                    "complete": not {"freight", "duty", "tooling"} & set(missing)})
    out.sort(key=lambda o: o["year1"])
    if out and not out[0]["complete"]:
        notes.insert(0, f"{out[0]['supplier']} looks cheapest, but its cost is not complete. Do not award yet.")
    return out, notes


def show_quotes(a):
    fx = dict((k, float(v)) for k, v in (x.split("=") for x in a.fx))
    out, notes = compare_quotes(read(a.file), a.qty, a.rev, fx)
    rows = [[i + 1, o["supplier"], money(o["piece"], 2), money(o["landed"], 2), money(o["tooling"]), money(o["year1"]),
             "ask" if o["weeks"] is None else f"{o['weeks']:.0f} weeks", "yes" if o["complete"] else "NO"] for i, o in enumerate(out)]
    return f"{len(out)} suppliers can be compared at {a.qty:,} pieces\n\n" + report(
        ["#", "Supplier", "Price each", "With freight, duty", "Tooling", "First year", "Lead time", "Cost complete"], rows, notes)


# ---------------------------------------------------------------- variance

def price_variance(rows):
    """(paid - standard) x quantity. Plus means we paid more than planned."""
    out = []
    for r in rows:
        qty, std, paid, last, usual = (num(r[k]) for k in ("qty", "standard", "paid", "last_paid", "usual_qty"))
        if not std:
            out.append({**r, "variance": None, "cause": "No standard cost", "next": "Set the standard with Finance, then measure"})
            continue
        v = round((paid - std) * qty, 2)
        if v == 0:
            cause, step = "On plan", ""
        elif last is None:
            cause, step = "First purchase", "Check the quote behind the standard"
        elif paid == last:
            cause, step = "Standard is out of date", "Update it at the next cost reset"
        elif paid > last and usual and qty < usual / 2:
            cause, step = "Small order", "Combine orders or ask for a price by volume"
        elif paid > last:
            cause, step = "Supplier raised the price", "Ask what changed: material, processing, or labor"
        else:
            cause, step = "Price came down", "Confirm it will last, then update the standard"
        out.append({**r, "variance": v, "cause": cause, "next": step})
    return sorted(out, key=lambda o: -abs(o["variance"]) if o["variance"] is not None else float("-inf"))


def show_variance(a):
    out = price_variance(read(a.file))
    known = [o["variance"] for o in out if o["variance"] is not None]
    over, under = sum(v for v in known if v > 0), sum(v for v in known if v < 0)
    skipped = len(known) < len(out)
    return report(["Part", "Supplier", "Variance", "Likely cause", "Next step"],
                  [[o["part"], o["supplier"], "not known" if o["variance"] is None else money(o["variance"]), o["cause"], o["next"]] for o in out],
                  [f"Over plan {money(over)}, under plan {money(-under)}, net {money(over + under)}."]
                  + ([f"Not in the total, because there is no standard cost: {', '.join(o['part'] for o in out if o['variance'] is None)}."] if skipped else [])
                  + ["The cause is a starting point from the numbers. Confirm it before reporting it."], "Summary:")


# ---------------------------------------------------------------- shortages

def rank_shortages(rows, today):
    """When does each part run out, and does the next delivery land before that?"""
    out = []
    for r in rows:
        use, stock = num(r["weekly_use"]), num(r["on_hand"])
        if not use or stock is None:
            out.append({**r, "runs_out": None, "gap": None, "value": num(r["weekly_revenue_at_risk"]) or 0, "rank": 1, "status": "Data missing", "next": "Get stock on hand and weekly use"})
            continue
        runs_out = today + timedelta(days=int(stock / use * 7))
        due = date.fromisoformat(r["next_delivery"]) if r["next_delivery"] else None
        gap = (due - runs_out).days if due else None
        confirmed = r["confirmed"].lower() == "yes"
        if due is None or gap > 0:
            rank, status = 0, "Will run out"
            step = "Ask for a partial shipment now; check the other approved source" if (num(r["approved_sources"]) or 0) > 1 else "Ask for a partial shipment now; start an alternate with Engineering"
        elif not confirmed:
            rank, status, step = 2, "Date not confirmed", "Get the ship date in writing"
        else:
            rank, status, step = 3, "Covered", ""
        out.append({**r, "runs_out": runs_out, "gap": gap, "value": num(r["weekly_revenue_at_risk"]) or 0, "rank": rank, "status": status, "next": step})
    return sorted(out, key=lambda o: (o["rank"], -o["value"], o["runs_out"] or date.min))


def show_shortages(a):
    out = rank_shortages(read(a.file), date.fromisoformat(a.today) if a.today else date.today())
    gap = lambda o: "no delivery date" if o["status"] == "Will run out" and o["gap"] is None else f"{o['gap']} days" if (o["gap"] or 0) > 0 else ""
    return table(["#", "Part", "Supplier", "Status", "Runs out", "Days without parts", "Revenue a week", "Next step"],
                 [[i + 1, o["part"], o["supplier"], o["status"], o["runs_out"] or "", gap(o), money(o["value"]), o["next"]] for i, o in enumerate(out)])


# ---------------------------------------------------------------- savings

def total_savings(rows):
    """Planned and realized savings, with price cuts and avoided increases kept apart."""
    seen, notes, out = set(), [], []
    totals = {k: {"planned": 0, "realized": 0} for k in ("cut", "avoided")}
    for r in rows:
        if r["id"] in seen:
            notes.append(f"{r['id']} is listed more than once. Counted once; check that the lines are the same project.")
            continue
        seen.add(r["id"])
        if r["type"] not in totals:
            raise SystemExit(f"{r['id']}: type must be 'cut' or 'avoided', not '{r['type']}'.")
        each = num(r["old_price"]) - num(r["new_price"])
        planned, realized = each * num(r["yearly_qty"]), each * (num(r["received_qty"]) or 0)
        if each < 0:
            notes.append(f"{r['id']} is a price increase. It lowers the total.")
        totals[r["type"]]["planned"] += planned
        totals[r["type"]]["realized"] += realized
        out.append({**r, "planned": planned, "realized": realized})
    return out, totals, notes


def show_savings(a):
    out, t, notes = total_savings(read(a.file))
    label = {"cut": "Price cut", "avoided": "Increase avoided"}
    rows = [[o["id"], o["project"], label[o["type"]], money(o["planned"]), money(o["realized"])] for o in out]
    rows += [["", f"TOTAL {label[k].lower()}", "", money(v["planned"]), money(v["realized"])] for k, v in t.items()]
    return report(["ID", "Project", "Type", "Planned a year", "Realized so far"], rows,
                  notes + ["Realized counts only parts received at the new price. The two types are never added together."], "Notes:")


# ---------------------------------------------------------------- forecast

def coverage(rows, horizon):
    """Weeks of cover against lead time, and how much to order for the horizon."""
    out = []
    for r in rows:
        demand, stock, due, lead, moq = (num(r[k]) for k in ("weekly_demand", "on_hand", "on_order", "lead_weeks", "min_qty"))
        used = num(r["weekly_used_last_year"])
        if not demand:
            out.append({**r, "cover": None, "need": None, "status": "No demand given", "next": "Confirm the build plan for this part"})
            continue
        cover = (stock + (due or 0)) / demand
        need = max(0.0, demand * horizon - stock - (due or 0))
        if moq and need:
            need = max(need, moq)
        if lead is None:
            status, step = "Lead time not known", "Ask the supplier for the lead time"
        elif cover < lead:
            status, step = "Short before the next lot can arrive", "Order now and ask the supplier to pull the date in"
        elif cover > horizon * 1.5:
            status, step = "More than needed", "Hold the next order and use up stock first"
        else:
            status, step = "Covered", ""
        if used and demand > used * 1.5:
            step = (step + " " if step else "") + f"Demand is {demand / used:.1f}x last year's use: confirm before sending it."
        out.append({**r, "cover": cover, "need": need, "status": status, "next": step.strip()})
    order = {"Short before the next lot can arrive": 0, "Lead time not known": 1, "No demand given": 2, "More than needed": 3, "Covered": 4}
    return sorted(out, key=lambda o: (order[o["status"]], o["cover"] if o["cover"] is not None else 0))


def show_forecast(a):
    out = coverage(read(a.file), a.weeks)
    rows = [[o["part"], o["supplier"], o["status"], "" if o["cover"] is None else f"{o['cover']:.0f}",
             o["lead_weeks"] or "ask", "" if o["need"] is None else f"{o['need']:,.0f}", o["next"]] for o in out]
    return report(["Part", "Supplier", "Status", "Weeks of cover", "Lead weeks", f"Order for {a.weeks} weeks", "Next step"], rows,
                  ["Cover counts stock on hand plus confirmed orders only.",
                   "Mark each line firm or forecast before sending it to a supplier."], "Before you send it:")


# ---------------------------------------------------------------- suppliers

# The person in the middle hears problems from both sides, so each issue says who it is waiting on.
# Waiting on the supplier: go up through the supplier. Waiting on one of your teams: go up through that team.
SUPPLIER_PATH = ["Supplier's daily contact", "Supplier's account manager", "Supplier's operations manager", "Supplier's executive, with one of yours"]
TEAM_PATH = ["{}", "{} manager", "{} director", "Your executive"]
# Days past the due date before an issue moves to level 2, 3, and 4. Change these to fit your company.
NORMAL, URGENT = (1, 7, 14), (0, 2, 5)
QUIET_DAYS = 7


def is_supplier(side):
    return side.lower() == "supplier"


def contact(issue, level):
    if not issue["waiting_on"]:
        return "nobody named"
    return SUPPLIER_PATH[level - 1] if is_supplier(issue["waiting_on"]) else TEAM_PATH[level - 1].format(issue["waiting_on"])


def also_tell(issue):
    """The other side: whoever is waiting for this to be fixed."""
    if is_supplier(issue["waiting_on"]):
        return "" if is_supplier(issue["raised_by"]) else issue["raised_by"]
    return "Supplier" if is_supplier(issue["raised_by"]) or not issue["raised_by"] else f"Supplier, {issue['raised_by']}"


def track_suppliers(rows, today):
    """The level each open issue should be at today, and one summary line per supplier."""
    issues, notes, suppliers, history = [], [], {}, {}
    for r in rows:
        key = supplier_key(r["supplier"])
        history.setdefault((key, r["type"]), []).append(r["id"])
        if r["status"].lower() == "closed":
            continue
        urgent = r["stops_work"].lower() == "yes"
        due = date.fromisoformat(r["due"]) if r["due"] else None
        late = (today - due).days if due else None
        quiet = (today - date.fromisoformat(r["last_update"] or r["opened"])).days
        now = int(num(r["level"]) or 1)
        # Work has stopped or will stop: start at level 2 even before a date is missed.
        should = 2 if urgent else 1
        if late is not None and late > 0:
            should = max(should, 1 + sum(late >= d for d in (URGENT if urgent else NORMAL)))
        if not r["waiting_on"]:
            rank, step = 1, "Decide who has to act next"
        elif should > now:
            rank, step = 0, f"Escalate to level {should}: {contact(r, should)}"
        elif due is None:
            rank, step = 1, f"Get a date in writing from: {contact(r, now)}"
        elif late > 0:
            rank, step = 1, f"Overdue: get a new date from: {contact(r, now)}"
        elif quiet >= QUIET_DAYS:
            rank, step = 2, f"No update for {quiet} days: ask {contact(r, now)}"
        else:
            rank, step = 3, "On track"
        o = {**r, "key": key, "age": (today - date.fromisoformat(r["opened"])).days, "late": late, "now": now,
             "should": max(should, now), "value": num(r["value_usd"]) or 0, "rank": rank, "urgent": urgent, "next": step}
        issues.append(o)
        s = suppliers.setdefault(key, {"supplier": r["supplier"], "open": 0, "on_them": 0, "on_us": 0, "shortages": 0, "invoices": 0, "unpaid": 0, "oldest": 0, "level": 1, "act": 0})
        s["open"] += 1
        if r["waiting_on"]:
            s["on_them" if is_supplier(r["waiting_on"]) else "on_us"] += 1
        s["shortages"] += r["type"] == "shortage"
        if r["type"] == "invoice":
            s["invoices"] += 1
            s["unpaid"] += o["value"]
        s["oldest"], s["level"] = max(s["oldest"], o["age"]), max(s["level"], o["should"])
        s["act"] += rank < 3
    for (key, kind), ids in history.items():
        if len(ids) > 1 and key in suppliers:
            notes.append(f"{suppliers[key]['supplier']}: {len(ids)} {kind} issues on record ({', '.join(ids)}). Fix the cause, not only the latest one.")
    for s in suppliers.values():
        if s["shortages"] and s["invoices"]:
            notes.insert(0, f"{s['supplier']}: {money(s['unpaid'])} is unpaid while you need parts from them. Clear the invoice first, or they may hold the shipment.")
    issues.sort(key=lambda o: (o["rank"], not o["urgent"], -o["should"], -o["value"]))
    return issues, sorted(suppliers.values(), key=lambda s: (-s["level"], -s["act"], -s["open"])), notes


def show_suppliers(a):
    rows = read(a.file)
    if a.supplier:
        rows = [r for r in rows if supplier_key(a.supplier) in supplier_key(r["supplier"])]
    issues, suppliers, notes = track_suppliers(rows, date.fromisoformat(a.today) if a.today else date.today())
    if not issues:
        return "No open issues."
    late = lambda o: "no date" if o["late"] is None else str(o["late"]) if o["late"] > 0 else ""
    return table(["Supplier", "Open", "Waiting on them", "Waiting on us", "Shortages", "Unpaid", "Oldest (days)", "Highest level"],
                 [[s["supplier"], s["open"], s["on_them"], s["on_us"], s["shortages"], money(s["unpaid"]), s["oldest"], s["level"]] for s in suppliers]) + "\n\n" + report(
        ["ID", "Supplier", "Issue", "Waiting on", "Days late", "Level now", "Next step", "Also tell"],
        [[o["id"], o["supplier"], o["issue"], o["waiting_on"] or "NOBODY", late(o), o["now"], o["next"], also_tell(o)] for o in issues], notes, "Watch:")


def main(argv=None):
    p = argparse.ArgumentParser(description="Sourcing checks that need exact math.")
    s = p.add_subparsers(dest="job", required=True)
    q = s.add_parser("quotes", help="compare supplier quotes at one quantity")
    q.add_argument("--qty", type=int, required=True, help="pieces a year")
    q.add_argument("--rev", help="current drawing revision")
    q.add_argument("--fx", action="append", default=[], help="units of a currency per 1 USD, for example CNY=7.10")
    v = s.add_parser("variance", help="paid price against standard cost")
    h = s.add_parser("shortages", help="rank parts by when they run out")
    h.add_argument("--today", help="YYYY-MM-DD, default today")
    g = s.add_parser("savings", help="planned and realized savings")
    c = s.add_parser("forecast", help="weeks of cover and what to order")
    c.add_argument("--weeks", type=int, default=26, help="weeks to cover, default 26")
    r = s.add_parser("suppliers", help="open issues for each supplier, and what to escalate")
    r.add_argument("--today", help="YYYY-MM-DD, default today")
    r.add_argument("--supplier", help="show one supplier only")
    for sub, fn in [(q, show_quotes), (v, show_variance), (h, show_shortages), (g, show_savings), (c, show_forecast), (r, show_suppliers)]:
        sub.add_argument("file")
        sub.set_defaults(fn=fn)
    a = p.parse_args(argv)
    print(a.fn(a))


if __name__ == "__main__":
    main()
