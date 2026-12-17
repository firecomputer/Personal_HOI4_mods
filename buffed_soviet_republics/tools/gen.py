"""Generate Buffed Soviet Republics content.

Run from anywhere:  python3 -I tools/gen.py
Source for the shared army/navy/air/industry focuses is the sibling mod "Vanilla Korea"
(common/national_focus/KOR_focus.txt etc). Its KOR_/KOR_VK_ ids are renamed to BSR_ so both
mods can be enabled together. Everything written here is generated - edit this script.

Outputs:
  common/national_focus/BSR_republic_focus.txt
  common/ideas/BSR_focus_ideas.txt
  common/technologies/BSR_focus_techs.txt   (only while Vanilla Korea has focus techs)
  history/states/<vanilla file name>        (state_category = megalopolis)
  history/units/BSR_<TAG>_army.txt
  common/units/names_divisions/BSR_names_divisions.txt
  localisation/{korean,english}/BSR_focus_l_*.yml
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, ".."))
VK = os.path.abspath(os.path.join(MOD, "..", "Vanilla Korea"))
GAME = os.path.expanduser("~/.local/share/Steam/steamapps/common/Hearts of Iron IV")

TAGS = ["BLR", "UKR", "GEO", "AZR", "ARM", "KAZ", "UZB", "TMS", "KYR", "TAJ"]
LANGS = ("korean", "english")

# first focus of the Korean political tree: everything before it is army/air/navy/industry
VK_FIRST_POLITICAL = "KOR_liberty_ethos"

# civ (construction) and mil (production) factory chains: steps 1-2 give 1 factory each,
# every later step is locked until FACTORY_LOCK_DATE
FACTORY_CHAIN = re.compile(r"^BSR_(construction|production)_(\d+)$")
FACTORY_OPEN_STEPS = 2
FACTORY_LOCK_DATE = "1946.1.1"


def read(path):
    with open(path, encoding="utf-8-sig") as fh:
        return fh.read()


def write(rel, text, bom=False):
    path = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig" if bom else "utf-8") as fh:
        fh.write(text)
    return rel


def blocks(text, key):
    """Top-level-ish `key = { ... }` blocks as (start, end, raw)."""
    out, i = [], 0
    pat = re.compile(r"^[ \t]*%s\s*=\s*\{" % key, re.M)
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
        out.append((m.start(), j + 1, text[m.start():j + 1]))
        i = j + 1


def rename(text):
    return text.replace("KOR_VK_", "BSR_").replace("KOR_", "BSR_")


###############################################################################
# shared focus tree
###############################################################################

def vk_military_focuses():
    src = read(os.path.join(VK, "common/national_focus/KOR_focus.txt"))
    out = []
    for _s, _e, raw in blocks(src, "focus"):
        fid = re.search(r"\bid\s*=\s*(\w+)", raw).group(1)
        if fid == VK_FIRST_POLITICAL:
            break
        # Korean state prioritisation is meaningless for the republics
        raw = re.sub(r"\n[ \t]*prioritize\s*=\s*\{[^}]*\}", "", raw)
        raw = rename(raw)
        # factory focuses: the first two of each chain (2 civ + 2 mil) stay open, the rest
        # wait for 1946 like the later VK steps already do
        m = FACTORY_CHAIN.match(fid.replace("KOR_VK_", "BSR_").replace("KOR_", "BSR_"))
        if m and int(m.group(2)) > FACTORY_OPEN_STEPS and not re.search(r"\n\t\tavailable\s*=", raw):
            raw = re.sub(r"((?:\n\t\tprerequisite = [^\n]*)+)",
                         r"\1\n\t\tavailable = {\n\t\t\tdate > %s\n\t\t}"
                         r"\n\t\tcancel_if_invalid = no\n\t\tcontinue_if_invalid = yes" % FACTORY_LOCK_DATE,
                         raw, count=1)
        # hidden techs: show their effects with tech_effect and set them silently. A plain
        # set_technology on a hidden unit-stat tech cuts the focus tooltip off after that line.
        raw = re.sub(r"(\n[ \t]*)set_technology = \{ (BSR_\w+) = 1 popup = no \}",
                     r"\1custom_effect_tooltip = tech_effect|\2\1hidden_effect = { set_technology = { \2 = 1 popup = no } }",
                     raw)
        out.append(raw)
    if not out:
        sys.exit("no focuses parsed from Vanilla Korea")
    return out


# political branch: every focus cuts the republic's autonomy and builds off-map factories
# for the overlord. (id, icon, x, y, prereqs, cost, autonomy, {building: levels})
POLITICAL = [
    ("BSR_pol_union_loyalty", "GFX_goal_generic_major_alliance", 84, 1, [["BSR_political_effort"]],
     7, -0.10, {"industrial_complex": 1}),
    ("BSR_pol_joint_planning", "GFX_goal_generic_soviet_construction", 82, 2, [["BSR_pol_union_loyalty"]],
     7, -0.10, {"industrial_complex": 2}),
    ("BSR_pol_light_industry", "GFX_goal_generic_construct_civ_factory", 82, 3, [["BSR_pol_joint_planning"]],
     7, -0.10, {"industrial_complex": 2}),
    ("BSR_pol_heavy_industry", "GFX_goal_generic_construct_civilian", 82, 4, [["BSR_pol_light_industry"]],
     7, -0.10, {"industrial_complex": 2, "arms_factory": 1}),
    ("BSR_pol_red_army_supply", "GFX_goal_generic_construct_mil_factory", 86, 2, [["BSR_pol_union_loyalty"]],
     7, -0.10, {"arms_factory": 2}),
    ("BSR_pol_arms_plants", "GFX_goal_generic_construct_military", 86, 3, [["BSR_pol_red_army_supply"]],
     7, -0.10, {"arms_factory": 2}),
    ("BSR_pol_naval_yards", "GFX_goal_generic_construct_naval_dockyard", 86, 4, [["BSR_pol_arms_plants"]],
     7, -0.10, {"dockyard": 2}),
    ("BSR_pol_party_integration", "GFX_goal_generic_propaganda", 84, 5,
     [["BSR_pol_heavy_industry"], ["BSR_pol_naval_yards"]],
     7, -0.15, {"industrial_complex": 1, "arms_factory": 1}),
    ("BSR_pol_union_treaty", "GFX_goal_generic_forceful_treaty", 84, 6, [["BSR_pol_party_integration"]],
     7, -0.15, {"industrial_complex": 2, "arms_factory": 2}),
    ("BSR_pol_indivisible_union", "GFX_goal_generic_political_pressure", 84, 7, [["BSR_pol_union_treaty"]],
     7, -0.20, {"industrial_complex": 2, "arms_factory": 2, "dockyard": 1}),
]

POLITICAL_LOC = {
    "BSR_pol_union_loyalty": (
        "연방에 대한 충성", "모스크바에 대한 충성을 공개적으로 맹세한다.",
        "Loyalty to the Union", "Publicly pledge our loyalty to Moscow."),
    "BSR_pol_joint_planning": (
        "공동 경제 계획", "공화국 경제를 연방 5개년 계획에 편입한다.",
        "Joint Economic Planning", "Fold the republic's economy into the Union five-year plan."),
    "BSR_pol_light_industry": (
        "경공업 이전", "공화국의 경공업 설비를 연방 중앙에 제공한다.",
        "Light Industry Transfer", "Hand our light industry capacity over to the Union centre."),
    "BSR_pol_heavy_industry": (
        "중공업 분담", "연방 중공업 건설 비용을 공화국이 분담한다.",
        "Share of Heavy Industry", "The republic carries part of the Union's heavy industry build-up."),
    "BSR_pol_red_army_supply": (
        "붉은 군대 보급 기지", "공화국을 붉은 군대의 보급 기지로 만든다.",
        "Red Army Supply Base", "Turn the republic into a supply base for the Red Army."),
    "BSR_pol_arms_plants": (
        "연방 군수 공장", "연방 군수 공장의 생산 할당량을 떠맡는다.",
        "Union Arms Plants", "Take on production quotas for Union arms plants."),
    "BSR_pol_naval_yards": (
        "연방 조선소 지원", "연방 함대 건조를 위해 자원과 인력을 보낸다.",
        "Support Union Shipyards", "Send resources and workers to build the Union fleet."),
    "BSR_pol_party_integration": (
        "당 기구 통합", "공화국 공산당을 연방 공산당 조직에 완전히 통합한다.",
        "Party Integration", "Merge the republic's party completely into the Union party apparatus."),
    "BSR_pol_union_treaty": (
        "연방 조약 갱신", "새 연방 조약으로 공화국의 권한을 중앙에 넘긴다.",
        "Renew the Union Treaty", "A new Union treaty hands the republic's powers to the centre."),
    "BSR_pol_indivisible_union": (
        "불가분의 연방", "공화국과 연방은 이제 하나다.",
        "The Indivisible Union", "The republic and the Union are now one."),
}

BUILDING_LOC = {"industrial_complex": ("민간 공장", "Civilian Factory"),
                "arms_factory": ("군수 공장", "Military Factory"),
                "dockyard": ("조선소", "Dockyard")}


def political_focus_block(p):
    fid, icon, x, y, prereqs, cost, autonomy, buildings = p
    lines = ["\tfocus = {", "\t\tid = %s" % fid, "\t\ticon = %s" % icon]
    for g in prereqs:
        lines.append("\t\tprerequisite = { %s }" % " ".join("focus = %s" % f for f in g))
    lines += [
        "\t\tavailable = {",
        "\t\t\tis_subject = yes",
        "\t\t}",
        "\t\tx = %d" % x,
        "\t\ty = %d" % y,
        "\t\tcost = %d" % cost,
        "\t\tsearch_filters = { FOCUS_FILTER_POLITICAL FOCUS_FILTER_INDUSTRY }",
        "\t\tavailable_if_capitulated = yes",
        "\t\tai_will_do = {",
        "\t\t\tfactor = 10",
        "\t\t}",
        "\t\tcompletion_reward = {",
        "\t\t\tadd_autonomy_ratio = {",
        "\t\t\t\tvalue = %.2f" % autonomy,
        "\t\t\t\tlocalization = BSR_pol_autonomy_loc",
        "\t\t\t}",
        # OVERLORD is only valid for subjects; the if keeps the tooltip valid otherwise
        "\t\t\tif = {",
        "\t\t\t\tlimit = { is_subject = yes }",
        "\t\t\t\tOVERLORD = {",
    ]
    for b, lvl in buildings.items():
        lines.append("\t\t\t\t\tadd_offsite_building = { type = %s level = %d }" % (b, lvl))
    lines += ["\t\t\t\t}", "\t\t\t}", "\t\t}", "\t}"]
    return "\n".join(lines)


def write_focus_tree(vk_focuses):
    country = "\n".join("\t\t\toriginal_tag = %s" % t for t in TAGS)
    head = """# Generated by tools/gen.py - do not edit.
# Shared tree of the Soviet republics: army/air/navy/industry from Vanilla Korea (renamed BSR_),
# political branch = off-map factories for the overlord + lower autonomy.
focus_tree = {
	id = BSR_republic_focus

	country = {
		factor = 0
		modifier = {
			add = 200
			OR = {
%s
			}
		}
	}

	default = no
	reset_on_civilwar = no

	initial_show_position = { focus = BSR_industrial_effort }
	continuous_focus_position = { x = 50 y = 1600 }

""" % "\n".join("\t" + l for l in country.splitlines())
    body = "\n\n".join(vk_focuses + [political_focus_block(p) for p in POLITICAL])
    return write("common/national_focus/BSR_republic_focus.txt", head + body + "\n}\n")


###############################################################################
# ideas / hidden techs from Vanilla Korea
###############################################################################

def write_ideas():
    src = read(os.path.join(VK, "common/ideas/KOR_focus_ideas.txt"))
    src = re.sub(r"\n[ \t]*allowed\s*=\s*\{[^}]*\}", "", src)
    src = rename(src).replace("tools/focus_gen/gen.py - edit data.py, not this file.",
                              "buffed_soviet_republics tools/gen.py (from Vanilla Korea) - do not edit.")
    return write("common/ideas/BSR_focus_ideas.txt", src)


TECHS_REL = "common/technologies/BSR_focus_techs.txt"
VK_TECHS = "common/technologies/KOR_VK_focus_techs.txt"


def read_opt(rel):
    path = os.path.join(MOD, rel)
    return read(path) if os.path.exists(path) else ""


def write_techs():
    """Hidden focus techs. Current Vanilla Korea military focuses use none: drop the stale file."""
    if not os.path.exists(os.path.join(VK, VK_TECHS)):
        if os.path.exists(os.path.join(MOD, TECHS_REL)):
            os.remove(os.path.join(MOD, TECHS_REL))
        return None
    src = rename(read(os.path.join(VK, VK_TECHS)))
    src = re.sub(r"^#.*\n", "", src, count=1)
    return write("common/technologies/BSR_focus_techs.txt",
                 "# Generated by tools/gen.py from Vanilla Korea - do not edit.\n" + src)


###############################################################################
# localisation
###############################################################################

LOC_OVERRIDE = {
    "korean": {
        "BSR_naval_effort_desc": "흑해와 카스피해를 지킬 해군을 세운다.",
        "BSR_dockyard_3": "흑해 조선소",
        "BSR_minerals_desc": "공화국의 광물을 캐낸다.",
        "BSR_industry_capstone_desc": "공화국이 근대 공업 국가로 거듭난다.",
        "BSR_political_effort_desc": "연방 안에서 공화국이 맡을 역할을 정한다.",
    },
    "english": {
        "BSR_naval_effort_desc": "Build a navy to guard the Black Sea and the Caspian.",
        "BSR_dockyard_3": "Black Sea Shipyards",
        "BSR_minerals_desc": "Dig out the minerals of the republic.",
        "BSR_industry_capstone_desc": "The republic becomes a modern industrial nation.",
        "BSR_political_effort_desc": "Decide the republic's role inside the Union.",
    },
}


CATEGORY_LOC = [("mot_rockets", "차량화 로켓포", "Motorized Rocket Artillery"),
                ("maintenance_company_tech", "정비 중대", "Maintenance Company")]


def write_loc(used_ids):
    outs = []
    for lang in LANGS:
        src = read(os.path.join(VK, "localisation/%s/KOR_focus_l_%s.yml" % (lang, lang)))
        ov = LOC_OVERRIDE[lang]
        lines = ["l_%s:" % lang, " # Generated by tools/gen.py - do not edit."]
        seen = set()
        for line in src.splitlines()[1:]:
            m = re.match(r'^ (KOR_\w+):\d* (".*")\s*$', line)
            if not m:
                continue
            key = rename(m.group(1))
            base = key[:-5] if key.endswith("_desc") else key
            if base not in used_ids or key in seen:
                continue
            seen.add(key)
            val = m.group(2)
            if key in ov:
                val = '"%s"' % ov[key]
            elif re.match(r"BSR_minerals_\d+_desc$", key):
                val = '"%s"' % ov["BSR_minerals_desc"]
            if re.match(r"BSR_population_\d+_desc$", key):
                # population decline starts 1940.7 here (1942.7 in Vanilla Korea)
                val = val.replace("1942년 7월", "1940년 7월").replace("July 1942", "July 1940")
            lines.append(" %s:0 %s" % (key, val))
        # keys that exist only in this mod
        k = lang == "korean"
        if "BSR_political_effort_desc" not in seen:
            lines.append(' BSR_political_effort_desc:0 "%s"' % ov["BSR_political_effort_desc"])
        lines.append(" # political branch")
        for p in POLITICAL:
            fid = p[0]
            ko, kod, en, end = POLITICAL_LOC[fid]
            lines.append(' %s:0 "%s"' % (fid, ko if k else en))
            lines.append(' %s_desc:0 "%s"' % (fid, kod if k else end))
        lines.append(' BSR_pol_autonomy_loc:0 "%s"' % ("연방 통합 중점" if k else "Union integration focus"))
        # vanilla has no loc for these research categories (tooltip showed the raw key)
        lines.append(" # research categories missing in vanilla loc")
        for key, ko_, en_ in CATEGORY_LOC:
            lines.append(' %s:0 "%s"' % (key, ko_ if k else en_))
        outs.append(write("localisation/%s/BSR_focus_l_%s.yml" % (lang, lang),
                          "\n".join(lines) + "\n", bom=True))
    return outs


###############################################################################
# states -> megalopolis
###############################################################################

def republic_states():
    d = os.path.join(GAME, "history/states")
    out = []
    for f in sorted(os.listdir(d)):
        t = read(os.path.join(d, f))
        owner = re.search(r"\bowner\s*=\s*(\w+)", t).group(1)
        cores = set(re.findall(r"\badd_core_of\s*=\s*(\w+)", t))
        # only states the USSR owns in 1936 (the ones the republics are released with);
        # Polish/Romanian/Persian/... claims are left alone so those countries are not buffed
        if owner == "SOV" and cores & set(TAGS):
            out.append((f, t))
    return out


def write_states():
    outs = []
    for f, t in republic_states():
        new, n = re.subn(r"\bstate_category\s*=\s*\w+", "state_category = megalopolis", t, count=1)
        if n != 1:
            sys.exit("no state_category in %s" % f)
        outs.append(write("history/states/" + f, new))
    return outs


###############################################################################
# army: unique templates per republic (OOB, loaded on release)
###############################################################################

# capital state -> province (capital victory point) per tag
CAPITAL_PROVINCE = {"UKR": 525, "BLR": 11370, "GEO": 1599, "AZR": 7661, "ARM": 12320,
                    "KAZ": 1591, "UZB": 1459, "TMS": 12333, "KYR": 12583, "TAJ": 1384}

# template building blocks
def inf(n):
    return [("infantry", n)]


ARMY = {
    # tag: [(template name, names group suffix, [(unit, count)] by column, [support], divisions)]
    "UKR": [
        ("우크라이나 소총 사단", "INF", [[("infantry", 3)], [("infantry", 3)], [("infantry", 3)], [("artillery_brigade", 2)]],
         ["engineer", "recon"], 6),
        ("자포로자 코사크 기병 사단", "CAV", [[("cavalry", 3)], [("cavalry", 3)]], ["recon"], 2),
    ],
    "BLR": [
        ("벨라루스 소총 사단", "INF", [[("infantry", 3)], [("infantry", 3)], [("infantry", 3)], [("artillery_brigade", 1)]],
         ["engineer", "recon"], 4),
        ("폴레시아 습지 수비 사단", "INF", [[("infantry", 3)], [("infantry", 3)]], ["engineer"], 2),
    ],
    "GEO": [
        ("조지아 산악 소총 사단", "MNT", [[("mountaineers", 3)], [("mountaineers", 3)], [("artillery_brigade", 1)]],
         ["engineer"], 3),
    ],
    "AZR": [
        ("아제르바이잔 소총 사단", "INF", [[("infantry", 3)], [("infantry", 3)], [("artillery_brigade", 1)]],
         ["engineer"], 2),
        ("바쿠 유전 경비 사단", "INF", [[("infantry", 2)], [("infantry", 2)]], ["engineer"], 1),
    ],
    "ARM": [
        ("아르메니아 산악 소총 사단", "MNT", [[("mountaineers", 3)], [("mountaineers", 3)], [("artillery_brigade", 1)]],
         ["engineer", "recon"], 3),
    ],
    "KAZ": [
        ("카자흐 기병 사단", "CAV", [[("cavalry", 3)], [("cavalry", 3)]], ["recon"], 3),
        ("카자흐 소총 사단", "INF", [[("infantry", 3)], [("infantry", 3)], [("artillery_brigade", 1)]],
         ["engineer"], 2),
    ],
    "UZB": [
        ("우즈베크 소총 사단", "INF", [[("infantry", 3)], [("infantry", 3)], [("artillery_brigade", 1)]],
         ["engineer"], 3),
        ("우즈베크 기병 사단", "CAV", [[("cavalry", 2)], [("cavalry", 2)]], ["recon"], 1),
    ],
    "TMS": [
        ("투르크멘 사막 기병 사단", "CAV", [[("cavalry", 3)], [("cavalry", 3)]], ["recon"], 3),
    ],
    "KYR": [
        ("키르기스 산악 기병 사단", "CAV", [[("cavalry", 3)], [("mountaineers", 3)]], ["recon"], 2),
    ],
    "TAJ": [
        ("타지크 파미르 산악 사단", "MNT", [[("mountaineers", 3)], [("mountaineers", 3)]], ["engineer", "recon"], 2),
    ],
}

TAG_ADJ = {"UKR": ("우크라이나", "Ukrainian"), "BLR": ("벨라루스", "Belarusian"),
           "GEO": ("조지아", "Georgian"), "AZR": ("아제르바이잔", "Azerbaijani"),
           "ARM": ("아르메니아", "Armenian"), "KAZ": ("카자흐", "Kazakh"),
           "UZB": ("우즈베크", "Uzbek"), "TMS": ("투르크멘", "Turkmen"), "KYR": ("키르기스", "Kyrgyz"),
           "TAJ": ("타지크", "Tajik")}

GROUP_TYPES = {"INF": ("infantry", "소총 사단"), "CAV": ("cavalry", "기병 사단"),
               "MNT": ("mountaineers", "산악 소총 사단")}


def write_division_names():
    lines = ["# Generated by tools/gen.py - do not edit.",
             "# Division name groups for the Soviet republics' unique templates."]
    for tag in TAGS:
        used = sorted({g for _n, g, *_r in ARMY[tag]})
        for g in used:
            utype, ko = GROUP_TYPES[g]
            lines += [
                "BSR_%s_%s = {" % (tag, g),
                '\tname = "%s %s"' % (TAG_ADJ[tag][0], ko),
                "\tfor_countries = { %s }" % tag,
                "\tcan_use = { always = yes }",
                '\tdivision_types = { "%s" }' % utype,
                '\tfallback_name = "제%%d %s %s"' % (TAG_ADJ[tag][0], ko),
                "}",
                "",
            ]
    return write("common/units/names_divisions/BSR_names_divisions.txt", "\n".join(lines))


def write_oobs():
    outs = []
    for tag in TAGS:
        lines = ["# Generated by tools/gen.py - do not edit.",
                 "# %s unique templates + starting divisions; loaded once by BSR_give_republic_army." % tag,
                 "# create_unit can't parse non-ASCII template names, so templates and units live here."]
        units = []
        for name, group, cols, support, ndiv in ARMY[tag]:
            lines += ["division_template = {", '\tname = "%s"' % name,
                      "\tdivision_names_group = BSR_%s_%s" % (tag, group), "\tregiments = {"]
            for x, col in enumerate(cols):
                y = 0
                for unit, n in col:
                    for _ in range(n):
                        lines.append("\t\t%s = { x = %d y = %d }" % (unit, x, y))
                        y += 1
            lines += ["\t}"]
            if support:
                lines.append("\tsupport = {")
                for y, s in enumerate(support):
                    lines.append("\t\t%s = { x = 0 y = %d }" % (s, y))
                lines.append("\t}")
            lines += ["}", ""]
            for _ in range(ndiv):
                units += ["\tdivision = {",
                          "\t\tlocation = %d" % CAPITAL_PROVINCE[tag],
                          '\t\tdivision_template = "%s"' % name,
                          "\t\tstart_experience_factor = 0.2",
                          "\t\tstart_equipment_factor = 1",
                          "\t}"]
        lines += ["units = {"] + units + ["}", ""]
        outs.append(write("history/units/BSR_%s_army.txt" % tag, "\n".join(lines)))
    return outs


###############################################################################
# validation
###############################################################################

def gfx_names():
    names = set()
    for root in (os.path.join(GAME, "interface"), os.path.join(MOD, "interface")):
        if not os.path.isdir(root):
            continue
        for f in os.listdir(root):
            if f.endswith(".gfx"):
                names |= set(re.findall(r'name\s*=\s*"?(GFX_\w+)', read(os.path.join(root, f))))
    return names


def validate(tree_rel):
    errors = []
    tree = read(os.path.join(MOD, tree_rel))
    ids = re.findall(r"^\t\tid = (\w+)", tree, re.M)
    if len(ids) != len(set(ids)):
        errors.append("duplicate focus ids")
    idset = set(ids)
    for p in re.findall(r"focus = (\w+)", tree):
        if p not in idset:
            errors.append("unknown focus reference %s" % p)
    if "KOR" in tree:
        errors.append("KOR left in focus tree")
    pos = {}
    for b in blocks(tree, "focus"):
        t = b[2]
        fid = re.search(r"\bid = (\w+)", t).group(1)
        xy = (int(re.search(r"\n\t\tx = (-?\d+)", t).group(1)), int(re.search(r"\n\t\ty = (-?\d+)", t).group(1)))
        if xy in pos:
            errors.append("focus %s overlaps %s at %s" % (fid, pos[xy], xy))
        pos[xy] = fid
        m = FACTORY_CHAIN.match(fid)
        if m and int(m.group(2)) > FACTORY_OPEN_STEPS and "date > %s" % FACTORY_LOCK_DATE not in t:
            errors.append("factory focus %s not locked until %s" % (fid, FACTORY_LOCK_DATE))
    gfx = gfx_names()
    for icon in set(re.findall(r"icon = (GFX_\w+)", tree)):
        if icon not in gfx:
            errors.append("unknown icon %s" % icon)
    # every BSR_ token used in script needs loc
    script = tree + read(os.path.join(MOD, "common/ideas/BSR_focus_ideas.txt")) + \
        read_opt(TECHS_REL)
    tokens = set(re.findall(r"\bBSR_\w+", script)) - {"BSR_republic_focus"}
    for lang in LANGS:
        loc = read(os.path.join(MOD, "localisation/%s/BSR_focus_l_%s.yml" % (lang, lang)))
        keys = set(re.findall(r"^ (\w+):", loc, re.M))
        for tok in sorted(tokens - keys):
            errors.append("%s: missing loc %s" % (lang, tok))
        for fid in ids:
            if fid + "_desc" not in keys:
                errors.append("%s: missing loc %s_desc" % (lang, fid))
    vanilla_keys = set()
    for root, _d, files in os.walk(os.path.join(GAME, "localisation", "korean")):
        for f in files:
            if f.endswith(".yml"):
                vanilla_keys |= set(re.findall(r"^\s*([\w.]+):", read(os.path.join(root, f)), re.M))
    ours = {c[0] for c in CATEGORY_LOC}
    for cat in sorted(set(re.findall(r"^\s*category = (\w+)", tree, re.M))):
        if cat not in vanilla_keys and cat not in ours:
            errors.append("research category without loc: %s" % cat)
    if re.search(r"^\s*set_technology = \{ BSR_", tree, re.M):
        errors.append("visible set_technology of hidden tech (use tech_effect tooltip)")
    for rel in ("common/national_focus/BSR_republic_focus.txt", "common/ideas/BSR_focus_ideas.txt", TECHS_REL):
        t = re.sub(r"#[^\n]*", "", read_opt(rel))
        if t.count("{") != t.count("}"):
            errors.append("unbalanced braces in %s" % rel)
    return ids, errors


def main():
    vk = vk_military_focuses()
    tree = write_focus_tree(vk)
    write_ideas()
    write_techs()
    tree_text = read(os.path.join(MOD, tree))
    used = set(re.findall(r"\bBSR_\w+", tree_text))
    used |= set(re.findall(r"^\t\t(BSR_\w+) = \{", read(os.path.join(MOD, "common/ideas/BSR_focus_ideas.txt")), re.M))
    used |= set(re.findall(r"^\t(BSR_\w+) = \{", read_opt(TECHS_REL), re.M))
    write_loc(used)
    states = write_states()
    write_division_names()
    write_oobs()
    ids, errors = validate(tree)
    print("focuses: %d (political %d)  megalopolis states: %d" % (len(ids), len(POLITICAL), len(states)))
    for e in errors:
        print("ERROR:", e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
