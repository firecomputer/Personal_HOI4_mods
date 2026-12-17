#!/usr/bin/env python3
"""KOR 중점 트리 생성기.

트리별 조각 파일(parts/*.txt)을 만든 뒤, 수작업 정치 조각과 함께
하나의 focus_tree(common/national_focus/KOR_focus.txt)로 병합한다.

실행: python3 tools/focus_gen/gen.py  (모드 루트 어디서든)
"""
import os

from data_industry import (STATES, SPINE_EFFICIENCY, SPINE_CONSTRUCTION, SPINE_EXTRA, RESOURCES, PLAN_GATES,
                           PLAN_2_EXTRA, PLAN_TRADEOFF, PLAN_4_DATE)
from data_military import TREES

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, "..", ".."))
PARTS = os.path.join(HERE, "parts")

# 전체 좌표 배치 (7.4 레이아웃 규칙)
#   정치:   x 0~5, y 0~     (세로 영역 전용)
#   산업:   x 7~,  y 0~5    (남쪽 9도 | 척추 | 북쪽 9도)
#   군사:   x 7~,  y 7~     (육군 | 해군 | 공군)
# 같은 줄의 이웃 중점은 x 2칸 이상 띄운다 (1칸이면 이름표가 겹친다).
XS = 2                      # 이웃 중점 간격
INDUSTRY_X = 7
STATE_W = 3 * XS            # 도 하나 = 자식 3칸(0, 2, 4) + 간격
SPINE_SLOTS = 9             # 척추 가로 칸 수 (가운데 칸은 계획 중점 전용)
SPINE_W = (SPINE_SLOTS - 1) * XS + 1
MILITARY_Y = 7
TRACK_GAP = 3               # 트랙 사이: 마지막 열에서 다음 트랙 첫 열까지
TREE_GAP = 4                # 트리 사이
CONTINUOUS_POS = "{ x = 50 y = 6000 }"

COST_REGION = 2   # 14일
COST_SPINE = 5    # 35일
COST_MILITARY = 5             # 35일
COST_MILITARY_MILESTONE = 10  # 70일


# ---------------------------------------------------------------------------
# 공통 출력 도우미
# ---------------------------------------------------------------------------

class Loc:
    def __init__(self):
        self.ko = {}
        self.en = {}

    def add(self, key, ko, en):
        self.ko[key] = ko
        self.en[key] = en


def fmt_num(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"


def pct(v):
    return ("+" if v > 0 else "") + fmt_num(v * 100) + "%"


def indent(text, n):
    pad = "\t" * n
    return "\n".join(pad + line if line.strip() else line for line in text.split("\n"))


class Focus:
    def __init__(self, fid, icon, x, y, cost, rel=None):
        self.id = fid
        self.icon = icon
        self.x = x
        self.y = y
        self.cost = cost
        self.rel = rel          # (anchor_id, anchor_x, anchor_y)
        self.prereqs = []       # 리스트의 리스트: 안쪽은 OR
        self.available = []
        self.filters = []
        self.reward = []
        self.ai = "ai_will_do = { factor = 10 }"
        self.bypass = None

    def render(self):
        out = ["focus = {", "\tid = %s" % self.id, "\ticon = %s" % self.icon]
        if self.rel:
            aid, ax, ay = self.rel
            out += ["\tx = %d" % (self.x - ax), "\ty = %d" % (self.y - ay),
                    "\trelative_position_id = %s" % aid]
        else:
            out += ["\tx = %d" % self.x, "\ty = %d" % self.y]
        out.append("\tcost = %s" % fmt_num(self.cost))
        for group in self.prereqs:
            out.append("\tprerequisite = { %s }" % " ".join("focus = %s" % p for p in group))
        if self.available:
            out.append("\tavailable = {")
            out += [indent(a, 2) for a in self.available]
            out.append("\t}")
        if self.filters:
            out.append("\tsearch_filters = { %s }" % " ".join(self.filters))
        out.append("\tcompletion_reward = {")
        out += [indent(r, 2) for r in self.reward]
        out.append("\t}")
        out.append(indent(self.ai, 1))
        out.append("}")
        return "\n".join(out)


def render_part(title, focuses):
    head = "#" * 59
    return "%s\n# %s (생성기 출력 - 직접 수정 금지)\n%s\n\n%s\n" % (
        head, title, head, "\n\n".join(f.render() for f in focuses))


# ---------------------------------------------------------------------------
# 산업 트리
# ---------------------------------------------------------------------------

DEV_MOD_LABELS = {}   # 동적 모디파이어 변수 → (ko, en)


def dev_var(modifier):
    return "KOR_dev_" + modifier


def secure_id(s):
    return "KOR_reg_%s_secure" % s["key"]


def build_industry(loc, gen):
    focuses = []
    south = [s for s in STATES if s["region"] == "south"]
    north = [s for s in STATES if s["region"] == "north"]
    spine_x = INDUSTRY_X + len(south) * STATE_W
    north_x = spine_x + SPINE_W + 1

    # --- 국가 척추 -----------------------------------------------------------
    cx = spine_x + (SPINE_SLOTS // 2) * XS
    slots = [spine_x + i * XS for i in range(SPINE_SLOTS) if i != SPINE_SLOTS // 2]

    plans = []
    for n, y in ((1, 0), (2, 2), (3, 4)):
        f = Focus("KOR_plan_%d" % n, "GFX_goal_generic_production", cx, y, COST_SPINE,
                  None if n == 1 else ("KOR_plan_1", cx, 0))
        if n > 1:
            f.prereqs.append(["KOR_plan_%d" % (n - 1)])
            gate = PLAN_GATES[n]
            f.available.append(
                "count_triggers = {\n\tamount = %d\n%s\n}" % (
                    gate, "\n".join("\thas_completed_focus = %s" % secure_id(s) for s in STATES)))
            if n == 2:
                f.available.append(PLAN_2_EXTRA)
            f.reward += ["custom_effect_tooltip = KOR_plan_burden_tt",
                         "hidden_effect = { KOR_add_plan_burden = yes }"]
        f.filters = ["FOCUS_FILTER_INDUSTRY", "FOCUS_FILTER_RESEARCH"]
        f.reward.append("add_research_slot = 1")
        f.ai = "ai_will_do = { factor = 30 }"
        plans.append(f)
        loc.add(f.id, "%d차 경제개발 5개년 계획" % n, "%s Five-Year Economic Development Plan" %
                ["First", "Second", "Third"][n - 1])
        loc.add(f.id + "_desc",
                "전쟁과 수탈로 무너진 경제를 계획에 따라 다시 세운다. 다음 단계 지역 개발의 문이 열린다.",
                "A planned economy to rebuild what war and exploitation destroyed. Opens the next stage of regional development.")
    focuses += plans

    # 3차 완수 → 4차: 미성숙 경제 국민정신을 단계적으로 걷어낸다 (척추 가운데 칸, 건설 줄 아래)
    done = Focus("KOR_plan_3_complete", "GFX_goal_generic_production2", cx, 5, COST_SPINE, ("KOR_plan_1", cx, 0))
    done.prereqs += [["KOR_%s" % key] for key, *_ in SPINE_CONSTRUCTION]
    done.prereqs += [["KOR_reg_%s_res" % s["key"]] for s in STATES]
    done.filters = ["FOCUS_FILTER_INDUSTRY"]
    done.reward.append("swap_ideas = { remove_idea = KOR_immature_economy add_idea = KOR_immature_economy_2 }")
    done.ai = "ai_will_do = { factor = 30 }"
    loc.add(done.id, "3차 5개년 계획 완수", "Completion of the Third Five-Year Plan")
    loc.add(done.id + "_desc",
            "세 차례의 계획으로 공업의 뼈대가 섰다. 공장은 여전히 서툴지만, 짓는 법만큼은 몸에 익었다.",
            "Three plans have raised the skeleton of an industrial economy. The factories are still clumsy, "
            "but the nation has learned how to build.")
    four = Focus("KOR_plan_4", "GFX_goal_generic_production", cx, 6, COST_SPINE, ("KOR_plan_1", cx, 0))
    four.prereqs.append(["KOR_plan_3_complete"])
    four.available.append("date > %s" % PLAN_4_DATE)
    four.filters = ["FOCUS_FILTER_INDUSTRY"]
    four.reward.append("swap_ideas = { remove_idea = KOR_immature_economy_2 add_idea = KOR_mature_economy }")
    four.ai = "ai_will_do = { factor = 30 }"
    loc.add(four.id, "4차 경제개발 5개년 계획", "Fourth Five-Year Economic Development Plan")
    loc.add(four.id + "_desc",
            "미성숙한 경제의 시대는 끝났다. 쌓아 올린 공장이 마침내 제 몫을 해낸다.",
            "The era of an immature economy is over. The factories built at such cost finally pull their weight.")
    focuses += [done, four]

    def spine_row(items, y, plan_id):
        out = []
        for (key, modifier, value, ko, en, icon), x in zip(items, slots):
            f = Focus("KOR_%s" % key, icon, x, y, COST_SPINE, ("KOR_plan_1", cx, 0))
            f.prereqs.append([plan_id])
            f.filters = ["FOCUS_FILTER_INDUSTRY"]
            if modifier is None:
                f.reward.append(gen.puppet_reward())
            else:
                var = dev_var(modifier)
                DEV_MOD_LABELS[var] = (modifier, ko, en)
                tt = var + "_tt"
                f.reward.append("custom_effect_tooltip = %s" % tt)
                f.reward.append("hidden_effect = {\n\tset_variable = { %s = %s }\n\tKOR_refresh_economic_development = yes\n}"
                                % (var, fmt_num(value)))
                loc.add(tt, "§Y경제개발§! 효과: %s §G%s§!" % (ko, pct(value)),
                        "§YEconomic Development§!: %s §G%s§!" % (en, pct(value)))
            if key in SPINE_EXTRA:
                effect, tko, ten = SPINE_EXTRA[key]
                f.reward += ["custom_effect_tooltip = KOR_%s_extra_tt" % key, "hidden_effect = { %s }" % effect]
                loc.add("KOR_%s_extra_tt" % key, tko, ten)
            f.ai = "ai_will_do = { factor = 15 }"
            loc.add(f.id, ko, en)
            loc.add(f.id + "_desc", "국가 경제 전체의 체질을 개선한다.",
                    "Improves the structure of the national economy as a whole.")
            out.append(f)
        return out

    focuses += spine_row(SPINE_EFFICIENCY, 3, "KOR_plan_2")
    focuses += spine_row(SPINE_CONSTRUCTION, 5, "KOR_plan_3")

    # --- 도별 세로줄 ---------------------------------------------------------
    for group, base in ((south, INDUSTRY_X), (north, north_x)):
        for i, s in enumerate(group):
            focuses += build_state(s, base + i * STATE_W, loc)
    return focuses


def build_state(s, x0, loc):
    k, sid, name, name_en = s["key"], s["state_id"], s["name"], s["name_en"]
    ax, ay = x0 + XS, 1
    anchor = secure_id(s)
    mult = 1.5 if s.get("is_capital") else 1.0
    level = int(2 * mult)
    ai = "ai_will_do = {\n\tfactor = %s\n}" % fmt_num(10 * s["ai_weight"])
    owns = "owns_state = %d" % sid

    def mk(suffix, icon, dx, dy):
        f = Focus("KOR_reg_%s_%s" % (k, suffix), icon, x0 + dx * XS, dy, COST_REGION,
                  None if suffix == "secure" else (anchor, ax, ay))
        f.filters = ["FOCUS_FILTER_INDUSTRY"]
        f.available.append(owns)
        f.ai = ai
        return f

    out = []
    sec = mk("secure", "GFX_goal_generic_national_unity", 1, 1)
    sec.prereqs.append(["KOR_plan_1"])
    sec.filters = ["FOCUS_FILTER_INDUSTRY", "FOCUS_FILTER_MANPOWER"]
    sec.reward += ["custom_effect_tooltip = KOR_secure_tt",
                   "%d = { add_building_construction = { type = infrastructure level = 3 instant_build = yes } }" % sid,
                   "hidden_effect = {\n\tadd_to_variable = { KOR_secured_states = 1 }\n\tKOR_refresh_economic_development = yes\n}"]
    out.append(sec)

    def building(f, btype, offsite=True):
        f.reward.append("%d = {\n\tadd_extra_state_shared_building_slots = %d\n"
                        "\tadd_building_construction = { type = %s level = %d instant_build = yes }\n}"
                        % (sid, level, btype, level))
        if offsite:
            f.reward.append("add_offsite_building = { type = %s level = %d }" % (btype, level))

    civ = mk("civ", "GFX_goal_generic_construct_civ_factory", 0, 2)
    civ.prereqs.append([anchor])
    building(civ, "industrial_complex", offsite=False)
    mil = mk("mil", "GFX_goal_generic_construct_mil_factory", 1, 2)
    mil.prereqs += [[anchor], ["KOR_plan_2"]]
    building(mil, "arms_factory")
    res = mk("res", "GFX_goal_generic_oil_refinery", 2, 2)
    res.prereqs += [[anchor], ["KOR_plan_3"]]
    res.reward += ["add_resource = { type = %s amount = %d state = %d }" % (r, a, sid) for r, a in RESOURCES]
    out += [civ, mil, res]

    if s["coastal"]:
        dock = mk("dock", "GFX_goal_generic_construct_naval_dockyard", 0, 3)
        dock.prereqs.append([civ.id])
        dock.available.append("has_completed_focus = KOR_plan_2")
        building(dock, "dockyard")
        out.append(dock)

    dev = mk("dev", "GFX_goal_generic_construction", 1, 3)
    dev.prereqs.append([mil.id])
    dev.available.append("has_completed_focus = KOR_plan_2")
    dev.reward.append("%d = { add_dynamic_modifier = { modifier = KOR_state_industrial_development } }" % sid)
    out.append(dev)

    rsch = mk("research", "GFX_goal_generic_scientific_exchange", 1, 4)
    rsch.prereqs.append([dev.id])
    rsch.available.append("has_completed_focus = KOR_plan_3")
    rsch.filters = ["FOCUS_FILTER_RESEARCH"]
    rsch.reward += ["custom_effect_tooltip = KOR_research_support_tt",
                    "hidden_effect = {\n\tadd_to_variable = { KOR_research_support_count = 1 }\n\tKOR_refresh_economic_development = yes\n}"]
    out.append(rsch)

    cap_ko = " 수도권의 이점으로 1.5배 규모로 건설된다." if s.get("is_capital") else ""
    cap_en = " As the capital region, construction is 1.5 times larger." if s.get("is_capital") else ""
    texts = {
        "secure": ("%s 치안 확보", "Secure %s",
                   "%s 지역의 치안을 확보하고 행정망을 복구한다.", "Restore order and administration in %s."),
        "civ": ("%s 민간 공업 육성", "%s Civilian Industry",
                "%s에 민간 공장을 세운다.", "Build civilian factories in %s."),
        "mil": ("%s 군수 공업 육성", "%s Arms Industry",
                "%s에 군수 공장을 세운다.", "Build military factories in %s."),
        "res": ("%s 자원 개발", "%s Resource Development",
                "%s의 지하자원을 조사하고 채굴한다.", "Survey and extract the mineral wealth of %s."),
        "dock": ("%s 조선소 건설", "%s Shipyards",
                 "%s 해안에 조선소를 세운다.", "Build shipyards on the coast of %s."),
        "dev": ("%s 산업 발전", "%s Industrial Development",
                "%s의 공업 기반을 확충해 공장 건설을 앞당긴다.",
                "Expand the industrial base of %s to speed up factory construction."),
        "research": ("%s 연구 지원", "%s Research Support",
                     "%s의 대학과 연구소를 지원한다.", "Fund the universities and institutes of %s."),
    }
    for f in out:
        suffix = f.id[len("KOR_reg_%s_" % k):]
        ko, en, dko, den = texts[suffix]
        loc.add(f.id, ko % name, en % name_en)
        extra_ko = cap_ko if suffix in ("civ", "mil", "dock") else ""
        extra_en = cap_en if suffix in ("civ", "mil", "dock") else ""
        loc.add(f.id + "_desc", "%s %s%s" % (s["flavor"], dko % name, extra_ko),
                "%s %s%s" % (s["flavor_en"], den % name_en, extra_en))
    return out


# ---------------------------------------------------------------------------
# 군사 트리
# ---------------------------------------------------------------------------

class Gen:
    """중점 효과 코드와 부속 정의(기술, 장비 보너스 이름 등)를 모은다."""

    def __init__(self, loc):
        self.loc = loc
        self.techs = []

    def puppet_reward(self):
        return ("custom_effect_tooltip = KOR_puppet_integration_tt\n"
                "hidden_effect = {\n\tset_country_flag = KOR_puppet_integration\n"
                "\tevery_subject_country = {\n\t\tlimit = { NOT = { has_dynamic_modifier = { modifier = KOR_puppet_integration } } }\n"
                "\t\tadd_dynamic_modifier = { modifier = KOR_puppet_integration }\n\t}\n}")

    def effect(self, item, tier_idx, fid):
        kind = item["kind"]
        v = sum(item["values"]) if item.get("values") else None
        if kind == "eq":
            name = "KOR_eqb_" + fid[4:]
            body = []
            for target in item["targets"]:
                stats = " ".join("%s = %s" % (st, fmt_num(v)) for st in item["stats"])
                body.append("\t\t%s = { %s instant = yes }" % (target, stats))
            self.loc.add(name, self.loc.ko[fid], self.loc.en[fid])
            return "add_equipment_bonus = {\n\tname = %s\n\tbonus = {\n%s\n\t}\n}" % (name, "\n".join(body))
        if kind == "tech":
            tech = "KOR_tech_" + fid[4:]
            lines = []
            for mod in item.get("country", []):
                lines.append("\t%s = %s" % (mod, fmt_num(v)))
            for cat, stats in item.get("units", []):
                lines.append("\t%s = {\n%s\n\t}" % (
                    cat, "\n".join("\t\t%s = %s" % (st, fmt_num(v)) for st in stats)))
            self.techs.append((tech, "\n".join(lines)))
            self.loc.add(tech, self.loc.ko[fid], self.loc.en[fid])
            self.loc.add(tech + "_desc", "", "")
            return ("custom_effect_tooltip = tech_effect|%s\n"
                    "hidden_effect = {\n\tset_technology = { %s = 1 popup = no }\n}" % (tech, tech))
        if kind == "research":
            name = "KOR_rb_" + fid[4:]
            self.loc.add(name, self.loc.ko[fid], self.loc.en[fid])
            cats = "\n".join("\tcategory = %s" % c for c in item["categories"])
            return "add_tech_bonus = {\n\tname = %s\n\tbonus = %s\n\tuses = %d\n%s\n}" % (
                name, fmt_num(item["bonus"]), item["uses"], cats)
        raise ValueError(kind)


def expand_line(line):
    """단계별 항목을 누적 효과 하나를 주는 중점 하나로 합친다."""
    return [("KOR_%s" % item["key"], item, 0, "") for item in line]


def build_military_tree(tree, x0, loc, gen):
    focuses = []
    tk = tree["key"]
    has_root = tree.get("root") is not None
    y_lines = MILITARY_Y + (1 if has_root else 0)

    # 트랙별 열 배치
    col = x0
    track_cols = []
    for track in tree["tracks"]:
        cols = [col + i * XS for i in range(len(track["lines"]))]
        track_cols.append(cols)
        col = cols[-1] + TRACK_GAP
    width = track_cols[-1][-1] - x0 + 1
    center = x0 + (width - 1) // 2

    expanded = [[expand_line(line) for line in track["lines"]] for track in tree["tracks"]]
    depth = max(len(l) for tr in expanded for l in tr)
    y_cap = y_lines + depth
    anchor_id = None
    anchor = None

    def place(fid, icon, x, y, cost):
        nonlocal anchor_id, anchor
        if anchor_id is None:
            anchor_id, anchor = fid, (x, y)
            return Focus(fid, icon, x, y, cost)
        return Focus(fid, icon, x, y, cost, (anchor_id, anchor[0], anchor[1]))

    war_ai = ("ai_will_do = {\n\tfactor = 10\n\tmodifier = {\n\t\tfactor = 3\n\t\thas_war_with = KPR\n\t}\n}"
              if tk == "army" else "ai_will_do = { factor = 8 }")

    root = None
    if has_root:
        r = tree["root"]
        root = place(r["id"], r["icon"], center, MILITARY_Y, COST_MILITARY_MILESTONE)
        root.filters = tree["filters"]
        root.reward += r["reward"]
        root.available += r.get("available", [])
        root.ai = "ai_will_do = { factor = 20 }"
        loc.add(root.id, r["ko"], r["en"])
        loc.add(root.id + "_desc", r["desc_ko"], r["desc_en"])
        focuses.append(root)

    capstones = []
    for track, cols, lines in zip(tree["tracks"], track_cols, expanded):
        ends = []
        for x, seq in zip(cols, lines):
            prev = root.id if root else None
            for dy, (fid, item, t, suffix) in enumerate(seq):
                f = place(fid, item.get("icon", track["icon"]), x, y_lines + dy, COST_MILITARY)
                if prev:
                    f.prereqs.append([prev])
                if dy == 0:
                    # 트랙 관문: 다른 조각의 중점이라 선 대신 available로 건다
                    f.available += track.get("available", [])
                f.filters = tree["filters"]
                f.ai = war_ai
                loc.add(fid, item["ko"] + suffix, item["en"] + suffix)
                loc.add(fid + "_desc", item.get("desc_ko", track["desc_ko"]), item.get("desc_en", track["desc_en"]))
                f.reward.append(gen.effect(item, t, fid))
                focuses.append(f)
                prev = fid
            ends.append(prev)
        cap_x = (cols[0] + cols[-1]) // 2
        cap = place("KOR_%s_%s_complete" % (tk, track["key"]), track["icon"], cap_x, y_cap, COST_MILITARY_MILESTONE)
        cap.prereqs += [[e] for e in ends]
        cap.filters = tree["filters"]
        cap.reward += track["cap_reward"]
        for i, item in enumerate(track.get("cap_effects", []), 1):
            effect_id = "%s_effect_%d" % (cap.id, i)
            loc.add(effect_id, track["cap_ko"], track["cap_en"])
            cap.reward.append(gen.effect(item, 0, effect_id))
        cap.ai = war_ai
        loc.add(cap.id, track["cap_ko"], track["cap_en"])
        loc.add(cap.id + "_desc", track["desc_ko"], track["desc_en"])
        focuses.append(cap)
        capstones.append(cap.id)

    y_next = y_cap + 1
    last = None
    if tree.get("rebuild"):
        r = tree["rebuild"]
        reb = place(r["id"], r["icon"], center, y_next, COST_MILITARY_MILESTONE)
        reb.prereqs.append(capstones)          # OR: 트랙 하나만 완료해도 가능
        reb.filters = tree["filters"]
        reb.reward += r["reward"]
        reb.ai = "ai_will_do = { factor = 50 }"
        loc.add(reb.id, r["ko"], r["en"])
        loc.add(reb.id + "_desc", r["desc_ko"], r["desc_en"])
        focuses.append(reb)
        last = reb.id
        y_next += 1

    inn = tree["innovation"]
    f = place(inn["id"], inn["icon"], center, y_next, COST_MILITARY_MILESTONE)
    f.prereqs += [[c] for c in capstones]
    if last:
        f.prereqs.append([last])
    f.filters = tree["filters"] + ["FOCUS_FILTER_RESEARCH"]
    f.reward += inn["reward"]
    for i, item in enumerate(inn.get("effects", []), 1):
        effect_id = "%s_effect_%d" % (f.id, i)
        loc.add(effect_id, inn["ko"], inn["en"])
        f.reward.append(gen.effect(item, 0, effect_id))
    f.ai = "ai_will_do = { factor = 30 }"
    loc.add(f.id, inn["ko"], inn["en"])
    loc.add(f.id + "_desc", inn["desc_ko"], inn["desc_en"])
    focuses.append(f)
    return focuses, width


# ---------------------------------------------------------------------------
# 부속 파일
# ---------------------------------------------------------------------------

BOM = "﻿"


def write(path, text, bom=False):
    full = os.path.join(MOD, path) if not os.path.isabs(path) else path
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as fh:
        fh.write((BOM if bom else "") + text)


def write_loc(name, loc):
    for lang, table in (("english", loc.en), ("korean", loc.ko)):
        lines = ["l_%s:" % lang]
        for k, v in table.items():
            lines.append(' %s:0 "%s"' % (k, v.replace('"', '\\"').replace("\n", "\\n")))
        write("localisation/%s/%s_l_%s.yml" % (lang, name, lang), "\n".join(lines) + "\n", bom=True)


SECURE_POPULATION = 0.02   # 치안 확보 도 하나당 월간 인구 (주요 성장은 정치 중점의 +2.50 한시·영구 정신이 담당)

# 시나리오 시작 시 일본·만주국 강화 (state, 민간, 군수)
# Reimu in Korea: 열강 강화는 Vanilla Korea on_action(KOR_VK_buff_powers)이 맡으므로 비워 둔다.
STARTUP_BUILDINGS = {}
STARTUP_IDEAS = {}
# 시작 시 예약하는 국가 이벤트 (tag, event id, days)
STARTUP_EVENTS = []

# 통일 후 결정
UNIFICATION = "KOR_proclaim_unified_government"
DEMOCRACY_CAP = 0.90          # 민주주의 지지도가 이 값 이상이면 민주주의 정착 결정 불가
REGIONAL_PP, REGIONAL_CP = 50, 15
REGIONAL_PROGRAMS = [
    # (접두사, 변수, 카테고리, 아이콘, 한국어 이름, 영어 이름, 툴팁 한국어, 툴팁 영어)
    ("rc", "KOR_research_center_count", "KOR_research_centers", "generic_research",
     "%s 연구 센터", "%s Research Center",
     "§Y지역 개발 사업§!: 연구 속도 §G+1%§!, 특별 프로젝트 속도 §G+1%§!",
     "§YRegional Programs§!: Research speed §G+1%§!, special project speed §G+1%§!"),
    ("saemaul", "KOR_saemaul_count", "KOR_saemaul_movement", "generic_industry",
     "%s 새마을 운동", "%s Saemaul Movement",
     "§Y지역 개발 사업§!: 최대 생산 효율 §G+1%§!, 생산 효율 성장 §G+1%§!, 공장 생산량 §G+1%§!",
     "§YRegional Programs§!: Max production efficiency §G+1%§!, production efficiency growth §G+1%§!, factory output §G+1%§!"),
]
BAD_WHEN_POSITIVE = {"consumer_goods_factor"}


def burden_var(modifier):
    return "KOR_burden_" + modifier


def colored(v, modifier):
    good = (v > 0) != (modifier in BAD_WHEN_POSITIVE)
    return "§%s%s§!" % ("G" if good else "R", pct(v))


def startup_effect():
    out = []
    for tag, rows in STARTUP_BUILDINGS.items():
        body = []
        for sid, civ, mil in rows:
            body.append("%d = {\n\tadd_extra_state_shared_building_slots = %d\n"
                        "\tadd_building_construction = { type = industrial_complex level = %d instant_build = yes }\n"
                        "\tadd_building_construction = { type = arms_factory level = %d instant_build = yes }\n}"
                        % (sid, civ + mil, civ, mil))
        body += ["add_ideas = %s" % i for i in STARTUP_IDEAS.get(tag, [])]
        out.append("%s = {\n%s\n}" % (tag, indent("\n".join(body), 1)))
    for tag, eid, days in STARTUP_EVENTS:
        out.append("%s = { country_event = { id = %s days = %d } }" % (tag, eid, days))
    return "\n".join(out)


def startup_block():
    """시작 효과가 있을 때만 on_startup 블록을 만든다 (KPR 존재 시나리오 한정)."""
    body = startup_effect()
    if not body:
        return ""
    return ("\t# 이 시나리오(KPR 존재)에서만 일본·만주국을 강화한다.\n\ton_startup = {\n\t\teffect = {\n"
            "\t\t\tif = {\n\t\t\t\tlimit = { country_exists = KPR }\n%s\n\t\t\t}\n\t\t}\n\t}\n"
            % indent(body, 4))


def write_decisions(loc):
    """통일 후 결정: 민주주의 정착(반복) + 도별 연구 센터·새마을 운동(도마다 1회)."""
    cost_trigger = ("custom_cost_trigger = {\n\thas_political_power > %s\n\tcommand_power > %s\n}\n"
                    "custom_cost_text = KOR_decision_cost_regional"
                    % (fmt_num(REGIONAL_PP - 0.01), fmt_num(REGIONAL_CP - 0.01)))
    cats = ["""KOR_postwar_politics = {
	icon = generic_democracy
	allowed = { original_tag = KOR }
	visible = { has_completed_focus = %s }
}""" % UNIFICATION]
    dec = ["""KOR_postwar_politics = {
	KOR_promote_democracy = {
		icon = generic_political_rally
		cost = 50
		allowed = { original_tag = KOR }
		visible = { has_completed_focus = %s }
		available = { democratic < %s }
		complete_effect = {
			add_popularity = { ideology = democratic popularity = 0.01 }
		}
		ai_will_do = {
			factor = 1
			modifier = { factor = 0 has_political_power < 150 }
		}
	}
}""" % (UNIFICATION, fmt_num(DEMOCRACY_CAP))]
    loc.add("KOR_postwar_politics", "전후 정치", "Post-War Politics")
    loc.add("KOR_postwar_politics_desc", "통일된 나라에 민주주의를 뿌리내린다.", "Root democracy in the unified nation.")
    loc.add("KOR_promote_democracy", "민주주의 정착", "Consolidate Democracy")
    loc.add("KOR_promote_democracy_desc",
            "선거와 지방 자치를 조금씩 넓혀 국민이 민주주의를 체감하게 한다. 민주주의 지지도가 %s%% 미만일 때만 가능하다."
            % fmt_num(DEMOCRACY_CAP * 100),
            "Expand elections and local self-government step by step. Only possible while democratic support is below %s%%."
            % fmt_num(DEMOCRACY_CAP * 100))

    for prefix, var, cat, icon, ko, en, tko, ten in REGIONAL_PROGRAMS:
        cats.append("""%s = {
	icon = %s
	allowed = { original_tag = KOR }
	visible = { has_completed_focus = %s }
}""" % (cat, "generic_research" if prefix == "rc" else "generic_economy", UNIFICATION))
        items = []
        for st in STATES:
            did = "KOR_%s_%s" % (prefix, st["key"])
            items.append("""	%s = {
		icon = %s
		allowed = { original_tag = KOR }
		fire_only_once = yes
		visible = { has_completed_focus = %s }
		available = {
			has_completed_focus = %s
			has_completed_focus = %s
		}
%s
		complete_effect = {
			add_political_power = -%d
			add_command_power = -%d
			custom_effect_tooltip = KOR_%s_tt
			hidden_effect = {
				add_to_variable = { %s = 1 }
				KOR_refresh_regional_programs = yes
			}
		}
		ai_will_do = { factor = 5 }
	}""" % (did, icon, UNIFICATION, UNIFICATION, secure_id(st), indent(cost_trigger, 2),
                REGIONAL_PP, REGIONAL_CP, prefix, var))
            loc.add(did, ko % st["name"], en % st["name_en"])
            loc.add(did + "_desc", "%s\n도당 한 번, 최대 %d번." % (tko, len(STATES)),
                    "%s\nOnce per province, up to %d times." % (ten, len(STATES)))
        dec.append("%s = {\n%s\n}" % (cat, "\n\n".join(items)))
        loc.add("KOR_%s_tt" % prefix, tko, ten)
    loc.add("KOR_research_centers", "도별 연구 센터", "Provincial Research Centers")
    loc.add("KOR_research_centers_desc", "치안을 확보한 도마다 연구 센터를 세운다.",
            "Found a research center in every secured province.")
    loc.add("KOR_saemaul_movement", "새마을 운동", "Saemaul Movement")
    loc.add("KOR_saemaul_movement_desc", "근면·자조·협동. 도마다 공장과 마을을 함께 바꾼다.",
            "Diligence, self-help, cooperation. Transform villages and factories province by province.")
    cost_ko = "£pol_power §%s{pp}§! £command_power §%s{cp}§!".format(pp=REGIONAL_PP, cp=REGIONAL_CP)
    loc.add("KOR_decision_cost_regional", cost_ko % ("Y", "Y"), cost_ko % ("Y", "Y"))
    loc.add("KOR_decision_cost_regional_blocked", cost_ko % ("R", "R"), cost_ko % ("R", "R"))
    loc.add("KOR_decision_cost_regional_tooltip",
            "정치력 §Y%d§!, 지휘력 §Y%d§!이 필요하다." % (REGIONAL_PP, REGIONAL_CP),
            "Costs §Y%d§! political power and §Y%d§! command power." % (REGIONAL_PP, REGIONAL_CP))

    head = "# 생성기 출력 - 직접 수정 금지 (tools/focus_gen/gen.py write_decisions)\n\n"
    write("common/decisions/categories/KOR_categories.txt", head + "\n\n".join(cats) + "\n")
    write("common/decisions/KOR_decisions.txt", head + "\n\n".join(dec) + "\n")


def write_support(gen, loc):
    # 동적 모디파이어
    dev_lines = ["\tmonthly_population = KOR_dev_monthly_population",
                 "\tresearch_speed_factor = KOR_dev_research_speed_factor",
                 "\tspecial_project_speed_factor = KOR_dev_special_project_speed_factor"]
    dev_lines += ["\t%s = %s" % (mod, var) for var, (mod, _, _) in DEV_MOD_LABELS.items()]
    write("common/dynamic_modifiers/KOR_dynamic_modifiers.txt", """# 생성기 출력 - 직접 수정 금지

# 경제개발 5개년 계획: 산업 트리의 국가 단위 버프를 하나로 모아 표시한다.
KOR_economic_development = {
	icon = GFX_idea_generic_production_bonus
%s
}

# 도별 산업 발전 (스테이트 단위)
KOR_state_industrial_development = {
	icon = GFX_idea_generic_production_bonus
	state_production_speed_arms_factory_factor = 0.25
	state_production_speed_industrial_complex_factor = 0.25
}

# 2·3차 계획의 부담 (계획마다 누적)
KOR_plan_burden = {
	icon = GFX_idea_generic_production_bonus
%s
}

# 통일 후 도별 결정 (연구 센터 / 새마을 운동)
KOR_regional_programs = {
	icon = GFX_idea_generic_production_bonus
	research_speed_factor = KOR_rp_research
	special_project_speed_factor = KOR_rp_research
	production_factory_max_efficiency_factor = KOR_rp_production
	production_factory_efficiency_gain_factor = KOR_rp_production
	industrial_capacity_factory = KOR_rp_production
}

# 괴뢰국 공장 흡수 (소련 코메콘 방식, 괴뢰국 쪽에 부여)
KOR_puppet_integration = {
	icon = GFX_idea_generic_production_bonus
	remove_trigger = { NOT = { is_subject_of = KOR } }
	cic_to_overlord_factor = 0.5
	mic_to_overlord_factor = 0.5
}
""" % ("\n".join(dev_lines), "\n".join("\t%s = %s" % (m, burden_var(m)) for m, _, _, _ in PLAN_TRADEOFF)))

    write("common/scripted_effects/KOR_focus_effects.txt", """# 생성기 출력 - 직접 수정 금지

# 누적 변수(치안 확보 도 수, 연구 지원 도 수)를 모디파이어 값으로 환산하고 갱신한다.
KOR_refresh_economic_development = {
	set_variable = { KOR_dev_monthly_population = KOR_secured_states }
	multiply_variable = { KOR_dev_monthly_population = %s }
	set_variable = { KOR_dev_research_speed_factor = KOR_research_support_count }
	multiply_variable = { KOR_dev_research_speed_factor = 0.01 }
	set_variable = { KOR_dev_special_project_speed_factor = KOR_research_support_count }
	multiply_variable = { KOR_dev_special_project_speed_factor = 0.02 }
	if = {
		limit = { NOT = { has_dynamic_modifier = { modifier = KOR_economic_development } } }
		add_dynamic_modifier = { modifier = KOR_economic_development }
	}
	force_update_dynamic_modifier = yes
}

# 도별 결정 횟수를 모디파이어 값으로 환산한다 (한 번에 +1%%).
KOR_refresh_regional_programs = {
	set_variable = { KOR_rp_research = KOR_research_center_count }
	multiply_variable = { KOR_rp_research = 0.01 }
	set_variable = { KOR_rp_production = KOR_saemaul_count }
	multiply_variable = { KOR_rp_production = 0.01 }
	if = {
		limit = { NOT = { has_dynamic_modifier = { modifier = KOR_regional_programs } } }
		add_dynamic_modifier = { modifier = KOR_regional_programs }
	}
	force_update_dynamic_modifier = yes
}

# 2·3차 계획의 부담을 한 단계 누적한다.
KOR_add_plan_burden = {
%s
	if = {
		limit = { NOT = { has_dynamic_modifier = { modifier = KOR_plan_burden } } }
		add_dynamic_modifier = { modifier = KOR_plan_burden }
	}
	force_update_dynamic_modifier = yes
}
""" % (fmt_num(SECURE_POPULATION),
       "\n".join("\tadd_to_variable = { %s = %s }" % (burden_var(m), fmt_num(v)) for m, v, _, _ in PLAN_TRADEOFF)))

    write("common/on_actions/KOR_on_actions.txt", """# 생성기 출력 - 직접 수정 금지

on_actions = {
%s
	# 매일/매월 on_action은 적용되지 않아 매주로 돌린다.
	on_weekly_KOR = {
		effect = {
			# 괴뢰국 흡수: 새로 생긴 괴뢰국에도 매주 재부여
			if = {
				limit = { has_country_flag = KOR_puppet_integration }
				every_subject_country = {
					limit = { NOT = { has_dynamic_modifier = { modifier = KOR_puppet_integration } } }
					add_dynamic_modifier = { modifier = KOR_puppet_integration }
				}
			}
		}
	}
}
""" % startup_block())

    techs = ["\t%s = {\n\t\tallow = { always = no }\n\t\tresearch_cost = 1\n\t\tstart_year = 1936\n%s\n\t\tai_will_do = { factor = 0 }\n\t}"
             % (t, indent(body, 1)) for t, body in gen.techs]
    write("common/technologies/KOR_focus_techs.txt",
          "# 생성기 출력 - 직접 수정 금지\n# 중점 보상 전용 숨김 기술 (연구 화면에 표시되지 않음, set_technology로만 획득)\n\n"
          "technologies = {\n%s\n}\n" % "\n\n".join(techs))

    loc.add("KOR_economic_development", "경제개발 5개년 계획", "Five-Year Economic Development Plans")
    loc.add("KOR_state_industrial_development", "지역 산업 발전", "Regional Industrial Development")
    loc.add("KOR_puppet_integration", "대한민국 경제권 편입", "Korean Economic Sphere")
    loc.add("KOR_secure_tt", "기반시설 §G+3§! (최대치 적용)\n§Y경제개발§! 효과: 월간 인구 증가 §G%s§! (치안을 확보한 도마다 누적)"
            % pct(SECURE_POPULATION),
            "Infrastructure §G+3§! (capped)\n§YEconomic Development§!: Monthly population §G%s§! (stacks for each secured province)"
            % pct(SECURE_POPULATION))
    loc.add("KOR_plan_burden", "계획 경제의 부담", "Burden of the Planned Economy")
    loc.add("KOR_regional_programs", "지역 개발 사업", "Regional Programs")
    loc.add("KOR_plan_burden_tt",
            "§Y계획 경제의 부담§! (2·3차 계획마다 누적): " + ", ".join(
                "%s %s" % (ko, colored(v, m)) for m, v, ko, _ in PLAN_TRADEOFF),
            "§YBurden of the Planned Economy§! (stacks with each of the 2nd and 3rd plans): " + ", ".join(
                "%s %s" % (en, colored(v, m)) for m, v, _, en in PLAN_TRADEOFF))
    loc.add("KOR_research_support_tt",
            "§Y경제개발§! 효과: 연구 속도 §G+1%§!, 특별 프로젝트 속도 §G+2%§! (연구를 지원한 도마다 누적)",
            "§YEconomic Development§!: Research speed §G+1%§!, special project speed §G+2%§! (stacks per province)")
    loc.add("KOR_puppet_integration_tt",
            "모든 괴뢰국이 §Y대한민국 경제권 편입§!을 얻는다: 민간 공장과 군수 공장의 §G50%§!를 대한민국에 제공한다.\n새로 생기는 괴뢰국에도 매달 적용된다.",
            "All subjects gain §YKorean Economic Sphere§!: §G50%§! of their civilian and military factories go to Korea.\nApplied monthly to new subjects as well.")


def main():
    loc_ind, loc_mil = Loc(), Loc()
    gen_ind = Gen(loc_ind)
    industry = build_industry(loc_ind, gen_ind)
    write(os.path.join(PARTS, "industry.txt"), render_part("산업 트리", industry))

    gen = Gen(loc_mil)
    x = INDUSTRY_X
    counts = {"industry": len(industry)}
    mil_locs = {}
    for tree in TREES:
        loc = Loc()
        gen.loc = loc
        focuses, width = build_military_tree(tree, x, loc, gen)
        write(os.path.join(PARTS, "%s.txt" % tree["key"]), render_part(tree["title"], focuses))
        mil_locs[tree["key"]] = loc
        counts[tree["key"]] = len(focuses)
        x += width - 1 + TREE_GAP

    # 병합
    order = ["political", "industry"] + [t["key"] for t in TREES]
    body = []
    for name in order:
        with open(os.path.join(PARTS, name + ".txt"), encoding="utf-8") as fh:
            body.append(indent(fh.read().rstrip(), 1))
    header = """###########################################################
# 대한민국 (KOR) 중점 트리 — 병합본 (Reimu in Korea)
# 정치 = 신규 (레이무), 산업·육군·해군·공군 = korea_mod 이식
# 생성기(tools/focus_gen/gen.py) 출력. 직접 수정 금지:
#   정치 = tools/focus_gen/parts/political.txt 수정 후 재실행
#   산업/육군/해군/공군 = tools/focus_gen/data_*.py 수정 후 재실행
# cost 1 = 7일 → 14일 = 2 / 35일 = 5 / 140일 = 20
###########################################################

focus_tree = {
	id = korea_focus

	country = {
		factor = 0
		modifier = {
			add = 10
			tag = KOR
		}
	}

	default = no
	continuous_focus_position = %s
	initial_show_position = { focus = KOR_reimu_arrives }

""" % CONTINUOUS_POS
    write("common/national_focus/KOR_focus.txt", header + "\n\n".join(body) + "\n}\n")

    write_support(gen, loc_ind)
    write_decisions(loc_ind)
    write_loc("KOR_focus_industry", loc_ind)
    for k, loc in mil_locs.items():
        write_loc("KOR_focus_%s" % k, loc)

    total = sum(counts.values())
    print("생성 완료:", ", ".join("%s %d" % kv for kv in counts.items()), "| 합계 %d (정치 제외)" % total)
    print("숨김 기술 %d개" % len(gen.techs))


if __name__ == "__main__":
    main()
