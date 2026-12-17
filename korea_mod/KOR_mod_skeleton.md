# 분단 한국 1936 — 모드 골격

> `descriptor.mod`: name "분단 한국 1936", version 0.1.0, supported_version 1.16.*
> 이 문서는 **현재 코드 기준** 구조 설명서다. 기획 의도는 `KOR_military_industry_design.md` 참고.
> 기준 시점: 2026-09-24, `validate.py` 결과 중점 253개 / 좌표 x 0~113, y 0~17 / 숨김 기술 36개 / 오류 0건

---

## 1. 디렉터리 구조와 소유권

"생성" = `tools/focus_gen/gen.py`가 매번 덮어씀. 직접 수정하면 다음 실행 때 사라진다.
"수작업" = 사람이 직접 관리.

```
korea_mod/
├─ descriptor.mod                                   수작업
├─ KOR_military_industry_design.md                  기획서 (산업·군사)
├─ KOR_mod_skeleton.md                              이 문서
│
├─ tools/focus_gen/                                 ── 중점 생성·병합 파이프라인
│  ├─ gen.py                   생성기 + 병합기
│  ├─ validate.py              바닐라 키 대조 검증기 (읽기 전용)
│  ├─ data_industry.py         산업 입력 데이터 (도 표, 척추, 자원, 계획 게이트)
│  ├─ data_military.py         군사 입력 데이터 (육군·해군·공군 트리 정의)
│  └─ parts/
│     ├─ political.txt         수작업   정치 트리 조각 (35개)
│     ├─ industry.txt          생성     산업 조각 (123개)
│     ├─ army.txt              생성     육군 조각 (41개)
│     ├─ navy.txt              생성     해군 조각 (29개)
│     └─ air.txt               생성     공군 조각 (25개)
│
├─ common/
│  ├─ national_focus/
│  │  ├─ KOR_focus.txt         생성     병합본 단일 focus_tree (korea_focus)
│  │  └─ KPR_focus.txt         수작업   북한 트리 (kpr_focus)
│  ├─ ideas/KOR_ideas.txt      수작업   KOR·KPR 국민정신 전부 + 일본 시나리오 정신(JAP_KOR_rapid_training)
│  ├─ dynamic_modifiers/KOR_dynamic_modifiers.txt   생성
│  ├─ scripted_effects/KOR_focus_effects.txt        생성
│  ├─ on_actions/KOR_on_actions.txt                 생성  ← 사사오입 월간 효과, on_startup 일본·만주국 강화 포함
│  ├─ technologies/KOR_focus_techs.txt              생성  숨김 기술 36개
│  ├─ decisions/KPR_decisions.txt, categories/KPR_categories.txt   수작업
│  ├─ decisions/KOR_decisions.txt, categories/KOR_categories.txt   생성  통일 후 결정 31개
│  ├─ characters/KOR_leaders.txt                    수작업  이승만, 김구
│  ├─ characters/KOR_advisors.txt                   수작업  통일 후 밈 참모 16명
│  ├─ country_leader/KOR_traits.txt                 수작업  최종 선택 2종 + 추대 지휘력 2종 + 밈 정치 고문 3종
│  ├─ ai_strategy/KOR_ai.txt                        수작업  KOR의 대 KPR conquer / front_control
│  ├─ country_tags/KPR_countries.txt                수작업  KPR 태그 신설
│  └─ countries/Korea.txt, North Korea.txt, colors.txt              수작업
│
├─ events/KOR_political.txt                         수작업  kor_pol.1/2/10/11/12/20
├─ history/
│  ├─ countries/KOR - Korea.txt, KPR - North Korea.txt
│  ├─ states/  (15개 도 + 525, 527)                  전부 megalopolis
│  └─ units/KOR_1936.txt, KPR_1936.txt
├─ localisation/{english,korean}/
│  ├─ KOR_political_l_*.yml                         수작업
│  └─ KOR_focus_{industry,army,navy,air}_l_*.yml    생성 (UTF-8 BOM)
├─ interface/KOR_characters.gfx                     수작업  초상화 스프라이트
├─ gfx/flags, gfx/leaders                           국기·초상화
└─ map/buildings.txt                                건물 좌표 (분할 스테이트용)
```

---

## 2. 생성·병합 파이프라인 (`gen.py`)

### 2.1 실행 흐름

```
python3 tools/focus_gen/gen.py      # 모드 루트 어디서든 실행 가능
python3 tools/focus_gen/validate.py # 생성 후 검증, 오류 있으면 exit 1
```

```
data_industry.py ──► build_industry() ──► parts/industry.txt ─┐
data_military.py ──► build_military_tree() ×3                 │
                       ├─► parts/army.txt ────────────────────┤
                       ├─► parts/navy.txt ────────────────────┤  병합 (indent 1 + 헤더)
                       └─► parts/air.txt ─────────────────────┤ ─► common/national_focus/KOR_focus.txt
parts/political.txt (수작업) ─────────────────────────────────┘
                     └─► write_support() ─► dynamic_modifiers / scripted_effects / on_actions / technologies
                     └─► write_decisions() ─► common/decisions/KOR_decisions.txt, categories/KOR_categories.txt
                     └─► write_loc()     ─► localisation/{english,korean}/KOR_focus_*_l_*.yml
```

`main()` 순서:
1. 산업 트리 생성 → `parts/industry.txt`
2. `TREES = [ARMY, NAVY, AIR]` 순서로 군사 트리 생성. x 시작점은 `INDUSTRY_X`, 트리마다 `width - 1 + TREE_GAP`만큼 오른쪽으로 이동
3. **병합**: `political → industry → army → navy → air` 순서로 조각을 읽어 탭 1칸 들여쓰기 후 `focus_tree = { id = korea_focus ... }` 안에 이어 붙임
4. 부속 파일(`write_support`), 통일 후 결정(`write_decisions`), 로컬라이제이션(`write_loc`) 출력. 결정 로컬은 `KOR_focus_industry_l_*.yml`에 들어간다
5. 트리별 중점 수와 숨김 기술 수 출력

### 2.2 병합본 헤더 (고정값)

| 항목 | 값 |
|---|---|
| `id` | `korea_focus` |
| `country` | `tag = KOR`이면 +10 |
| `default` | `no` |
| `continuous_focus_position` | `{ x = 50 y = 6000 }` (`CONTINUOUS_POS`) |
| `initial_show_position` | `KOR_dissolve_banmin` |

### 2.3 핵심 클래스·함수

| 이름 | 역할 |
|---|---|
| `Loc` | ko/en 사전 쌍. `add(key, ko, en)` |
| `Focus` | 중점 하나. `prereqs`는 리스트의 리스트(안쪽 = OR). `rel=(anchor_id, ax, ay)`면 상대좌표로 렌더 |
| `render_part()` | 조각 파일 헤더("생성기 출력 - 직접 수정 금지") + 중점 나열 |
| `build_industry()` | 척추(계획 3 + 효율 7 + 건설 7) + 도별 세로줄 |
| `build_state()` | 도 하나의 세로줄 (secure → civ/mil/res → dock/dev → research) |
| `Gen.effect()` | 군사 항목 `kind`별 보상 코드 생성 (`eq` / `tech` / `research`) |
| `Gen.puppet_reward()` | 괴뢰국 흡수 보상 (플래그 + 동적 모디파이어) |
| `expand_line()` | 단계(values 리스트)를 **중점 하나로 합산**. I/II/III 분리 안 함 |
| `build_military_tree()` | 트랙 열 배치 → 줄별 체인 → 트랙 완료(cap) → 재건(OR) → 혁신(AND) |
| `write_support()` | 동적 모디파이어·스크립트 효과·on_actions·숨김 기술 파일 + 공용 툴팁 로컬 |
| `write_loc()` | `l_english` / `l_korean` yml, BOM 포함, `"`·개행 이스케이프 |

### 2.4 레이아웃 상수

| 상수 | 값 | 의미 |
|---|---|---|
| `XS` | 2 | 같은 줄 이웃 간격 (1이면 이름표 겹침, validate가 검사) |
| `INDUSTRY_X` | 7 | 산업·군사 영역 시작 x (정치는 x 0~6) |
| `STATE_W` | 6 | 도 세로줄 폭 (자식 3칸) |
| `SPINE_SLOTS` | 9 | 척추 가로 칸, 가운데 칸 = 계획 중점 |
| `MILITARY_Y` | 7 | 군사 트리 시작 y (산업은 y 0~5) |
| `TRACK_GAP` / `TREE_GAP` | 3 / 4 | 트랙 사이 / 트리 사이 간격 |
| `COST_REGION` / `COST_SPINE` | 2 / 5 | 14일 / 35일 |

### 2.5 전체 좌표 평면

```
x:  0 ─ 6 │ 7 ──────────────── 산업·군사 ─────────────────────────────── 113
y 0       │ [남쪽 9도 세로줄 x7~]  [척추 17칸]  [북쪽 6도 세로줄]
  …  정치 │      계획1(y0) / 도 치안(y1) / 민간·군수·자원(y2)
  5       │      계획2(y2)·효율7(y3) / 조선·발전(y3) / 계획3(y4)·건설7+3차 완수(y5) / 연구(y4)
  6       │      4차 계획(y6, 척추 가운데 칸)
  7       │ [육군 4트랙]          [해군: 재건 → 3트랙]      [공군: 창설 → 3트랙]
  …       │   트랙 완료 → 육군 재건 → 육군 혁신        각 트랙 완료 → 혁신
 16  정치 │
 17  정치 │  최종 선택 (국부 / 임시정부의 계승자)
```

---

## 3. 정치 트리 (수작업, `parts/political.txt`, 35개)

```
 [KOR_dissolve_banmin]  ✕  [KOR_keep_banmin] ──► kor_pol.1 ──► 내전 (KPR_annex_south 결정 개방)
        │ (140일)
 recruit_police ─ constitution ─┬─ general_election ─ womens_suffrage ─┐
                                └─ suppress_skwp ─ rhee_propaganda ────┴─ land_reform
                                                                           │
 ── 한국전쟁 압축 7개 ──  wartime_cabinet ─┬─ state_of_emergency ─ total_mobilization ─┐
                                           └─ appeal_to_the_free_world ─ request_arms_aid ┴─ march_north
                                                                                              │
                                                     proclaim_unified_government (KPR 항복 → annex_country)
                                                                    ┌─────────┴─────────┐
                                                             acclaim_rhee   ✕   acclaim_kim_gu   ← 시작 디버프 잔재 해제
                                                                    └──── (OR) ────────┘
      ┌────────────────────┬────────────────────┬────────────────────┐   각 갈래 첫 중점: 정치력 100 소모
 foreign_policy       sasaoip_amendment      army_supremacy      industrial_program
 conquer_japan        religious_freedom      navy_supremacy      resource_mobilization
 heir_of_gwanggaeto   cultural_power         air_supremacy       production_miracle
 heir_of_muryeong     heirs_of_sejong                            construction_revolution
      └────────────── 네 갈래 마지막 중점 중 하나 (OR) ─────────────────┘
               father_of_the_nation   ✕   heir_of_provisional_government     (1942.1.1 이후)
```

**통일 이후 쿨다운**: `acclaim_*`부터 최종 선택까지 통일 이후 정치 중점 19개는 완료 시
`set_country_flag = { flag = KOR_political_cooldown days = 90 value = 1 }`, `available`에 `NOT = { has_country_flag = KOR_political_cooldown }`.
툴팁 `KOR_political_cooldown_tt`.

| 구간 | 규칙 |
|---|---|
| 한국전쟁 6개 (`wartime_cabinet`~`march_north`) | 시작 디버프를 해제하지 않음. 버프는 전부 `add_timed_idea` 1024일. 병력 `add_manpower` 75,000 / 125,000 |
| `proclaim_unified_government` | `available`: KPR 항복(`has_capitulated`) 또는 KPR 소멸. 보상: `annex_country = { target = KPR transfer_troops = no }`, 전시 한시 정신 11종 제거, 밈 참모 16명 고용 가능, 통일 후 결정 해금 (3.2) |
| `acclaim_rhee` / `acclaim_kim_gu` | `KOR_police_4`, `KOR_skwp_4`, `KOR_neglect_3`, `KOR_ruined_industry_2` 해제 (`KOR_starting_debuffs_end_tt`). 이승만 `KOR_rhee_first_president_trait`(지휘력 획득 +30%, 최대 지휘력 +10) / 김구 `KOR_kim_gu_baekbeom_trait`(지휘력 획득 +5%, 최대 지휘력 +50) |
| 외교 갈래 | 외교 규칙 해제 + `KOR_diplomatic_freedom_spirit` → 대일 `annex_everything` + `KOR_anti_japanese_strategy_spirit` → 만주 핵심주(745, 717, 716, 328) → 규슈 핵심주(528, 1018). 광개토·무령이 `KOR_overextended_rule`(저항 목표 +50%, 순응 증가 -8%) 부여 |
| 사사오입 갈래 | `KOR_sasaoip_spirit`: 드리프트 + 공세·방어 전쟁 안정도 불이익 +20%. `stability_weekly`·`war_support_weekly` +0.125% (매일/매월 방식은 적용 안 됨). `heirs_of_sejong` 연구 +10%, 특프 +10% |
| 산업 갈래 | 연구 슬롯 없음. 중점마다 오프맵 민간 7·군수 7·조선 1 (합계 60). 생산의 기적: 공장·조선 +15%, 건설 혁명: 건설 +15% |
| 최종 선택 | 선행 = `heir_of_muryeong` / `heirs_of_sejong` / `air_supremacy` / `construction_revolution` 중 하나(OR), `date > 1942.1.1`, 상호 배타 |

| 최종 선택 | 지도자 조건 | 특성 (`common/country_leader/KOR_traits.txt`) |
|---|---|---|
| `KOR_father_of_the_nation` 국부 | `kor_korea_mod_syngman_rhee` | 월간 인구 +25%, 징병 +2%, 징병 계수 +10%, 공장 -5%, 건설 -5%, `factory_energy_consumption` -25%, 순응 증가 +2% |
| `KOR_heir_of_provisional_government` 임시정부의 계승자 | `KOR_Gu_Kim` | 공장 +5%, 소비재 -5%, 공산·중립·파시 드리프트 -0.04, 민주 +0.04, 정당 지지율 안정도 +10%, 육군 공격 +5%, 저항 목표 -50% |

인력 규칙: 정치 중점이 주는 `monthly_population`은 절반, 그 밖의 인력 모디파이어(`conscription`, `conscription_factor`, `weekly_manpower`)는 75% 삭감.

정치 조각 전체 합계 계약 (validate 검사): 연구 슬롯 0, 오프맵 공장·조선소 +60

### 3.1 시작 디버프 (history `add_ideas`)와 해제 위치

| 디버프 | 단계 | 해제 |
|---|---|---|
| `KOR_banmin` 반민특위 | 1 | `KOR_dissolve_banmin` |
| `KOR_police_1~4` 친일경찰 | 레벨형 | 정치 초반 1→4, 4는 통일 후 지도자 추대 |
| `KOR_skwp_1~4` 남로당 | 레벨형 | 정치 초반 1→4, 4는 통일 후 지도자 추대 |
| `KOR_neglect_1~3` 국제사회 외면 | 레벨형 | 선거·여성 선거권 1→3, 3은 통일 후 지도자 추대 |
| `KOR_ruined_industry_1~2` 파괴된 산업 | 레벨형 | 토지개혁(1→2), 2는 통일 후 지도자 추대 |
| `KOR_incompetent_army` 무능한 군대 | 1 | 공격 -5%. `KOR_army_rebuild` → `KOR_competent_army` |
| `KOR_immature_economy` 미성숙한 경제 | 3단계 | `KOR_plan_3_complete` → `_2`, `KOR_plan_4` → `KOR_mature_economy` (4.3 참고) |

### 3.2 정치력 소모처

| 항목 | 위치 | 내용 |
|---|---|---|
| 빨치산 토벌 `kor_pol.20` | `events/KOR_political.txt`, 예약은 gen.py `STARTUP_EVENTS` | 시작 35일 후부터 35일마다: 정치력 -30, 안정도 -1%, 전쟁지지도 -1%. `KOR_police_recruited` 또는 `KOR_banmin_kept` 플래그가 생기면 중단 |
| 민주주의 정착 `KOR_promote_democracy` | 생성 결정 (카테고리 `KOR_postwar_politics`) | 정치력 50, 민주주의 지지도 +1%, 무한 반복, 지지도 90% 이상이면 불가 |
| `KOR_rc_<도>` ×15 | 생성 결정 (`KOR_research_centers`) | 정치력 50 + 지휘력 15, 도마다 1회. 연구 속도 +1%, 특프 속도 +1% |
| `KOR_saemaul_<도>` ×15 | 생성 결정 (`KOR_saemaul_movement`) | 정치력 50 + 지휘력 15, 도마다 1회. 최대 생산 효율 +1%, 생산 효율 성장 +1%, 공장 생산량 +1% |

도별 결정 조건: `visible` = 통일정부 선포, `available` = 통일정부 선포 + 해당 도 `secure` 중점.
횟수는 변수 `KOR_research_center_count` / `KOR_saemaul_count` → scripted effect `KOR_refresh_regional_programs` → 동적 모디파이어 `KOR_regional_programs`.

### 3.3 밈 참모단 (`common/characters/KOR_advisors.txt`)

모두 `allowed = { original_tag = KOR }`, `available` = 통일정부 선포. 게임 시작 시 국가 history에서 등록하고 중점 완료 후 고용 가능해진다.
바닐라 기본 참모(`history/general/generic_advisors.txt`)는 그대로 남는다. 기본 참모 생성은 `communist_revolutionary` / `democratic_reformer` / `fascist_demagogue` / `head_of_intelligence` 네 특성만 검사하므로 밈 참모는 이 넷을 쓰지 않는다 (validate 검사).

| 슬롯 | 이름 | 특성 | 본뜬 인물 |
|---|---|---|---|
| 정치 고문 (150) | 김벽돌 | `KOR_meme_nogada_trait` 국가 생산 총감독: 공장·조선소 생산량 +5%, 소비재 -10%, 생산 효율 성장 +3% | (자체) |
| 정치 고문 (150) | 이기관 | `KOR_meme_railfan_trait` 철도 행정가: 철도·보급 중심지 건설 +50%, 연료 +25%, 보급 소비 -10%, 민주주의 지지도 +0.05/일 | 카가노비치 |
| 정치 고문 (150) | 박성실 | `KOR_meme_godsaeng_trait` 국민적 명망가: 안정도 +25%, 전쟁지지도 +20%, 정치력 +15% | 칼리닌 |
| 최고사령부 | 황근출 | `army_commando_2` | (사용자 예시) |
| 최고사령부 | 김공수 | `air_airborne_2` | 지가레프 |
| 최고사령부 (200) | 최무한 | `army_armored_3` | 로코솝스키 |
| 최고사령부 | 이존버 | `army_regrouping_2` | 바실렙스키 |
| 최고사령부 | 박위장 | `army_concealment_2` | 코네프 |
| 최고사령부 | 나지원 | `air_close_air_support_2` | 후댜코프 |
| 이론가 | 차돌격 | `mass_assault_expert` (대규모 돌격 통달 +15%) | |
| 이론가 | 신포대 | `superior_firepower_expert` | |
| 이론가 | 한칼퇴 | `mobile_warfare_expert` | |
| 육군 장교단 | 강유격 | `army_chief_reform_2` | 티모셴코 |
| 육군 장교단 | 오행군 | `army_chief_maneuver_2` | 블류헤르 |
| 해군 장교단 | 박갑판 | `navy_chief_reform_2` | 쿠즈네초프 |
| 해군 장교단 | 이결전 | `navy_chief_decisive_battle_2` | 유마셰프 |

비용은 표기 없으면 100. 초상화는 바닐라 아시아 일반 초상화. 이름에는 별명을 붙이지 않고, 직함은 특성 이름(바닐라 또는 바닐라식 전용 특성)으로 표시된다.

---

## 4. 산업 트리 (생성, 123개)

입력: `data_industry.py`

| 데이터 | 내용 |
|---|---|
| `STATES` | 15개 도 dict (`key`, `name`, `name_en`, `state_id`, `region`, `coastal`, `is_capital`, `ai_weight`, `flavor`, `flavor_en`). 순서 = 세로줄 순서 |
| `RESOURCES` | 도별 자원 중점 공통: steel 10, aluminium 5, tungsten 4, chromium 5, rubber 1, oil 2, coal 10 (석탄 합계 150 = 가동 공장 수의 실질 상한) |
| `PLAN_GATES` | `{2: 4, 3: 15}` — 2·3차 계획에 필요한 치안 확보 도 수. 3차는 15개 도 전부 |
| `PLAN_2_EXTRA` | 2차 계획 추가 조건 `has_completed_focus = KOR_proclaim_unified_government` |
| `PLAN_TRADEOFF` | 2·3차 계획마다 누적되는 부담: 소비재 +5%, 건설 속도 +5%, 공장 생산량 -5% |
| `PLAN_4_DATE` | 4차 계획 날짜 조건 `1945.1.1` |
| `SPINE_EFFICIENCY` | 2차 뒤 생산 효율 7종 (key, modifier, value, ko, en, icon) |
| `SPINE_CONSTRUCTION` | 3차 뒤 7종. `modifier=None`이면 괴뢰국 흡수 |
| `SPINE_EXTRA` | 척추 중점의 추가 효과 (모디파이어로 못 쓰는 것). 현재 정제소 고무 +5 |

### 4.1 도 표

| 남쪽 | state_id | | 북쪽 | state_id |
|---|---|---|---|---|
| 경기 (수도, 1.5배) | 525 | | 황해 | 1084 |
| 강원 | 1029 | | 평남 | 527 |
| 충북 (내륙, 조선소 없음) | 1086 | | 평북 | 1083 |
| 충남 | 1031 | | 함남 | 1028 |
| 전북 | 1087 | | 함북 | 1082 |
| 전남 | 1088 | | 강원(북) | 1085 |
| 경북 | 1090 | | | |
| 경남 | 1030 | | | |
| 제주 | 1089 | | | |

### 4.2 도별 세로줄 (ID = `KOR_reg_<key>_<suffix>`)

| suffix | 선행 | 추가 조건 | 보상 |
|---|---|---|---|
| `secure` | `KOR_plan_1` | `owns_state` | 기반시설 +3, `KOR_secured_states` +1 → 월간 인구 +15%/도 |
| `civ` | secure | | 슬롯 + 민간공장 2 (수도 3). 오프맵 없음 |
| `mil` | secure **+ `KOR_plan_2`** | | 슬롯 + 군수공장 2 (수도 3) + 오프맵 같은 수 |
| `res` | secure **+ `KOR_plan_3`** | | `RESOURCES` 7종 |
| `dock` | civ | 해안 도만, `KOR_plan_2` | 슬롯 + 조선소 2 (수도 3) + 오프맵 |
| `dev` | mil | `KOR_plan_2` | 스테이트 동적 모디파이어 `KOR_state_industrial_development` |
| `research` | dev | `KOR_plan_3` | `KOR_research_support_count` +1 → 연구 +1%, 특프 +2%/도 |

모든 도 중점: `available = { owns_state = <id> }`, cost 2, `ai_will_do = 10 × ai_weight`.
`mil`·`res`의 계획 선행은 `prerequisite`(선으로 표시), `dock`·`dev`·`research`는 `available`.

### 4.3 척추

| ID | 선행 | 조건 | 보상 |
|---|---|---|---|
| `KOR_plan_1` | — | — | 연구 슬롯 +1 |
| `KOR_plan_2` | plan_1 | secure 4개 이상 (`count_triggers`) + 통일정부 선포 | 연구 슬롯 +1, `KOR_plan_burden` 1단계 |
| `KOR_plan_3` | plan_2 | secure 15개 전부 | 연구 슬롯 +1, `KOR_plan_burden` 1단계 |
| `KOR_plan_3_complete` | plan_3 | — | `KOR_immature_economy` → `KOR_immature_economy_2` |
| `KOR_plan_4` | plan_3_complete | `date > 1945.1.1` | `KOR_immature_economy_2` → `KOR_mature_economy` |
| `KOR_eff_*` ×7 | plan_2 | | 변수 `KOR_dev_<modifier>` 설정 → `KOR_economic_development` |
| `KOR_con_*` ×6, `KOR_puppet_absorption` | plan_3 | | 동일 / 괴뢰국 흡수 |

`KOR_con_synthetic_refinery` (정제소 연료 생산): `fuel_gain_factor_from_states` +50% + `modify_building_resources = { building = synthetic_refinery resource = rubber amount = 5 }`.

| 미성숙 경제 단계 | 공장 | 조선 | 최대 효율 | 건설 |
|---|---|---|---|---|
| `KOR_immature_economy` (시작) | -10% | -10% | | |
| `KOR_immature_economy_2` (3차 완수) | -5% | -5% | -5% | +15% |
| `KOR_mature_economy` (4차 계획) | +10% | +10% | +10% | +15% |

### 4.4 누적 효과 구조

```
중점 보상 ─► 변수 (KOR_secured_states, KOR_research_support_count, KOR_dev_<modifier>)
          └► KOR_refresh_economic_development (scripted effect)
                ├─ KOR_dev_monthly_population       = secured × 0.15 (SECURE_POPULATION)
                ├─ KOR_dev_research_speed_factor    = research × 0.01
                ├─ KOR_dev_special_project_speed_factor = research × 0.02
                ├─ 동적 모디파이어 KOR_economic_development 없으면 추가
                └─ force_update_dynamic_modifier
2·3차 계획 ─► KOR_add_plan_burden (scripted effect)
                ├─ KOR_burden_<modifier> += PLAN_TRADEOFF 값
                └─ 동적 모디파이어 KOR_plan_burden 없으면 추가, 갱신
```

- `KOR_economic_development`: 위 3개 + 척추 모디파이어 13종을 변수로 참조하는 단일 국가 모디파이어
- `KOR_plan_burden`: 소비재·건설 속도·공장 생산량 3종 (계획 두 번 = 각 ±10%)
- `KOR_state_industrial_development`: 민간·군수공장 스테이트 건설 속도 +25%
- `KOR_puppet_integration`: 괴뢰국 쪽에 부여, `cic/mic_to_overlord_factor = 0.5`, 종속 해제 시 자동 제거. `on_weekly_KOR`에서 새 괴뢰국에 재부여

---

## 5. 군사 트리 (생성)

입력: `data_military.py` → `TREES = [ARMY, NAVY, AIR]`

### 5.1 트리 dict 스키마

| 필드 | 의미 |
|---|---|
| `key`, `title`, `filters` | 트리 키, 조각 제목, `search_filters` |
| `root` | 트랙 앞 공통 시작 중점 (해군·공군). 없으면 `None`. `available` 리스트로 관문 지정 |
| `rebuild` | 트랙 **하나** 완료 시 열리는 중점 (육군만, OR 선행) |
| `innovation` | 모든 트랙 완료(+ rebuild) 요구, 연구 슬롯 +1 |
| `tracks[]` | `key`, `icon`, `cap_ko/en`, `cap_reward`, `desc_ko/en`, `lines`, 선택 `available`(각 줄 첫 중점 조건) |
| `lines` | 줄 리스트. 줄 = 앞 항목을 선행으로 잇는 체인 |

### 5.2 항목 종류 (`kind`)

| kind | 도우미 | 생성 코드 | 부속 출력 |
|---|---|---|---|
| `eq` | `eq()`, `cost()` | `add_equipment_bonus` (`instant = yes`) | 보너스 이름 로컬 `KOR_eqb_*` |
| `tech` | `tech()` | `set_technology` (hidden) + `tech_effect` 툴팁 | 숨김 기술 `KOR_tech_*` (`allow = { always = no }`) |
| `research` | `research()` | `add_tech_bonus` (기본 50%, 2회) | 이름 로컬 `KOR_rb_*` |

단계값 상수: `T3 = [0.05, 0.08, 0.12]`, `COST3 = [-0.05, -0.08, -0.12]`, `SPEED3 = [0.10, 0.15, 0.25]`.
`values`는 **합산해서 한 중점**에 넣는다 (예: T3 → +25%). validate가 `_1/_2/_3` 접미 중점을 금지.

### 5.3 트리별 구성

**육군 (41개)** — root 없음 → 4트랙 → 트랙 완료 → `KOR_army_rebuild`(OR) → `KOR_army_innovation`
| 트랙 | 줄 |
|---|---|
| infantry | 대인→돌파→대물 / 방어→보급 / 비용→연구 |
| support | 대전차→비용 / 대공→비용 / 통신 / 보급 / 공병 / 정비 / 연대지원 / 포 너비→로켓 너비→차량화 로켓 |
| armor | 구축전차 비용→대물 / 자주포 비용→대인 / 중전차 비용→돌파·방어 / 신뢰도→경전차 속도 / 중대 연계 3종 (대안 A) |
| operations | 전장너비 / 지속 작전 / 계획 속도 / 계획 유지 / 작전 보안 (국가 모디파이어, 기획서에 없는 4번째 트랙) |

전쟁 중(`has_war_with = KPR`) 육군 ai ×3.

관문 (다른 조각의 중점이라 선 대신 `available`):

| 대상 | 조건 |
|---|---|
| 육군 `armor` 트랙 각 줄 첫 중점 | `KOR_plan_3` |
| 육군 `operations` 트랙 각 줄 첫 중점 | `KOR_proclaim_unified_government` (KPR과 전쟁 중 작전 보너스 없음) |
| 해군 루트 `KOR_navy_rebuild` | 정치 `KOR_navy_supremacy` |
| 공군 루트 `KOR_air_foundation` | 정치 `KOR_air_supremacy` |

`KOR_army_rebuild`가 주는 `KOR_competent_army`: 공격·방어 보너스 없음. 조직 강도 +10%, 조직력 +10%, 소모 -10%, 보급 소비 -10%.

**해군 (29개)** — `KOR_navy_rebuild` → surface / submarine / support → `KOR_navy_innovation`
**공군 (25개)** — `KOR_air_foundation` → superiority / bombing / support → `KOR_air_innovation`

### 5.4 트리 내부 배치

```
y = MILITARY_Y          root (있으면)
y = +1 … +depth         트랙별 열, 줄마다 한 열 (XS 간격), 체인은 아래로
y = y_cap               트랙 완료 중점 (트랙 열 가운데)
y = y_cap+1             rebuild (육군)
y = 다음                innovation (트리 가운데)
```

첫 번째로 배치된 중점이 트리의 상대좌표 앵커가 된다.

---

## 6. 북한 (KPR)

| 구성 | 내용 |
|---|---|
| 태그 | `common/country_tags/KPR_countries.txt` 신설, 색 rgb(131,66,66) |
| 트리 `kpr_focus` | pyeongyang_armament / population_drive(30일 뒤 `kor_pol.10` 발사) / universal_conscription / labor_mobilization / munitions_acceleration / end_the_purges |
| 국민정신 | `KPR_purge_penalty`(공격·방어 -50%, 소모 +150%, 숙청 종결까지) 외 `*_spirit` 6개. 중점 정신 지속 720일 (`population_drive_spirit`만 45일) |
| `KPR_human_wave` | 시작부터 영구. 징병 +15%, 동원 속도 +50%, 월간 인구 +250%, 공장 +250%, 건설 +100%, 훈련 시간 -95% |
| 부대 | `KPR_1936.txt` 9개 사단 모두 `start_equipment_factor = 1.0` |
| 결정 | `KPR_southern_question` → `KPR_annex_south`: KOR가 반민특위 유지(`KOR_banmin_kept`) 시 내전 분열국 + KOR 합병 |

## 7. 이벤트 흐름 (`events/KOR_political.txt`)

| ID | 제목 | 발동 | 결과 |
|---|---|---|---|
| `kor_pol.1` | 나라가 둘로 갈라지다 | `KOR_keep_banmin` | `KOR_banmin_kept` 플래그 + 내전 |
| `kor_pol.2` | 임박한 내전 | 조건 트리거 (MTTH 1일) | 내전 |
| `kor_pol.10` | 국토완정 | KPR `population_drive` 30일 후 | KPR → KOR 선전포고 (`annex_everything`) + `kor_pol.11` |
| `kor_pol.11` | 북괴의 남침 | kor_pol.10/12 | KOR 통보 |
| `kor_pol.12` | (10과 같은 제목) | 조건 트리거 (MTTH 1일) | kor_pol.10 대체 경로 |
| `kor_pol.20` | 빨치산 토벌 | on_startup 35일 후, 이후 스스로 35일마다 재예약 | 정치력 -30, 안정도 -1%, 전쟁지지도 -1%. 친일경찰 등용·반민특위 유지 시 중단 |

## 8. 시작 설정 (history)

- KOR: 수도 525, 연구 슬롯 2, 민주주의(선거 금지), 인기 민주 55 / 공산 30 / 파시 5 / 중립 10, 안정 35%, 전쟁지지 30%, 지도자 이승만(+김구 영입)
- KOR 시작 정신: 3.1 표의 디버프 6종 + `KOR_immature_economy`
- 15개 도 전부 `state_category = megalopolis` (슬롯 12), 자원 원래 값 유지
- KOR 시작 공장 14개 = 민간 8, 군수 5, 조선 1

| 도 | 민간 | 군수 | 조선 |
|---|---|---|---|
| 경기 525 | 3 | 3 | |
| 경남 1030 | 2 | 1 | 1 |
| 경북 1090 | 1 | 1 | |
| 충남 1031 | 1 | | |
| 전북 1087 | 1 | | |

- 부대: `history/units/KOR_1936.txt` 24개 사단, 템플릿 `국군 보병사단` = 보병 6개 대대 (2열 × 3)
- `KPR_1936.txt`: 6장 참고

### 8.1 시나리오 시작 강화 (`on_startup`, `country_exists = KPR`일 때만, gen.py `STARTUP_BUILDINGS`)

| 국가 | 도 | 민간 | 군수 | 추가 슬롯 |
|---|---|---|---|---|
| JAP | 기타큐슈 528 / 미나미큐슈 1018 / 간토 282 / 오사카 531 | 각 3 | 각 2 | 각 5 |
| MAN | 다롄 745 / 쑹장 717 / 랴오닝 716 / 지린 328 | 각 2 | 각 2 | 각 4 |

- JAP: 국민정신 `JAP_KOR_rapid_training` (훈련 시간 -50%)
- 다롄 745의 소유국은 바닐라에서 JAP이다. 건물은 도 스코프로 지으므로 다롄 몫 4개는 일본 소유가 된다.

### 8.2 KOR AI (`common/ai_strategy/KOR_ai.txt`)

- `KOR_conquer_the_north`: KPR 존재 시 `conquer` KPR 250
- `KOR_korean_war_front`: KPR과 전쟁 중 `front_control` KPR, priority 100, `rush`, `execute_order = yes`

## 9. 검증기 (`validate.py`) 검사 목록

바닐라 경로: `~/.local/share/Steam/steamapps/common/Hearts of Iron IV` (`documentation/*.md` 필요)

| 분류 | 검사 |
|---|---|
| 모디파이어 | 국민정신·동적 모디파이어·숨김 기술·국가 지도자 특성의 키 존재, country/state 카테고리 적합성, 특별 프로젝트 키 별도 보고 |
| 숨김 기술 | 바닐라 이름 충돌, 유닛/카테고리 이름, 유닛 스탯 이름 |
| 장비·연구 | `add_equipment_bonus` 장비 키·스탯, `add_tech_bonus` 카테고리, `set_technology` 대상 |
| 효과·트리거 | 중점·scripted_effects·on_actions에서 쓴 키가 문서/알려진 블록에 있는지 (국가 태그·캐릭터 스코프 허용) |
| 중점 구조 | ID 중복, 선행·상대좌표 대상, 좌표 충돌, 같은 줄 간격 ≥ 2, 아이콘 GFX |
| 로컬 | 중점 이름·`_desc`, `custom_effect_tooltip`, 숨김 기술 이름, 지도자 특성 이름, 모든 국민정신 이름 (english/korean 둘 다) |
| 설계 계약 | 한국전쟁 7개 중점, 통일 직후 지도자 선택, 4갈래 정치력 100, 외교 규칙·국민정신 수치, 외교 체인, 만주·규슈 핵심주, 정치 슬롯 0 / 공장 60, 군사 I/II/III 금지, 치안 기반시설 15개 |
| 관문 계약 | 계획 게이트 4 / 15, 2차 ← 통일, `mil` ← 2차, `res` ← 3차 (선행), `civ` 오프맵 없음, `operations` ← 통일, `armor` ← 3차, 해군 루트 ← `navy_supremacy`, 공군 루트 ← `air_supremacy` |
| 결정·참모 계약 | 민주주의 정착(50 / +1% / 90% 미만 / 반복), 도별 결정 30개의 조건·비용·효과, 참모 슬롯 구성(정치 3·최고사령부 6·이론가 3·육군 2·해군 2), 참모 특성 정의·기본 참모 차단 특성 금지·초상화·영입, 이론가 통달 3종, 추대 지휘력 특성, 빨치산 이벤트 예약, 결정·참모·이벤트 로컬 |
| 통일·정치 계약 | 통일정부 선포의 KPR 항복 조건 + `annex_country`, 통일 이후 정치 중점 19개의 90일 쿨다운, 최종 선택 2개의 1942 날짜·상호 배타·지도자 조건·네 갈래 OR 선행·특성 정의 |

## 10. 작업 규칙 요약

| 바꿀 것 | 수정 위치 | 이후 |
|---|---|---|
| 정치 중점 | `parts/political.txt` + `KOR_political_l_*.yml` | gen → validate |
| 산업 수치·도 | `data_industry.py` | gen → validate |
| 군사 항목 | `data_military.py` | gen → validate |
| 동적 모디파이어·scripted effect·on_actions·숨김 기술 틀 | `gen.py` `write_support()` | gen → validate |
| 국민정신 | `common/ideas/KOR_ideas.txt` (수작업) | validate |
| 북한 | `KPR_focus.txt`, `KPR_decisions.txt` | 게임 내 확인 (validate 대상 아님) |
| 지도자 특성 | `common/country_leader/KOR_traits.txt` (수작업) | validate |
| 일본·만주국 시작 강화, 사사오입 월간 효과 | `gen.py` `STARTUP_BUILDINGS` / `write_support()` | gen → validate |
| KOR AI 전략 | `common/ai_strategy/KOR_ai.txt` (수작업) | 게임 내 확인 |
| 통일 후 결정 | `gen.py` `REGIONAL_PROGRAMS` / `write_decisions()` | gen → validate |
| 밈 참모 | `common/characters/KOR_advisors.txt` + `KOR_traits.txt` + `KOR_political_l_*.yml` | validate |
| 빨치산 이벤트 | `events/KOR_political.txt` (+ 예약 `STARTUP_EVENTS`) | gen → validate |

**주의**
- `KOR_focus.txt`, `parts/{industry,army,navy,air}.txt`, `dynamic_modifiers`, `scripted_effects`, `on_actions`, `technologies`, `KOR_focus_*_l_*.yml`은 직접 수정 금지.
- 중점 ID는 데이터 키 기반. 키 변경 = 세이브 호환 깨짐.

## 11. 기획서와 코드의 차이 (확인 필요)

| 항목 | 기획서 | 현재 코드 |
|---|---|---|
| 치안 확보 인구 | 도당 +5% | 도당 +15% (`SECURE_POPULATION = 0.15`, 툴팁도 +15%) + 기반시설 +3 |
| 군사 단계화 | I→II→III 별도 중점, ~205개 | 단계값 합산해 한 중점, 95개 |
| 육군 트랙 | 3개 | 4개 (operations 추가, 통일 후 개방) |
| 정치 트리 좌표 | x 9~14 | x 0~6, y 0~17 |
| 레벨형 국민정신 파일 | `KOR_scaling_ideas.txt` | 동적 모디파이어 `KOR_economic_development`, `KOR_plan_burden`으로 대체 |
| 커스텀 검색 필터 | 지역 / 계획 / 병과 | 바닐라 필터만 사용 |
| 중점 총량 목표 | ~436 | 253 (정치 35 + 산업 123 + 육군 41 + 해군 29 + 공군 25) |
| 정제소 중점 | 정제소 건설 속도 | 정제소 연료 +50%, 고무 +5 (정제소 건설을 강제) |
