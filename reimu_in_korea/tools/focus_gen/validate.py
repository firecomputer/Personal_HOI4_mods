#!/usr/bin/env python3
"""모드 스크립트가 바닐라에 존재하는 키만 쓰는지 검증한다.

검사 항목
  1. 모디파이어 (국민정신, 동적 모디파이어, 숨김 기술의 국가 모디파이어) — 문서 목록 + 템플릿 모디파이어
     + 카테고리(국가/스테이트) 적합성, 특별 프로젝트 관련 키는 따로 보고
  2. 숨김 기술의 유닛 블록: 유닛/카테고리 이름, 스탯 이름
  3. add_equipment_bonus: 장비 키, 스탯 이름
  4. add_tech_bonus: 기술 카테고리
  5. 중점: ID 중복, 선행/상대좌표 대상 존재, 좌표 충돌, 아이콘 GFX, 로컬라이제이션 키
실행: python3 tools/focus_gen/validate.py
"""
import glob
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, "..", ".."))
GAME = os.path.expanduser("~/.local/share/Steam/steamapps/common/Hearts of Iron IV")
DOC = os.path.join(GAME, "documentation")

errors, notes = [], []


def err(msg):
    errors.append(msg)


def read(path):
    with open(path, encoding="utf-8-sig", errors="ignore") as fh:
        return re.sub(r"#[^\n]*", "", fh.read())


def blocks(text, name_re):
    """name = { ... } 블록들의 (이름, 본문) 을 돌려준다."""
    for m in re.finditer(r"\b(%s)\s*=\s*\{" % name_re, text):
        i, d = m.end(), 1
        while d and i < len(text):
            d += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        yield m.group(1), text[m.end():i - 1], m.start()


def top_level(body):
    """본문의 최상위 항목 (키, 값 또는 블록본문)."""
    out, i, n = [], 0, len(body)
    tok = re.compile(r"\s*([A-Za-z0-9_.@|:\-\"]+)\s*(=|<|>)\s*")
    while i < n:
        m = tok.match(body, i)
        if not m:
            i += 1
            continue
        key, i = m.group(1), m.end()
        if i < n and body[i] == "{":
            d, j = 1, i + 1
            while d and j < n:
                d += {"{": 1, "}": -1}.get(body[j], 0)
                j += 1
            out.append((key, body[i + 1:j - 1]))
            i = j
        else:
            v = re.match(r"[^\s{}]+", body[i:])
            out.append((key, v.group(0) if v else ""))
            i += len(v.group(0)) if v else 1
    return out


# ---------------------------------------------------------------------------
# 바닐라 목록 수집
# ---------------------------------------------------------------------------

def load_modifiers():
    text = open(os.path.join(DOC, "modifiers_documentation.md"), encoding="utf-8").read()
    plain, templates = {}, []
    for sec in re.split(r"\n(?=## )", text):
        head = sec.split("\n", 1)[0]
        cats = re.search(r"\*\*Categories\*\*: ([^\n]*)", sec)
        cats = set(c.strip() for c in cats.group(1).split(",")) if cats else set()
        if "<" in head:
            name = re.sub(r"<span[^>]*></span>", "", head[3:]).strip()
            types = re.search(r"\*\*Modified types\*\*: ([^\n]*)", sec)
            types = [t.strip() for t in types.group(1).split(",")] if types else []
            pat = "^" + re.sub(r"<[A-Za-z]+>", "(?P<t>[a-z0-9_]+)", name) + "$"
            templates.append((name, re.compile(pat), set(types), cats))
        elif head.startswith("## "):
            plain[head[3:].strip()] = cats
    return plain, templates


PLAIN_MODS, TEMPLATE_MODS = load_modifiers()


def modifier_info(key):
    if key in PLAIN_MODS:
        return key, PLAIN_MODS[key]
    for name, pat, types, cats in TEMPLATE_MODS:
        m = pat.match(key)
        if m and (not types or m.group("t") in types):
            return name, cats
    return None, None


def load_doc_names(fname):
    text = open(os.path.join(DOC, fname), encoding="utf-8").read()
    return set(re.findall(r"^## ([a-z_A-Z0-9]+)\s*$", text, re.M))


EFFECTS = load_doc_names("effects_documentation.md")
TRIGGERS = load_doc_names("triggers_documentation.md")

UNITS, UNIT_CATS = set(), set()
for f in glob.glob(os.path.join(GAME, "common/units/*.txt")):
    t = read(f)
    for name, body, _ in blocks(t, r"sub_units"):
        for k, _ in top_level(body):
            UNITS.add(k)
for f in glob.glob(os.path.join(GAME, "common/unit_tags/*.txt")):
    UNIT_CATS |= set(re.findall(r"category_[a-z_]+", read(f)))

# 바닐라 기술·교리의 유닛 블록에서 쓰인 스탯 이름
UNIT_STATS = set()
for f in glob.glob(os.path.join(GAME, "common/technologies/*.txt")) + \
        glob.glob(os.path.join(GAME, "common/doctrines/**/*.txt"), recursive=True):
    t = read(f)
    for m in re.finditer(r"\b([a-z_]+)\s*=\s*\{", t):
        if m.group(1) in UNITS or m.group(1) in UNIT_CATS:
            for name, body, _ in blocks(t[m.start():], re.escape(m.group(1))):
                UNIT_STATS |= {k for k, v in top_level(body) if not v.startswith("{") and re.match(r"-?[\d.]+$", v)}
                break

# 장비 키: 장비 정의 이름 + type 값 + 바닐라 equipment_bonus 에서 쓰인 키
EQUIP, EQUIP_STATS = set(), set()
for f in glob.glob(os.path.join(GAME, "common/units/equipment/*.txt")):
    t = read(f)
    for _, body, _ in blocks(t, r"equipments"):
        for k, v in top_level(body):
            EQUIP.add(k)
            for kk, vv in top_level(v):
                if kk == "type":
                    EQUIP |= set(re.findall(r"[a-z_]+", vv))
                elif re.match(r"-?[\d.]+$", vv):
                    EQUIP_STATS.add(kk)
for f in glob.glob(os.path.join(GAME, "common/**/*.txt"), recursive=True):
    t = read(f)
    if "equipment_bonus" not in t:
        continue
    for _, body, _ in blocks(t, r"equipment_bonus"):
        for k, v in top_level(body):
            EQUIP.add(k)
            EQUIP_STATS |= {kk for kk, _ in top_level(v)}

TECH_CATS = set()
for f in glob.glob(os.path.join(GAME, "common/technology_tags/*.txt")):
    for _, body, _ in blocks(read(f), r"technology_categories"):
        TECH_CATS |= set(re.findall(r"[a-z_0-9]+", body))

GFX = set()
for f in glob.glob(os.path.join(GAME, "interface/*.gfx")) + glob.glob(os.path.join(MOD, "interface/*.gfx")):
    GFX |= set(re.findall(r'name\s*=\s*"?(GFX_[A-Za-z0-9_]+)', open(f, encoding="utf-8-sig", errors="ignore").read()))

VANILLA_TECHS = set()
for f in glob.glob(os.path.join(GAME, "common/technologies/*.txt")):
    for _, body, _ in blocks(read(f), r"technologies"):
        VANILLA_TECHS |= {k for k, _ in top_level(body)}

# ---------------------------------------------------------------------------
# 1. 모디파이어
# ---------------------------------------------------------------------------

SP_WATCH = re.compile(r"special_project|facility|sp_")
sp_report = []
STATE_ONLY = {"state"}


def check_modifier(key, where, scope):
    name, cats = modifier_info(key)
    if name is None:
        err("[모디파이어 없음] %s — %s" % (key, where))
        return
    if scope == "country" and cats and cats <= STATE_ONLY:
        err("[카테고리 불일치] %s 는 state 전용인데 국가 단위로 사용 — %s" % (key, where))
    if scope == "state" and cats and "state" not in cats:
        err("[카테고리 불일치] %s 는 state 카테고리가 아닌데 스테이트에 사용 — %s" % (key, where))
    if SP_WATCH.search(key):
        sp_report.append("%s → 문서 항목 '%s', 카테고리 %s, 범위 %s — %s" % (
            key, name, ",".join(sorted(cats)) or "?", scope, where))


NON_MOD = {"icon", "enable", "remove_trigger", "attacker_modifier", "custom_modifier_tooltip", "picture",
           "allowed", "allowed_civil_war", "removal_cost", "name", "cancel", "visible", "available",
           "on_add", "on_remove", "do_effect", "ledger", "cost", "level", "research_bonus", "equipment_bonus"}

# 국민정신
for f in glob.glob(os.path.join(MOD, "common/ideas/*.txt")):
    t = read(f)
    for _, body, _ in blocks(t, r"modifier"):
        for k, v in top_level(body):
            if k not in NON_MOD:
                check_modifier(k, os.path.basename(f), "country")

idea_text = read(os.path.join(MOD, "common/ideas/KOR_ideas.txt"))

# 국가 지도자 특성
TRAIT_FIELDS = {"random", "ai_will_do", "sprite", "type", "command_cap_increase", "command_cap", "allowed"}
LEADER_TRAITS = set()
for f in glob.glob(os.path.join(MOD, "common/country_leader/*.txt")):
    for _, body, _ in blocks(read(f), r"leader_traits"):
        for trait, tb in top_level(body):
            LEADER_TRAITS.add(trait)
            for k, v in top_level(tb):
                if k not in TRAIT_FIELDS:
                    check_modifier(k, "%s:%s" % (os.path.basename(f), trait), "country")

# 동적 모디파이어
dyn_scope = {"KOR_state_industrial_development": "state"}
for f in glob.glob(os.path.join(MOD, "common/dynamic_modifiers/*.txt")):
    t = read(f)
    for k, body in top_level(t):
        for mk, mv in top_level(body):
            if mk not in NON_MOD:
                check_modifier(mk, "%s:%s" % (os.path.basename(f), k), dyn_scope.get(k, "country"))

# ---------------------------------------------------------------------------
# 2. 숨김 기술
# ---------------------------------------------------------------------------

TECH_FIELDS = {"allow", "research_cost", "start_year", "ai_will_do", "folder", "categories", "allow_branch"}
MOD_TECHS = set()
for f in glob.glob(os.path.join(MOD, "common/technologies/*.txt")):
    for _, body, _ in blocks(read(f), r"technologies"):
        for tech, tb in top_level(body):
            MOD_TECHS.add(tech)
            if tech in VANILLA_TECHS:
                err("[기술 이름 충돌] %s 가 바닐라 기술과 같음" % tech)
            for k, v in top_level(tb):
                if k in TECH_FIELDS:
                    continue
                if k in UNITS or k in UNIT_CATS:
                    for sk, sv in top_level(v):
                        if sk not in UNIT_STATS:
                            err("[유닛 스탯 없음] %s.%s — %s" % (k, sk, tech))
                elif re.match(r"^[a-z_]+$", k) and not v.startswith("{") and re.match(r"-?[\d.]+$", v):
                    check_modifier(k, tech, "country")
                else:
                    err("[알 수 없는 유닛/카테고리] %s — %s" % (k, tech))

# ---------------------------------------------------------------------------
# 3~5. 중점 파일
# ---------------------------------------------------------------------------

focus_text = read(os.path.join(MOD, "common/national_focus/KOR_focus.txt"))
focuses = {}
for _, body, pos in blocks(focus_text, r"focus"):
    fields = top_level(body)
    fid = dict(fields).get("id")
    if not fid:
        continue
    if fid in focuses:
        err("[중점 ID 중복] %s" % fid)
    focuses[fid] = fields

def field(fid, key):
    return " ".join(v for k, v in focuses.get(fid, []) if k == key)


# 계획 게이트: 2차 4개 도 + 통일, 3차 15개 도
for fid, amount in (("KOR_plan_2", 4), ("KOR_plan_3", 18)):
    m = re.search(r"count_triggers = \{\s*amount = (\d+)", field(fid, "available"))
    if not m or int(m.group(1)) != amount:
        err("[계획 게이트] %s 치안 확보 도 수가 %s, 기대값 %d" % (fid, m.group(1) if m else "없음", amount))
if "has_completed_focus = KOR_proclaim_unified_government" not in field("KOR_plan_2", "available"):
    err("[계획 게이트] KOR_plan_2가 통일정부 선포를 요구하지 않음")

# 도별 관문: mil ← 2차, res ← 3차 (선행 중점)
import data_industry  # noqa: E402
split_states = {
    1091: ({12040}, 170000),
    1092: ({6963, 11775, 978, 11828}, 528000),
    1093: ({906, 9899, 3904, 3803, 3860}, 160000),
}
province_owners = {}
state_provinces = {}
for path in glob.glob(os.path.join(MOD, "history/states/*.txt")):
    state_text = read(path)
    sid = int(re.search(r"\bid\s*=\s*(\d+)", state_text).group(1))
    provinces = {int(p) for p in re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", state_text).group(1).split()}
    state_provinces[sid] = provinces
    for province in provinces:
        if province in province_owners:
            err("[주 분리] 프로빈스 %d가 주 %d와 %d에 중복" % (province, province_owners[province], sid))
        province_owners[province] = sid
    if sid in split_states:
        expected, population = split_states[sid]
        if provinces != expected or not re.search(r"\bmanpower\s*=\s*%d\b" % population, state_text):
            err("[주 분리] 주 %d의 프로빈스 또는 인구 불일치" % sid)
for sid, (provinces, _) in split_states.items():
    if any(province_owners.get(p) != sid for p in provinces) or sid not in {s["state_id"] for s in data_industry.STATES}:
        err("[주 분리] 주 %d의 프로빈스 소속 또는 산업 중점 없음" % sid)
coastal_provinces = set()
with open(os.path.join(GAME, "map/definition.csv"), errors="ignore") as fh:
    for line in fh:
        fields = line.split(";")
        if fields[0].isdigit() and fields[5] == "true":
            coastal_provinces.add(int(fields[0]))
model_counts = defaultdict(Counter)
with open(os.path.join(MOD, "map/buildings.txt")) as fh:
    for line in fh:
        fields = line.strip().split(";")
        if len(fields) != 7 or not fields[0].isdigit():
            continue
        model_counts[int(fields[0])][fields[1]] += 1
        if fields[1] == "floating_harbor" and fields[6].isdigit():
            province = int(fields[6])
            if province in province_owners and int(fields[0]) != province_owners[province]:
                err("[주 분리] 프로빈스 %d 부유항 표시의 주 ID 불일치" % province)
single_models = ("fuel_silo", "air_base", "nuclear_reactor_spawn", "radar_station",
                 "rocket_site_spawn", "stronghold_network", "synthetic_refinery")
coastal_models = ("coastal_bunker", "naval_supply_hub", "naval_base_spawn", "naval_headquarters", "floating_harbor")
for sid, provinces in state_provinces.items():
    coastal_count = len(provinces & coastal_provinces)
    expected_models = (("industrial_complex", 6), ("arms_factory", 6), ("anti_air_building", 3),
                       *((kind, 1) for kind in single_models),
                       *((kind, len(provinces)) for kind in ("supply_node", "bunker", "special_project_facility_spawn")),
                       *((kind, coastal_count) for kind in coastal_models), ("dockyard", int(coastal_count > 0)))
    for kind, count in expected_models:
        if model_counts[sid][kind] != count:
            err("[주 분리] 주 %d의 %s 지도 표시 %d개, 기대 %d개" % (sid, kind, model_counts[sid][kind], count))
expected_done = {"KOR_%s" % key for key, *_ in data_industry.SPINE_CONSTRUCTION}
expected_done.update("KOR_reg_%s_res" % st["key"] for st in data_industry.STATES)
done_prereqs = [re.findall(r"focus\s*=\s*(\w+)", v)
                for k, v in focuses.get("KOR_plan_3_complete", []) if k == "prerequisite"]
if len(done_prereqs) != len(expected_done) or {p[0] for p in done_prereqs if len(p) == 1} != expected_done:
    err("[계획 게이트] 3차 계획 완수에 하위 중점 %d개의 개별 선행 조건이 없음" % len(expected_done))
for st in data_industry.STATES:
    for suffix, plan in (("mil", "KOR_plan_2"), ("res", "KOR_plan_3")):
        fid = "KOR_reg_%s_%s" % (st["key"], suffix)
        if plan not in field(fid, "prerequisite"):
            err("[도 관문] %s 선행에 %s 없음" % (fid, plan))
    if "add_offsite_building" in field("KOR_reg_%s_civ" % st["key"], "completion_reward"):
        err("[도 관문] %s 민간공장 중점에 오프맵 공장이 남아 있음" % st["key"])

# 군사 관문: 트랙 첫 중점 / 루트의 available
import data_military  # noqa: E402
military_gates = {("army", "operations"): "KOR_proclaim_unified_government", ("army", "armor"): "KOR_plan_3"}
for tree in data_military.TREES:
    for track in tree["tracks"]:
        gate = military_gates.get((tree["key"], track["key"]))
        if not gate:
            continue
        for line in track["lines"]:
            fid = "KOR_" + line[0]["key"]
            if "has_completed_focus = %s" % gate not in field(fid, "available"):
                err("[군사 관문] %s 트랙 %s가 %s를 요구하지 않음" % (track["key"], fid, gate))
for root, gate in (("KOR_navy_rebuild", "KOR_navy_supremacy"), ("KOR_air_foundation", "KOR_air_supremacy")):
    if "has_completed_focus = %s" % gate not in field(root, "available"):
        err("[군사 관문] %s가 %s를 요구하지 않음" % (root, gate))

# 정치 관문: 다른 조각이 거는 정치 중점이 존재해야 한다
for gate in ("KOR_proclaim_unified_government", "KOR_navy_supremacy", "KOR_air_supremacy"):
    if gate not in focuses:
        err("[정치 관문] %s 중점 없음" % gate)

# 최종 중점: 레이무 특성
if "add_country_leader_trait = KOR_reimu_guardian_trait" not in field("KOR_guardian_of_paradise", "completion_reward"):
    err("[지도자] 낙원의 수호자에 레이무 특성 없음")

# 통일: KPR 항복 시 스크립트 합병
if "has_capitulated = yes" not in field("KOR_proclaim_unified_government", "available") or \
        "annex_country = { target = KPR" not in field("KOR_proclaim_unified_government", "completion_reward"):
    err("[통일] 통일정부 선포에 KPR 항복 조건 또는 합병이 없음")

military_parts = "\n".join(read(os.path.join(MOD, "tools/focus_gen/parts", name + ".txt"))
                            for name in ("army", "navy", "air"))
if re.search(r"\bid = KOR_[A-Za-z0-9_]+_[123]\b", military_parts):
    err("[군사 단계 통합] I/II/III 중점이 남아 있음")

industry_part = read(os.path.join(MOD, "tools/focus_gen/parts/industry.txt"))
if len(re.findall(r"type = infrastructure level = 3", industry_part)) != len(data_industry.STATES):
    err("[치안 기반시설] %d개 도에 기반시설 3이 부여되지 않음" % len(data_industry.STATES))

# 장비 보너스
for _, body, _ in blocks(focus_text, r"add_equipment_bonus"):
    for k, v in top_level(body):
        if k != "bonus":
            continue
        for eqk, stats in top_level(v):
            if eqk not in EQUIP:
                err("[장비 키 없음] %s" % eqk)
            for sk, _ in top_level(stats):
                if sk != "instant" and sk not in EQUIP_STATS:
                    err("[장비 스탯 없음] %s.%s" % (eqk, sk))

# 연구 보너스 카테고리
for _, body, _ in blocks(focus_text, r"add_tech_bonus"):
    for k, v in top_level(body):
        if k == "category" and v not in TECH_CATS:
            err("[기술 카테고리 없음] %s" % v)

# set_technology 대상
for tech in re.findall(r"set_technology = \{ ([A-Za-z0-9_]+) = 1", focus_text):
    if tech not in MOD_TECHS and tech not in VANILLA_TECHS:
        err("[기술 없음] set_technology %s" % tech)

# 효과·트리거 이름 (중점, 스크립트 효과, on_action)
KNOWN_BLOCKS = {"focus", "focus_tree", "country", "modifier", "prerequisite", "completion_reward", "available",
                "ai_will_do", "search_filters", "limit", "hidden_effect", "bonus", "effect", "on_actions",
                "if", "else", "else_if", "NOT", "OR", "AND", "id", "icon", "x", "y", "cost", "relative_position_id",
                "mutually_exclusive", "factor", "add", "tag", "default", "continuous_focus_position",
                "initial_show_position", "name", "amount", "type", "level", "instant_build", "state", "uses",
                "category", "popup", "days", "value", "ideology", "popularity", "remove_idea", "add_idea",
                "bypass", "allow_branch", "will_lead_to_war_with", "select_effect", "cancel_if_invalid",
                "continue_if_invalid", "offset", "base",
                "ROOT", "target", "country_leader", "expire", "traits", "ruling_party", "elections_allowed",
                "can_create_collaboration_government", "can_create_factions", "can_declare_war_on_same_ideology",
                "can_join_opposite_factions", "can_only_justify_war_on_threat_country", "can_puppet",
                "can_send_volunteers", "flag", "idea", "transfer_troops", "building", "resource", "character",
                "on_startup", "fire_only_once", "visible", "allowed", "custom_cost_trigger", "custom_cost_text",
                "complete_effect", "democratic",
                "province", "ruling_only", "producer"}
CHARACTERS = set()
for f in glob.glob(os.path.join(MOD, "common/characters/*.txt")):
    for _, body, _ in blocks(read(f), r"characters"):
        CHARACTERS |= {k for k, _ in top_level(body)}
used = set(re.findall(r"\b([A-Za-z_]+)\s*=", focus_text))
for f in ("common/scripted_effects/KOR_focus_effects.txt", "common/on_actions/KOR_on_actions.txt",
          "common/decisions/KOR_decisions.txt", "common/decisions/categories/KOR_categories.txt"):
    used |= set(re.findall(r"\b([A-Za-z_]+)\s*=", read(os.path.join(MOD, f))))
scripted = set(re.findall(r"^([A-Za-z_]+)\s*=\s*\{", read(os.path.join(MOD, "common/scripted_effects/KOR_focus_effects.txt")), re.M))
for key in sorted(used):
    if key in KNOWN_BLOCKS or key in scripted or key in EFFECTS or key in TRIGGERS:
        continue
    if re.match(r"^[A-Z]{3}$", key) or key in CHARACTERS:   # 국가 태그 / 캐릭터 스코프
        continue
    if key.startswith(("KOR_", "KPR_", "on_daily_", "on_weekly_", "on_monthly_")) or key in EQUIP or key in EQUIP_STATS or key in MOD_TECHS:
        continue
    err("[효과/트리거 확인 불가] %s" % key)

# ---------------------------------------------------------------------------
# 통일 후 결정 / 밈 참모 / 빨치산 이벤트 계약
# ---------------------------------------------------------------------------

decision_text = read(os.path.join(MOD, "common/decisions/KOR_decisions.txt"))
DECISIONS = {}
for cat, cat_body in top_level(decision_text):
    for did, body in top_level(cat_body):
        DECISIONS[did] = body
demo = DECISIONS.get("KOR_promote_democracy", "")
if "cost = 50" not in demo or "democratic < 0.9" not in demo or "fire_only_once" in demo or \
        "popularity = 0.01" not in demo or "KOR_proclaim_unified_government" not in demo:
    err("[결정] 민주주의 정착: 정치력 50 / 지지도 +1% / 90% 미만 / 반복 / 통일 후 조건 불일치")
for st in data_industry.STATES:
    for prefix, var in (("rc", "KOR_research_center_count"), ("saemaul", "KOR_saemaul_count")):
        body = DECISIONS.get("KOR_%s_%s" % (prefix, st["key"]), "")
        need = ["fire_only_once = yes", "has_completed_focus = KOR_proclaim_unified_government",
                "has_completed_focus = KOR_reg_%s_secure" % st["key"], "has_political_power > 49.99",
                "command_power > 14.99", "add_political_power = -50", "add_command_power = -15",
                "add_to_variable = { %s = 1 }" % var]
        if not body or not all(n in body for n in need):
            err("[결정] KOR_%s_%s 조건·비용·효과 불일치" % (prefix, st["key"]))

# 밈 참모: 특성 존재, 초상화, 로컬, 통일 후 조건, 기본 참모를 막는 특성 금지
VANILLA_TRAITS = set()
for f in glob.glob(os.path.join(GAME, "common/country_leader/*.txt")):
    for _, body, _ in blocks(read(f), r"leader_traits"):
        VANILLA_TRAITS |= {k for k, _ in top_level(body)}
GENERIC_GATES = {"communist_revolutionary", "democratic_reformer", "fascist_demagogue", "head_of_intelligence"}
advisor_text = read(os.path.join(MOD, "common/characters/KOR_advisors.txt"))
country_history = read(os.path.join(MOD, "history/countries/KOR - Korea.txt"))
ADVISORS = {}
for _, body, _ in blocks(advisor_text, r"characters"):
    ADVISORS = dict(top_level(body))
slots = {}
for cid, body in ADVISORS.items():
    adv = " ".join(v for k, v in top_level(body) if k == "advisor")
    slot = re.search(r"slot = (\w+)", adv).group(1)
    slots[slot] = slots.get(slot, 0) + 1
    for t in re.findall(r"\btraits = \{([^}]*)\}", adv)[0].split():
        if t not in VANILLA_TRAITS and t not in LEADER_TRAITS:
            err("[참모] %s 특성 %s 정의 없음" % (cid, t))
        if t in GENERIC_GATES:
            err("[참모] %s 특성 %s 는 바닐라 기본 참모 생성을 막음" % (cid, t))
    for g in re.findall(r"small = (GFX_\w+)", body):
        if g not in GFX:
            err("[참모] %s 초상화 %s 없음" % (cid, g))
    if "recruit_character = %s" % cid not in country_history:
        err("[참모] %s 가 시작 시 등록되지 않음" % cid)
    if "recruit_character = %s" % cid in field("KOR_proclaim_unified_government", "completion_reward"):
        err("[참모] %s 가 중점 효과에서 영입됨" % cid)
expected_slots = {"political_advisor": 3, "high_command": 6, "theorist": 3, "army_chief": 2, "navy_chief": 2}
if slots != expected_slots:
    err("[참모] 슬롯 구성 %s, 기대값 %s" % (slots, expected_slots))
theorist_traits = set()
for body in ADVISORS.values():
    if "slot = theorist" in body:
        theorist_traits |= set(re.search(r"\btraits = \{([^}]*)\}", body).group(1).split())
if theorist_traits != {"mass_assault_expert", "superior_firepower_expert", "mobile_warfare_expert"}:
    err("[참모] 이론가 특성 %s" % sorted(theorist_traits))

# 고문 16명은 9레벨 장군 겸직, 별도 장군 25명은 6레벨로 시작한다.
GENERALS = {}
for _, body, _ in blocks(read(os.path.join(MOD, "common/characters/KOR_generals.txt")), r"characters"):
    entries = top_level(body)
    GENERALS = dict(entries)
    if len(entries) != len(GENERALS):
        err("[장군] 인물 ID 중복")
if len(GENERALS) != 25 or set(GENERALS) & set(ADVISORS):
    err("[장군] 추가 장군은 기존 참모와 다른 ID의 25명이어야 함")
for cid, body in {**ADVISORS, **GENERALS}.items():
    commanders = [v for k, v in top_level(body) if k == "corps_commander"]
    if len(commanders) != 1:
        err("[장군] %s 장군 역할이 정확히 하나여야 함" % cid)
        continue
    stats = dict(top_level(commanders[0]))
    expected_level = 9 if cid in ADVISORS else 6
    if stats.get("skill") != str(expected_level):
        err("[장군] %s 레벨은 %d이어야 함" % (cid, expected_level))
    for key in ("attack_skill", "defense_skill", "planning_skill", "logistics_skill"):
        if not re.fullmatch(r"[1-9]|10", stats.get(key, "")):
            err("[장군] %s의 %s가 1~10 범위가 아님" % (cid, key))
    if len(re.findall(r"\brecruit_character\s*=\s*%s\b" % re.escape(cid), country_history)) != 1:
        err("[장군] %s가 시작 시 정확히 한 번 등록되어야 함" % cid)
    portraits = [v for _, v, _ in blocks(body, r"army")]
    if not portraits or not re.search(r"\blarge\s*=\s*GFX_", " ".join(portraits)):
        err("[장군] %s 육군 대형 초상화 없음" % cid)
    for gfx in re.findall(r"\b(?:large|small)\s*=\s*(GFX_\w+)", body):
        if gfx not in GFX:
            err("[장군] %s 초상화 %s 없음" % (cid, gfx))

# ---------------------------------------------------------------------------
# Reimu in Korea: 스테이트 소유, 지도자, KPR 트리
# ---------------------------------------------------------------------------

NORTH = {527, 1028, 1082, 1083, 1084, 1085, 1091, 1092, 1093}
for path in glob.glob(os.path.join(MOD, "history/states/*.txt")):
    st = read(path)
    sid = int(re.search(r"\bid\s*=\s*(\d+)", st).group(1))
    owner = re.search(r"\bowner\s*=\s*(\w+)", st).group(1)
    if owner != ("KPR" if sid in NORTH else "KOR"):
        err("[스테이트] %d 소유국 %s" % (sid, owner))
    if "add_core_of = KOR" not in st:
        err("[스테이트] %d KOR 핵심주 누락" % sid)
    if ("add_core_of = KPR" in st) != (sid in NORTH):
        err("[스테이트] %d KPR 핵심주는 북한 9개 주에만" % sid)
if "promote_character = KOR_reimu_hakurei" not in country_history:
    err("[지도자] 레이무가 국가 지도자로 승격되지 않음")
if "KOR_reimu_hakurei" not in CHARACTERS:
    err("[지도자] 레이무 캐릭터 정의 없음")

kpr_text = read(os.path.join(MOD, "common/national_focus/KPR_focus.txt"))
KPR_FOCUSES = {}
for _, body, _ in blocks(kpr_text, r"focus"):
    d = top_level(body)
    fid = dict(d).get("id")
    if fid:
        KPR_FOCUSES[fid] = d
kpr_pos = {}
for fid, d in KPR_FOCUSES.items():
    dd = dict(d)
    if dd.get("icon") not in GFX:
        err("[KPR 아이콘 없음] %s — %s" % (dd.get("icon"), fid))
    for k, v in d:
        if k == "prerequisite":
            for p in re.findall(r"focus = ([A-Za-z0-9_]+)", v):
                if p not in KPR_FOCUSES:
                    err("[KPR 선행 중점 없음] %s → %s" % (fid, p))
    xy = (int(dd["x"]), int(dd["y"]))
    if xy in kpr_pos:
        err("[KPR 좌표 충돌] %s 와 %s" % (fid, kpr_pos[xy]))
    kpr_pos[xy] = fid
if "remove_ideas = KPR_purge_penalty" not in kpr_text:
    err("[KPR] 숙청 불이익을 해제하는 중점 없음")
for key in sorted(set(re.findall(r"\b([A-Za-z_]+)\s*=", kpr_text))):
    if key in KNOWN_BLOCKS or key in EFFECTS or key in TRIGGERS or re.match(r"^[A-Z]{3}$", key):
        continue
    if key.startswith(("KOR_", "KPR_")):
        continue
    err("[KPR 효과/트리거 확인 불가] %s" % key)

# 선행·상대좌표·좌표 충돌·아이콘
pos = {}


def abs_pos(fid, seen=()):
    if fid in pos:
        return pos[fid]
    d = dict(focuses[fid])
    x, y = int(d["x"]), int(d["y"])
    rel = d.get("relative_position_id")
    if rel:
        if rel not in focuses or rel in seen:
            err("[상대좌표 대상 없음] %s → %s" % (fid, rel))
        else:
            rx, ry = abs_pos(rel, seen + (fid,))
            x, y = x + rx, y + ry
    pos[fid] = (x, y)
    return pos[fid]


occupied = {}
for fid, fields in focuses.items():
    for k, v in fields:
        if k == "prerequisite":
            for p in re.findall(r"focus = ([A-Za-z0-9_]+)", "focus = " + v if not v.strip().startswith("focus") else v):
                if p not in focuses:
                    err("[선행 중점 없음] %s → %s" % (fid, p))
        if k == "icon" and v not in GFX:
            err("[아이콘 없음] %s — %s" % (v, fid))
        if k == "search_filters":
            pass
    p = abs_pos(fid)
    if p in occupied:
        err("[좌표 충돌] %s 와 %s 가 %s" % (fid, occupied[p], p))
    occupied[p] = fid

# 같은 줄 이웃 간격: 1칸이면 이름표가 겹친다
rows = {}
for fid, (x, y) in pos.items():
    rows.setdefault(y, []).append((x, fid))
for y, items in rows.items():
    items.sort()
    for (x1, a), (x2, b) in zip(items, items[1:]):
        if x2 - x1 < 2:
            err("[간격 부족] %s(x=%d) 와 %s(x=%d), y=%d" % (a, x1, b, x2, y))

# 로컬라이제이션
for lang in ("english", "korean"):
    keys = set()
    for f in glob.glob(os.path.join(MOD, "localisation", lang, "*.yml")):
        keys |= set(re.findall(r"^ ([A-Za-z0-9_.]+):\d* ", open(f, encoding="utf-8-sig").read(), re.M))
    for fid in focuses:
        for k in (fid, fid + "_desc"):
            if k not in keys:
                err("[로컬 키 없음/%s] %s" % (lang, k))
    for k in re.findall(r"custom_effect_tooltip = ([A-Za-z0-9_]+)\n", focus_text):
        if k not in keys:
            err("[툴팁 로컬 없음/%s] %s" % (lang, k))
    for t in MOD_TECHS:
        if t not in keys:
            err("[기술 로컬 없음/%s] %s" % (lang, t))
    for t in LEADER_TRAITS:
        if t not in keys:
            err("[특성 로컬 없음/%s] %s" % (lang, t))
    for k in list(ADVISORS) + list(GENERALS) + list(DECISIONS) + list(KPR_FOCUSES) + [f + "_desc" for f in KPR_FOCUSES] + \
            ["KOR_decision_cost_regional", "KOR_decision_cost_regional_blocked", "KOR_reimu_hakurei"]:
        if k not in keys:
            err("[로컬 없음/%s] %s" % (lang, k))
    for f in glob.glob(os.path.join(MOD, "common/ideas/*.txt")):
        for _, body, _ in blocks(read(f), r"country"):
            for idea, _ in top_level(body):
                if idea not in keys:
                    err("[국민정신 로컬 없음/%s] %s" % (lang, idea))

# ---------------------------------------------------------------------------
xs = [p[0] for p in pos.values()]
ys = [p[1] for p in pos.values()]
print("중점 %d개, 좌표 범위 x %d~%d, y %d~%d" % (len(focuses), min(xs), max(xs), min(ys), max(ys)))
print("숨김 기술 %d개, 모디파이어 문서 항목 %d개 + 템플릿 %d개" % (len(MOD_TECHS), len(PLAIN_MODS), len(TEMPLATE_MODS)))
print("\n[특별 프로젝트 관련 모디파이어]")
for line in sp_report:
    print("  " + line)
print("\n[오류 %d건]" % len(errors))
for e in errors:
    print("  " + e)
sys.exit(1 if errors else 0)
