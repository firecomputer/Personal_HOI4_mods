# Buffed AI

플레이어 동맹 여부와 플레이어 조작 여부에 따라 세 가지 숨겨진 국가정신 중 하나를 적용합니다.

## 플레이어 동맹이 없는 AI

국가정신: `BAI_war_of_exhaustion` (강력하지만 소모적인 군대)

| 구분 | 효과 | 수치 | Modifier |
|---|---|---:|---|
| 버프 | 육군 공격 | +185% | `army_attack_factor` |
| 버프 | 육군 방어 | +105% | `army_defence_factor` |
| 버프 | 최대 계획 수립 | +15% | `max_planning_factor` |
| 버프 | 계획 수립 속도 | +30% | `planning_speed` |
| AI 행동 | 공세 중점 성향 | +300% | `ai_focus_aggressive_factor` |
| 디버프 | 보급 소비량 | +50% | `supply_consumption_factor` |
| 디버프 | 숙련병 손실률 | +300% | `experience_loss_factor` |
| 디버프 | 사단 손실 | +85% | `attrition` |
| 디버프 | 자원 부족 불이익 | +150% | `production_lack_of_resource_penalty_factor` |
| 버프 | 사단 내구도(HP) | +55% | `army_strength_factor` |
| 디버프 | 연구 속도 | -70% | `research_speed_factor` |
| 디버프 | 특별 프로젝트 속도 | -55% | `special_project_speed_factor` |

공격력은 기본값의 2.85배, 방어력은 2.05배가 됩니다. HP는 기본값의 155%이므로 HP만 고려하면 동일한 피격 피해에서 인력·장비 손실 비율이 약 0.65배가 됩니다.

`attrition`은 전투 사상자 배율이 아니라 보급 부족, 험지 등의 비전투 손실 보정입니다. 실제 소모량은 전투 피해, 보급, 편제와 지형에 따라 달라집니다.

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
| 버프 | 전장 너비 | -50% | `combat_width_factor` |

## 항복 한계치

항복 한계치는 `0.8 × (1 + 합산 modifier)`이며 20%~100%로 잘립니다(`00_defines.lua`의 `BASE_SURRENDER_LIMIT`, `MIN_SURRENDER_LIMIT`, `BASE_SURRENDER_LEVEL`). 위 세 국가정신과 별개로 아래 국가정신이 붙습니다.

| 국가정신 | 대상 | 수치 | 결과 |
|---|---|---:|---|
| `BAI_surrender_limit` (총력 항전) | 모든 국가 | +75% | 프랑스의 분열된 정부(-50%)를 포함해 모두 100% |
| `BAI_ethiopia_surrender_limit` (취약한 제국) | `ETH`, 위와 중첩 | -90% | 바닐라 -15%와 합쳐 0.8 × 0.7 = 56% (바닐라 국민정신 제거 후 68%) |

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
