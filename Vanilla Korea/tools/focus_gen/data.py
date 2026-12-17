"""Focus tree data: vanilla generic.txt branches, each vanilla focus stretched into a lane.

Branch layout (absolute x):
  army      0..8   root x=4
  air      10..16  root x=13
  navy     18..25  root x=21
  industry 27..37  root x=31
  politics 38..51  root x=42  (raw x 76..94 hand-written: parts/political.txt; democratic 49..51)

Lane step = (id_suffix, ko, en, reward_lines[, opts]).  opts keys: icon, available,
prereq (override), excl, x, y, ai, cost, desc_ko, desc_en.
"""

from rewards import (L, pp, stab, ws, manpower, xp, research_slot, idea, swap, timed_idea,
                     popularity, doc, tb, bt, stockpile, factory, shared_building,
                     state_building, resource)

AFTER_1946 = ["date > 1946.1.1"]

ROOTS = []   # (id, x, ko, en, desc_ko, desc_en, icon, reward, filters)
LANES = []   # dict(prefix, x, y0, prereq, icon, filters, desc_ko, desc_en, steps)
EXTRA = []   # free-standing focuses (joins, exclusive pairs): full dicts


def lane(prefix, x, y0, prereq, icon, filters, desc_ko, desc_en, steps):
    LANES.append(dict(prefix=prefix, x=x, y0=y0, prereq=prereq, icon=icon,
                      filters=filters, desc_ko=desc_ko, desc_en=desc_en, steps=steps))


def extra(**kw):
    EXTRA.append(kw)


ARMY = ["FOCUS_FILTER_ARMY_XP", "FOCUS_FILTER_RESEARCH"]
AIR = ["FOCUS_FILTER_AIR_XP", "FOCUS_FILTER_RESEARCH"]
NAVY = ["FOCUS_FILTER_NAVY_XP", "FOCUS_FILTER_RESEARCH"]
IND = ["FOCUS_FILTER_INDUSTRY"]
RES = ["FOCUS_FILTER_RESEARCH"]
POL = ["FOCUS_FILTER_POLITICAL"]

INF = ["infantry_weapons"]
ART = ["artillery"]

###############################################################################
# INDUSTRY
###############################################################################
ROOTS.append(dict(id="KOR_industrial_effort", x=31, icon="GFX_goal_generic_production",
                  ko="산업 노력", en="Industrial Effort",
                  desc_ko="산업 기반을 일으킨다.", desc_en="Raise the industrial base.",
                  reward=tb("industrial_bonus", ["industry"]), filters=IND))

CIV_NAMES = [("민수 공업 육성", "Construction Effort"), ("경공업 확충", "Light Industry"),
             ("건설 노력 II", "Construction Effort II"), ("도시 공업 지대", "Urban Industrial Zones"),
             ("건설 노력 III", "Construction Effort III"), ("소비재 산업", "Consumer Industry"),
             ("전후 재건", "Postwar Reconstruction"), ("민수 공업 확대", "Civilian Industry Expansion"),
             ("공업 단지 조성", "Industrial Parks"), ("수출 산업", "Export Industry"),
             ("중화학 공업화", "Heavy-Chemical Industrialization"), ("산업 고도화", "Industrial Upgrading")]
MIL_NAMES = [("군수 생산", "Production Effort"), ("병기창 확장", "Arsenal Expansion"),
             ("생산 노력 II", "Production Effort II"), ("군수 공장 지대", "Munitions Districts"),
             ("생산 노력 III", "Production Effort III"), ("전시 생산 체제", "Wartime Production"),
             ("방위 산업 육성", "Defense Industry"), ("병기 공업 확대", "Armaments Expansion"),
             ("방산 단지", "Defense Industrial Complex"), ("자주 국방", "Self-Reliant Defense"),
             ("첨단 방위 산업", "Advanced Defense Industry"), ("국가 병기창", "National Arsenal")]
CIV_LEVELS = [1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3]


def factory_lane(prefix, x, btype, names, icon, desc_ko, desc_en):
    steps = []
    for i, ((ko, en), lvl) in enumerate(zip(names, CIV_LEVELS)):
        opts = dict(available=AFTER_1946) if i >= 6 else {}
        steps.append((str(i + 1), ko, en, factory(btype, lvl), opts))
    lane(prefix, x, 1, "KOR_industrial_effort", icon, IND, desc_ko, desc_en, steps)


factory_lane("KOR_construction", 27, "industrial_complex", CIV_NAMES, "GFX_goal_generic_construct_civ_factory",
             "민간 공장을 늘린다. 후반 단계는 1946년 이후에 열린다.",
             "Build civilian factories. Later steps open after 1946.")
factory_lane("KOR_production", 28, "arms_factory", MIL_NAMES, "GFX_goal_generic_construct_mil_factory",
             "군수 공장을 늘린다. 후반 단계는 1946년 이후에 열린다.",
             "Build military factories. Later steps open after 1946.")

lane("KOR_infrastructure", 29, 1, "KOR_industrial_effort", "GFX_goal_generic_construct_infrastructure", IND,
     "도로와 철도를 깔아 국토를 잇는다.", "Lay roads and railways across the country.", [
    ("1", "기반 시설 노력", "Infrastructure Effort", L(state_building("infrastructure", 1), state_building("infrastructure", 1))),
    ("2", "철도 부설", "Railway Construction", L(tb("KOR_train_bonus", ["train_tech"]), state_building("infrastructure", 1)), dict(icon="GFX_focus_generic_railroad")),
    ("3", "기반 시설 노력 II", "Infrastructure Effort II", L(state_building("infrastructure", 2), state_building("infrastructure", 1))),
    ("4", "도로망 투자", "Road Investment", L(state_building("infrastructure", 1), state_building("infrastructure", 1)), dict(icon="GFX_focus_generic_road_investment")),
    ("5", "건설 기술", "Construction Technology", tb("KOR_construction_bonus", ["construction_tech"], uses=2), dict(icon="GFX_goal_generic_construction")),
    ("6", "전력망", "Electrification", L(state_building("infrastructure", 2), state_building("infrastructure", 2)), dict(icon="GFX_focus_generic_electrification")),
    ("7", "국토 종합 개발", "National Development Plan", L(state_building("infrastructure", 2), state_building("infrastructure", 2), state_building("infrastructure", 2)), dict(icon="GFX_focus_generic_public_works")),
])

lane("KOR_industrial_policy", 30, 1, "KOR_industrial_effort", "GFX_focus_generic_industry_1", IND,
     "생산 효율과 공업 기술을 끌어올린다.", "Raise production efficiency and industrial technique.", [
    ("1", "공업 기술", "Industrial Technology", tb("industrial_bonus", ["industry"])),
    ("2", "생산 합리화", "Production Rationalization", idea("KOR_industrial_policy_1"), dict(icon="GFX_focus_generic_mass_production")),
    ("3", "공작 기계", "Machine Tools", tb("industrial_bonus", ["industry", "cat_production"]), dict(icon="GFX_focus_generic_industry_2")),
    ("4", "산업 현대화", "Industrial Modernization", swap("KOR_industrial_policy_1", "KOR_industrial_policy_2"), dict(icon="GFX_focus_generic_modernize_industry")),
    ("5", "자동화 공정", "Automated Production", tb("industrial_bonus", ["industry", "cat_production"], uses=2), dict(icon="GFX_focus_generic_industry_3")),
    ("6", "계획 경제", "Planned Economy", swap("KOR_industrial_policy_2", "KOR_industrial_policy_3"), dict(icon="GFX_focus_generic_central_planning")),
])

POP_NAMES = [("인구 증가 정책", "Population Growth Policy"), ("보건 위생 개선", "Public Health"),
             ("출산 장려", "Birth Encouragement"), ("서민 주택 보급", "Low-Cost Housing"),
             ("복지 제도", "Welfare System"), ("농촌 의료망", "Rural Healthcare"),
             ("인구 대국", "Populous Nation")]
POP_ICONS = ["GFX_focus_generic_population_growth", "GFX_focus_generic_welfare",
             "GFX_focus_generic_population_growth", "GFX_focus_generic_low_cost_housing",
             "GFX_focus_generic_welfare", "GFX_focus_generic_low_cost_housing",
             "GFX_focus_generic_population_growth"]
lane("KOR_population", 31, 1, "KOR_industrial_effort", "GFX_focus_generic_population_growth", IND,
     "인구를 늘려 국력의 바탕을 키운다. 단계마다 월간 인구 +100%. 1942년 7월부터 매월 10%p씩 줄어든다.",
     "Grow the population as the base of national power. Each step adds +100% monthly population. From July 1942 the bonus drops 10 percentage points a month.", [
    (str(i + 1), ko, en,
     idea("KOR_population_1") if i == 0 else swap("KOR_population_%d" % i, "KOR_population_%d" % (i + 1)),
     dict(icon=POP_ICONS[i]))
    for i, (ko, en) in enumerate(POP_NAMES)
])

lane("KOR_research", 32, 1, "KOR_industrial_effort", "GFX_focus_research", RES,
     "연구 기관을 세우고 과학자를 길러낸다.", "Found research institutes and train scientists.", [
    ("1", "연구 슬롯", "Extra Research Slot", research_slot()),
    ("2", "전자 공학", "Electronics", tb("electronics_bonus", ["electronics"]), dict(icon="GFX_focus_generic_phone")),
    ("3", "대학 육성", "University Program", idea("KOR_research_policy_1"), dict(icon="GFX_focus_generic_university_1")),
    ("4", "연구 슬롯 II", "Extra Research Slot II", research_slot()),
    ("5", "계산 기계", "Computing Machines", tb("KOR_computing_bonus", ["computing_tech", "electronics"], uses=2), dict(icon="GFX_focus_generic_university_2")),
    ("6", "국립 과학원", "National Academy of Sciences", swap("KOR_research_policy_1", "KOR_research_policy_2"), dict(icon="GFX_focus_generic_university_3")),
    ("7", "연구 슬롯 III", "Extra Research Slot III", research_slot(), dict(available=["num_of_factories > 50"])),
])

lane("KOR_minerals", 33, 1, "KOR_industrial_effort", "GFX_focus_generic_mining_industry", IND,
     "한반도의 광물을 캐낸다.", "Dig out the minerals of the peninsula.", [
    ("1", "광물 탐사", "Mineral Prospecting", L(resource("steel", 12), resource("tungsten", 8)), dict(icon="GFX_focus_generic_mineral_prospecting")),
    ("2", "제철소", "Steel Mills", resource("steel", 16), dict(icon="GFX_focus_generic_steel_mill")),
    ("3", "텅스텐 광산", "Tungsten Mines", resource("tungsten", 16), dict(icon="GFX_focus_generic_tungsten")),
    ("4", "알루미늄 제련", "Aluminium Smelting", resource("aluminium", 20), dict(icon="GFX_focus_generic_aluminum")),
    ("5", "크롬 광산", "Chromium Mines", resource("chromium", 20), dict(icon="GFX_focus_generic_chromium")),
    ("6", "자원 채굴 확대", "Resource Extraction", L(idea("KOR_resource_policy_1"), resource("steel", 16)), dict(icon="GFX_focus_generic_resource_extraction")),
    ("7", "광업 현대화", "Modern Mining", L(swap("KOR_resource_policy_1", "KOR_resource_policy_2"), resource("aluminium", 16), resource("chromium", 12)), dict(icon="GFX_focus_generic_coal_mining")),
])

lane("KOR_energy", 34, 1, "KOR_industrial_effort", "GFX_goal_generic_oil_refinery", IND,
     "석유와 고무를 확보하고 합성 연료를 만든다.", "Secure oil and rubber and make synthetic fuel.", [
    ("1", "유전 탐사", "Oil Exploration", resource("oil", 16)),
    ("2", "합성 정유", "Synthetic Refineries", L(shared_building("synthetic_refinery", 1), tb("synth_bonus", ["synth_resources"]))),
    ("3", "고무 조달", "Rubber Supply", resource("rubber", 16), dict(icon="GFX_focus_generic_rubber")),
    ("4", "연료 비축", "Fuel Stockpiles", L(shared_building("fuel_silo", 1), resource("oil", 12)), dict(icon="GFX_focus_generic_stockpile_fuel")),
    ("5", "합성 고무", "Synthetic Rubber", L(resource("rubber", 16), tb("synth_bonus", ["cat_synth_rubber", "cat_synth_oil"]))),
    ("6", "해상 유전", "Offshore Oil", resource("oil", 24), dict(icon="GFX_focus_generic_offshore_oil_rig")),
    ("7", "에너지 자립", "Energy Independence", L(shared_building("synthetic_refinery", 2), resource("rubber", 16)), dict(icon="GFX_focus_generic_energy")),
])

lane("KOR_nuclear", 35, 1, "KOR_industrial_effort", "GFX_focus_wonderweapons", RES,
     "원자력의 비밀을 연구한다.", "Research the secrets of the atom.", [
    ("1", "원자 물리학", "Atomic Physics", L(bt("nuclear", 0.25), tb("nuclear_bonus", ["nuclear"]))),
    ("2", "우라늄 채굴", "Uranium Extraction", bt("nuclear", 0.25), dict(icon="GFX_focus_generic_uranium_extraction")),
    ("3", "핵 연구", "Nuclear Effort", L(bt("nuclear", 0.5), tb("nuclear_bonus", ["nuclear"], ahead=1)), dict(icon="GFX_focus_generic_nuclear_development")),
    ("4", "원자로", "Reactor Program", bt("nuclear", 0.5)),
    ("5", "핵 개발 완성", "Nuclear Program Complete", L(bt("nuclear", 0.75), tb("nuclear_bonus", ["nuclear"], ahead=1))),
])

lane("KOR_secret_weapons", 36, 1, "KOR_industrial_effort", "GFX_goal_generic_secret_weapon", RES,
     "비밀 병기를 연구한다.", "Research secret weapons.", [
    ("1", "비밀 병기", "Secret Weapons", idea("generic_secret_weapons_ns")),
    ("2", "로켓 공학", "Rocket Engineering", L(bt("air", 0.1), tb("KOR_rocketry_bonus", ["rocketry"]))),
    ("3", "암호 기술", "Cryptology", tb("KOR_crypto_bonus", ["encryption_tech", "decryption_tech"]), dict(icon="GFX_focus_generic_cryptologic_bomb")),
    ("4", "야간 투시", "Night Vision", tb("KOR_night_vision_bonus", ["night_vision"])),
    ("5", "첨단 무기 연구", "Advanced Weapons Research", L(bt("land", 0.2), bt("air", 0.2), bt("naval", 0.2))),
])

lane("KOR_excavation", 37, 1, "KOR_industrial_effort", "GFX_goal_generic_construction2", IND,
     "건설·굴착 기술을 발전시킨다.", "Advance construction and excavation technology.", [
    ("1", "굴착 기술", "Excavation Technology", tb("KOR_excavation_bonus", ["excavation_tech"])),
    ("2", "분산 산업", "Dispersed Industry", tb("industrial_bonus", ["dispersed_industry_category", "concentrated_industry_category"])),
    ("3", "농업 기계화", "Agricultural Mechanization", L(manpower(30000), stab(0.03)), dict(icon="GFX_focus_generic_modernizing_agriculture")),
    ("4", "국토 개간", "Land Reclamation", L(state_building("infrastructure", 1), manpower(30000)), dict(icon="GFX_focus_generic_land_reclamation")),
])

extra(id="KOR_industry_capstone", x=31, y=13, icon="GFX_goal_generic_construct_civilian", filters=IND,
      prereq=[["KOR_construction_12"], ["KOR_production_12"], ["KOR_research_7"]],
      ko="산업 국가 완성", en="Industrial Nation Complete",
      desc_ko="반도가 근대 공업 국가로 거듭난다.", desc_en="The peninsula becomes a modern industrial nation.",
      available=AFTER_1946,
      reward=L(tb("industrial_bonus", ["industry", "construction_tech"], uses=3), resource("steel", 24), resource("oil", 24)))

###############################################################################
# POLITICS
###############################################################################
ROOTS.append(dict(id="KOR_political_effort", x=42, icon="GFX_goal_generic_demand_territory",
                  ko="정치 노력", en="Political Effort",
                  desc_ko="국정의 방향을 정한다.", desc_en="Set the course of the state.",
                  reward=pp(120), filters=POL + ["FOCUS_FILTER_STABILITY"]))

# KOR_collectivist_ethos and the fascist/communist branches are hand-written:
# tools/focus_gen/parts/political.txt
extra(id="KOR_liberty_ethos", x=50, y=1, icon="GFX_goal_support_democracy", filters=POL,
      prereq=[["KOR_political_effort"]], excl=["KOR_collectivist_ethos"],
      available=["OR = {", "has_government = democratic", "has_government = neutrality", "}"],
      ko="자유주의 정신", en="Liberty Ethos",
      desc_ko="개인의 자유를 국가의 근본으로 삼는다.", desc_en="Make individual liberty the foundation of the state.",
      reward=idea("liberty_ethos_focus"))

extra(id="KOR_neutrality_focus", x=49, y=2, icon="GFX_goal_generic_neutrality_focus", filters=POL,
      prereq=[["KOR_liberty_ethos"]], excl=["KOR_interventionism_focus"],
      ko="중립", en="Neutrality",
      desc_ko="열강의 분쟁에서 거리를 둔다.", desc_en="Stay out of the quarrels of the great powers.",
      reward=L("if = { limit = { NOT = { has_idea = neutrality_idea } }", "add_ideas = neutrality_idea", "}", pp(150)))
extra(id="KOR_interventionism_focus", x=51, y=2, icon="GFX_goal_generic_political_pressure", filters=POL,
      prereq=[["KOR_liberty_ethos"]], excl=["KOR_neutrality_focus"],
      ko="개입주의", en="Interventionism",
      desc_ko="세계의 분쟁에 적극적으로 개입한다.", desc_en="Take an active hand in the world's conflicts.",
      reward=L("if = { limit = { has_idea = neutrality_idea }", "remove_ideas = neutrality_idea", "}",
               "set_rule = { can_send_volunteers = yes }", pp(150)))
extra(id="KOR_deterrence", x=49, y=3, icon="GFX_goal_generic_defence", filters=POL,
      prereq=[["KOR_neutrality_focus"]], ko="억제", en="Deterrence",
      desc_ko="침략을 단념시킬 만큼 방비를 갖춘다.", desc_en="Arm enough to deter any aggressor.",
      reward=idea("deterrence"))
extra(id="KOR_volunteer_corps", x=51, y=3, icon="GFX_goal_generic_allies_build_infantry", filters=POL,
      prereq=[["KOR_interventionism_focus"]], ko="의용군", en="Volunteer Corps",
      desc_ko="해외 분쟁에 의용군을 보낸다.", desc_en="Send volunteers to foreign conflicts.",
      reward=idea("volunteer_corps_focus"))
extra(id="KOR_foreign_expeditions", x=51, y=4, icon="GFX_goal_generic_more_territorial_claims", filters=POL,
      prereq=[["KOR_volunteer_corps"]], ko="해외 원정", en="Foreign Expeditions",
      desc_ko="원정군을 운용할 경험을 쌓는다.", desc_en="Gain experience running expeditionary forces.",
      reward=idea("foreign_expeditions_focus"))
extra(id="KOR_why_we_fight", x=50, y=5, icon="GFX_goal_generic_propaganda", filters=POL + ["FOCUS_FILTER_WAR_SUPPORT"],
      prereq=[["KOR_foreign_expeditions", "KOR_deterrence"]],
      available=["OR = {", "threat > 0.75", "has_defensive_war = yes", "}"],
      ko="우리는 왜 싸우는가", en="Why We Fight",
      desc_ko="국민에게 싸워야 할 이유를 알린다.", desc_en="Tell the people why they must fight.",
      reward=L(idea("why_we_fight_focus"), "custom_effect_tooltip = why_we_fight_effect",
               "hidden_effect = {", "if = { limit = { NOT = { has_idea = neutrality_idea } }",
               "set_rule = { can_create_factions = yes }", "}", "}"))
###############################################################################
# IDEAS  (id, picture, modifiers, ko, en)
###############################################################################
IDEAS = [
    ("KOR_industrial_policy_1", "generic_production_bonus", {"industrial_capacity_factory": 0.05, "production_speed_buildings_factor": 0.05}, "생산 합리화", "Production Rationalization"),
    ("KOR_industrial_policy_2", "generic_production_bonus", {"industrial_capacity_factory": 0.10, "production_speed_buildings_factor": 0.10, "production_factory_efficiency_gain_factor": 0.05}, "산업 현대화", "Industrial Modernization"),
    ("KOR_industrial_policy_3", "generic_production_bonus", {"industrial_capacity_factory": 0.15, "production_speed_buildings_factor": 0.15, "production_factory_efficiency_gain_factor": 0.10}, "계획 경제", "Planned Economy"),
    ("KOR_population_1", "generic_manpower_bonus", {"monthly_population": 1.0}, "인구 증가 정책", "Population Growth Policy"),
    ("KOR_population_2", "generic_manpower_bonus", {"monthly_population": 2.0}, "보건 위생 개선", "Public Health"),
    ("KOR_population_3", "generic_manpower_bonus", {"monthly_population": 3.0}, "출산 장려", "Birth Encouragement"),
    ("KOR_population_4", "generic_manpower_bonus", {"monthly_population": 4.0}, "서민 주택 보급", "Low-Cost Housing"),
    ("KOR_population_5", "generic_manpower_bonus", {"monthly_population": 5.0}, "복지 제도", "Welfare System"),
    ("KOR_population_6", "generic_manpower_bonus", {"monthly_population": 6.0}, "농촌 의료망", "Rural Healthcare"),
    ("KOR_population_7", "generic_manpower_bonus", {"monthly_population": 7.0}, "인구 대국", "Populous Nation"),
    ("KOR_research_policy_1", "generic_research_bonus", {"research_speed_factor": 0.03}, "대학 육성", "University Program"),
    ("KOR_research_policy_2", "generic_research_bonus", {"research_speed_factor": 0.07}, "국립 과학원", "National Academy of Sciences"),
    ("KOR_resource_policy_1", "generic_exploit_mines", {"local_resources_factor": 0.10}, "자원 채굴 확대", "Expanded Extraction"),
    ("KOR_resource_policy_2", "generic_exploit_mines", {"local_resources_factor": 0.20}, "광업 현대화", "Modern Mining"),
]

###############################################################################
# TECH BONUS NAMES  (only the ones vanilla does not already localise)
###############################################################################
BONUS_LOC = {
    "KOR_air_bomb_bonus": ("항공 폭탄", "Aerial Bombs"),
    "KOR_air_engine_bonus": ("항공 엔진", "Aircraft Engines"),
    "KOR_air_gun_bonus": ("항공 기관포", "Aircraft Guns"),
    "KOR_anti_air_bonus": ("대공포", "Anti-Air"),
    "KOR_anti_tank_bonus": ("대전차포", "Anti-Tank"),
    "KOR_armored_car_bonus": ("장갑차", "Armored Cars"),
    "KOR_artillery_bonus": ("포병", "Artillery"),
    "KOR_asw_bonus": ("대잠전", "Anti-Submarine Warfare"),
    "KOR_ca_bonus": ("순양함", "Cruisers"),
    "KOR_computing_bonus": ("계산 기계", "Computing"),
    "KOR_construction_bonus": ("건설 기술", "Construction"),
    "KOR_crypto_bonus": ("암호 기술", "Cryptology"),
    "KOR_engineers_bonus": ("공병", "Engineers"),
    "KOR_excavation_bonus": ("굴착 기술", "Excavation"),
    "KOR_flexible_navy_bonus": ("유연한 해군", "Flexible Navy"),
    "KOR_fortification_bonus": ("요새", "Fortification"),
    "KOR_heavy_battery_bonus": ("함포", "Heavy Batteries"),
    "KOR_helicopter_bonus": ("회전익기", "Rotorcraft"),
    "KOR_hospital_bonus": ("야전 병원", "Field Hospitals"),
    "KOR_land_bonus": ("육군 근대화", "Army Modernization"),
    "KOR_large_navy_bonus": ("대양 해군", "Large Navy"),
    "KOR_light_battery_bonus": ("경포", "Light Batteries"),
    "KOR_logistics_bonus": ("군수", "Logistics"),
    "KOR_maritime_patrol_bonus": ("해상 초계기", "Maritime Patrol"),
    "KOR_medium_battery_bonus": ("중포", "Medium Batteries"),
    "KOR_mine_bonus": ("기뢰전", "Mine Warfare"),
    "KOR_naval_armor_bonus": ("함선 장갑", "Naval Armor"),
    "KOR_night_vision_bonus": ("야간 투시", "Night Vision"),
    "KOR_radar_bonus": ("레이더", "Radar"),
    "KOR_recon_bonus": ("정찰", "Reconnaissance"),
    "KOR_research_bonus": ("교육 개혁", "Education Reform"),
    "KOR_rocket_artillery_bonus": ("로켓 포병", "Rocket Artillery"),
    "KOR_rocketry_bonus": ("로켓 공학", "Rocketry"),
    "KOR_ship_modules_bonus": ("함선 모듈", "Ship Modules"),
    "KOR_signal_bonus": ("통신", "Signals"),
    "KOR_ss_doc_bonus": ("잠수함 교리", "Submarine Doctrine"),
    "KOR_support_bonus": ("지원 장비", "Support Equipment"),
    "KOR_torpedo_bonus": ("어뢰", "Torpedoes"),
    "KOR_train_bonus": ("철도", "Railways"),
    "KOR_transport_plane_bonus": ("수송기", "Transport Aircraft"),
}
