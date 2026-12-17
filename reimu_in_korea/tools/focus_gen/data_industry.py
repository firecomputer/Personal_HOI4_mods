"""산업 트리 입력 데이터 (설계서 1장, 7.1)."""

# 도 표. 순서 = 트리 세로줄 순서.
STATES = [
    # --- 남쪽 9개 도 ---
    dict(key="gyeonggi", name="경기", name_en="Gyeonggi", state_id=525, region="south", coastal=True,
         is_capital=True, ai_weight=1.2,
         flavor="한강 하류의 공업 지대이자 수도 서울을 품은 땅이다.",
         flavor_en="The industrial lower Han valley, home to the capital Seoul."),
    dict(key="gangwon", name="강원", name_en="Gangwon", state_id=1029, region="south", coastal=True,
         ai_weight=1.0,
         flavor="태백산맥의 험준한 산줄기 아래 광산이 잠들어 있다.",
         flavor_en="Mines lie beneath the rugged ridges of the Taebaek mountains."),
    dict(key="chungbuk", name="충북", name_en="North Chungcheong", state_id=1086, region="south", coastal=False,
         ai_weight=1.0,
         flavor="바다가 없는 한반도의 한가운데, 남북을 잇는 길목이다.",
         flavor_en="The landlocked heart of the peninsula, linking north and south."),
    dict(key="chungnam", name="충남", name_en="South Chungcheong", state_id=1031, region="south", coastal=True,
         ai_weight=1.0,
         flavor="너른 내포평야와 서해의 포구가 어우러진 곳이다.",
         flavor_en="Wide plains meet the harbours of the Yellow Sea."),
    dict(key="jeonbuk", name="전북", name_en="North Jeolla", state_id=1087, region="south", coastal=True,
         ai_weight=1.0,
         flavor="호남평야의 곡창과 군산항이 있는 땅이다.",
         flavor_en="The granary of the Honam plain and the port of Gunsan."),
    dict(key="jeonnam", name="전남", name_en="South Jeolla", state_id=1088, region="south", coastal=True,
         ai_weight=1.0,
         flavor="수많은 섬과 포구가 남해를 수놓는다.",
         flavor_en="Countless islands and harbours dot the southern sea."),
    dict(key="gyeongbuk", name="경북", name_en="North Gyeongsang", state_id=1090, region="south", coastal=True,
         ai_weight=1.0,
         flavor="낙동강 상류의 분지와 동해안 포항이 자리한다.",
         flavor_en="The basins of the upper Nakdong and the east-coast port of Pohang."),
    dict(key="gyeongnam", name="경남", name_en="South Gyeongsang", state_id=1030, region="south", coastal=True,
         ai_weight=1.1,
         flavor="부산항은 대한민국의 관문이다.",
         flavor_en="The port of Busan is the gateway to the Republic."),
    dict(key="jeju", name="제주", name_en="Jeju", state_id=1089, region="south", coastal=True,
         ai_weight=0.8,
         flavor="남해 끝의 화산섬이다.",
         flavor_en="A volcanic island at the southern edge of the sea."),
    # --- 북쪽 9개 도 (항상 표시, 소유 시에만 선택 가능) ---
    dict(key="gyeonggi_north", name="북경기", name_en="North Gyeonggi", state_id=1091, region="north", coastal=True,
         ai_weight=0.9,
         flavor="개성을 중심으로 한 한강 북쪽의 관문이다.",
         flavor_en="The northern Han River gateway centered on Kaesong."),
    dict(key="hwanghae", name="황해", name_en="Hwanghae", state_id=1084, region="north", coastal=True,
         ai_weight=1.0,
         flavor="재령평야와 철광산을 품은 서해안의 땅이다.",
         flavor_en="A western coastal land of plains and iron mines."),
    dict(key="pyeongnam", name="평남", name_en="South Pyeongan", state_id=527, region="north", coastal=True,
         ai_weight=1.1,
         flavor="대동강의 평양은 북부 공업의 중심이다.",
         flavor_en="Pyongyang on the Taedong is the heart of northern industry."),
    dict(key="pyeongbuk", name="평북", name_en="North Pyeongan", state_id=1083, region="north", coastal=True,
         ai_weight=1.0,
         flavor="압록강 너머로 대륙과 마주한다.",
         flavor_en="It faces the continent across the Yalu."),
    dict(key="jagang", name="자강", name_en="Jagang", state_id=1092, region="north", coastal=False,
         ai_weight=0.9,
         flavor="압록강 상류의 산지와 강계의 산업 기반이 있다.",
         flavor_en="Upper Yalu mountains and the industrial base around Kanggye."),
    dict(key="hamnam", name="함남", name_en="South Hamgyong", state_id=1028, region="north", coastal=True,
         ai_weight=1.0,
         flavor="흥남의 화학 공업과 개마고원의 수력이 있다.",
         flavor_en="The chemical works of Hungnam and the hydropower of the Kaema plateau."),
    dict(key="ryanggang", name="양강", name_en="Ryanggang", state_id=1093, region="north", coastal=False,
         ai_weight=0.9,
         flavor="혜산과 삼지연을 잇는 고원 지대이다.",
         flavor_en="The highlands linking Hyesan and Samjiyon."),
    dict(key="hambuk", name="함북", name_en="North Hamgyong", state_id=1082, region="north", coastal=True,
         ai_weight=1.0,
         flavor="무산의 철광과 청진의 제철소가 있는 북쪽 끝이다.",
         flavor_en="The far north, with the iron of Musan and the steelworks of Chongjin."),
    dict(key="gangwon_north", name="강원(북)", name_en="North Gangwon", state_id=1085, region="north", coastal=True,
         ai_weight=0.9,
         flavor="분단선 너머의 강원 땅이다.",
         flavor_en="The part of Gangwon beyond the dividing line."),
]

# 도별 자원 중점이 제공하는 자원 (18개 도 공통).
RESOURCES = [
    ("steel", 10),
    ("aluminium", 5),
    ("tungsten", 4),
    ("chromium", 5),
    ("rubber", 1),
    ("oil", 2),
    ("coal", 10),
]

# 계획 해금에 필요한 치안 확보 도 수 (N값). 3차는 18개 도 전부 = 통일 이후에만 가능.
PLAN_GATES = {2: 4, 3: 18}

# 2차 계획 추가 조건: 통일정부 선포 (정치 조각이라 선 대신 available로 건다)
PLAN_2_EXTRA = "has_completed_focus = KOR_proclaim_unified_government"

# 2·3차 계획이 각각 누적해서 주는 부담 (modifier, 값, 한국어, 영어)
PLAN_TRADEOFF = [
    ("consumer_goods_factor", 0.05, "소비재 공장", "Consumer goods factories"),
    ("production_speed_buildings_factor", 0.05, "건설 속도", "Construction speed"),
    ("industrial_capacity_factory", -0.05, "공장 생산량", "Factory output"),
]

# 미성숙 경제 국민정신 교체 (3차 완수 → 4차)
PLAN_4_DATE = "1945.1.1"

# 국가 척추 (key, modifier, 값, 한국어, 영어, 아이콘). modifier None = 특수 처리(괴뢰국 흡수)
SPINE_EFFICIENCY = [
    ("eff_factory_output", "industrial_capacity_factory", 0.10, "공장 생산량", "Factory Output",
     "GFX_goal_generic_production"),
    ("eff_max_efficiency", "production_factory_max_efficiency_factor", 0.10, "최대 생산 효율", "Max Production Efficiency",
     "GFX_goal_generic_production2"),
    ("eff_efficiency_gain", "production_factory_efficiency_gain_factor", 0.10, "생산 효율 성장", "Production Efficiency Growth",
     "GFX_goal_generic_production2"),
    ("eff_start_efficiency", "production_factory_start_efficiency_factor", 0.10, "기본 생산 효율", "Base Production Efficiency",
     "GFX_goal_generic_production"),
    ("eff_line_change", "line_change_production_efficiency_factor", 0.15, "생산 효율 유지", "Production Efficiency Retention",
     "GFX_goal_generic_production2"),
    ("eff_local_resources", "local_resources_factor", 0.15, "자원 채굴 효율", "Resource Extraction Efficiency",
     "GFX_goal_generic_oil_refinery"),
    ("eff_lack_of_resource", "production_lack_of_resource_penalty_factor", -0.25, "자원 부족 불이익", "Resource Shortage Penalty",
     "GFX_goal_generic_trade"),
]

SPINE_CONSTRUCTION = [
    ("con_buildings", "production_speed_buildings_factor", 0.10, "건설 속도", "Construction Speed",
     "GFX_goal_generic_construction2"),
    ("con_arms_factory", "production_speed_arms_factory_factor", 0.15, "군수공장 건설 속도", "Military Factory Construction Speed",
     "GFX_goal_generic_construct_mil_factory"),
    ("con_industrial_complex", "production_speed_industrial_complex_factor", 0.15, "민간공장 건설 속도", "Civilian Factory Construction Speed",
     "GFX_goal_generic_construct_civ_factory"),
    ("puppet_absorption", None, None, "괴뢰국 경제 흡수", "Subject Economic Integration",
     "GFX_goal_generic_military_sphere"),
    ("con_supply_node", "production_speed_supply_node_factor", 0.25, "보급 중심지 건설 속도", "Supply Hub Construction Speed",
     "GFX_goal_generic_construct_infrastructure"),
    ("con_synthetic_refinery", "fuel_gain_factor_from_states", 0.50, "정제소 연료 생산", "Refinery Fuel Output",
     "GFX_goal_generic_oil_refinery"),
    ("con_facility", "production_speed_facility_factor", 0.25, "특별 프로젝트 시설 건설 속도", "Special Project Facility Construction Speed",
     "GFX_goal_generic_secret_weapon"),
]

# 척추 중점의 추가 보상 (key → (효과, 툴팁 한국어, 툴팁 영어)). 모디파이어로 표현할 수 없는 효과.
SPINE_EXTRA = {
    "con_synthetic_refinery": (
        "modify_building_resources = { building = synthetic_refinery resource = rubber amount = 5 }",
        "합성 정제소 하나당 §Y고무§! 생산 §G+5§!",
        "Each synthetic refinery produces §G+5§! §Yrubber§!"),
}
