# COMPATIBILITY

- 대상 빌드: HOI4 1.19.4.2 (Operation Postern, 2da5)
- 검증 방법: 설치본 `documentation/*.md`(공식 effects/triggers/modifiers 문서), `common/factions/_documentation.md`, 바닐라 스크립트 사용례 대조.
- 2026-11-11 인게임 M1 테스트 결과는 아래 "인게임 검증 결과" 참조.
- **표에 '인게임 미검증'으로 남은 항목은 아직 미확인.** 아래 "문서 확인"은 문서·바닐라 사용례로 존재가 확인된 것이며, 실제 동작은 M1 인게임 테스트에서 확정한다.

## 문서·바닐라 사용례로 확인된 효과/트리거 (M1 사용)

| 기능 | 명령 | 상태 |
|---|---|---|
| 세력 창설 | `create_faction_from_template`, `set_rule = { can_create_factions = yes }` | **인게임 확인** (ENG) |
| 세력 가입·탈퇴·해체 | `add_to_faction`, `leave_faction`, `dismantle_faction` | **인게임 확인** (M5 autotest) |
| 전쟁 명분 | `create_wargoal = { type = puppet_wargoal_focus target = X }` | **인게임 확인** (ENG→VEN, USA→FRA 카리브 인접) |
| 국가 변수 | `set_variable`, `add_to_variable`, `clamp_variable`, `clear_variable` | 문서 확인 |
| 국가쌍 변수 | `var@TAG` / `var@ROOT` 형식 (예: `opinion@SWI`, `political_platform_@ROOT`) | 바닐라 사용례 존재 — M4 호감도 우선안 가능성 높음 |
| 배열 | `add_to_array`, `remove_from_array`, `for_each_scope_loop` | 문서 확인 — M4 활성 관계 목록용 |
| 저항/주둔군 | 점령국 측: `resistance_target`, `resistance_growth`, `required_garrison_factor`. `*_on_our_occupied_states`는 **적에게 점령당한 우리 주**용(인게임 확인) | 사용 중 |
| 종속국 자치도 | 모디파이어 `subjects_autonomy_gain`(종주국 측), 효과 `add_autonomy_ratio`, `add_autonomy_score` | 문서 확인 |
| 세계 긴장도 | 트리거 `threat` (0~1) | 문서 확인. 국가별 긴장도 기여량 트리거는 **찾지 못함** → 대리 변수 필요 |
| 사단 삭제 | `delete_unit` (template/id/state 필터, `disband`) | 문서 확인. 개수 지정 없음 → M3에서 대체안 검토 |
| 건물 제거/건설 | `remove_building`, `add_building_construction` | 문서 확인 |
| on_action | `on_monthly`, `on_peaceconference_ended`, `on_join_faction`, `on_leave_faction`, `on_create_faction`, `on_send_volunteers`, `on_war_relation_added`, `on_puppet`, `on_capitulation` 등 | 바닐라 파일 존재 |

## M2에서 새로 사용 (아래 결과표의 M2 항목으로 확인)

| 기능 | 명령 |
|---|---|
| 동적 변수 | `num_owned_states`, `num_core_states`, `num_occupied_states`, `num_subjects` |
| 무작위 | `set_temp_variable_to_random` |
| 종속국 반복 | `every_subject_country`, `random_subject_country`, 디시전 `target_array = subjects` |
| 소멸 국가 반복 | `every_possible_country` + `random_select_amount = 1`, `any_core_state` |
| 독립/해방 | `set_autonomy = { autonomy_state = autonomy_free }`, `release` (**인게임 확인: 독립국으로 해방**) |
| 장비 소모 | `has_equipment` + 임시 변수, `add_equipment_to_stockpile` 음수 (바닐라 `weapons_for_the_resistance` 방식) |
| 국가 변수에 국가 저장 | `set_variable = { x = PREV }`, `var:x = { }`, 로컬라이제이션 `[?var:x.GetName]` |

## M3에서 새로 사용 (아래 결과표의 M3 항목으로 확인)

| 기능 | 명령 |
|---|---|
| 큰 전쟁 판정 | `has_war_with_major`, `has_defensive_war`, `has_offensive_war`, `has_wargoal_against`, `is_justifying_wargoal_against` |
| 법 한 단계 변경 | `add_ideas = <같은 카테고리 법>` (기존 법 교체) |
| 공장 전환 | 주 스코프 `remove_building = { type = arms_factory level = 1 }`, `add_building_construction = { type = industrial_complex level = 1 instant_build = yes }`, 트리거 `arms_factory > 0` |
| 사단 해체 | `random_country_division = { destroy_unit = yes }` + `while_loop_effect` |
| 장비 폐기 | `num_equipment@infantry_equipment` 등(archetype), `add_equipment_to_stockpile` 음수 |
| 수치 | `num_divisions`, `num_of_military_factories`, `num_of_civilian_factories`, `round_temp_variable`, `clamp_temp_variable` |
| 법 비용 모디파이어 | `mobilization_laws_cost_factor`, `economy_cost_factor` |

**인게임 확인 (2026-11-12):** `random_country_division` 안의 `destroy_unit` 동작, 공장 전환, 법 한 단계 변경. `autarkic_economy`("경제 자립")는 `trade_laws` 소속 — 군축 대상 아님.

## 대체 구현이 필요할 것으로 보이는 항목

| 항목 | 이유 | 계획 |
|---|---|---|
| 국가별 긴장도 기여량 | 직접 트리거 없음 | 침략/합병/명분 이벤트 누적 변수 (PLAN §2.3) |
| 무기 대여 감지 | `on_lend_lease` 류 on_action 미발견 | 디시전·주기 체크 근사 (PLAN §11.1) |
| 사단 개수 단위 해체 | `delete_unit`에 개수 인자 없음 | M3: `random_country_division` + `destroy_unit` 반복 (DECISION-016) |
| 장비 비율 폐기 | `set_equipment_fraction`은 배치 장비 포함 우려 | M3: `num_equipment@` × 20% 음수 추가 (DECISION-016) |

## 세력 템플릿

- `id_faction_template_balance` (script-only, `visible = { always = no }`).
- 이름 생략 시 세력명이 **빈칸**으로 표시됨(인게임 확인).
- 세력 이름 로컬라이제이션에서 `[Faction.Leader.GetAdjective]`는 동작하지 않음: error.log `Unknown promotion "Faction"` / `"Leader"`, 문자열 그대로 표시(인게임 확인).
- 현재: 템플릿 이름 `id_faction_name_default`(정적) → 창설 직후 `set_faction_name`으로 수도 대륙 × 이념별 정적 이름 28종 중 하나로 변경. 인게임 확인.

## 인게임 검증 결과 (2026-11-11, 1.19.4.2)

| 항목 | 결과 |
|---|---|
| 모드 로드, error.log | `id_` 관련 오류 없음 |
| 위기 ±20 / 초기화 / 단계 idea 교체 | 성공 |
| 상태 보고 이벤트 변수 표시 | 성공 |
| 세력 창설 (ENG, 연합국 해체 후) | 성공. 세력명: 빈칸 → 동적 이름 실패 → 정적 이름 "유럽 민주 협약" 표시 확인 |
| M2 로드·디버그 사용 후 error.log | 세력명 오류 외 `id_` 관련 오류 없음 |
| `release` | 독립국으로 해방됨 |
| 월간 위기 계산 (ENG 1936) | 위기 0→2 (월 +2 한도 수렴), 단계 0 유지. 식민지 기준선 정상 |
| 위기 디시전 카테고리 | 일반 디시전 4종 + 종속국별 독립 승인(대상 지정) 표시 |
| 종속국 독립 요구 이벤트 | 국가명 표시, 독립 승인 동작 |
| 합병지 봉기 이벤트 | 국가명 표시, `release`로 독립국 부활 |
| 인접국 전쟁 명분 | 성공 (`is_neighbor_of`는 해외 영토 인접도 포함) |
| M2 장기 관전 (0.3.4, 1936→1942.4) | 진압 원한·순응도 패널티 적정 수준 확인. 일본 조기 몰락은 바닐라와 동일 현상으로 허용 |
| M3 디버그 군축 (0.4.0) | 단계 이행·사단 해체·공장 전환 동작. 고정 소량이라 1945 대군엔 효과 미미 → 0.4.1 비례 감축 |
| M3 사단 하한 (0.4.1) | 1936 시작 직후 디버그 시 위기 인구 변수 없어 하한 6 → 일본 약 4만까지 감축(버그) |
| M3 0.4.2 | 독일 경제법 민간경제까지 하강, 군수공장 26→21. 일본 사단 하한 유지(약 30만 명) |
| 테스트 중 크래시 (2026-11-12, 2회) | 1936.01.01 독일-덴마크 전쟁 중 `tag DEN` 후 다른 행동(선전포고 / `tag POL`)에서 SIGSEGV, 두 번 모두 같은 스택. `error.log`에 `id_` 오류 없음, 월간 모드 코드 실행 전. 원인 미확정(엔진 추정) → 테스트 절차에서 태그 전환 제거 |
| M3 상태 전이 (0.4.3, 디버그) | 자동 시작(12개월 기록 → 평화 시 시작), 방어 전쟁 시 정지, 백평화 후 재개, Major 선전포고 시 중단, AI 기한 이행(ITA·JAP·SOV·USA 1단계) 모두 정상 |
| M3 정지 규칙 | 1936 ENG·FRA는 인접 ITA의 에티오피아 공격 전쟁으로 정지(정지 1) — 의도대로 |
| M4 자동 테스트 (0.5.0, autotest) | 자체 테스트 8/8, 강대국 목록 7, `on_declare_war` 즉시 −40, 월간 갱신·분기 감쇠(−40→−39), M3 군축 자동 시작·1단계 회귀 정상, `error.log` 모드 오류 0 |
| M4 스페인 내전 autotest (1936.10) | `on_send_volunteers` 동작(파병마다 호출 → 상한 40 추가), 내전 선전포고 −40, `improve_relation` 감지 동작(FRA→USA, ITA→GER +1~2) |
| M4 무기 대여 (autotest, 1939.12 세이브에서 이어 실행) | `is_lend_leasing` 감지 동작: FRA→SYR, JAP→MAN, ENG→MAL, CHI→NXM/PRC |
| M4 미검증 | `on_call_allies`, `on_war_relation_added` 보장 이행 |
| 1936→1939.12 autotest | 기록 국가 22, 총 기록 30(증가 정체 → 감쇠 정상). 중국 내전·스페인 내전 관계 반영 |
| 실행 인자 추가 | `-start_save=<세이브 파일명>`(`-start_tag` 없이)으로 세이브에서 자동 진행 |
| M5 자동 테스트 (0.6.0, autotest 1936→1939.12 + 강제 시나리오) | 세력 균형 자체 테스트 9/9, 종속국 이동(ITA-ALB), 강제 탈퇴(MON), 전시 탈퇴 차단 + 평화 시 탈퇴, 패권 강제 시 견제 세력 가입(JAP→ITA), 강대국 6개월 후 세력 창설(FRA·ITA·JAP), `error.log` 모드 오류 0 |
| M5 엔진 동작 | `every_faction_member`는 세력장 포함. `any_allied_country`는 세력 구성원 포함(전시 탈퇴 차단 테스트로 확인). 임시 변수에 국가 저장 후 `var:x = { }`, `tag = var:x` 동작. 1.19 시작 세력: ENG(12), SOV(3), USA(2), GER(1); FRA는 무소속 |
| M5 플레이어 세력장 가입 요청 `id_faction.1` | 사용자 인게임 확인 (2026-11-12) |
| M6 자동 테스트 (0.7.0, autotest 1936→1937.02 + 강제 시나리오) | 이념·명분 자체 테스트 8/8, `add_popularity = { popularity = var:x }`·`party_popularity@<ideology>` 동작(POR 민주 0.20→0.22), AI 월간 경로 명분(FRA→GER `topple_government`, 점수 87)·플레이어 알림, `has_non_aggression_pact_with = PREV` 로드 오류 없음, `error.log` 모드 오류 0 |
| M6 미검증 | 자연 발생 명분 빈도(긴장도 상승기 1938+), AI가 받은 명분을 실제 사용하는지 — 장기 관전 밸런스 항목 |
| 실행 인자 | `-start_tag=GER -start_speed=5 -nosound -debug`로 메뉴 없이 자동 진행 확인 (1.19.4.2) |

