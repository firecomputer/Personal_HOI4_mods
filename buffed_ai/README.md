# Buffed AI

플레이어 동맹 여부와 플레이어 조작 여부에 따라 세 가지 숨겨진 국가정신 중 하나를 적용합니다.

## 플레이어 동맹이 없는 AI

국가정신: `BAI_war_of_exhaustion` (끈질긴 군대)

| 구분 | 효과 | 수치 | Modifier |
|---|---|---:|---|
| 버프 | 육군 공격 | +7% | `army_attack_factor` |
| 버프 | 육군 방어 | +5% | `army_defence_factor` |
| 버프 | 사단 내구도(HP) | +55% | `army_strength_factor` |
| 버프 | 조직력 | +150% | `army_org_factor` |
| 버프 | 조직력 회복 | +30% | `army_org_regain` |
| 버프 | 사기 | +30% | `army_morale_factor` |
| 버프 | 조직력 저하 시 손실 | -30% | `org_loss_at_low_org_factor` |
| 버프 | 이동 시 조직력 손실 | -30% | `org_loss_when_moving` |
| 버프 | 보급 소비량 | -15% | `supply_consumption_factor` |
| 버프 | 사단 손실 | -5% | `attrition` |
| 버프 | 최대 계획 수립 | +15% | `max_planning_factor` |
| 버프 | 계획 수립 속도 | +30% | `planning_speed` |
| 버프 | 건설 속도 | +30% | `production_speed_buildings_factor` |
| AI 행동 | 공세 중점 성향 | +500% | `ai_focus_aggressive_factor` |
| 디버프 | 숙련병 손실률 | +150% | `experience_loss_factor` |
| 디버프 | 자원 부족 불이익 | +150% | `production_lack_of_resource_penalty_factor` |
| 디버프 | 연구 속도 | -15% | `research_speed_factor` |
| 디버프 | 특별 프로젝트 속도 | -55% | `special_project_speed_factor` |

`attrition`은 전투 사상자 배율이 아니라 보급 부족, 험지 등의 비전투 손실 보정입니다.

## 내장된 Better AI / Frontline AI

`buffed_ai`만 켜면 됩니다. 창작마당의 Better AI(`3369706283`)와 Frontline AI(`2984937408`)는 **끄십시오**. 두 모드의 파일이 이 모드 안에 들어 있습니다(목록: `tools/bundled_files.txt`).

원본과 다른 점:

- Better AI의 무료 장비·사단·육군 경험치와 생산 보정(결정 31개)은 `BAI_war_of_exhaustion`을 가진 AI만 받습니다. 지급량은 원본 그대로입니다.
- 레드불 팝업은 뜨지 않으며, 건설 +30%가 이를 대신합니다. 팝업 선택이 조건인 최후 보병 물결 결정도 발동하지 않습니다.
- Frontline AI의 생산·훈련 보정 게임 규칙은 기본으로 꺼져 있습니다.
- 기계화 중형전차·구축전차 편제의 괄호 오류와 중복된 전략 ID를 고쳤습니다.
- Frontline AI의 상단 바 아이콘은 뺐습니다.
- `zzzzzzzzz_buffed_ai_defines.lua`가 AI 재계산 주기 등 13개 값을 `faster_fps_and_buffed_armor`와 같게 맞춥니다. 그 모드가 없어도 적용됩니다.

창작마당 업데이트를 반영하려면 두 모드를 구독한 상태에서 `python3 buffed_ai/tools/build_ai_bundle.py`를 실행합니다. 내장 파일은 직접 수정하지 마십시오.

## 플레이어 동맹 AI

국가정신: `BAI_allied_ai_attrition` (아군 AI 소모)

| 구분 | 효과 | 수치 | Modifier |
|---|---|---:|---|
| 디버프 | 사단 손실 | +50% | `attrition` |

## 플레이어 국가

국가정신: `BAI_player_army_buff` (플레이어 군대 강화)

| 구분 | 효과 | 수치 | Modifier |
|---|---|---:|---|
| 버프 | 조직력 | +50% | `army_org_factor` |
| 버프 | 사단 내구도(HP) | +50% | `army_strength_factor` |
| 버프 | 사단 손실 | -80% | `attrition` |
| 버프 | 충원율 | +10% | `land_reinforce_rate` |
| 버프 | 우선권 | +15% | `initiative_factor` |
| 버프 | 전장 너비 | -35% | `combat_width_factor` |
| 디버프 | 육군 공격 | -10% | `army_attack_factor` |
| 디버프 | 육군 방어 | -50% | `army_defence_factor` |
| 버프 | 최대 지휘력 | +50 | `max_command_power` |
| 버프 | 지휘력 획득 | +50% | `command_power_gain_mult` |
| 버프 | 공장 에너지 소비 | -30% | `factory_energy_consumption` |

## 플레이어와 전쟁 중인 AI 주요국

`is_ai = yes`, `is_major = yes`, `has_civil_war = no`이고 적 중에 플레이어가 있으면 적용됩니다. 위 국가정신과 중첩되며, 조건이 풀리면 다음 일일 갱신에 제거됩니다.

| 국가정신 | 조건 | 효과 | 수치 | Modifier |
|---|---|---|---:|---|
| `BAI_war_against_player` | 플레이어와 전쟁 | 사단 훈련 시간 | -25% | `training_time_army_factor` |
| | | 동원 속도 | +50% | `mobilization_speed` |
| | | 숙련병 손실률 | -50% | `experience_loss_factor` |
| | | 자원 부족 불이익 | -50% | `production_lack_of_resource_penalty_factor` |
| | | 생산 효율 증가 | +15% | `production_factory_efficiency_gain_factor` |
| | | 공장 수리 | +25% | `industry_repair_factor` |
| | | 적 제공권 지상 보너스 | -15% | `enemy_army_bonus_air_superiority_factor` |
| | | 충원율 | +2% | `land_reinforce_rate` |
| `BAI_homeland_defence` | 위 조건 + `surrender_progress > 0.20` | 핵심 영토 방어 | +10% | `army_core_defence_factor` |
| | | 핵심 영토 보급 부족 전투 불이익 | -15% | `supply_combat_penalties_on_core_factor` |
| | | 사단 훈련 시간 | -15% | `training_time_army_factor` |

## 항복 한계치

항복 한계치는 `0.8 × (1 + 합산 modifier)`이며 20%~100%로 잘립니다(`00_defines.lua`의 `BASE_SURRENDER_LIMIT`, `MIN_SURRENDER_LIMIT`, `BASE_SURRENDER_LEVEL`). 위 세 국가정신과 별개로 아래 국가정신이 붙습니다.

| 국가정신 | 대상 | 수치 | 결과 |
|---|---|---:|---|
| `BAI_surrender_limit` (총력 항전) | 모든 국가 (최후의 저항 발동 중 제외) | +10% | 88% (프랑스는 분열된 정부 -50%로 48%) |
| `BAI_ethiopia_surrender_limit` (취약한 제국) | `ETH`, 위와 중첩 | -25% | 바닐라 -15%와 합쳐 0.8 × 0.7 = 56% (바닐라 국민정신 제거 후 68%) |

`national_sacrifice_for_total_war`의 최후의 저항이 발동하면 `nsftw_last_stand_active` 국가 플래그를 보고 `BAI_surrender_limit`을 제거합니다. 최후의 저항은 `0.10 + 단계 × 0.01`을 대신 주므로 두 보정이 중복되지 않습니다(1단계 89%, 12단계 98%). 어느 한 모드만 켜도 작동합니다.

에티오피아의 중점과 이벤트(`ethiopia.txt`, `BBA_Ethiopia.txt`, `BBA_Italy.txt`, `ITA.txt`)는 `surrender_progress`를 읽으므로, 한계치를 올리면 이탈리아-에티오피아 전쟁 체인이 늦어지거나 멈춥니다. 에티오피아만 상쇄분을 더 얹어 바닐라보다 약간 빨리 진행되게 합니다.

## 점령법: 점령지 착취

`common/occupation_laws/buffed_ai_occupation_laws.txt`의 `BAI_exploitation_occupation`은 파시즘 정부에만 표시됩니다. 적이 항복하지 않아도 점령지에서 이득을 얻도록 합니다.

| 구분 | 효과 | 수치 | Modifier |
|---|---|---:|---|
| 버프 | 점령지 공장 | +50% | `local_factories` |
| 버프 | 점령지 자원 | +50% | `local_resources` |
| 버프 | 저항 목표치 | -40% | `resistance_target` |

`ai_will_do` 기본값 2000이라 파시스트 AI는 바닐라 잔혹한 탄압(1000)보다 항상 이 법을 우선합니다. 플레이어는 직접 선택합니다.

## 적용과 갱신

세력 가입·탈퇴와 종속국 관계 변경 시 모든 국가를 즉시 동기화합니다. 그 밖의 스크립트 변경과 플레이어 전환도 늦어도 다음 일일 갱신에 반영됩니다. 수치는 `common/ideas/buffed_ai_ideas.txt`에서 조정합니다.

## 플레이세트 변경

`+2 Research Slots`, `Cheap Doctrines`, `Buffed Puppets`, `Buffed Navy`, `Buffed Bombing`은 비활성화하고 이 모드를 활성화합니다. 원본 모드 파일은 보존합니다.
소련 시작 연구 슬롯은 5개이며, 이후 중점의 추가 슬롯 보상은 그대로입니다.

## 검증

모드 폴더에서 `python3 buffed_ai/test_balance.py`를 실행합니다.
게임에 설치된 효과 목록과 스크립트 구조·전환을 검사하며, 실제 전쟁 밸런스를 검증하는 엔진 테스트는 아닙니다.
변경 전 파일과 런처 설정은 `../balance_backup_20260905`에 보관합니다.
