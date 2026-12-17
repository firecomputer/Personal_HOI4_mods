"""Completion-reward building blocks, written in the style of vanilla generic.txt.

Every helper returns a list of script lines (indentation is fixed up by gen.fmt).
Factory helpers also report how many factories they grant through FACTORY_KEYS,
so the generator can check the 1945 factory cap.
"""

KOR_STATES = [525, 527, 1028, 1029, 1030, 1031, 1082, 1083, 1084, 1085, 1086,
              1087, 1088, 1089, 1090, 1091, 1092, 1093]
PRIORITIZE = "prioritize = { %s }" % " ".join(str(s) for s in KOR_STATES)

FACTORY_TYPES = ("industrial_complex", "arms_factory", "dockyard")


def L(*lines):
    out = []
    for line in lines:
        if isinstance(line, (list, tuple)):
            out.extend(line)
        else:
            out.append(line)
    return out


# --- country-level -----------------------------------------------------------

def pp(n):
    return ["add_political_power = %d" % n]


def stab(v):
    return ["add_stability = %s" % v]


def ws(v):
    return ["add_war_support = %s" % v]


def manpower(n):
    return ["add_manpower = %d" % n]


def xp(kind, n):
    return ["%s_experience = %d" % (kind, n)]


def research_slot():
    return ["add_research_slot = 1"]


def idea(name):
    return ["add_ideas = %s" % name]


def swap(old, new):
    return ["swap_ideas = { remove_idea = %s add_idea = %s }" % (old, new)]


def timed_idea(name, days):
    return ["add_timed_idea = { idea = %s days = %d }" % (name, days)]


def popularity(ideology, v):
    return ["add_popularity = { ideology = %s popularity = %s }" % (ideology, v)]


def doc(category, name, red=0.5, uses=1):
    return ["add_doctrine_cost_reduction = {",
            "name = %s" % name,
            "cost_reduction = %s" % red,
            "uses = %d" % uses,
            "category = %s" % category,
            "}"]


def tb(name, cats=(), techs=(), bonus=1.0, uses=1, ahead=None):
    out = ["add_tech_bonus = {", "name = %s" % name]
    if ahead is not None:
        out.append("ahead_reduction = %s" % ahead)
    else:
        out.append("bonus = %s" % bonus)
    out.append("uses = %d" % uses)
    out += ["category = %s" % c for c in cats]
    out += ["technology = %s" % t for t in techs]
    out.append("}")
    return out


def bt(spec, v):
    return ["add_breakthrough_progress = {",
            "specialization = specialization_%s" % spec,
            "value = %s" % v,
            "}"]


def stockpile(eq, amount, tech=None):
    body = ["add_equipment_to_stockpile = { type = %s amount = %d }" % (eq, amount)]
    if tech:
        return ["if = {", "limit = { has_tech = %s }" % tech] + body + ["}"]
    return body


# --- state-level -------------------------------------------------------------

def _in_state(limit, body):
    return (["random_owned_controlled_state = {",
             "limit = {"] + limit + ["}", PRIORITIZE] + body + ["}"])


def factory(btype, level):
    """Vanilla construction/production effort: extra shared slots + instant factory."""
    assert btype in FACTORY_TYPES
    limit = ["free_building_slots = { building = %s size > %d include_locked = yes }" % (btype, level - 1)]
    if btype == "dockyard":
        limit.append("is_coastal = yes")
    return _in_state(limit, [
        "add_extra_state_shared_building_slots = %d" % level,
        "add_building_construction = { type = %s level = %d instant_build = yes }" % (btype, level),
    ])


def shared_building(btype, level):
    """Non-factory shared-slot building (synthetic refinery, fuel silo)."""
    limit = ["free_building_slots = { building = %s size > %d include_locked = yes }" % (btype, level - 1)]
    return _in_state(limit, [
        "add_extra_state_shared_building_slots = %d" % level,
        "add_building_construction = { type = %s level = %d instant_build = yes }" % (btype, level),
    ])


def state_building(btype, level):
    """Non-shared building with its own cap (infrastructure, air base, anti-air)."""
    limit = ["free_building_slots = { building = %s size > %d }" % (btype, level - 1)]
    return _in_state(limit, [
        "add_building_construction = { type = %s level = %d instant_build = yes }" % (btype, level),
    ])


def resource(rtype, amount):
    return _in_state(["is_core_of = ROOT"], [
        "add_resource = { type = %s amount = %d }" % (rtype, amount),
    ])


def factories_in(lines):
    """Count factories granted by a reward (for the 1945 cap check)."""
    n = 0
    for line in lines:
        for t in FACTORY_TYPES:
            tag = "add_building_construction = { type = %s level = " % t
            if tag in line:
                n += int(line.split(tag)[1].split()[0])
    return n
