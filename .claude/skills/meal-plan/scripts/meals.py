#!/usr/bin/env python3
"""Read the meal plan and scale recipes.

  meals.py day [--date YYYY-MM-DD]              one day's meals (default: today)
  meals.py plan                                 overview of every planned day
  meals.py shopping                             the shopping list
  meals.py recipes --people N                   the catalogue, with how much to cook for N people
  meals.py brief                                the plan as text to paste into a scheduled brief
  meals.py evening --people N --days D [--date] tonight's prep and tomorrow's meals from the fixed
                                                rotation, with the shopping list when a new block starts
  meals.py auto --people N --days D [--date]    the same block as a full plan, ready to save
  meals.py check                                validate the plan and recipe paths

--plan takes a file or an https URL. Without it, the plan is meal-plans/current.md in the
cookbook this skill belongs to, or meal-plan.md in the current folder.
"""
import argparse, datetime as dt, fractions, json, math, pathlib, re, sys, urllib.request

SKILL = pathlib.Path(__file__).resolve().parent.parent
REF = SKILL / "references"
REPO = SKILL.parents[2]  # the cookbook, when the skill is used from inside it
BASE = "https://github.com/aldrineeinsteen/cooking_recipes/blob/main/recipes/"
MEALS = ["Breakfast", "Lunch", "Dinner"]
MEAL = re.compile(r"^- (Breakfast|Lunch|Dinner) \(about (\d+) g\): (.+)$")


def parse(text):
    people = int(re.search(r"^People: (\d+)", text, re.M)[1])
    target = int(re.search(r"^Protein target: about (\d+)", text, re.M)[1])
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    sections = {k.strip(): v.strip() for k, v in zip(parts[1::2], parts[2::2])}
    days = {dt.date.fromisoformat(k): v for k, v in sections.items() if re.fullmatch(r"\d{4}-\d\d-\d\d", k)}
    return people, target, dict(sorted(days.items())), sections.get("Shopping List")


def load(where):
    """Return the parsed plan and where it came from, or exit with a message."""
    if not where:
        spots = [pathlib.Path("meal-plan.md")]
        if (REPO / "recipes").is_dir():
            spots.insert(0, REPO / "meal-plans" / "current.md")
        where = next((str(f) for f in spots if f.is_file()), None)
        if not where:
            sys.exit("No plan yet. Looked for: " + ", ".join(map(str, spots)))
    try:
        if where.startswith("https://"):
            with urllib.request.urlopen(where, timeout=10) as r:
                text = r.read().decode("utf-8")
        else:
            text = pathlib.Path(where).read_text(encoding="utf-8")
    except OSError as e:
        sys.exit(f"Could not read the plan at {where}: {e}")
    return parse(text), where


def meals(body):
    return {m[1]: (int(m[2]), m[3]) for m in map(MEAL.match, body.splitlines()) if m}


def grams(body):
    return sum(g for g, _ in meals(body).values())


def amount(people, serves):
    f = fractions.Fraction(people, int(serves))
    whole, rest = divmod(f.numerator, f.denominator)
    return " ".join(([str(whole)] if whole else []) + ([f"{rest}/{f.denominator}"] if rest else []))


def rotation(cmd, today, people, length):
    """Meals depend only on the date, so separate runs always agree without storing anything."""
    data = json.loads((REF / "rotation.json").read_text(encoding="utf-8"))
    catalogue = {}
    for line in (REF / "recipes.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if line.startswith("| ") and c[2].isdigit():
            catalogue[c[1][:-3]] = (c[0], c[2])
    anchor, menu = dt.date.fromisoformat(data["anchor"]), data["days"]
    tomorrow = today + dt.timedelta(1)
    start = tomorrow - dt.timedelta((tomorrow - anchor).days % length)
    block = [start + dt.timedelta(i) for i in range(length)]
    on = lambda d: menu[(d - anchor).days % len(menu)]
    show = lambda d: f"{d:%a} {d.day} {d:%b}"

    def meal_lines(d):
        for label, m in zip(MEALS, on(d)["meals"]):
            links = [f"[{catalogue[r][0]}]({BASE}{r}.md)" for r in m["recipes"]]
            cook = ", ".join((f"{catalogue[r][0]}: " if len(links) > 1 else "") + f"cook {amount(people, catalogue[r][1])} x recipe"
                             for r in m["recipes"])
            yield f"- {label} (about {m['protein']} g): {', '.join(links)}. Portion: {cook}" + (f"; serve with {m['with']}" if m["with"] else "") + "."

    def shopping_lines():
        total = {}
        for d in block:
            for item, q in on(d)["buy"].items():
                total[item] = total.get(item, 0) + q * people
        yield f"For {people} people, {show(block[0])} to {show(block[-1])}. Amounts are rounded up."
        yield ""
        for aisle, items in data["aisles"].items():
            parts = []
            for item, unit in items.items():
                if item in total:
                    q = round(total[item], 2)
                    q = math.ceil(q / 50) * 50 if unit in ("g", "ml") else math.ceil(q)
                    if unit in ("g", "ml") and q >= 1000:
                        q, unit = f"{q / 1000:g}", {"g": "kg", "ml": "litres"}[unit]
                    parts.append(f"{item} {q}{' ' + unit if unit else ''}")
            if parts:
                yield f"- **{aisle}:** " + "; ".join(parts)
        yield f"- **Herbs and flavourings:** {data['herbs']}"
        yield f"- **Check at home:** {data['check_at_home']}"

    if cmd == "auto":
        print(f"# Meal Plan\n\nPeople: {people}\nProtein target: about 100 g per person per day\n\n"
              "Protein figures are estimates per adult portion.")
        for d in block:
            print(f"\n## {d}\n\n" + "\n".join(meal_lines(d)))
            print(f"- Prep tonight: {on(d + dt.timedelta(1))['prep']}." if d != block[-1] else "- Prep tonight: make or check the next plan, and shop for it.")
        print("\n## Shopping List\n\n" + "\n".join(shopping_lines()))
        return
    print(f"Block: {show(block[0])} to {show(block[-1])}, {people} people\n\nTonight's prep: {on(tomorrow)['prep']}.")
    print(f"\nTomorrow, {show(tomorrow)} (about {sum(m['protein'] for m in on(tomorrow)['meals'])} g protein per adult)\n" + "\n".join(meal_lines(tomorrow)))
    if tomorrow == start:
        if length > 1:
            print("\nThe rest of the block")
            for d in block[1:]:
                print(f"- {show(d)}: " + " / ".join(" and ".join(catalogue[r][0] for r in m["recipes"]) for m in on(d)["meals"]))
        print("\nShopping list\n" + "\n".join(shopping_lines()))
    else:
        print(f"\nShopping: already listed on {show(start - dt.timedelta(1))}. The next list comes on {show(block[-1])}.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["day", "plan", "shopping", "brief", "evening", "auto", "recipes", "check"])
    p.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today())
    p.add_argument("--people", type=int)
    p.add_argument("--days", type=int)
    p.add_argument("--plan", metavar="FILE_OR_URL")
    a = p.parse_args()
    if a.cmd == "recipes":
        n = a.people
        if not n or n < 1:
            p.error("recipes needs --people, at least 1")
        print(f"For {n} people, at the protein shown per person:")
        for line in (REF / "recipes.md").read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                print(f"\n{line[3:]}")
            c = [x.strip() for x in line.strip("|").split("|")]
            if line.startswith("| ") and c[2].isdigit():
                print(f"  {c[0]}: cook {amount(n, c[2])} x recipe | {c[3]} g | {c[4]}" + (f" | {c[5]}" if c[5] else ""))
        return
    if a.cmd in ("evening", "auto"):
        if not a.people or not a.days or a.people < 1 or a.days < 1:
            p.error(f"{a.cmd} needs --people and --days, each at least 1")
        rotation(a.cmd, a.date, a.people, a.days)
        return

    (people, target, days, shopping), source = load(a.plan)

    if a.cmd == "day":
        print(f"{a.date:%A} {a.date}\nPlan: {source}, for {people} people, {min(days)} to {max(days)}")
        body, repeat = days.get(a.date), False
        if not body and a.date > max(days):  # past the end: reuse the latest same weekday
            body = next((days[d] for d in sorted(days, reverse=True) if d.weekday() == a.date.weekday()), None)
            repeat = bool(body)
        if not body:
            print("Nothing planned for this date")
            return
        if repeat:  # notes belong to one date, so they do not carry over
            body = "\n".join(l for l in body.splitlines() if not l.startswith("- Note:"))
        print(f"Repeat: {'yes' if repeat else 'no'}\nDay total: about {grams(body)} g protein per person\n{body}")
    elif a.cmd == "plan":
        print(f"{len(days)} days for {people} people")
        for d, body in days.items():
            print(f"\n{d:%A} {d} (about {grams(body)} g)")
            for k, (_, text) in meals(body).items():
                print(f"  {k}: " + re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text.split(". Portion:")[0]))
    elif a.cmd == "brief":
        plain = lambda s: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s).rstrip(".")
        print("Meals 🍽️ — use only the meal plan below and today's date in my time zone. Show tonight's prep from "
              "today's line, then tomorrow's breakfast, lunch and dinner with the portions and approximate protein. "
              "If tomorrow has no line, say the meal plan has run out.")
        print(f"Meal plan for {people} people, protein per person:")
        for d, body in days.items():
            out = []
            for k, (g, text) in meals(body).items():
                name, _, portion = text.partition(". Portion: ")
                out.append(f"{k}: {plain(name)} ({plain(portion)}; about {g} g)")
            for label in ("Prep tonight", "Note"):
                m = re.search(rf"^- {label}: (.+)$", body, re.M)
                if m:
                    out.append(f"{label}: {plain(m[1])}")
            print(f"- {d:%a} {d.day} {d:%b %Y}. " + ". ".join(out) + ".")
    elif a.cmd == "shopping":
        print(shopping)
    else:
        bad = []
        for d, body in days.items():
            bad += [f"{d}: no {k}" for k in MEALS if k not in meals(body)]
            if grams(body) < target:
                bad.append(f"{d}: {grams(body)} g is under the {target} g target")
            if "- Prep tonight:" not in body:
                bad.append(f"{d}: no 'Prep tonight' line")
        first, last = min(days), max(days)
        bad += [f"{d}: no plan for this day" for d in (first + dt.timedelta(i) for i in range((last - first).days)) if d not in days]
        if not shopping:
            bad.append("no shopping list")
        text = (REF / "recipes.md").read_text(encoding="utf-8")
        menu = json.loads((REF / "rotation.json").read_text(encoding="utf-8"))["days"]
        bad += [f"rotation recipe not in catalogue: {r}" for x in menu for m in x["meals"] for r in m["recipes"] if f"| {r}.md |" not in text]
        if (REPO / "recipes").is_dir():
            paths = set(re.findall(r"/blob/main/(recipes/[\w/-]+\.md)", "".join(days.values())))
            paths |= {"recipes/" + x for x in re.findall(r"\| ([\w-]+/[\w-]+\.md) \|", text)}
            bad += [f"missing recipe: {x}" for x in sorted(paths) if not (REPO / x).is_file()]
            print(f"{len(paths)} recipe paths checked")
        print("\n".join(bad) or f"OK: {len(days)} days for {people} people")
        sys.exit(bool(bad))


if __name__ == "__main__":
    main()
