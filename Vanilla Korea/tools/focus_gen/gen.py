"""Generate the Vanilla Korea focus tree, ideas and localisation from data.py.

Run:  python3 -I tools/focus_gen/gen.py        (from the mod root)
Hand-written focuses in parts/{military,political,diplomacy}.txt are merged verbatim (their x is
already in tree columns; their loc lives in localisation/*/KOR_{military,political,diplomacy}_l_*.yml).
Outputs:
  common/national_focus/KOR_focus.txt
  common/ideas/KOR_focus_ideas.txt
  localisation/{korean,english}/KOR_focus_l_*.yml
Then runs validation and prints a summary; exits non-zero on any error.
"""

import itertools
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import data  # noqa: E402
from rewards import factories_in  # noqa: E402

MOD = os.path.abspath(os.path.join(HERE, "..", ".."))
GAME = os.path.expanduser("~/.local/share/Steam/steamapps/common/Hearts of Iron IV")

START_FACTORIES = 4       # vanilla Korea: 2 civ + 1 mil + 1 dock
FACTORY_CAP_1945 = 70
TARGET_COST_UNITS = 1300  # x7 days ~= 1936 -> 1961

ROOT_COST = 7
EXTRA_COST = 6


# AI weight per branch, by data x (lane units, see data.py header): industry very high,
# army medium, air/navy low. Political (x >= 38) keeps 10; hand-written focuses set their own.
AI_WEIGHTS = [(8, 15), (16, 2), (25, 2), (37, 50)]   # (max data x, ai_will_do factor)
AI_WEIGHT_DEFAULT = 10
# industry lanes the AI should leave for last (vanilla also weights these down)
AI_LOW_PREFIXES = ("KOR_nuclear_", "KOR_secret_weapons_", "KOR_excavation_")
AI_LOW_WEIGHT = 2


# industry branch (data x 27..37): only civ/mil factory and population lanes (plus the root that
# gates them) keep full weight; every other industry focus is lowered by AI_IND_OTHER_CUT (min 1).
AI_IND_X = (27, 37)
AI_IND_KEEP = ("KOR_industrial_effort", "KOR_construction_", "KOR_production_", "KOR_population_")
AI_IND_OTHER_CUT = 25


def ai_weight(f):
    if f["id"].startswith(AI_LOW_PREFIXES):
        w = AI_LOW_WEIGHT
    else:
        w = next((w for top, w in AI_WEIGHTS if f["x"] <= top), AI_WEIGHT_DEFAULT)
    if AI_IND_X[0] <= f["x"] <= AI_IND_X[1] and not f["id"].startswith(AI_IND_KEEP):
        w = max(1, w - AI_IND_OTHER_CUT)
    return w


def lane_cost(i, n):
    return 5 if i < math.ceil(n / 2) else 6


###############################################################################
# build focus list
###############################################################################

def build():
    focuses = []
    for r in data.ROOTS:
        focuses.append(dict(id=r["id"], icon=r["icon"], x=r["x"], y=0, prereq=[], excl=[],
                            reward=r["reward"], cost=ROOT_COST, available=None,
                            ko=r["ko"], en=r["en"], desc_ko=r["desc_ko"], desc_en=r["desc_en"],
                            filters=r["filters"]))
    for ln in data.LANES:
        prev = ln["prereq"]
        n = len(ln["steps"])
        for i, step in enumerate(ln["steps"]):
            suffix, ko, en, reward = step[:4]
            opts = step[4] if len(step) > 4 else {}
            fid = "%s_%s" % (ln["prefix"], suffix)
            focuses.append(dict(
                id=fid, icon=opts.get("icon", ln["icon"]),
                x=opts.get("x", ln["x"]), y=opts.get("y", ln["y0"] + i),
                prereq=opts.get("prereq", [[prev]]), excl=opts.get("excl", []),
                reward=reward, cost=opts.get("cost", lane_cost(i, n)),
                available=opts.get("available"),
                ko=ko, en=en,
                desc_ko=opts.get("desc_ko", ln["desc_ko"]), desc_en=opts.get("desc_en", ln["desc_en"]),
                filters=ln["filters"]))
            prev = fid
    for e in data.EXTRA:
        focuses.append(dict(id=e["id"], icon=e["icon"], x=e["x"], y=e["y"], prereq=e["prereq"],
                            excl=e.get("excl", []), reward=e["reward"], cost=e.get("cost", EXTRA_COST),
                            available=e.get("available"), ko=e["ko"], en=e["en"],
                            desc_ko=e["desc_ko"], desc_en=e["desc_en"], filters=e["filters"],
                            ))
    for f in focuses:
        f["rx"] = f["x"] * 2   # data x is in lane units; one lane = 2 focus columns
        f["hand"] = None
    return focuses + parse_parts()


###############################################################################
# hand-written parts
###############################################################################

PARTS = [os.path.join(HERE, "parts", n) for n in ("military.txt", "political.txt", "diplomacy.txt")]
HAND_LOC = ("military", "political", "diplomacy")   # localisation/*/KOR_<name>_l_*.yml


def blocks(text, key):
    """Top-level `key = { ... }` blocks of text, as raw strings."""
    out, i = [], 0
    pat = re.compile(r"^\s*%s\s*=\s*\{" % key, re.M)
    while True:
        m = pat.search(text, i)
        if not m:
            return out
        depth, j = 0, m.end() - 1
        while True:
            c = text[j]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out.append(text[m.start():j + 1])
        i = j + 1


def strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def parse_parts():
    raw = ""
    for part in PARTS:
        with open(part, encoding="utf-8") as fh:
            raw += fh.read() + "\n"
    focuses = []
    for b in blocks(raw, "focus"):
        t = strip_comments(b)
        get = lambda k: re.search(r"\b%s\s*=\s*([\w.-]+)" % k, t).group(1)
        inner = lambda k: [blk.split("{", 1)[1].rsplit("}", 1)[0] for blk in blocks(t, k)]
        avail = inner("available")
        reward = inner("completion_reward")
        focuses.append(dict(
            id=get("id"), icon=get("icon"), rx=int(get("x")), x=None, y=int(get("y")), cost=int(get("cost")),
            prereq=[re.findall(r"focus\s*=\s*(\w+)", g) for g in inner("prerequisite")],
            excl=[f for g in inner("mutually_exclusive") for f in re.findall(r"focus\s*=\s*(\w+)", g)],
            available=avail[0].splitlines() if avail else None,
            reward=reward[0].splitlines() if reward else [],
            hand=b))
    return focuses


###############################################################################
# formatting
###############################################################################

def fmt(lines, depth):
    out = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        opens, closes = line.count("{"), line.count("}")
        if line.startswith("}"):
            depth -= 1
            out.append("\t" * depth + line)
            depth += opens - (closes - 1)
        else:
            out.append("\t" * depth + line)
            depth += opens - closes
    return out


def focus_block(f):
    b = ["focus = {", "id = %s" % f["id"], "icon = %s" % f["icon"]]
    for group in f["prereq"]:
        b.append("prerequisite = { %s }" % " ".join("focus = %s" % p for p in group))
    if f["excl"]:
        b.append("mutually_exclusive = { %s }" % " ".join("focus = %s" % m for m in f["excl"]))
    if f["available"]:
        b += ["available = {"] + f["available"] + ["}"]
        b += ["cancel_if_invalid = no", "continue_if_invalid = yes"]
    b += ["x = %d" % f["rx"], "y = %d" % f["y"], "cost = %d" % f["cost"]]
    b.append("search_filters = { %s }" % " ".join(f["filters"]))
    b.append("available_if_capitulated = yes")
    b += ["ai_will_do = {", "factor = %d" % ai_weight(f), "}"]
    b += ["completion_reward = {"] + f["reward"] + ["}"]
    b.append("}")
    return fmt(b, 1)


def write_tree(focuses):
    head = [
        "# Generated by tools/focus_gen/gen.py - edit data.py, not this file.",
        "focus_tree = {",
        "\tid = KOR_focus",
        "",
        "\tcountry = {",
        "\t\tfactor = 0",
        "\t\tmodifier = {",
        "\t\t\tadd = 100",
        "\t\t\toriginal_tag = KOR",
        "\t\t}",
        "\t}",
        "",
        "\tdefault = no",
        "\treset_on_civilwar = no",
        "",
        "\tinitial_show_position = { focus = KOR_industrial_effort }",
        "\tcontinuous_focus_position = { x = 50 y = 1600 }",
        "",
    ]
    body = []
    for f in focuses:
        if f["hand"]:
            body += ["\t" + f["hand"].strip(), ""]
        else:
            body += focus_block(f) + [""]
    path = os.path.join(MOD, "common/national_focus/KOR_focus.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(head + body + ["}", ""]))
    return path


def write_ideas():
    lines = ["# Generated by tools/focus_gen/gen.py - edit data.py, not this file.",
             "ideas = {", "\tcountry = {"]
    for iid, pic, mods, _ko, _en in data.IDEAS:
        lines += ["\t\t%s = {" % iid,
                  "\t\t\tallowed = { original_tag = KOR }",
                  "\t\t\tremoval_cost = -1",
                  "\t\t\tpicture = %s" % pic,
                  "\t\t\tmodifier = {"]
        lines += ["\t\t\t\t%s = %s" % (k, v) for k, v in mods.items()]
        lines += ["\t\t\t}", "\t\t}", ""]
    lines += ["\t}", "}", ""]
    path = os.path.join(MOD, "common/ideas/KOR_focus_ideas.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def q(s):
    return s.replace('"', '\\"')


def write_loc(focuses):
    for lang, nk, dk, ik in (("korean", "ko", "desc_ko", 3), ("english", "en", "desc_en", 4)):
        lines = ["﻿l_%s:" % lang]
        for f in focuses:
            if f["hand"]:
                continue
            lines.append(' %s:0 "%s"' % (f["id"], q(f[nk])))
            lines.append(' %s_desc:0 "%s"' % (f["id"], q(f[dk])))
        for idea in data.IDEAS:
            lines.append(' %s:0 "%s"' % (idea[0], q(idea[ik])))
        for key, names in list(data.BONUS_LOC.items()):
            lines.append(' %s:0 "%s"' % (key, q(names[ik - 3])))
        path = os.path.join(MOD, "localisation/%s/KOR_focus_l_%s.yml" % (lang, lang))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")


###############################################################################
# validation
###############################################################################

def load_gfx():
    names = set()
    for gfx_dir in (os.path.join(GAME, "interface"), os.path.join(MOD, "interface")):
        for fn in os.listdir(gfx_dir):
            if fn.endswith(".gfx"):
                with open(os.path.join(gfx_dir, fn), encoding="utf-8", errors="ignore") as fh:
                    names.update(re.findall(r'name\s*=\s*"?(GFX_\w+)', fh.read(), re.I))
    return names


def mod_definitions():
    """KOR_ names the mod defines anywhere: blocks, ids, flags, variables, templates."""
    names = set()
    dirs = [os.path.join(MOD, sub) for sub in ("common", "events", "history")]
    dirs += [os.path.join(HERE, "parts"), os.path.join(GAME, "common/units/names_divisions")]
    for d in dirs:
        for root, _dirs, files in os.walk(d):
            for fn in files:
                if not fn.endswith(".txt"):
                    continue
                with open(os.path.join(root, fn), encoding="utf-8-sig", errors="ignore") as fh:
                    t = fh.read()
                names.update(re.findall(r"^\s*(KOR_\w+)\s*=", t, re.M))
                names.update(re.findall(r"add_namespace\s*=\s*(KOR_\w+)", t))
                names.update(re.findall(r"^\s*(KOR_\w+)\s*=\s*\{", t, re.M))
                names.update(re.findall(r"\bid\s*=\s*(KOR_[\w.]+)", t))
                names.update(re.findall(r"set_(?:country|global|state)_flag\s*=\s*(?:\{\s*flag\s*=\s*)?(KOR_\w+)", t))
                names.update(re.findall(r"(?:set|add_to)_variable\s*=\s*\{\s*(KOR_\w+)", t))
    return names


def hand_loc():
    keys = {}
    for lang in ("korean", "english"):
        keys[lang] = set()
        for name in HAND_LOC:
            path = os.path.join(MOD, "localisation/%s/KOR_%s_l_%s.yml" % (lang, name, lang))
            with open(path, encoding="utf-8-sig") as fh:
                keys[lang] |= set(re.findall(r"^ ([\w.]+):", fh.read(), re.M))
    return keys


def completable_sets(focuses):
    """Every way to resolve the mutually-exclusive groups; returns list of id-sets."""
    by_id = {f["id"]: f for f in focuses}
    pairs = sorted({tuple(sorted((f["id"], m))) for f in focuses for m in f["excl"]})
    results = []
    for choice in itertools.product((0, 1), repeat=len(pairs)):
        banned = {p[1 - c] for p, c in zip(pairs, choice)}
        done = set()
        changed = True
        while changed:
            changed = False
            for f in focuses:
                if f["id"] in done or f["id"] in banned:
                    continue
                if all(any(p in done for p in g) for g in f["prereq"]):
                    done.add(f["id"])
                    changed = True
        results.append(done)
    return results, by_id


def validate(focuses):
    errors = []
    ids = [f["id"] for f in focuses]
    idset = set(ids)
    if len(ids) != len(idset):
        errors.append("duplicate ids: %s" % sorted({i for i in ids if ids.count(i) > 1}))
    for f in focuses:
        if not f["id"].startswith("KOR_"):
            errors.append("id without KOR_ prefix: %s" % f["id"])
        for g in f["prereq"]:
            for p in g:
                if p not in idset:
                    errors.append("%s: unknown prerequisite %s" % (f["id"], p))
        for m in f["excl"]:
            if m not in idset:
                errors.append("%s: unknown exclusive %s" % (f["id"], m))
            elif f["id"] not in next(x for x in focuses if x["id"] == m)["excl"]:
                errors.append("%s: exclusive with %s is not symmetric" % (f["id"], m))
    pos = {}
    for f in focuses:
        k = (f["rx"], f["y"])
        if k in pos:
            errors.append("position clash %s: %s / %s" % (k, pos[k], f["id"]))
        pos[k] = f["id"]
    by_id = {f["id"]: f for f in focuses}
    for f in focuses:
        for g in f["prereq"]:
            for p in g:
                if p in by_id and by_id[p]["y"] >= f["y"]:
                    errors.append("%s sits above/level with its prerequisite %s" % (f["id"], p))

    gfx = load_gfx()
    for f in focuses:
        if f["icon"] not in gfx:
            errors.append("%s: unknown icon %s" % (f["id"], f["icon"]))
    for iid, pic, *_ in data.IDEAS:
        if "GFX_idea_" + pic not in gfx:
            errors.append("idea %s: unknown picture %s" % (iid, pic))

    # technology categories / technologies / tech-bonus names must exist in vanilla
    with open(os.path.join(GAME, "common/technology_tags/00_technology.txt"), encoding="utf-8") as fh:
        tags = fh.read()
    cats = set(re.findall(r"\w+", tags.split("technology_categories", 1)[1].split("}", 1)[0]
                          .replace("#", "\n#")))
    techs = set()
    tech_dir = os.path.join(GAME, "common/technologies")
    for fn in os.listdir(tech_dir):
        with open(os.path.join(tech_dir, fn), encoding="utf-8", errors="ignore") as fh:
            techs.update(re.findall(r"^\t(\w+) = \{", fh.read(), re.M))
    vanilla_loc = set()
    loc_dir = os.path.join(GAME, "localisation/korean")
    for fn in os.listdir(loc_dir):
        with open(os.path.join(loc_dir, fn), encoding="utf-8-sig", errors="ignore") as fh:
            vanilla_loc.update(re.findall(r"^ ([\w.]+):", fh.read(), re.M))
    doctrine_cats = {"land_doctrine", "air_doctrine", "naval_doctrine"}
    defined = mod_definitions()
    hloc = hand_loc()
    for f in (f for f in focuses if f["hand"]):
        for lang, keys in hloc.items():
            for k in (f["id"], f["id"] + "_desc"):
                if k not in keys:
                    errors.append("%s: missing %s localisation %s" % (f["id"], lang, k))
        for tok in set(re.findall(r"\bKOR_\w+", strip_comments(f["hand"]))):
            if tok not in defined and tok not in idset and tok not in data.BONUS_LOC \
                    and not tok.endswith("_tt") and tok not in hloc["korean"]:
                errors.append("%s: references undefined %s" % (f["id"], tok))

    for f in (f for f in focuses if not f["hand"]):
        text = "\n".join(f["reward"])
        for c in re.findall(r"category = (\w+)", text):
            if c not in cats and c not in doctrine_cats:
                errors.append("%s: unknown tech category %s" % (f["id"], c))
        for t in re.findall(r"technology = (\w+)", text):
            if t not in techs:
                errors.append("%s: unknown technology %s" % (f["id"], t))
        for n in re.findall(r"name = (\w+)", text):
            if n not in vanilla_loc and n not in data.BONUS_LOC:
                errors.append("%s: bonus name %s has no localisation" % (f["id"], n))

    idea_ids = {i[0] for i in data.IDEAS}
    for f in (f for f in focuses if not f["hand"]):
        for line in f["reward"]:
            for tok in line.replace("{", " ").replace("}", " ").split():
                if tok.startswith("KOR_") and tok not in idea_ids and tok not in idset \
                        and not tok.endswith("_bonus"):
                    errors.append("%s: reward references unknown KOR id %s" % (f["id"], tok))

    # factory cap: everything not date-gated past 1946 may land before 1946
    early = sum(factories_in(f["reward"]) for f in focuses
                if not (f["available"] and any("1946" in a for a in f["available"])))
    late = sum(factories_in(f["reward"]) for f in focuses) - early
    if START_FACTORIES + early > FACTORY_CAP_1945:
        errors.append("factory cap: %d start + %d from focuses > %d" % (START_FACTORIES, early, FACTORY_CAP_1945))

    sets, _ = completable_sets(focuses)
    best = max(sets, key=lambda s: sum(by_id[i]["cost"] for i in s))
    best_cost = sum(by_id[i]["cost"] for i in best)
    unreachable = idset - set().union(*sets)
    if unreachable:
        errors.append("never completable: %s" % sorted(unreachable))

    return errors, dict(count=len(focuses), early=early, late=late, start=START_FACTORIES,
                        path_focuses=len(best), path_cost=best_cost,
                        end_year=1936 + best_cost * 7 / 365.0)


def main():
    focuses = build()
    errors, s = validate(focuses)
    print("focuses: %(count)d  | factories before 1946: %(early)d (+%(start)d start)  after: %(late)d" % s)
    print("longest completable path: %(path_focuses)d focuses, %(path_cost)d cost units -> ~%(end_year).1f" % s)
    if errors:
        print("\n".join("ERROR " + e for e in errors))
        sys.exit(1)
    write_tree(focuses)
    write_ideas()
    write_loc(focuses)
    print("written.")


if __name__ == "__main__":
    main()
