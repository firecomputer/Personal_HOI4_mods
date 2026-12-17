# Random Box generator: one table -> events, scripted effects/triggers, ideas, loc.
import os, re, sys
ROOT = sys.argv[1]

# ---------------- tuning ----------------
# 모든 보상이 같은 확률(풀 전체 균등 추첨). 등급 비율은 등급별 보상 수가 결정.
TIERS = ["common", "rare", "legendary"]
BOX_OPTIONS = 5
BOX_OPTIONS_EXTRA = 7
PEN_ODDS = [50, 25, 15, 10]
PEN_VALUES = {"legendary": [0.20, 0.10, 0.05, 0.03], "rare": [0.05, 0.03, 0.02, 0.01]}
BOX_MONTHS = 4

# ---------------- common pool (existing, no penalty) ----------------
COMMON_TIMED = [
 (3, "rb_infrastructure", "인프라 정비", "Infrastructure Overhaul"),
 (4, "rb_officer_training", "장교 교육", "Officer Training"),
 (5, "rb_command_reform", "지휘 체계 개편", "Command Reform"),
 (6, "rb_personnel_reform", "인사 개혁", "Personnel Reform"),
 (7, "rb_diplomatic_offensive", "외교 공세", "Diplomatic Offensive"),
 (8, "rb_ideological_defense", "이념 방어", "Ideological Defense"),
 (9, "rb_equipment_refit", "장비 개조", "Equipment Refit"),
 (10, "rb_admin_streamline", "행정 간소화", "Administrative Streamlining"),
 (11, "rb_production_learning", "생산 숙련", "Production Learning"),
 (12, "rb_line_retooling", "생산 라인 관리", "Production Line Management"),
 (13, "rb_trade_network", "교역망 확대", "Trade Network"),
 (14, "rb_military_works", "군사 시설 공사", "Military Works"),
 (15, "rb_fuel_infrastructure", "연료 기반 시설", "Fuel Infrastructure"),
 (16, "rb_field_manuals", "실전 교범", "Field Manuals"),
 (17, "rb_command_staff", "참모 양성", "Staff Cultivation"),
 (18, "rb_volunteer_corps", "국제 의용군", "Volunteer Corps"),
 (19, "rb_intelligence", "정보 활동 강화", "Intelligence Drive"),
 (20, "rb_occupation_policy", "점령지 행정", "Occupation Administration"),
 (21, "rb_special_projects", "특수 계획 지원", "Special Project Support"),
]

R = []  # dict(id, tier, ko, en, effect, avail, pen, idea)
def add(i, tier, ko, en, effect="", avail="", pen=None, idea=None, idea_ko=None, idea_en=None, pic="generic_production_bonus"):
    R.append(dict(id=i, tier=tier, ko=ko, en=en, effect=effect, avail=avail, pen=pen,
                  idea=idea, idea_ko=idea_ko or ko, idea_en=idea_en or en, pic=pic))

add(1, "common", "[영구] 사회 안정", "[Permanent] Social Stability", "add_stability = 0.05")
add(2, "common", "[영구] 국민 결속", "[Permanent] National Unity", "add_war_support = 0.05")
for i, idea, ko, en in COMMON_TIMED:
    add(i, "common", f"[90일] {ko}", f"[90 days] {en}",
        f"if = {{ limit = {{ has_idea = {idea} }} remove_ideas = {idea} }}\nadd_timed_idea = {{ idea = {idea} days = 90 }}")
add(22, "common", "다음 상자 2개월 앞당김", "Next Box 2 Months Early", "add_to_variable = { rb_months = 2 }\ncustom_effect_tooltip = rb_early_tt")

def perm(i, tier, ko, en, mods, pen, pic="generic_production_bonus", extra_avail=""):
    name = f"rb_p{i}"
    add(i, tier, ko, en, f"add_ideas = {name}", f"NOT = {{ has_idea = {name} }} {extra_avail}".strip(), pen, idea=(name, mods), pic=pic)

def pct_factories(kind, pct, minimum):
    trig = "num_of_civilian_factories" if kind == "industrial_complex" else "num_of_military_factories"
    return f"""set_temp_variable = {{ rb_n = {trig} }}
multiply_temp_variable = {{ rb_n = {pct} }}
round_temp_variable = rb_n
clamp_temp_variable = {{ var = rb_n min = {minimum} }}
custom_effect_tooltip = rb_{'civ' if kind == 'industrial_complex' else 'mil'}_{int(pct*100)}_tt
hidden_effect = {{
	while_loop_effect = {{
		limit = {{ check_variable = {{ rb_n > 0 }} }}
		capital_scope = {{
			add_extra_state_shared_building_slots = 1
			add_building_construction = {{ type = {kind} level = 1 instant_build = yes }}
		}}
		subtract_from_temp_variable = {{ rb_n = 1 }}
	}}
}}"""

MAJOR_TARGET = "random_country = {{ limit = {{ is_major = yes NOT = {{ tag = ROOT }} exists = yes }} ROOT = {{ {} }} }}"
HAS_MAJOR = "any_country = { is_major = yes NOT = { tag = ROOT } exists = yes }"
STEAL_CATS = " ".join(f"category = {c}" for c in ["industry", "electronics", "infantry_weapons", "artillery", "armor", "naval_equipment", "light_air", "medium_air", "heavy_air"])

perm(23, "common", "[영구] 평화 선전", "[Permanent] Peace Propaganda", "enemy_justify_war_goal_time = 0.5", None, "generic_flexible_foreign_policy")

# ---------------- legendary ----------------
add(201, "legendary", "§Y[전설]§! 국가 연구소 설립", "§Y[Legendary]§! National Research Institute", "add_research_slot = 1", "", "stab")
add(202, "legendary", "§Y[전설]§! 기술 대탈취", "§Y[Legendary]§! Grand Technology Heist",
    MAJOR_TARGET.format(f"steal_random_tech_bonus = {{ {STEAL_CATS} instant = yes dynamic = yes base_bonus = 1.0 bonus = 3.0 uses = 5 name = rb_tech_bonus target = PREV }}"),
    HAS_MAJOR, "ws")
add(203, "legendary", "§Y[전설]§! 대규모 자원 발견", "§Y[Legendary]§! Major Resource Discovery",
    """capital_scope = {
	random_list = {
		25 = { add_resource = { type = oil amount = 40 } }
		20 = { add_resource = { type = steel amount = 48 } }
		15 = { add_resource = { type = aluminium amount = 32 } }
		15 = { add_resource = { type = rubber amount = 32 } }
		15 = { add_resource = { type = tungsten amount = 24 } }
		10 = { add_resource = { type = chromium amount = 24 } }
	}
}""", "", "stab")
# 204 극비 핵무기: 제거 (ICBM·전략폭격기 없으면 사용 불가)
perm(205, "legendary", "§Y[전설]§! 국민 총동원", "§Y[Legendary]§! Total National Mobilization", "conscription_factor = 0.5", "stab", "generic_manpower_bonus")
perm(206, "legendary", "§Y[전설]§! 천재 참모진", "§Y[Legendary]§! Genius General Staff", "max_planning = 0.2", "ws", "generic_army_war_college")
perm(207, "legendary", "§Y[전설]§! 제국 통합 정책", "§Y[Legendary]§! Imperial Integration", "non_core_manpower = 0.5", "stab", "generic_manpower_bonus")
# -- 2026-12-14 user-picked lasting modifiers (legendary) --
perm(209, "legendary", "§Y[전설]§! 상시 징병 체계", "§Y[Legendary]§! Standing Draft System", "weekly_manpower = 1000", "stab", "generic_manpower_bonus")
perm(210, "legendary", "§Y[전설]§! 대체 자원 공정", "§Y[Legendary]§! Resource Substitution", "production_lack_of_resource_penalty_factor = -0.5", "ws", "generic_production_bonus")
perm(211, "legendary", "§Y[전설]§! 점령지 회유 정책", "§Y[Legendary]§! Occupation Pacification", "starting_compliance = 0.25 compliance_growth = 0.25", "stab", "generic_flexible_foreign_policy")
perm(212, "legendary", "§Y[전설]§! 보급 단절 대비", "§Y[Legendary]§! Isolation Readiness", "out_of_supply_factor = -0.5", "ws", "generic_war_preparation")
perm(213, "legendary", "§Y[전설]§! 기후 적응 훈련", "§Y[Legendary]§! Climate Acclimatization", "winter_attrition_factor = -0.75 heat_attrition_factor = -0.75", "stab", "generic_war_preparation")
perm(214, "legendary", "§Y[전설]§! 총사령부 개편", "§Y[Legendary]§! Supreme Command Reform", "max_command_power = 50 command_power_gain = 0.25", "ws", "generic_army_war_college")
# 215 전천후 기동 교리: 제거 (terrain_penalty_reduction 국가 단위 작동 불확실)
perm(216, "legendary", "§Y[전설]§! 고참병 보존 체계", "§Y[Legendary]§! Veteran Preservation", "experience_loss_factor = -0.5", "ws", "generic_army_war_college")
# -- 2026-12-14 user-picked combat/production legendaries --
perm(217, "legendary", "§Y[전설]§! 상승 공세 교리", "§Y[Legendary]§! Offensive Spirit", "army_attack_factor = 0.3", "stab", "generic_army_war_college")
perm(218, "legendary", "§Y[전설]§! 철벽 방어 교리", "§Y[Legendary]§! Iron Defense Doctrine", "army_defence_factor = 0.3", "ws", "generic_fortify_the_borders")
perm(219, "legendary", "§Y[전설]§! 공군 전투 교리", "§Y[Legendary]§! Air Combat Doctrine", "air_attack_factor = 0.3", "stab", "generic_air_fighter")
perm(220, "legendary", "§Y[전설]§! 공군 생존 교리", "§Y[Legendary]§! Air Survivability Doctrine", "air_defence_factor = 0.3", "ws", "generic_air_interception")
perm(221, "legendary", "§Y[전설]§! 장거리 비행 기술", "§Y[Legendary]§! Long-Range Aviation", "air_range_factor = 0.5", "stab", "generic_air_bonus")
perm(222, "legendary", "§Y[전설]§! 정밀 지상 공격", "§Y[Legendary]§! Precision Ground Attack", "ground_attack_factor = 0.15", "ws", "generic_aircraft_support")
perm(223, "legendary", "§Y[전설]§! 전략폭격 교리", "§Y[Legendary]§! Strategic Bombing Doctrine", "air_strategic_bomber_bombing_factor = 0.5", "stab", "generic_air_bonus")
perm(224, "legendary", "§Y[전설]§! 공지 협동 체계", "§Y[Legendary]§! Air-Ground Coordination", "army_bonus_air_superiority_factor = 0.15", "ws", "generic_aircraft_support")
perm(225, "legendary", "§Y[전설]§! 근접 항공 지원 체계", "§Y[Legendary]§! Close Support Network", "air_cas_present_factor = 0.15", "stab", "generic_aircraft_support")
perm(226, "legendary", "§Y[전설]§! 항공 정비 표준화", "§Y[Legendary]§! Standardized Aircraft Maintenance", "air_accidents_factor = -0.5", "ws", "generic_air_research")
perm(227, "legendary", "§Y[전설]§! 전천후 비행 훈련", "§Y[Legendary]§! All-Weather Flight Training", "air_weather_penalty = -0.45", "stab", "generic_air_bonus")
perm(228, "legendary", "§Y[전설]§! 에이스 양성 학교", "§Y[Legendary]§! Ace Pilot School", "air_ace_generation_chance_factor = 0.3", "ws", "generic_air_fighter")
perm(229, "legendary", "§Y[전설]§! 함대 방공 강화", "§Y[Legendary]§! Fleet Air Defense", "navy_anti_air_attack_factor = 0.5", "stab", "generic_anti_air")
perm(230, "legendary", "§Y[전설]§! 급소 사격 교리", "§Y[Legendary]§! Vital Point Gunnery", "naval_critical_score_chance_factor = 0.3", "ws", "generic_navy_bonus")
perm(231, "legendary", "§Y[전설]§! 함포 화력 강화", "§Y[Legendary]§! Naval Firepower", "naval_damage_factor = 0.3", "stab", "generic_navy_bonus")
perm(232, "legendary", "§Y[전설]§! 함선 방호 강화", "§Y[Legendary]§! Ship Protection", "naval_defense_factor = 0.3", "ws", "generic_navy_bonus")
perm(233, "legendary", "§Y[전설]§! 해상 탐지망", "§Y[Legendary]§! Naval Detection Network", "naval_detection = 0.3", "stab", "generic_radar")
perm(234, "legendary", "§Y[전설]§! 강군 조직 교리", "§Y[Legendary]§! Cohesive Army Doctrine", "army_org_factor = 0.5", "ws", "generic_morale_bonus")
perm(235, "legendary", "§Y[전설]§! 신속 재편 교리", "§Y[Legendary]§! Rapid Regrouping", "army_org_regain = 0.3", "stab", "generic_morale_bonus")
perm(236, "legendary", "§Y[전설]§! 강인한 병사", "§Y[Legendary]§! Hardened Soldiers", "army_strength_factor = 0.5", "ws", "generic_infantry_bonus")
perm(237, "legendary", "§Y[전설]§! 총력 생산 체제", "§Y[Legendary]§! Total Production", "industrial_capacity_factory = 0.3", "stab", "generic_production_bonus")
perm(238, "legendary", "§Y[전설]§! 생산 공정 혁신", "§Y[Legendary]§! Production Process Innovation", "production_factory_max_efficiency_factor = 0.3", "ws", "generic_improved_industries")
perm(239, "legendary", "§Y[전설]§! 숙련 노동자 양성", "§Y[Legendary]§! Skilled Workforce", "production_factory_efficiency_gain_factor = 0.5", "stab", "generic_improved_industries")
# 208 황금 상자 예약: 제거 (구세이브의 rb_force_legendary 플래그 처리는 rb_roll_box에 유지)

# ---------------- rare ----------------
add(101, "rare", "§B[희귀]§! 기술 첩보", "§B[Rare]§! Technology Espionage",
    MAJOR_TARGET.format(f"steal_random_tech_bonus = {{ {STEAL_CATS} dynamic = yes base_bonus = 1.0 bonus = 2.0 uses = 1 name = rb_tech_bonus target = PREV }}"),
    HAS_MAJOR, "stab")
add(102, "rare", "§B[희귀]§! 집중 연구 지원", "§B[Rare]§! Focused Research Grant",
    "custom_effect_tooltip = rb_choose_tech_tt\nhidden_effect = { country_event = random_box.2 }", "", "ws")
add(103, "rare", "§B[희귀]§! 교리 혁신", "§B[Rare]§! Doctrinal Innovation",
    "custom_effect_tooltip = rb_choose_doctrine_tt\nhidden_effect = { country_event = random_box.3 }", "", "stab")
add(104, "rare", "§B[희귀]§! 군산복합체 투자", "§B[Rare]§! Industrial Organization Investment",
    "random_military_industrial_organization = { limit = { is_mio_available = yes } add_mio_size = 3 add_mio_research_bonus = 0.2 }",
    "any_military_industrial_organization = { is_mio_available = yes }", "ws")
perm(105, "rare", "§B[희귀]§! 국토 개발 계획", "§B[Rare]§! National Development Plan", "global_building_slots = 1", "stab", "generic_build_infrastructure")
add(106, "rare", "§B[희귀]§! 민수 공업 확충", "§B[Rare]§! Civilian Industry Expansion", pct_factories("industrial_complex", 0.1, 3), "", "ws")
add(107, "rare", "§B[희귀]§! 군수 공업 확충", "§B[Rare]§! Arms Industry Expansion", pct_factories("arms_factory", 0.1, 3), "", "stab")
add(108, "rare", "§B[희귀]§! 연료 단지 건설", "§B[Rare]§! Fuel Complex",
    """capital_scope = {
	add_extra_state_shared_building_slots = 4
	add_building_construction = { type = synthetic_refinery level = 2 instant_build = yes }
	add_building_construction = { type = fuel_silo level = 2 instant_build = yes }
}""", "", "ws")
# 109 수도권 광맥 개발: 제거 (구세이브용 rb_capital_resources 정의는 유지)
perm(110, "rare", "§B[희귀]§! 합성유 혁신", "§B[Rare]§! Synthetic Oil Breakthrough", "production_oil_factor = 1.0", "ws", "generic_fuel_reserves")
perm(111, "rare", "§B[희귀]§! 전략 연료 비축", "§B[Rare]§! Strategic Fuel Reserve", "base_fuel_gain_factor = 1.0", "stab", "generic_fuel_reserves")
# 112 열차포 인도: 제거 (열강은 쉽게 생산)
add(113, "rare", "§B[희귀]§! 무기고 개방", "§B[Rare]§! Armory Opened",
    """add_equipment_to_stockpile = { type = infantry_equipment amount = 3000 }
add_equipment_to_stockpile = { type = artillery_equipment amount = 600 }
add_equipment_to_stockpile = { type = support_equipment amount = 400 }
add_equipment_to_stockpile = { type = motorized_equipment amount = 400 }""", "", "stab")
add(114, "rare", "§B[희귀]§! 전차 인도", "§B[Rare]§! Tank Delivery",
    """if = { limit = { has_tech = advanced_medium_tank_chassis } add_equipment_to_stockpile = { type = medium_tank_chassis_3 amount = 200 } }
else_if = { limit = { has_tech = improved_medium_tank_chassis } add_equipment_to_stockpile = { type = medium_tank_chassis_2 amount = 200 } }
else = { add_equipment_to_stockpile = { type = medium_tank_chassis_1 amount = 200 } }""",
    "has_tech = basic_medium_tank_chassis", "ws")
add(115, "rare", "§B[희귀]§! 정예 사단 창설", "§B[Rare]§! Elite Divisions Raised",
    """if = {
	limit = { NOT = { has_country_flag = rb_template_made } }
	set_country_flag = rb_template_made
	division_template = {
		name = "Supply Box Elite"
		regiments = {
			infantry = { x = 0 y = 0 } infantry = { x = 0 y = 1 } infantry = { x = 0 y = 2 }
			infantry = { x = 1 y = 0 } infantry = { x = 1 y = 1 } infantry = { x = 1 y = 2 }
			infantry = { x = 2 y = 0 }
			artillery_brigade = { x = 3 y = 0 } artillery_brigade = { x = 3 y = 1 }
		}
		support = { engineer = { x = 0 y = 0 } recon = { x = 0 y = 1 } artillery = { x = 0 y = 2 } }
	}
}
capital_scope = { create_unit = { division = "name = \\"Supply Box Elite\\" division_template = \\"Supply Box Elite\\" start_experience_factor = 1.0 start_equipment_factor = 1" owner = ROOT count = 3 } }""",
    "", "stab")
perm(116, "rare", "§B[희귀]§! 출산 장려 정책", "§B[Rare]§! Natalist Policy", "monthly_population = 1.5", "ws", "generic_manpower_bonus")
perm(117, "rare", "§B[희귀]§! 야전 의료 혁신", "§B[Rare]§! Field Medicine Revolution", "casualty_trickleback = 0.5", "stab", "generic_manpower_bonus")
perm(118, "rare", "§B[희귀]§! 전리품 수집대", "§B[Rare]§! Salvage Corps", "equipment_capture = 0.25", "ws", "generic_license_production")
add(119, "rare", "§B[희귀]§! 전설적 원수 영입", "§B[Rare]§! Legendary Marshal Recruited",
    "create_field_marshal = { name = \"Supply Box Marshal\" traits = { brilliant_strategist } skill = 5 attack_skill = 5 defense_skill = 4 planning_skill = 4 logistics_skill = 4 }",
    "", "stab")
# 120 장군 특별 교육: 제거 (장군 한 명은 약함)
# 121 대군 지휘 체계: 제거 (max_commander_army_size 미작동)
add(122, "rare", "§B[희귀]§! 장군단 단체 연수", "§B[Rare]§! Officer Corps Retreat",
    "every_army_leader = { add_random_trait = { brilliant_strategist war_hero trickster adaptable organizer logistics_wizard inspirational_leader } }",
    "any_army_leader = { always = yes }", "ws")
perm(123, "rare", "§B[희귀]§! 첩보원 증원", "§B[Rare]§! Additional Operative", "operative_slot = 1", "stab", "generic_spy_intel")
add(124, "rare", "§B[희귀]§! 비전 전술 교범", "§B[Rare]§! Secret Tactical Manual",
    """random_list = {
	25 = { unlock_tactic = tactic_masterful_blitz }
	25 = { unlock_tactic = tactic_masterful_delay }
	25 = { unlock_tactic = tactic_overwhelming_fire }
	25 = { unlock_tactic = tactic_relentless_assault }
}""", "", "ws")
perm(125, "rare", "§B[희귀]§! 자급 보급 훈련", "§B[Rare]§! Self-Sufficient Supply Drill", "no_supply_grace = 168", "stab", "generic_war_preparation")
perm(126, "rare", "§B[희귀]§! 응급 수리반", "§B[Rare]§! Damage Control Teams", "naval_ship_recovery_chance = 0.3", "ws", "generic_navy_bonus")
perm(127, "rare", "§B[희귀]§! 상륙전 전문가", "§B[Rare]§! Amphibious Experts", "naval_invasion_prep_speed = 1.0", "stab", "generic_navy_bonus")
perm(128, "rare", "§B[희귀]§! 초토화 교리", "§B[Rare]§! Scorched Earth Doctrine", "enemy_local_supplies = -0.2", "ws", "generic_fortify_the_borders")
perm(129, "rare", "§B[희귀]§! 소모전 교리", "§B[Rare]§! Attrition Doctrine", "enemy_attrition = 0.25", "stab", "generic_fortify_the_borders")
# 130 영토 통합: 제거 (무작위 주 하나는 약함)
# 131 속국 흡수 계획: 제거 (흡수 비용만으로는 약함)
perm(138, "rare", "§B[희귀]§! 특수부대 확충", "§B[Rare]§! Special Forces Expansion", "special_forces_cap = 0.1 special_forces_cap_flat = 6", "ws", "generic_army_war_college")
add(139, "rare", "§B[희귀]§! 합성 고무 공정 혁신", "§B[Rare]§! Synthetic Rubber Breakthrough",
    "modify_building_resources = { building = synthetic_refinery resource = rubber amount = 1 }\nset_country_flag = rb_got_139",
    "NOT = { has_country_flag = rb_got_139 }", "stab")
# -- 2026-12-14 user-picked lasting modifiers (rare) --
perm(140, "rare", "§B[희귀]§! 자원 무역 협정", "§B[Rare]§! Resource Trade Agreement", "resource_trade_cost_bonus_per_factory = 3", "stab", "generic_flexible_foreign_policy")
perm(141, "rare", "§B[희귀]§! 심층 참호 교리", "§B[Rare]§! Deep Entrenchment Doctrine", "max_dig_in = 10", "ws", "generic_fortify_the_borders")
perm(142, "rare", "§B[희귀]§! 전쟁 정당화 선전", "§B[Rare]§! War Justification Propaganda", "offensive_war_stability_factor = 0.5", "stab", "generic_war_preparation")
perm(143, "rare", "§B[희귀]§! 복수의 함성", "§B[Rare]§! Cry for Vengeance", "weekly_casualties_war_support = 0.005", "stab", "generic_war_preparation")
perm(144, "rare", "§B[희귀]§! 석유 수입 계약", "§B[Rare]§! Oil Import Contract", "country_resource_oil = 20", "ws", "generic_fuel_reserves")
perm(145, "rare", "§B[희귀]§! 석탄 수입 계약", "§B[Rare]§! Coal Import Contract", "country_resource_coal = 50", "stab", "generic_production_bonus")
perm(146, "rare", "§B[희귀]§! 고무 수입 계약", "§B[Rare]§! Rubber Import Contract", "country_resource_rubber = 20", "ws", "generic_production_bonus")
perm(147, "rare", "§B[희귀]§! 지휘력 상한 확대", "§B[Rare]§! Expanded Command Capacity", "max_command_power = 50", "stab", "generic_army_war_college")
perm(148, "rare", "§B[희귀]§! 지휘력 회복 강화", "§B[Rare]§! Faster Command Recovery", "command_power_gain = 0.25", "ws", "generic_army_war_college")
perm(149, "rare", "§B[희귀]§! 보급 절약 훈련", "§B[Rare]§! Supply Discipline", "supply_consumption_factor = -0.25", "stab", "generic_war_preparation")
perm(150, "rare", "§B[희귀]§! 수송대 정비 체계", "§B[Rare]§! Convoy Maintenance", "truck_attrition_factor = -0.5", "ws", "generic_war_preparation")
perm(151, "rare", "§B[희귀]§! 후방 교란 작전", "§B[Rare]§! Rear-Area Raiding", "enemy_truck_attrition_factor = 0.5", "stab", "generic_war_preparation")
perm(152, "rare", "§B[희귀]§! 보급망 확장", "§B[Rare]§! Extended Supply Network", "supply_node_range = 0.25", "ws", "generic_build_infrastructure")
perm(153, "rare", "§B[희귀]§! 연료 절약 교리", "§B[Rare]§! Fuel Economy Doctrine", "army_fuel_consumption_factor = -0.5", "stab", "generic_fuel_reserves")
perm(154, "rare", "§B[희귀]§! 공장 방공 설계", "§B[Rare]§! Hardened Factories", "industry_air_damage_factor = -0.5", "ws", "generic_production_bonus")
perm(155, "rare", "§B[희귀]§! 국가 기반시설 공단", "§B[Rare]§! National Infrastructure Corps", "production_speed_infrastructure_factor = 0.5 production_speed_rail_way_factor = 0.5 production_speed_supply_node_factor = 0.5", "stab", "generic_build_infrastructure")
perm(156, "rare", "§B[희귀]§! 국토 개발 확대", "§B[Rare]§! Expanded Land Development", "global_building_slots_factor = 0.2", "ws", "generic_build_infrastructure")
perm(157, "rare", "§B[희귀]§! 도하 공병대", "§B[Rare]§! River Crossing Engineers", "river_crossing_factor = -0.4", "stab", "generic_army_war_college")
perm(158, "rare", "§B[희귀]§! 해안 방어 계획", "§B[Rare]§! Coastal Defense Plan", "amphibious_invasion_defence = 0.5", "ws", "generic_fortify_the_borders")
perm(159, "rare", "§B[희귀]§! 국제 의용 여단", "§B[Rare]§! International Brigades", "send_volunteer_size = 4 send_volunteer_divisions_required = -0.75", "stab", "generic_flexible_foreign_policy")
perm(160, "rare", "§B[희귀]§! 진영 연구 공유", "§B[Rare]§! Faction Research Sharing", "research_sharing_per_country_bonus = 0.15", "ws", "generic_production_bonus")
perm(161, "rare", "§B[희귀]§! 장교 인사 개혁", "§B[Rare]§! Officer Personnel Reform", "promote_cost_factor = -0.5 army_leader_cost_factor = -0.5", "stab", "generic_army_war_college")
perm(162, "rare", "§B[희귀]§! 기후 적응 교육", "§B[Rare]§! Acclimatization Training", "acclimatization_cold_climate_gain_factor = 0.25 acclimatization_hot_climate_gain_factor = 0.25", "ws", "generic_war_preparation")
perm(163, "rare", "§B[희귀]§! 야전 위생 규정", "§B[Rare]§! Field Hygiene Regulations", "attrition = -0.1", "stab", "generic_manpower_bonus")
perm(164, "rare", "§B[희귀]§! 실전 경험 공유", "§B[Rare]§! Combat Lessons Shared", "experience_gain_army = 0.5", "ws", "generic_army_war_college")
add(132, "rare", "§B[희귀]§! 확장 상자", "§B[Rare]§! Expanded Box",
    "set_country_flag = rb_extra_option\ncustom_effect_tooltip = rb_extra_option_tt", "NOT = { has_country_flag = rb_extra_option }", "ws")
add(133, "rare", "§B[희귀]§! 리롤권", "§B[Rare]§! Reroll Ticket",
    "add_to_variable = { rb_reroll = 1 }\ncustom_effect_tooltip = rb_reroll_get_tt", "", "stab")
# 134 행운의 부적: 제거 (구세이브의 rb_shield 플래그 처리는 rb_pen_*에 유지)
add(135, "rare", "§B[희귀]§! 상자 두 개 추가", "§B[Rare]§! Two More Boxes",
    "add_to_variable = { rb_bonus_boxes = 2 }\ncustom_effect_tooltip = rb_bonus_boxes_tt", "", "stab")
add(136, "rare", "§B[희귀]§! 싹쓸이", "§B[Rare]§! Take Everything",
    "custom_effect_tooltip = rb_take_all_tt\nrb_take_all = yes\nadd_to_variable = { rb_skip_boxes = 2 }", "", "ws")
add(137, "rare", "§B[희귀]§! 암시장 무기 경매", "§B[Rare]§! Black Market Arms Auction",
    """add_equipment_to_stockpile = { type = infantry_equipment amount = 6000 }
add_equipment_to_stockpile = { type = artillery_equipment amount = 1200 }
add_equipment_to_stockpile = { type = support_equipment amount = 800 }
add_equipment_to_stockpile = { type = motorized_equipment amount = 1000 }
custom_effect_tooltip = rb_auction_tt
hidden_effect = {
	random_owned_controlled_state = { limit = { industrial_complex > 0 } damage_building = { type = industrial_complex damage = 3 repair_speed_modifier = -0.5 } }
	random_owned_controlled_state = { limit = { industrial_complex > 0 } damage_building = { type = industrial_complex damage = 3 repair_speed_modifier = -0.5 } }
	random_owned_controlled_state = { limit = { arms_factory > 0 } damage_building = { type = arms_factory damage = 3 repair_speed_modifier = -0.5 } }
}""", "", None)

IDS = [r["id"] for r in R]
BY = {r["id"]: r for r in R}
def ind(s, n): return "\n".join(("\t" * n + l) if l.strip() else l for l in s.split("\n"))

# ---------------- scripted triggers ----------------
st = ["# generated by gen.py"]
for r in R:
    st.append(f"rb_avail_{r['id']} = {{\n\tNOT = {{ has_country_flag = rb_opt_{r['id']} }}\n" + (f"\t{r['avail']}\n" if r['avail'] else "") + "}")
for t in TIERS:
    st.append(f"rb_tier_{t}_avail = {{\n\tOR = {{\n" + "".join(f"\t\trb_avail_{r['id']} = yes\n" for r in R if r['tier'] == t) + "\t}\n}")
st.append("rb_any_avail = {\n\tOR = {\n" + "".join(f"\t\trb_tier_{t}_avail = yes\n" for t in TIERS) + "\t}\n}")

# ---------------- scripted effects ----------------
se = ["# generated by gen.py"]
for tier, vals in PEN_VALUES.items():
    for kind, eff in (("stab", "add_stability"), ("ws", "add_war_support")):
        rl = "".join(f"\t\t\t{o} = {{ {eff} = -{v} }}\n" for o, v in zip(PEN_ODDS, vals))
        se.append(f"""rb_pen_{tier}_{kind} = {{
	if = {{
		limit = {{ has_country_flag = rb_shield }}
		clr_country_flag = rb_shield
		custom_effect_tooltip = rb_shield_used_tt
	}}
	else = {{
		random_list = {{
{rl}		}}
	}}
}}""")
for r in R:
    body = r["effect"]
    if r["pen"]:
        pen = f"rb_pen_{r['tier']}_{r['pen']} = yes"
        # 행운의 부적은 자기 대가에 바로 소모되면 안 되므로 대가를 먼저 처리
        body = f"{pen}\n{body}" if r["id"] == 134 else f"{body}\n{pen}"
    se.append(f"rb_reward_{r['id']} = {{\n{ind(body, 1)}\n}}")
for t in TIERS:
    entries = "".join(f"""		10 = {{
			modifier = {{ factor = 0 NOT = {{ rb_avail_{r['id']} = yes }} }}
			set_country_flag = rb_opt_{r['id']}
			add_to_variable = {{ rb_count = 1 }}
		}}
""" for r in R if r["tier"] == t)
    se.append(f"rb_roll_{t} = {{\n\trandom_list = {{\n{entries}\t}}\n}}")
clr = "".join(f"\tclr_country_flag = rb_opt_{i}\n" for i in IDS)
flat = "".join(f"""			10 = {{
				modifier = {{ factor = 0 NOT = {{ rb_avail_{r['id']} = yes }} }}
				set_country_flag = rb_opt_{r['id']}
				add_to_variable = {{ rb_count = 1 }}
			}}
""" for r in R)
se.append(f"""rb_roll_box = {{
{clr}	set_variable = {{ rb_count = 0 }}
	set_variable = {{ rb_target = {BOX_OPTIONS} }}
	if = {{
		limit = {{ has_country_flag = rb_extra_option }}
		clr_country_flag = rb_extra_option
		set_variable = {{ rb_target = {BOX_OPTIONS_EXTRA} }}
	}}
	if = {{
		limit = {{ has_country_flag = rb_force_legendary rb_tier_legendary_avail = yes }}
		clr_country_flag = rb_force_legendary
		rb_roll_legendary = yes
	}}
	while_loop_effect = {{
		limit = {{ check_variable = {{ rb_count < rb_target }} rb_any_avail = yes }}
		random_list = {{
{flat}		}}
	}}
}}""")
se.append("rb_open_box = {\n\trb_roll_box = yes\n\tcountry_event = random_box.1\n}")
se.append("""rb_after_pick = {
	if = {
		limit = { check_variable = { rb_bonus_boxes > 0 } }
		subtract_from_variable = { rb_bonus_boxes = 1 }
		country_event = { id = random_box.4 days = 1 }
	}
}""")
se.append("rb_take_all = {\n" + "".join(
    f"\tif = {{ limit = {{ has_country_flag = rb_opt_{i} }} rb_reward_{i} = yes }}\n" for i in IDS if i != 136) + "}")

# ---------------- events ----------------
ev = ["add_namespace = random_box", "# generated by gen.py",
"""# 구버전 세이브 호환: 예전에 예약된 random_box.0은 아무 것도 하지 않음 (스케줄은 on_monthly로 이동)
country_event = {
	id = random_box.0
	hidden = yes
	is_triggered_only = yes
}"""]
opts = "".join(f"""	option = {{
		name = random_box.1.o{r['id']}
		trigger = {{ has_country_flag = rb_opt_{r['id']} }}
		rb_reward_{r['id']} = yes
		rb_after_pick = yes
	}}
""" for r in R)
ev.append(f"""# 보상 선택. 선택지 {BOX_OPTIONS}개(확장 상자 {BOX_OPTIONS_EXTRA}개), 모든 보상 동일 확률
country_event = {{
	id = random_box.1
	title = random_box.1.t
	desc = random_box.1.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes

{opts}	option = {{
		name = random_box.1.reroll
		trigger = {{ check_variable = {{ rb_reroll > 0 }} }}
		subtract_from_variable = {{ rb_reroll = 1 }}
		rb_open_box = yes
	}}
}}""")
TECH = [("infantry", "category = infantry_weapons"), ("artillery", "category = artillery"), ("armor", "category = armor"),
        ("industry", "category = industry"), ("electronics", "category = electronics"), ("naval", "category = naval_equipment"),
        ("air", "category = light_air category = medium_air category = heavy_air category = naval_air")]
ev.append("country_event = {\n\tid = random_box.2\n\ttitle = random_box.2.t\n\tdesc = random_box.2.d\n\tpicture = GFX_report_event_generic_read_write\n\tis_triggered_only = yes\n" +
    "".join(f"\toption = {{ name = random_box.2.{k} add_tech_bonus = {{ name = rb_tech_bonus bonus = 2.0 uses = 1 {c} }} }}\n" for k, c in TECH) + "}")
DOC = ["land_doctrine", "air_doctrine", "naval_doctrine"]
ev.append("country_event = {\n\tid = random_box.3\n\ttitle = random_box.3.t\n\tdesc = random_box.3.d\n\tpicture = GFX_report_event_generic_read_write\n\tis_triggered_only = yes\n" +
    "".join(f"\toption = {{ name = random_box.3.{d} add_doctrine_cost_reduction = {{ name = rb_tech_bonus cost_reduction = 0.75 uses = 2 category = {d} }} }}\n" for d in DOC) + "}")
ev.append("country_event = {\n\tid = random_box.4\n\thidden = yes\n\tis_triggered_only = yes\n\timmediate = { rb_open_box = yes }\n}")

onact = f"""on_actions = {{
	on_monthly = {{
		effect = {{
			if = {{
				limit = {{ is_ai = no }}
				add_to_variable = {{ rb_months = 1 }}
				if = {{
					limit = {{ check_variable = {{ rb_months > {BOX_MONTHS - 1} }} }}
					set_variable = {{ rb_months = 0 }}
					if = {{
						limit = {{ check_variable = {{ rb_skip_boxes > 0 }} }}
						subtract_from_variable = {{ rb_skip_boxes = 1 }}
					}}
					else = {{
						rb_open_box = yes
					}}
				}}
			}}
		}}
	}}
}}
"""

# ---------------- ideas (keep commons, regenerate permanents) ----------------
ip = f"{ROOT}/common/ideas/random_box_ideas.txt"
it = open(ip, encoding="utf-8").read()
it = re.sub(r"\n\t\t# ---- generated permanent ideas ----.*?# ---- end generated ----\n", "\n", it, flags=re.S)
gen = "\n\t\t# ---- generated permanent ideas ----\n" + "".join(f"""		{r['idea'][0]} = {{
			picture = {r['pic']}
			allowed = {{ always = no }}
			allowed_civil_war = {{ always = yes }}
			removal_cost = -1
			modifier = {{ {r['idea'][1]} }}
		}}
""" for r in R if r["idea"]) + "\t\t# ---- end generated ----\n"
it = it.rstrip()
assert it.endswith("}\n}") or it.endswith("}\r\n}") or re.search(r"\}\s*\}$", it)
it = re.sub(r"\}\s*\}$", "", it).rstrip() + "\n" + gen + "\t}\n}\n"

dyn = """rb_capital_resources = {
	icon = GFX_modifiers_increased_metal_production
	state_resources_factor = 1.0
}
"""

def w(path, txt, bom=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8-sig" if bom else "utf-8").write(txt)
w(f"{ROOT}/common/scripted_triggers/random_box_triggers.txt", "\n".join(st) + "\n")
w(f"{ROOT}/common/scripted_effects/random_box_effects.txt", "\n".join(se) + "\n")
w(f"{ROOT}/events/random_box.txt", "\n\n".join(ev) + "\n")
w(f"{ROOT}/common/on_actions/random_box_on_actions.txt", onact)
w(ip, it)
w(f"{ROOT}/common/dynamic_modifiers/random_box_dynamic_modifiers.txt", dyn)

# ---------------- localisation ----------------
LOC = {
 "korean": {
  "random_box.1.t": "보급 상자 도착",
  "random_box.1.d": "정부에 새 보급 상자가 도착했습니다. 상자에 든 것 중 하나를 고르십시오.\\n\\n§B희귀§!와 §Y전설§! 보상은 확실히 주어지지만, 그 대가는 운에 달려 있습니다.",
  "random_box.1.reroll": "§G리롤권 사용§! (상자를 다시 굴림)",
  "random_box.2.t": "집중 연구 지원", "random_box.2.d": "어느 분야에 연구 지원을 집중하시겠습니까? 다음 기술 1개에 200% 보너스가 주어집니다.",
  "random_box.2.infantry": "보병 장비", "random_box.2.artillery": "포병", "random_box.2.armor": "기갑",
  "random_box.2.industry": "산업", "random_box.2.electronics": "전자공학", "random_box.2.naval": "해군 장비", "random_box.2.air": "항공기",
  "random_box.3.t": "교리 혁신", "random_box.3.d": "어느 군의 교리를 혁신하시겠습니까? 다음 교리 2개의 비용이 75% 줄어듭니다.",
  "random_box.3.land_doctrine": "육군 교리", "random_box.3.air_doctrine": "공군 교리", "random_box.3.naval_doctrine": "해군 교리",
  "rb_tech_bonus": "보급 상자 기술 지원",
  "rb_shield_used_tt": "§G행운의 부적이 대가를 막아냈습니다!§!",
  "rb_shield_get_tt": "다음 §B희귀§!/§Y전설§! 보상의 대가를 §G1회 면제§!합니다.",
  "rb_force_legendary_tt": "다음 보급 상자에 §Y전설§! 보상이 반드시 1개 포함됩니다.",
  "rb_extra_option_tt": f"다음 보급 상자의 선택지가 §G{BOX_OPTIONS_EXTRA}개§!가 됩니다.",
  "rb_reroll_get_tt": "§G리롤권§! 1개를 얻습니다. 상자 화면에서 사용하면 선택지를 다시 굴립니다.",
  "rb_bonus_boxes_tt": "이 선택 직후 보급 상자를 §G2개 더§! 연달아 엽니다.",
  "rb_take_all_tt": "이번 상자의 §G다른 보상을 전부§! 받습니다 (각 보상의 대가 포함). 대신 다음 정기 상자 §R2회§!를 건너뜁니다.",
  "rb_auction_tt": "대가: §R무작위 주 3곳의 공장이 파괴됩니다§! (수리 속도 -50%)",
  "rb_early_tt": "다음 보급 상자가 §G2개월 일찍§! 도착합니다.",
  "rb_civ_10_tt": "수도에 민간 공장을 §G보유 민간 공장의 10%§!만큼 즉시 건설합니다 (최소 3개).",
  "rb_mil_10_tt": "수도에 군수 공장을 §G보유 군수 공장의 10%§!만큼 즉시 건설합니다 (최소 3개).",
  "choose_tech_dummy": "",
  "rb_choose_tech_tt": "원하는 연구 분야를 골라 다음 기술 1개에 §G200%§! 보너스를 받습니다.",
  "rb_choose_doctrine_tt": "원하는 군의 교리를 골라 다음 교리 2개 비용을 §G75%§! 줄입니다.",
  "rb_capital_resources": "수도권 광맥 개발",
 },
 "english": {
  "random_box.1.t": "A Supply Box Arrives",
  "random_box.1.d": "A new supply box has arrived for the government. Choose one of the items inside.\\n\\n§BRare§! and §YLegendary§! rewards are guaranteed, but their price is left to chance.",
  "random_box.1.reroll": "§GUse a Reroll Ticket§! (reroll the box)",
  "random_box.2.t": "Focused Research Grant", "random_box.2.d": "Which field should receive the grant? The next technology gets a 200% bonus.",
  "random_box.2.infantry": "Infantry Equipment", "random_box.2.artillery": "Artillery", "random_box.2.armor": "Armor",
  "random_box.2.industry": "Industry", "random_box.2.electronics": "Electronics", "random_box.2.naval": "Naval Equipment", "random_box.2.air": "Aircraft",
  "random_box.3.t": "Doctrinal Innovation", "random_box.3.d": "Which branch should innovate? The next 2 doctrines cost 75% less.",
  "random_box.3.land_doctrine": "Land Doctrine", "random_box.3.air_doctrine": "Air Doctrine", "random_box.3.naval_doctrine": "Naval Doctrine",
  "rb_tech_bonus": "Supply Box Tech Support",
  "rb_shield_used_tt": "§GThe Lucky Charm blocked the price!§!",
  "rb_shield_get_tt": "The price of the next §BRare§!/§YLegendary§! reward is §Gwaived once§!.",
  "rb_force_legendary_tt": "The next supply box is guaranteed to contain a §YLegendary§! reward.",
  "rb_extra_option_tt": f"The next supply box offers §G{BOX_OPTIONS_EXTRA} choices§!.",
  "rb_reroll_get_tt": "Gain §G1 Reroll Ticket§!. Use it on the box screen to reroll the choices.",
  "rb_bonus_boxes_tt": "Open §G2 more§! supply boxes right after this choice.",
  "rb_take_all_tt": "Receive §Gevery other reward§! in this box (including their prices), but skip the next §R2§! regular boxes.",
  "rb_auction_tt": "Price: §RFactories in 3 random states are damaged§! (repair speed -50%)",
  "rb_early_tt": "The next supply box arrives §G2 months early§!.",
  "rb_civ_10_tt": "Instantly build civilian factories in the capital equal to §G10% of your civilian factories§! (min 3).",
  "rb_mil_10_tt": "Instantly build military factories in the capital equal to §G10% of your military factories§! (min 3).",
  "choose_tech_dummy": "",
  "rb_choose_tech_tt": "Choose a research field: the next technology gets a §G200%§! bonus.",
  "rb_choose_doctrine_tt": "Choose a branch: the next 2 doctrines cost §G75%§! less.",
  "rb_capital_resources": "Capital Mining Boom",
 },
}
for lang, base in LOC.items():
    p = f"{ROOT}/localisation/{lang}/random_box_l_{lang}.yml"
    old = open(p, encoding="utf-8-sig").read()
    names = {c[1] for c in COMMON_TIMED}
    keep = [l for l in old.splitlines()[1:] if (m := re.match(r"\s*(rb_[a-z_]+?)(_desc)?:", l)) and m.group(1) in names]
    lines = [f"l_{lang}:"] + [f' {k}: "{v}"' for k, v in base.items() if k != "choose_tech_dummy"]
    lines += [f' random_box.1.o{r["id"]}: "{"[일반] " if lang=="korean" and r["tier"]=="common" else "[Common] " if r["tier"]=="common" else ""}{r["ko" if lang=="korean" else "en"]}"' for r in R]
    lines += keep
    for r in R:
        if r["idea"]:
            nm = re.sub(r"^§.\[[^\]]*\]§! ", "", r["ko" if lang == "korean" else "en"])
            lines.append(f' {r["idea"][0]}: "{nm}"')
    w(p, "\n".join(lines) + "\n", bom=True)

# ---------------- autotest (tools/autotest, installed only by tools/autotest.sh) ----------------
TAG = "GER"
SNAP = [("s", "stability"), ("w", "has_war_support"), ("slots", "amount_research_slots"), ("civ", "num_of_civilian_factories"),
        ("mil", "num_of_military_factories"), ("nuk", "num_of_nukes"), ("div", "num_divisions"), ("ops", "num_operative_slots"),
        ("gen", "army_leaders^num")]
def snap(suffix): return "".join(f"\t\tset_temp_variable = {{ t_{k}{suffix} = {v} }}\n" for k, v in SNAP)
CHECK = {
    201: "check_variable = { t_slots1 > t_slots0 }",
    119: "check_variable = { t_gen1 > t_gen0 }",
    123: "check_variable = { t_ops1 > t_ops0 }",
    132: "has_country_flag = rb_extra_option",
    133: "check_variable = { rb_reroll > 0 }",
    135: "check_variable = { rb_bonus_boxes > 0 }",
    136: "check_variable = { rb_skip_boxes > 0 }",
    22: "check_variable = { rb_months > 1 }",
    1: "check_variable = { t_s1 > t_s0 }",
    2: "check_variable = { t_w1 > t_w0 }",
}
clear_all = clr.replace("\t", "\t\t") + """		clr_country_flag = rb_extra_option
		clr_country_flag = rb_force_legendary
		clr_country_flag = rb_shield
		set_variable = { rb_reroll = 0 }
		set_variable = { rb_bonus_boxes = 0 }
		set_variable = { rb_skip_boxes = 0 }
"""
tally = "".join(f"\t\t\tif = {{ limit = {{ has_country_flag = rb_opt_{r['id']} }} add_to_temp_variable = {{ t_n = 1 }} add_to_temp_variable = {{ t_{r['tier']} = 1 }} }}\n" for r in R)
sweep = ""
for r in R:
    conds = []
    if r["idea"]: conds.append(f"has_idea = {r['idea'][0]}")
    if r["id"] in CHECK: conds.append(CHECK[r["id"]])
    if r["pen"] and r["id"] != 134:
        conds.append("OR = { check_variable = { t_s1 < t_s0 } check_variable = { t_w1 < t_w0 } }")
    verdict = (f"""		if = {{ limit = {{ {' '.join(conds)} }} log = "RB_TEST PASS r{r['id']}" }}
		else = {{ log = "RB_TEST FAIL r{r['id']}" }}
""" if conds else f'\t\tlog = "RB_TEST INFO r{r["id"]} (no auto check)"\n')
    sweep += f"""		set_stability = 0.6
		set_war_support = 0.6
{snap('0')}		rb_reward_{r['id']} = yes
{snap('1')}		log = "RB_TEST r{r['id']} stab [?t_s0]->[?t_s1] ws [?t_w0]->[?t_w1] slots [?t_slots0]->[?t_slots1] civ [?t_civ0]->[?t_civ1] mil [?t_mil0]->[?t_mil1] nukes [?t_nuk0]->[?t_nuk1] div [?t_div0]->[?t_div1] ops [?t_ops0]->[?t_ops1] leaders [?t_gen0]->[?t_gen1]"
{verdict}{clear_all}"""

def tev(n, comment, body):
    return f"# {comment}\ncountry_event = {{\n\tid = rb_autotest.{n}\n\thidden = yes\n\tis_triggered_only = yes\n\timmediate = {{\n{body}\t}}\n}}\n"
EXP = [300 * BOX_OPTIONS * sum(1 for r in R if r["tier"] == t) // len(R) for t in TIERS]
test_ev = ["# AUTOTEST ONLY - generated by tools/gen.py, installed by tools/autotest.sh and removed after.", "add_namespace = rb_autotest",
tev(1, "Day 1: roll distribution, extra-option box, forced legendary", f"""{clear_all}		set_temp_variable = {{ t_i = 0 }}
		set_temp_variable = {{ t_common = 0 }}
		set_temp_variable = {{ t_rare = 0 }}
		set_temp_variable = {{ t_legendary = 0 }}
		set_temp_variable = {{ t_bad = 0 }}
		while_loop_effect = {{
			limit = {{ check_variable = {{ t_i < 300 }} }}
			add_to_temp_variable = {{ t_i = 1 }}
			set_temp_variable = {{ t_n = 0 }}
			rb_roll_box = yes
{tally}			if = {{ limit = {{ NOT = {{ check_variable = {{ t_n = {BOX_OPTIONS} }} }} }} add_to_temp_variable = {{ t_bad = 1 }} }}
		}}
		log = "RB_TEST roll300 common [?t_common] rare [?t_rare] legendary [?t_legendary] (expect ~{EXP[0]}/{EXP[1]}/{EXP[2]}) wrong_size [?t_bad]"
		if = {{ limit = {{ check_variable = {{ t_bad = 0 }} check_variable = {{ t_common > {EXP[0]*4//5} }} check_variable = {{ t_rare > {EXP[1]*4//5} }} check_variable = {{ t_legendary > {EXP[2]*4//5} }} }} log = "RB_TEST PASS roll_distribution" }}
		else = {{ log = "RB_TEST FAIL roll_distribution" }}
		set_country_flag = rb_extra_option
		set_temp_variable = {{ t_n = 0 }}
		rb_roll_box = yes
{tally.replace(chr(9)*3, chr(9)*2)}		if = {{ limit = {{ check_variable = {{ t_n = {BOX_OPTIONS_EXTRA} }} NOT = {{ has_country_flag = rb_extra_option }} }} log = "RB_TEST PASS extra_option" }}
		else = {{ log = "RB_TEST FAIL extra_option n=[?t_n]" }}
		set_temp_variable = {{ t_i = 0 }}
		set_temp_variable = {{ t_ok = 0 }}
		while_loop_effect = {{
			limit = {{ check_variable = {{ t_i < 30 }} }}
			add_to_temp_variable = {{ t_i = 1 }}
			set_country_flag = rb_force_legendary
			set_temp_variable = {{ t_n = 0 }}
			set_temp_variable = {{ t_legendary = 0 }}
			rb_roll_box = yes
{tally}			if = {{ limit = {{ check_variable = {{ t_legendary > 0 }} }} add_to_temp_variable = {{ t_ok = 1 }} }}
		}}
		if = {{ limit = {{ check_variable = {{ t_ok = 30 }} }} log = "RB_TEST PASS force_legendary" }}
		else = {{ log = "RB_TEST FAIL force_legendary [?t_ok]/30" }}
{clear_all}"""),
tev(2, "Day 2: apply every reward once, snapshot before/after", "\t\tset_variable = { rb_t_civ = num_of_civilian_factories }\n\t\tset_variable = { rb_t_mil = num_of_military_factories }\n\t\tset_variable = { rb_t_div = num_divisions }\n" + sweep + "\t\tset_stability = 0.5\n\t\tset_war_support = 0.5\n"),
tev(3, "Day 3: shield, take-all, bonus box chain", f"""		log = "RB_TEST day3 civ [?rb_t_civ]->[?num_of_civilian_factories] mil [?rb_t_mil]->[?num_of_military_factories] div [?rb_t_div]->[?num_divisions]"
		if = {{ limit = {{ check_variable = {{ num_of_civilian_factories > rb_t_civ }} }} log = "RB_TEST PASS r106 (next day)" }} else = {{ log = "RB_TEST FAIL r106 (next day)" }}
		if = {{ limit = {{ check_variable = {{ num_of_military_factories > rb_t_mil }} }} log = "RB_TEST PASS r107 (next day)" }} else = {{ log = "RB_TEST FAIL r107 (next day)" }}
		if = {{ limit = {{ check_variable = {{ num_divisions > rb_t_div }} }} log = "RB_TEST PASS r115 (next day)" }} else = {{ log = "RB_TEST FAIL r115 (next day)" }}
{clear_all}		set_stability = 0.6
		set_country_flag = rb_shield
		rb_pen_legendary_stab = yes
		if = {{ limit = {{ check_variable = {{ stability > 0.59 }} NOT = {{ has_country_flag = rb_shield }} }} log = "RB_TEST PASS shield" }}
		else = {{ log = "RB_TEST FAIL shield stab [?stability]" }}
		set_country_flag = rb_opt_133
		set_country_flag = rb_opt_135
		set_country_flag = rb_opt_136
		rb_reward_136 = yes
		if = {{ limit = {{ check_variable = {{ rb_reroll = 1 }} check_variable = {{ rb_bonus_boxes = 2 }} check_variable = {{ rb_skip_boxes = 2 }} }} log = "RB_TEST PASS take_all" }}
		else = {{ log = "RB_TEST FAIL take_all reroll [?rb_reroll] bonus [?rb_bonus_boxes] skip [?rb_skip_boxes]" }}
{clear_all}		set_variable = {{ rb_bonus_boxes = 1 }}
		rb_after_pick = yes
		set_variable = {{ rb_count = -99 }}
		log = "RB_TEST bonus box queued, bonus left [?rb_bonus_boxes]"
"""),
tev(4, "Day 5: bonus box opened? then arm scheduler test (skip 1, then open)", """		if = { limit = { check_variable = { rb_count > 2 } } log = "RB_TEST PASS bonus_box_opened" }
		else = { log = "RB_TEST FAIL bonus_box_opened count [?rb_count]" }
		set_stability = 0.5
		set_war_support = 0.5
		set_variable = { rb_months = 0 }
		set_variable = { rb_skip_boxes = 1 }
		set_variable = { rb_count = -99 }
"""),
tev(5, "Day 125 (after 4 monthly ticks): box skipped", """		if = { limit = { check_variable = { rb_count = -99 } check_variable = { rb_skip_boxes = 0 } } log = "RB_TEST PASS scheduler_skip" }
		else = { log = "RB_TEST FAIL scheduler_skip count [?rb_count] skip [?rb_skip_boxes] months [?rb_months]" }
"""),
tev(6, "Day 250 (after 8 monthly ticks): box opened", """		if = { limit = { check_variable = { rb_count > 2 } } log = "RB_TEST PASS scheduler_open" }
		else = { log = "RB_TEST FAIL scheduler_open count [?rb_count] months [?rb_months]" }
"""),
]
# Day 1 (1월 1일): 굴림·전 보상 적용·전 보상 선택지 이벤트 표시. 공장/사단은 다음 날 확인.
test_ev.append(tev(7, "Day 1: show every reward option and the tech/doctrine events on screen", """		log = "RB_TEST showing all reward options"
		country_event = rb_autotest.8
		country_event = random_box.2
		country_event = random_box.3
"""))
test_ev.append("# Visible: every reward as an option, so every tooltip is built on day 1\ncountry_event = {\n\tid = rb_autotest.8\n\ttitle = random_box.1.t\n\tdesc = random_box.1.d\n\tpicture = GFX_report_event_generic_read_write\n\tis_triggered_only = yes\n" +
    "".join(f"\toption = {{ name = random_box.1.o{r['id']} rb_reward_{r['id']} = yes }}\n" for r in R) + "}\n")
DAYS = {1: 1, 2: 1, 7: 1, 3: 2, 4: 4, 5: 125, 6: 250}
test_on = "# AUTOTEST ONLY - generated by tools/gen.py\non_actions = {\n\ton_startup = {\n\t\teffect = {\n\t\t\tlog = \"RB_TEST startup\"\n\t\t\tset_global_flag = rb_autotest\n\t\t\tset_variable = { global.rb_autotest_day = 0 }\n\t\t}\n\t}\n\ton_daily = {\n\t\teffect = {\n\t\t\tif = {\n\t\t\t\tlimit = { tag = " + TAG + " has_global_flag = rb_autotest }\n\t\t\t\tadd_to_variable = { global.rb_autotest_day = 1 }\n\t\t\t\tlog = \"RB_TEST day [?global.rb_autotest_day]\"\n" + \
    "".join(f"\t\t\t\tif = {{ limit = {{ check_variable = {{ global.rb_autotest_day = {d} }} }} country_event = {{ id = rb_autotest.{n} }} }}\n" for n, d in DAYS.items()) + \
    "\t\t\t\tif = { limit = { check_variable = { global.rb_autotest_day = @DONE_DAY@ } } log = \"RB_TEST DONE\" }\n\t\t\t}\n\t\t}\n\t}\n}\n"
w(f"{ROOT}/tools/autotest/rb_autotest_events.txt", "\n".join(test_ev))
w(f"{ROOT}/tools/autotest/rb_autotest_on_actions.txt", test_on)

print("rewards:", {t: sum(1 for r in R if r["tier"] == t) for t in TIERS})
