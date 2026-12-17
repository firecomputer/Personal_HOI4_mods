"""군사 트리 입력 데이터 (설계서 2~5장, 7.2).

항목 종류(kind)
  eq       : add_equipment_bonus (장비 성능·생산 비용). targets = 장비 키, stats = 장비 스탯
  tech     : 숨김 기술 (대대 스탯, 국가 모디파이어). units = [(유닛/카테고리, [스탯])], country = [모디파이어]
  research : add_tech_bonus (연구 단축)
values 가 여러 개면 한 중점에서 합산한다.

관문 (다른 조각의 중점이라 선 대신 available로 건다)
  track["available"] : 트랙의 각 줄 첫 중점에 붙는 조건
  root["available"]  : 루트 중점 조건
"""

T3 = [0.05, 0.08, 0.12]          # 성능 단계값
COST3 = [-0.05, -0.08, -0.12]    # 생산 비용 단계값
SPEED3 = [0.10, 0.15, 0.25]      # 건설 속도·효율 단계값


def eq(key, ko, en, targets, stats, values=T3, **kw):
    return dict(key=key, ko=ko, en=en, kind="eq", targets=targets, stats=stats, values=values, **kw)


def cost(key, ko, en, targets, values=COST3, **kw):
    return eq(key, ko, en, targets, ["build_cost_ic"], values, **kw)


def tech(key, ko, en, values, units=(), country=(), **kw):
    return dict(key=key, ko=ko, en=en, kind="tech", units=list(units), country=list(country),
                values=values if isinstance(values, list) else [values], **kw)


def research(key, ko, en, categories, bonus=0.5, uses=2, **kw):
    return dict(key=key, ko=ko, en=en, kind="research", categories=categories, bonus=bonus, uses=uses, **kw)


def equipment_bonus(name, targets, value, stat="build_cost_ic"):
    body = "\n".join("\t\t%s = { %s = %s instant = yes }" % (target, stat, value)
                     for target in targets)
    return "add_equipment_bonus = {\n\tname = %s\n\tbonus = {\n%s\n\t}\n}" % (name, body)


TD = ["light_tank_destroyer_chassis", "medium_tank_destroyer_chassis", "heavy_tank_destroyer_chassis"]
SPG = ["light_tank_artillery_chassis", "medium_tank_artillery_chassis", "heavy_tank_artillery_chassis",
       "modern_tank_artillery_chassis"]
ROCKET = ["rocket_artillery_brigade", "mot_rocket_artillery_brigade", "motorized_rocket_brigade"]

# ---------------------------------------------------------------------------
# 육군: 트랙 3개 → (트랙 하나 완료) 육군 재건 → (세 트랙 모두) 육군 혁신
# ---------------------------------------------------------------------------

ARMY = dict(
    key="army", title="육군 트리", filters=["FOCUS_FILTER_ARMY_XP"],
    root=None,
    rebuild=dict(
        id="KOR_army_rebuild", icon="GFX_goal_generic_allies_build_infantry",
        ko="육군 재건", en="Rebuild the Army",
        desc_ko="한 병과의 개혁이 결실을 맺었다. 이를 본보기로 군 전체를 다시 세운다.",
        desc_en="Reform in one branch has borne fruit. It becomes the model for rebuilding the whole army.",
        reward=["remove_ideas = KOR_incompetent_army", "add_ideas = KOR_competent_army",
                "army_experience = 25"]),
    innovation=dict(
        id="KOR_army_innovation", icon="GFX_goal_generic_army_doctrines",
        ko="육군 혁신", en="Army Innovation",
        desc_ko="보병, 지원, 기갑 모든 병과가 현대화되었다.",
        desc_en="Infantry, support and armour have all been modernised.",
        reward=["add_research_slot = 1", "army_experience = 50"],
        effects=[tech("army_innovation_strength", "육군 혁신", "Army Innovation", 0.15,
                      country=["army_strength_factor"]),
                 tech("army_innovation_attack", "육군 혁신", "Army Innovation", 0.10,
                      country=["army_attack_factor"])]),
    tracks=[
        dict(key="infantry", icon="GFX_goal_generic_small_arms",
             cap_ko="보병 개혁 완수", cap_en="Infantry Reform Complete",
             cap_reward=["army_experience = 25"],
             cap_effects=[tech("infantry_complete_conscription", "보병 개혁 완수", "Infantry Reform Complete", 0.01,
                               country=["conscription"])],
             desc_ko="국군의 근간인 보병을 개혁한다.", desc_en="Reform the infantry, the backbone of the army.",
             lines=[
                 [eq("inf_soft_attack", "보병 대인 공격", "Infantry Soft Attack", ["infantry_equipment"], ["soft_attack"]),
                  eq("inf_breakthrough", "보병 돌파", "Infantry Breakthrough", ["infantry_equipment"], ["breakthrough"]),
                  eq("inf_hard_attack", "보병 대물 공격", "Infantry Hard Attack", ["infantry_equipment"],
                     ["hard_attack", "ap_attack"])],
                 [eq("inf_defense", "보병 방어", "Infantry Defense", ["infantry_equipment"], ["defense"],
                     icon="GFX_goal_generic_defence"),
                  tech("inf_supply", "보병 보급 소비량 감소", "Infantry Supply Consumption", -0.10,
                       units=[("category_all_infantry", ["supply_consumption"])],
                       icon="GFX_goal_generic_defence")],
                 [cost("inf_cost", "보병장비 생산 비용 감소", "Infantry Equipment Cost", ["infantry_equipment"],
                       icon="GFX_goal_generic_axis_build_infantry"),
                  research("inf_research", "보병장비 연구 단축", "Infantry Weapons Research", ["infantry_weapons"],
                           icon="GFX_goal_generic_axis_build_infantry")],
             ]),
        dict(key="support", icon="GFX_goal_generic_army_artillery",
             cap_ko="지원 병과 개혁 완수", cap_en="Support Arms Reform Complete",
             cap_reward=["army_experience = 25",
                         equipment_bonus("KOR_army_support_complete", ["support_equipment"], -0.15),
                         equipment_bonus("KOR_army_support_complete", ["armored_support_vehicle"], -0.05)],
             desc_ko="대전차, 대공, 포병과 지원 중대를 정비한다.",
             desc_en="Overhaul anti-tank, anti-air, artillery and support companies.",
             lines=[
                 [eq("at_attack", "대전차포 대인·대물·관통", "Anti-Tank Gun Firepower", ["anti_tank_equipment"],
                     ["soft_attack", "hard_attack", "ap_attack"]),
                  cost("at_cost", "대전차포 생산 비용 감소", "Anti-Tank Gun Cost", ["anti_tank_equipment"])],
                 [eq("aa_attack", "대공포 대공 공격", "Anti-Air Gun Attack", ["anti_air_equipment"], ["air_attack"]),
                  cost("aa_cost", "대공포 생산 비용 감소", "Anti-Air Gun Cost", ["anti_air_equipment"])],
                 [tech("signal_initiative", "통신 중대 우선권", "Signal Company Initiative", 0.05,
                       units=[("signal_company", ["initiative"])], icon="GFX_goal_generic_radar"),
                  tech("armored_signal_initiative", "기갑통신중대 우선권", "Armoured Signal Company Initiative", 0.05,
                       units=[("armored_signal", ["initiative"])], icon="GFX_goal_generic_radar")],
                 [tech("logistics_supply", "보급 중대 보급 효율", "Logistics Company Efficiency", -0.05,
                       units=[("logistics_company", ["supply_consumption_factor"])],
                       icon="GFX_goal_generic_construct_infrastructure"),
                  tech("helicopter_supply", "헬리콥터 수송중대 보급 효율", "Helicopter Transport Company Efficiency", -0.05,
                       units=[("helicopter_transport", ["supply_consumption_factor"])],
                       icon="GFX_goal_generic_construct_infrastructure")],
                 [tech("engineer_entrenchment", "공병 중대 참호 강화", "Engineer Company Entrenchment", 0.25,
                       units=[("engineer", ["entrenchment"])], icon="GFX_goal_generic_fortify_city")],
                 [tech("maintenance_reliability", "정비 중대 신뢰도 혜택", "Maintenance Company Reliability", 0.05,
                       units=[("maintenance_company", ["reliability_factor"])], icon="GFX_goal_generic_production"),
                  tech("armored_maintenance_reliability", "기갑정비중대 신뢰도", "Armoured Maintenance Company Reliability", 0.05,
                       units=[("armored_maintenance", ["reliability_factor"])], icon="GFX_goal_generic_production")],
                 [tech("regimental_support_attack", "연대지원중대 대인 공격", "Regimental Support Soft Attack", 0.10,
                       units=[("category_regimental_support_battalions", ["soft_attack"])],
                       icon="GFX_goal_generic_special_forces"),
                  tech("line_mobile_artillery_attack", "전열·기동 포병 대인 공격", "Line and Mobile Artillery Soft Attack", 0.10,
                       units=[("artillery_brigade", ["soft_attack"]), ("mot_artillery_brigade", ["soft_attack"])])],
                 [tech("artillery_width", "포 대대 전장너비 감소", "Artillery Combat Width", -0.10,
                       units=[("artillery_brigade", ["combat_width"]), ("mot_artillery_brigade", ["combat_width"])]),
                  tech("rocket_width", "로켓포 대대 전장너비 감소", "Rocket Artillery Combat Width", -0.10,
                       units=[(u, ["combat_width"]) for u in ROCKET]),
                  tech("mot_rocket_attack", "차량화 로켓포 대인 공격", "Motorized Rocket Soft Attack", T3,
                       units=[("mot_rocket_artillery_brigade", ["soft_attack"]),
                              ("motorized_rocket_brigade", ["soft_attack"])])],
             ]),
        dict(key="armor", icon="GFX_goal_generic_army_tanks",
             available=["has_completed_focus = KOR_plan_3"],
             cap_ko="기갑 개혁 완수", cap_en="Armour Reform Complete", cap_reward=["army_experience = 25"],
             cap_effects=[tech("armor_complete_armor", "기갑 개혁 완수", "Armour Reform Complete", 0.50,
                               units=[("category_tanks", ["armor_value"])]),
                          tech("armor_complete_mech", "기갑 개혁 완수", "Armour Reform Complete", 0.25,
                               units=[("mechanized", ["armor_value"])])],
             desc_ko="기갑 전력을 육성한다.", desc_en="Build up the armoured forces.",
             lines=[
                 [cost("td_cost", "구축전차 생산 비용 할인", "Tank Destroyer Cost", TD),
                  eq("td_hard_attack", "구축전차 대물 공격 강화", "Tank Destroyer Hard Attack", TD,
                     ["hard_attack", "ap_attack"])],
                 [cost("spg_cost", "자주포 생산 비용 할인", "Self-Propelled Gun Cost", SPG),
                  eq("spg_soft_attack", "자주포 대인 공격 강화", "Self-Propelled Gun Soft Attack", SPG, ["soft_attack"])],
                 [cost("ht_cost", "중전차 생산 비용 할인", "Heavy Tank Cost", ["heavy_tank_chassis"]),
                  eq("ht_breakthrough", "중전차 돌파·방어 강화", "Heavy Tank Breakthrough and Defense",
                     ["heavy_tank_chassis"], ["breakthrough", "defense"])],
                 [eq("tank_reliability", "전차 신뢰도 강화", "Tank Reliability", ["armor"], ["reliability"]),
                  eq("light_tank_speed", "경전차 속도 강화", "Light Tank Speed", ["light_tank_chassis"],
                     ["maximum_speed"])],
                 # 중대 연계 3종: 대안 A (전차 대대 전체 대인 공격, 설명만 중대와 연결)
                 [tech("flame_company_link", "중형화염방사중대 연계", "Flame Tank Company Doctrine", 0.05,
                       units=[("category_tanks", ["soft_attack"])],
                       desc_ko="기갑 공격 1", desc_en="Armoured Attack I"),
                  tech("recon_company_link", "경기갑수색중대 연계", "Armoured Recon Doctrine", 0.05,
                       units=[("category_tanks", ["soft_attack"])],
                       desc_ko="기갑 공격 2", desc_en="Armoured Attack II"),
                  tech("signal_company_link", "기갑통신중대 연계", "Armoured Signal Doctrine", 0.05,
                       units=[("category_tanks", ["soft_attack"])],
                       desc_ko="기갑 공격 3", desc_en="Armoured Attack III")],
             ]),
        dict(key="operations", icon="GFX_goal_generic_army_doctrines",
             available=["has_completed_focus = KOR_proclaim_unified_government"],
             cap_ko="육군 작전 체계 완성", cap_en="Army Operations Complete",
             cap_reward=["army_experience = 25"],
             cap_effects=[tech("operations_complete_slots", "육군 작전 체계 완성", "Army Operations Complete", 2,
                               country=["operative_slot"]),
                          tech("operations_complete", "육군 작전 체계 완성", "Army Operations Complete", 0.50,
                               country=["decryption_factor"]),
                          tech("operations_complete_width", "육군 작전 체계 완성", "Army Operations Complete", -0.15,
                               country=["combat_width_factor"])],
             desc_ko="지휘, 계획, 보안 체계를 하나의 작전 교리로 통합한다.",
             desc_en="Unify command, planning and security under one operational doctrine.",
             lines=[
                 [tech("operations_width", "작전 편제", "Operational Formations", -0.15,
                       country=["combat_width_factor"])],
                 [tech("operations_resilience", "지속 작전", "Sustained Operations", 0.15,
                       country=["army_strength_factor", "max_planning_factor", "army_org_factor"])],
                 [tech("operations_planning", "신속한 계획", "Rapid Planning", 0.30,
                       country=["planning_speed"])],
                 [tech("operations_retention", "계획 유지", "Planning Retention", -0.30,
                       country=["planning_decay_rate_factor"])],
                 [tech("operations_security", "작전 보안", "Operational Security", -45,
                       country=["army_intel_to_others"])],
             ]),
    ],
)

# ---------------------------------------------------------------------------
# 해군: 해군 재건 → 트랙 3개 → 해군 혁신
# ---------------------------------------------------------------------------

NAVY = dict(
    key="navy", title="해군 트리", filters=["FOCUS_FILTER_NAVY_XP"],
    root=dict(id="KOR_navy_rebuild", icon="GFX_goal_generic_build_navy",
              ko="해군 재건", en="Rebuild the Navy",
              desc_ko="삼면이 바다인 나라에 해군은 선택이 아니다.",
              desc_en="For a nation bordered by sea on three sides, a navy is no luxury.",
              reward=["navy_experience = 25"],
              available=["has_completed_focus = KOR_navy_supremacy"]),
    rebuild=None,
    innovation=dict(
        id="KOR_navy_innovation", icon="GFX_goal_generic_navy_doctrines_tactics",
        ko="해군 혁신", en="Naval Innovation",
        desc_ko="수상함, 잠수함, 해군 지원 전력이 모두 현대화되었다.",
        desc_en="Surface, submarine and support forces have all been modernised.",
        reward=["add_research_slot = 1", "navy_experience = 50",
                equipment_bonus("KOR_navy_innovation", ["ship_hull_light", "ship_hull_cruiser", "ship_hull_heavy", "ship_hull_carrier", "ship_hull_submarine"], 0.25, "max_strength")],
        effects=[tech("navy_innovation_org", "해군 혁신", "Naval Innovation", 0.25,
                      country=["navy_org_factor"])]),
    tracks=[
        dict(key="surface", icon="GFX_goal_generic_navy_cruiser",
             cap_ko="수상함대 정비 완수", cap_en="Surface Fleet Complete",
             cap_reward=["navy_experience = 25", equipment_bonus("KOR_navy_surface_complete", ["ship_hull_light", "ship_hull_cruiser", "ship_hull_heavy"], -0.15)],
             desc_ko="수상 전투함을 강화한다.", desc_en="Strengthen the surface combatants.",
             lines=[
                 [eq("dd_sub_attack", "구축함 대잠 공격", "Destroyer Anti-Submarine Attack", ["destroyer"],
                     ["sub_attack"], icon="GFX_goal_generic_navy_anti_submarine"),
                  cost("dd_cost", "구축함 생산 비용", "Destroyer Cost", ["destroyer"],
                       icon="GFX_goal_generic_navy_anti_submarine")],
                 [eq("cl_light_attack", "순양함 경공격", "Cruiser Light Attack", ["ship_hull_cruiser"], ["lg_attack"]),
                  eq("ca_armor", "순양함 장갑", "Cruiser Armor", ["ship_hull_cruiser"], ["armor_value"])],
                 [eq("bb_heavy_attack", "전함 중공격", "Battleship Heavy Attack", ["capital_ship"], ["hg_attack"],
                     icon="GFX_goal_generic_navy_battleship"),
                  cost("capital_cost", "주력함 생산 비용", "Capital Ship Cost", ["capital_ship"],
                       icon="GFX_goal_generic_navy_battleship")],
                 [eq("surface_torpedo", "수상함 어뢰", "Surface Ship Torpedoes", ["screen_ship"], ["torpedo_attack"]),
                  research("surface_research", "수상함 연구 단축", "Surface Ship Research",
                           ["dd_tech", "ca_tech", "bb_tech"])],
             ]),
        dict(key="submarine", icon="GFX_goal_generic_navy_submarine",
             cap_ko="잠수함대 정비 완수", cap_en="Submarine Fleet Complete",
             cap_reward=["navy_experience = 25", equipment_bonus("KOR_navy_submarine_complete", ["submarine"], -0.15)],
             desc_ko="잠수함 전력을 육성한다.", desc_en="Build up the submarine arm.",
             lines=[
                 [eq("sub_visibility", "잠수함 가시성 감소", "Submarine Visibility", ["submarine"], ["sub_visibility"],
                     values=COST3),
                  eq("sub_torpedo", "잠수함 어뢰 공격", "Submarine Torpedo Attack", ["submarine"], ["torpedo_attack"])],
                 [eq("sub_range", "잠수함 사거리", "Submarine Range", ["submarine"], ["naval_range"], values=[0.10]),
                  cost("sub_cost", "잠수함 생산 비용", "Submarine Cost", ["submarine"])],
                 [tech("convoy_raiding", "호송 습격 효율", "Convoy Raiding Efficiency", T3,
                       country=["convoy_raiding_efficiency_factor"]),
                  tech("wolfpack", "울프팩", "Wolfpack", 0.10, country=["navy_submarine_attack_factor"],
                       icon="GFX_goal_generic_wolf_pack"),
                  research("sub_research", "잠수함 연구 단축", "Submarine Research", ["ss_tech"])],
             ]),
        dict(key="support", icon="GFX_goal_generic_construct_naval_dockyard",
             cap_ko="해군 지원 정비 완수", cap_en="Naval Support Complete",
             cap_reward=["navy_experience = 25", equipment_bonus("KOR_navy_support_complete", ["convoy", "carrier"], -0.15)],
             desc_ko="기지, 기뢰, 상륙 전력을 정비한다. 삼면이 바다인 한반도에서 기뢰와 상륙은 필수다.",
             desc_en="Bases, mines and amphibious forces. On a peninsula, mines and landings are essential.",
             lines=[
                 [tech("naval_base_speed", "해군기지 건설 속도", "Naval Base Construction Speed", SPEED3,
                       country=["production_speed_naval_base_factor"]),
                  tech("ship_repair", "함선 수리 속도", "Ship Repair Speed", SPEED3, country=["repair_speed_factor"])],
                 [cost("convoy_cost", "호송선 생산 비용", "Convoy Cost", ["convoy"])],
                 [tech("mine_laying", "기뢰 부설", "Mine Laying", SPEED3, country=["mines_planting_by_fleets_factor"]),
                  tech("mine_sweeping", "소해", "Minesweeping", SPEED3, country=["mines_sweeping_by_fleets_factor"])],
                 [tech("invasion_speed", "상륙 작전 준비 단축", "Amphibious Preparation", [-0.10, -0.15, -0.25],
                       country=["invasion_preparation"], icon="GFX_goal_generic_amphibious_assault"),
                  tech("marine_attack", "해병 대대 공격", "Marine Attack", T3,
                       units=[("category_marines", ["soft_attack", "hard_attack"])],
                       icon="GFX_goal_generic_amphibious_assault")],
                 [tech("carrier_air", "항모 비행단", "Carrier Air Wings", 0.10, country=["navy_carrier_air_attack_factor"],
                       icon="GFX_goal_generic_navy_carrier"),
                  cost("carrier_cost", "항모 생산 비용", "Carrier Cost", ["carrier"], icon="GFX_goal_generic_navy_carrier")],
             ]),
    ],
)

# ---------------------------------------------------------------------------
# 공군: 공군 창설 → 트랙 3개 → 공군 혁신
# ---------------------------------------------------------------------------

AIR = dict(
    key="air", title="공군 트리", filters=["FOCUS_FILTER_AIR_XP"],
    root=dict(id="KOR_air_foundation", icon="GFX_goal_generic_build_airforce",
              ko="공군 창설", en="Found the Air Force",
              desc_ko="하늘을 지키지 못하는 나라는 땅도 지키지 못한다.",
              desc_en="A nation that cannot hold its skies cannot hold its land.",
              reward=["air_experience = 25"],
              available=["has_completed_focus = KOR_air_supremacy"]),
    rebuild=None,
    innovation=dict(
        id="KOR_air_innovation", icon="GFX_goal_generic_air_doctrine",
        ko="공군 혁신", en="Air Force Innovation",
        desc_ko="제공, 폭격, 항공 지원 전력이 모두 현대화되었다.",
        desc_en="Air superiority, bombing and support forces have all been modernised.",
        reward=["add_research_slot = 1", "air_experience = 50"]),
    tracks=[
        dict(key="superiority", icon="GFX_goal_generic_air_fighter",
             cap_ko="제공권 확보 완수", cap_en="Air Superiority Complete",
             cap_reward=["air_experience = 25", equipment_bonus("KOR_air_superiority_complete", ["fighter"], -0.15)],
             desc_ko="전투기 전력을 강화한다.", desc_en="Strengthen the fighter force.",
             lines=[
                 [eq("fighter_attack", "전투기 공격", "Fighter Attack", ["fighter"], ["air_attack"]),
                  eq("fighter_agility", "전투기 기동성", "Fighter Agility", ["fighter"], ["air_agility"])],
                 [cost("fighter_cost", "전투기 생산 비용", "Fighter Cost", ["fighter"],
                       icon="GFX_goal_generic_air_production"),
                  research("fighter_research", "전투기 연구 단축", "Fighter Research", ["light_fighter"],
                           icon="GFX_goal_generic_air_production")],
                 [tech("intercept", "요격 임무 효율", "Interception Efficiency", T3,
                       country=["air_intercept_efficiency"], icon="GFX_goal_generic_air_fighter2"),
                  tech("ace_chance", "에이스 발생 확률", "Ace Generation", 0.25,
                       country=["air_ace_generation_chance_factor"], icon="GFX_goal_generic_air_fighter2"),
                  tech("superiority_efficiency", "영공 우세 효율", "Air Superiority Efficiency", T3,
                       country=["air_superiority_efficiency"], icon="GFX_goal_generic_air_fighter2")],
             ]),
        dict(key="bombing", icon="GFX_goal_generic_air_bomber",
             cap_ko="폭격 전력 완수", cap_en="Bomber Force Complete",
             cap_reward=["air_experience = 25", equipment_bonus("KOR_air_bombing_complete", ["cas", "tactical_bomber", "strategic_bomber", "naval_bomber"], -0.15)],
             desc_ko="폭격기와 근접항공지원기를 강화한다.", desc_en="Strengthen bombers and close air support.",
             lines=[
                 [eq("cas_attack", "근접항공지원기 지상 공격", "CAS Ground Attack", ["cas"], ["air_ground_attack"]),
                  cost("cas_cost", "근접항공지원기 생산 비용", "CAS Cost", ["cas"])],
                 [eq("tac_bombing", "전술폭격기 폭격", "Tactical Bomber Bombing", ["tactical_bomber"], ["air_bombing"]),
                  tech("strategic_bombing", "전략폭격 효율", "Strategic Bombing Efficiency", T3,
                       country=["air_strategic_bomber_bombing_factor"])],
                 [eq("naval_bombing", "해상폭격", "Naval Bombing", ["naval_bomber"], ["naval_strike_attack"],
                     icon="GFX_goal_generic_air_naval_bomber"),
                  eq("bomber_defence", "폭격기 방어", "Bomber Defense", ["tactical_bomber", "strategic_bomber"],
                     ["air_defence"]),
                  research("bomber_research", "폭격기 연구 단축", "Bomber Research",
                           ["tactical_bomber", "cas_bomber", "naval_bomber"])],
             ]),
        dict(key="support", icon="GFX_goal_generic_air_doctrine",
             cap_ko="항공 지원 완수", cap_en="Air Support Complete",
             cap_reward=["air_experience = 25", equipment_bonus("KOR_air_support_complete", ["medium_plane_scout_plane_airframe", "transport_plane_equipment"], -0.15)],
             desc_ko="비행장, 레이더, 조종사 훈련을 정비한다.", desc_en="Airfields, radar and pilot training.",
             lines=[
                 [tech("air_base_speed", "비행장 건설 속도", "Air Base Construction Speed", SPEED3,
                       country=["production_speed_air_base_factor"], icon="GFX_goal_generic_construction"),
                  tech("radar_speed", "레이더 건설 속도", "Radar Construction Speed", SPEED3,
                       country=["production_speed_radar_station_factor"], icon="GFX_goal_generic_radar")],
                 [tech("air_experience", "공군 경험치 획득", "Air Experience Gain", SPEED3,
                       country=["experience_gain_air_factor"]),
                  tech("air_weather", "기상 페널티 감소", "Weather Penalty", [-0.05, -0.08, -0.12],
                       country=["air_weather_penalty"])],
                 [tech("air_accidents", "항공 사고율 감소", "Air Accidents", [-0.10, -0.15, -0.25],
                       country=["air_accidents_factor"]),
                  tech("paratroopers", "공수부대", "Paratroopers", 0.10,
                       units=[("category_paratroopers", ["soft_attack", "defense"])],
                       icon="GFX_goal_generic_special_forces")],
             ]),
    ],
)

TREES = [ARMY, NAVY, AIR]
