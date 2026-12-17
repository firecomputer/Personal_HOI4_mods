# 육군 대교리·전용 하위교리 전체 변동치

> 상태: 이 문서는 2026-09-22의 8→3 마일스톤 압축 전 수치표다. 현재 스크립트에는 적용하지 말고, 상세 표는 다음 밸런스 패스에서 갱신한다.

작성 기준: 2026-09-09, 현재 작업 폴더의 당시 스크립트. 대교리 4개와 각 대교리에 종속된 전용 하위교리 4개씩, 총 16개를 정리했다.

## 범위와 읽는 방법

- 포함: 대교리 선택 즉시 효과, 마일스톤 32개, 전용 하위교리 선택 즉시 효과와 보상 5단계 전부, 전술 해금, 편제·인력·장비 변동치.
- 제외: 대교리 제한이 없는 독립 하위교리 16개, 바닐라·선행 모드의 하위교리, 별도 특수부대 대교리인 해병 원정전. 앞선 육군 4대 교리 비교와 같은 범위다.
- 모든 값은 원문 수치다. 비율형 값의 `+0.10`은 보통 +10%에 해당하지만, `max_organisation` 등 고정 수치와 구분해야 한다. `conscription`, `land_reinforce_rate`, `max_planning` 등의 비율 자체에 더하는 값은 %p로 읽는다. 보급 유예는 시간, 주간 인력은 명이다.
- 한국어 명칭은 독해용이며 실제 적용 대상을 식별하는 기준은 함께 기재한 원문 키다. `max_strength`는 HP 수치이므로 소수라는 이유만으로 퍼센트로 바꾸지 않는다.
- 국가 효과, 부대 범주 효과, 개별 대대 효과, 장비 효과는 서로 다른 적용 층이다. 같은 대대가 여러 범주에 속할 수 있으며 최종 사단 수치는 편제·장비·다른 모드와 게임 계산에 따라 달라진다.
- `armored_car_recon → battalion_mult[...]`는 장갑차 수색대가 제공하는 지정 범주 보너스다. 무조건 적용되는 국가 보너스와 구분했다. `add=yes`와 기본 모드를 별도로 보존했다.
- 장비 효과는 `equipment_bonus[장비; instant=yes]`로 표기했다. 즉시 적용 플래그를 포함하며 일반 부대 능력치와 합치지 않았다.
- 누적표는 동일 적용 경로·동일 키·동일 모드의 원문 수치만 합산한다. 서로 다른 층을 곱한 최종 전투력, 사단 조직력, 실제 UI 표시값은 아니다.

## 공통 구조·비전투 설정

- 대교리: 선택 비용 육군 경험치 50, `available = { always = yes }`. 보병·전투 지원·기갑·작전 각각 8슬롯으로 총 32슬롯.
- 각 분야 마일스톤 1~4만 효과를 주며, 5~8은 추가 선택 슬롯으로 변동치가 없다.
- 각 분야 4번째 마일스톤은 대응 변수(`infantry_milestone_var`, `support_milestone_var`, `armor_milestone_var`, `operations_milestone_var`)를 미보유 시 1로 설정하고, 보유 시 1을 더한다. 모든 분야 완료 시 각 변수에 1회씩 반영된다.
- 전용 하위교리: 모두 육군 경험치 100, 해당 대교리 보유 조건, `ai_will_do = { base = 0 }`. 효과가 AI에 적용되지 않는다는 뜻과 AI가 스스로 선택할 가중치가 0이라는 뜻은 구분해야 한다.
- 대교리 AI 가중치: 기동전·화력 우세는 기본 1이고 비주요국이면 ×0, 대전략은 기본 2, 대규모 돌격은 기본 1.

## 목차

- [1. 기동전](#doctrine-1)
- [2. 화력 우세](#doctrine-2)
- [3. 대전략](#doctrine-3)
- [4. 대규모 돌격](#doctrine-4)

<a id="doctrine-1"></a>

## 1. 기동전 — `new_mobile_warfare`

### 대교리 기본 효과

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_unexpected_thrust` |
| 국가 전체 | 육군 속도 계수 `army_speed_factor` | `+0.1` |
| 국가 전체 | 기갑 공격 계수 `army_armor_attack_factor` | `+0.1` |
| 모든 보병 `category_all_infantry` | 방어 `defense` | `+0.05` |
| 모든 기갑 `category_all_armor` | 대인 공격 `soft_attack` | `+0.1` |
| 모든 기갑 `category_all_armor` | 대전차 공격 `hard_attack` | `+0.05` |
| 모든 기갑 `category_all_armor` | 관통 `ap_attack` | `+0.1` |
| 모든 기갑 `category_all_armor` | 장갑 `armor_value` | `+0.03` |
| 모든 기갑 `category_all_armor` | 돌파 `breakthrough` | `+0.05` |
| 모든 기갑 `category_all_armor` | 최대 속도 `maximum_speed` | `+0.1` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 최대 조직력 `max_organisation` | `+10` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 대인 공격 `soft_attack` | `+0.05` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 돌파 `breakthrough` | `+0.05` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 최대 속도 `maximum_speed` | `+0.1` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.05` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.05` |
| `equipment_bonus[heavy_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.05` |
| `equipment_bonus[modern_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 `armored_car` | 제압 계수 `suppression_factor` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.5` |
| 장갑차 수색대 `armored_car_recon` | 선제권 `initiative` | `+0.01` |
| 장갑차 수색대 `armored_car_recon` | 최대 조직력 `max_organisation` | `+5` |

### 대교리 마일스톤

#### 보병 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화 보병 `motorized` | 대인 공격 `soft_attack` | `+0.1` |
| 차량화 보병 `motorized` | 대전차 공격 `hard_attack` | `+0.05` |
| 차량화 보병 `motorized` | 돌파 `breakthrough` | `+0.05` |
| 기계화 보병 `mechanized` | 대인 공격 `soft_attack` | `+0.1` |
| 기계화 보병 `mechanized` | 대전차 공격 `hard_attack` | `+0.05` |
| 기계화 보병 `mechanized` | 돌파 `breakthrough` | `+0.1` |
| 장갑차 `armored_car` | 대인 공격 `soft_attack` | `+0.1` |
| 장갑차 `armored_car` | 대전차 공격 `hard_attack` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.006` |

#### 보병 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_delay` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 최대 조직력 `max_organisation` | `+15` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 조직력 회복 `default_morale` | `+0.1` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 방어 `defense` | `+0.05` |
| `equipment_bonus[mechanized_equipment; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[mechanized_equipment; instant=yes]` | 방어 `defense` | `+0.05` |
| `equipment_bonus[armored_car_equipment; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[armored_car_equipment; instant=yes]` | 방어 `defense` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.006` |

#### 보병 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 이동 중 조직력 손실 `org_loss_when_moving` | `-0.15` |
| 차량화 보병 `motorized` | 최대 속도 `maximum_speed` | `+0.15` |
| 기계화 보병 `mechanized` | 최대 속도 `maximum_speed` | `+0.15` |
| 장갑차 `armored_car` | 최대 속도 `maximum_speed` | `+0.15` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 보급 소모 `supply_consumption` | `-0.02` |

#### 보병 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.05` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 선제권 `initiative` | `+0.02` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.01` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 보병 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 전투 지원 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 연대 지원 대대 `category_regimental_support_battalions` | 대전차 공격 `hard_attack` | `+0.1` |
| 연대 지원 대대 `category_regimental_support_battalions` | 대인 공격 `soft_attack` | `+0.05` |
| 기동 대전차 `category_mobile_anti_tank` | 대전차 공격 `hard_attack` | `+0.1` |
| 기동 대전차 `category_mobile_anti_tank` | 관통 `ap_attack` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 대인 공격 `soft_attack` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 대전차 공격 `hard_attack` | `+0.05` |

#### 전투 지원 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_overwhelming_fire` |
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `+10` |
| 지원 대대 `category_support_battalions` | 방어 `defense` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 최대 조직력 `max_organisation` | `+5` |
| 장갑차 수색대 `armored_car_recon` | 방어 `defense` | `+0.05` |

#### 전투 지원 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화 화력 지원 `mot_fire_support` | 최대 속도 `maximum_speed` | `+0.15` |
| 차량화 화력 지원 `mot_fire_support` | 보급 소모 `supply_consumption` | `-0.02` |
| 정비중대 `maintenance_company` | 최대 조직력 `max_organisation` | `+10` |
| 장갑차 수색대 `armored_car_recon` | 최대 속도 `maximum_speed` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` | 보급 소모 `supply_consumption` | `-0.02` |

#### 전투 지원 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `+1` |
| 국가 전체 | 육군 연료 소모 계수 `army_fuel_consumption_factor` | `-0.1` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` | 선제권 `initiative` | `+0.01` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 전투 지원 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 기갑 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_breakthrough` |
| 전차 `category_tanks` | 대전차 공격 `hard_attack` | `+0.1` |
| 전차 `category_tanks` | 대인 공격 `soft_attack` | `+0.05` |
| 전차 `category_tanks` | 돌파 `breakthrough` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

#### 기갑 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `+10` |
| 모든 기갑 `category_all_armor` | 조직력 회복 `default_morale` | `+0.1` |
| 모든 기갑 `category_all_armor` | 방어 `defense` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.006` |

#### 기갑 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 기갑 속도 계수 `army_armor_speed_factor` | `+0.1` |
| 모든 기갑 `category_all_armor` | 최대 속도 `maximum_speed` | `+0.15` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.1` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.1` |
| `equipment_bonus[heavy_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.1` |
| `equipment_bonus[modern_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

#### 기갑 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_blitz` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `+25` |
| 전차 `category_tanks` | 선제권 `initiative` | `+0.02` |
| 전차 `category_tanks` | 돌파 `breakthrough` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.01` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 기갑 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 작전 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 공격 중 이동 속도 계수 `army_attack_speed_factor` | `+0.15` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.03` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.03` |

#### 작전 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_tactical_withdrawal` |
| 국가 전체 | 낮은 조직력 상태의 조직력 손실 계수 `org_loss_at_low_org_factor` | `-0.2` |
| 국가 전체 | 기갑 방어 계수 `army_armor_defence_factor` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.006` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.006` |

#### 작전 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.03` |
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `-0.05` |
| 국가 전체 | 육군 연료 소모 계수 `army_fuel_consumption_factor` | `-0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

#### 작전 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_backhand_blow` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.1` |
| 국가 전체 | 돌파 계수 `breakthrough_factor` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.006` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.006` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 작전 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

### 전용 하위교리

#### 기계화 선봉 — 보병 / `gdo_mechanized_vanguard`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 최대 조직력 `max_organisation` | `+10` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 대인 공격 `soft_attack` | `+0.05` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.006` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

**1단계: 차량 종대 행군** — `motorized_column_march`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화 보병 `motorized` | 최대 속도 `maximum_speed` | `+0.1` |
| 기계화 보병 `mechanized` | 최대 속도 `maximum_speed` | `+0.1` |
| 장갑차 `armored_car` | 최대 속도 `maximum_speed` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.1` |

**2단계: 트럭 수송 예비대** — `truck_borne_reserves`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 최대 조직력 `max_organisation` | `+10` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 조직력 회복 `default_morale` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.01` |

**3단계: 반궤도 강습** — `halftrack_assault`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 기계화 보병 `mechanized` | 대인 공격 `soft_attack` | `+0.1` |
| 기계화 보병 `mechanized` | 대전차 공격 `hard_attack` | `+0.05` |
| 기계화 보병 `mechanized` | 돌파 `breakthrough` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

**4단계: 승차 추격** — `mounted_pursuit`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 장갑차 `armored_car` | 대인 공격 `soft_attack` | `+0.1` |
| 장갑차 `armored_car` | 대전차 공격 `hard_attack` | `+0.05` |
| 장갑차 `armored_car` | 돌파 `breakthrough` | `+0.05` |
| 장갑차 `armored_car` | 최대 조직력 `max_organisation` | `+5` |
| 장갑차 `armored_car` | 제압 계수 `suppression_factor` | `+0.1` |
| `equipment_bonus[armored_car_equipment; instant=yes]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` | 선제권 `initiative` | `+0.01` |

**5단계: 선봉 교리** — `vanguard_doctrine`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 이동 중 조직력 손실 `org_loss_when_moving` | `-0.1` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 조직력 회복 `default_morale` | `+0.2` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.01` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

#### 차량화 지원단 — 전투 지원 / `gdo_motorized_support`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `+5` |
| 차량화 수색대 `mot_recon` | 최대 속도 `maximum_speed` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` | 선제권 `initiative` | `+0.01` |
| 장갑차 수색대 `armored_car_recon` | 최대 조직력 `max_organisation` | `+5` |
| 장갑차 수색대 `armored_car_recon` | 최대 속도 `maximum_speed` | `+0.1` |

**1단계: 차량 견인 포대** — `truck_drawn_batteries`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화 포병 대대 `mot_artillery_brigade` | 대인 공격 `soft_attack` | `+0.15` |
| 차량화 포병 대대 `mot_artillery_brigade` | 최대 속도 `maximum_speed` | `+0.1` |

**2단계: 전방 정찰막** — `forward_recon_screen`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화 수색대 `mot_recon` | 정찰 `recon` | `+0.25` |
| 차량화 수색대 `mot_recon` | 대인 공격 `soft_attack` | `+0.15` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.5` |
| 장갑차 수색대 `armored_car_recon` | 대인 공격 `soft_attack` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` | 대전차 공격 `hard_attack` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 선제권 `initiative` | `+0.02` |
| 장갑차 수색대 `armored_car_recon` | 최대 조직력 `max_organisation` | `+5` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.01` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.01` |

**3단계: 기동 대전차막** — `mobile_antitank_screen`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화 대전차 대대 `mot_anti_tank_brigade` | 대전차 공격 `hard_attack` | `+0.15` |
| 차량화 대전차 대대 `mot_anti_tank_brigade` | 관통 `ap_attack` | `+0.1` |
| 기동 대전차 `category_mobile_anti_tank` | 대전차 공격 `hard_attack` | `+0.05` |
| 기동 대전차 `category_mobile_anti_tank` | 관통 `ap_attack` | `+0.05` |

**4단계: 야전 정비 종대** — `field_repair_columns`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 정비중대 `maintenance_company` | 최대 조직력 `max_organisation` | `+10` |

**5단계: 종대 보급 행군** — `column_supply_march`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `-0.05` |
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `+10` |
| 지원 대대 `category_support_battalions` | 조직력 회복 `default_morale` | `+0.15` |

#### 돌파 기갑 — 기갑 / `gdo_breakthrough_armor`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 전차 `category_tanks` | 대전차 공격 `hard_attack` | `+0.05` |
| 전차 `category_tanks` | 대인 공격 `soft_attack` | `+0.05` |
| 전차 `category_tanks` | 돌파 `breakthrough` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.006` |

**1단계: 차체 집중 운용** — `concentrated_hulls`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 중형전차 `medium_armor` | 대전차 공격 `hard_attack` | `+0.1` |
| 중형전차 `medium_armor` | 대인 공격 `soft_attack` | `+0.05` |
| 중형전차 `medium_armor` | 관통 `ap_attack` | `+0.05` |
| 중형전차 `medium_armor` | 돌파 `breakthrough` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.01` |

**2단계: 중전차 선봉** — `heavy_spearhead`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 중전차 `heavy_armor` | 대전차 공격 `hard_attack` | `+0.1` |
| 중전차 `heavy_armor` | 방어 `defense` | `+0.05` |
| 중전차 `heavy_armor` | 돌파 `breakthrough` | `+0.15` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

**3단계: 차체 은폐 진지** — `hull_down_positions`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 전차 `category_tanks` | 방어 `defense` | `+0.1` |
| 전차 `category_tanks` | 최대 조직력 `max_organisation` | `+5` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.006` |

**4단계: 확전 차단막** — `exploitation_screen`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 장갑차 `armored_car` | 최대 속도 `maximum_speed` | `+0.15` |
| 장갑차 `armored_car` | 최대 조직력 `max_organisation` | `+10` |
| 장갑차 `armored_car` | 대인 공격 `soft_attack` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.5` |
| 장갑차 수색대 `armored_car_recon` | 최대 속도 `maximum_speed` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` | 선제권 `initiative` | `+0.01` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

**5단계: 충격 쐐기** — `shock_wedge`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 전차 `category_tanks` | 대인 공격 `soft_attack` | `+0.1` |
| 전차 `category_tanks` | 돌파 `breakthrough` | `+0.1` |
| 전차 `category_tanks` | 조직력 회복 `default_morale` | `+0.1` |
| 전차 `category_tanks` | 선제권 `initiative` | `+0.02` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.01` |

#### 전격 지휘 — 작전 / `gdo_blitz_command`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 이동 중 조직력 손실 `org_loss_when_moving` | `-0.1` |
| 국가 전체 | 육군 속도 계수 `army_speed_factor` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` | 선제권 `initiative` | `+0.01` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.006` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.006` |

**1단계: 무전망 지휘** — `radio_net_command`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.05` |
| 통신중대 `signal_company` | 최대 조직력 `max_organisation` | `+10` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.01` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.01` |

**2단계: 종심 돌진** — `deep_thrust`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 기갑 공격 계수 `army_armor_attack_factor` | `+0.05` |
| 국가 전체 | 육군 속도 계수 `army_speed_factor` | `+0.05` |
| 국가 전체 | 돌파 계수 `breakthrough_factor` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

**3단계: 추격 명령** — `pursuit_orders`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 공격 중 이동 속도 계수 `army_attack_speed_factor` | `+0.15` |
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.02` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` | 최대 속도 `maximum_speed` | `+0.05` |

**4단계: 포위망 소탕** — `pocket_reduction`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 기갑 `category_all_armor` | 대인 공격 `soft_attack` | `+0.1` |
| 모든 기갑 `category_all_armor` | 대전차 공격 `hard_attack` | `+0.05` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 대인 공격 `soft_attack` | `+0.05` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 대전차 공격 `hard_attack` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `+0.01` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `+0.01` |

**5단계: 작전 속도** — `operational_tempo`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 낮은 조직력 상태의 조직력 손실 계수 `org_loss_at_low_org_factor` | `-0.15` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `+15` |
| 장갑차 수색대 `armored_car_recon` | 선제권 `initiative` | `+0.01` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `+0.05` |

### 전부 완료 시 누적표

대교리 기본 + 전체 마일스톤 + 전용 하위교리 4개의 즉시 효과·전체 보상. 공통 하위교리는 포함하지 않았다.

| 적용 대상·경로 | 변동치 | 대교리 기본 | 마일스톤 합계 | 전용 하위교리 합계 | 전체 합계 |
|---|---|---:|---:|---:|---:|
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `0` | `+1` | `0` | `+1` |
| 국가 전체 | 기갑 공격 계수 `army_armor_attack_factor` | `+0.1` | `0` | `+0.05` | `+0.15` |
| 국가 전체 | 기갑 방어 계수 `army_armor_defence_factor` | `0` | `+0.05` | `0` | `+0.05` |
| 국가 전체 | 기갑 속도 계수 `army_armor_speed_factor` | `0` | `+0.1` | `0` | `+0.1` |
| 국가 전체 | 공격 중 이동 속도 계수 `army_attack_speed_factor` | `0` | `+0.15` | `+0.15` | `+0.3` |
| 국가 전체 | 육군 연료 소모 계수 `army_fuel_consumption_factor` | `0` | `-0.2` | `0` | `-0.2` |
| 국가 전체 | 육군 속도 계수 `army_speed_factor` | `+0.1` | `0` | `+0.1` | `+0.2` |
| 국가 전체 | 돌파 계수 `breakthrough_factor` | `0` | `+0.1` | `+0.05` | `+0.15` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `0` | `+0.15` | `+0.05` | `+0.2` |
| 국가 전체 | 충원율 `land_reinforce_rate` | `0` | `+0.03` | `+0.02` | `+0.05` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `0` | `+25` | `+15` | `+40` |
| 국가 전체 | 낮은 조직력 상태의 조직력 손실 계수 `org_loss_at_low_org_factor` | `0` | `-0.2` | `-0.15` | `-0.35` |
| 국가 전체 | 이동 중 조직력 손실 `org_loss_when_moving` | `0` | `-0.15` | `-0.2` | `-0.35` |
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `0` | `-0.05` | `-0.05` | `-0.1` |
| 장갑차 `armored_car` | 돌파 `breakthrough` | `0` | `0` | `+0.05` | `+0.05` |
| 장갑차 `armored_car` | 대전차 공격 `hard_attack` | `0` | `+0.05` | `+0.05` | `+0.1` |
| 장갑차 `armored_car` | 최대 조직력 `max_organisation` | `0` | `0` | `+15` | `+15` |
| 장갑차 `armored_car` | 최대 속도 `maximum_speed` | `0` | `+0.15` | `+0.25` | `+0.4` |
| 장갑차 `armored_car` | 대인 공격 `soft_attack` | `0` | `+0.1` | `+0.2` | `+0.3` |
| 장갑차 `armored_car` | 제압 계수 `suppression_factor` | `+0.25` | `0` | `+0.1` | `+0.35` |
| 장갑차 수색대 `armored_car_recon` | 방어 `defense` | `0` | `+0.05` | `0` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` | 대전차 공격 `hard_attack` | `0` | `+0.05` | `+0.05` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` | 선제권 `initiative` | `+0.01` | `+0.01` | `+0.07` | `+0.09` |
| 장갑차 수색대 `armored_car_recon` | 최대 조직력 `max_organisation` | `+5` | `+5` | `+10` | `+20` |
| 장갑차 수색대 `armored_car_recon` | 최대 속도 `maximum_speed` | `0` | `+0.1` | `+0.25` | `+0.35` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.5` | `+0.75` | `+2.5` | `+3.75` |
| 장갑차 수색대 `armored_car_recon` | 대인 공격 `soft_attack` | `0` | `+0.05` | `+0.1` | `+0.15` |
| 장갑차 수색대 `armored_car_recon` | 보급 소모 `supply_consumption` | `0` | `-0.02` | `0` | `-0.02` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 선제권 `initiative` | `0` | `+0.028` | `+0.068` | `+0.096` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 최대 속도 `maximum_speed` | `0` | `+0.18` | `+0.35` | `+0.53` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 선제권 `initiative` | `0` | `+0.034` | `+0.062` | `+0.096` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 최대 속도 `maximum_speed` | `0` | `+0.18` | `+0.4` | `+0.58` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_vehicle_infantry; 기본 모드]` | 보급 소모 `supply_consumption` | `0` | `-0.02` | `0` | `-0.02` |
| 모든 기갑 `category_all_armor` | 관통 `ap_attack` | `+0.1` | `0` | `0` | `+0.1` |
| 모든 기갑 `category_all_armor` | 장갑 `armor_value` | `+0.03` | `0` | `0` | `+0.03` |
| 모든 기갑 `category_all_armor` | 돌파 `breakthrough` | `+0.05` | `0` | `0` | `+0.05` |
| 모든 기갑 `category_all_armor` | 조직력 회복 `default_morale` | `0` | `+0.1` | `0` | `+0.1` |
| 모든 기갑 `category_all_armor` | 방어 `defense` | `0` | `+0.05` | `0` | `+0.05` |
| 모든 기갑 `category_all_armor` | 대전차 공격 `hard_attack` | `+0.05` | `0` | `+0.05` | `+0.1` |
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `0` | `+10` | `0` | `+10` |
| 모든 기갑 `category_all_armor` | 최대 속도 `maximum_speed` | `+0.1` | `+0.15` | `0` | `+0.25` |
| 모든 기갑 `category_all_armor` | 대인 공격 `soft_attack` | `+0.1` | `0` | `+0.1` | `+0.2` |
| 모든 보병 `category_all_infantry` | 방어 `defense` | `+0.05` | `0` | `0` | `+0.05` |
| 기동 대전차 `category_mobile_anti_tank` | 관통 `ap_attack` | `0` | `+0.05` | `+0.05` | `+0.1` |
| 기동 대전차 `category_mobile_anti_tank` | 대전차 공격 `hard_attack` | `0` | `+0.1` | `+0.05` | `+0.15` |
| 연대 지원 대대 `category_regimental_support_battalions` | 대전차 공격 `hard_attack` | `0` | `+0.1` | `0` | `+0.1` |
| 연대 지원 대대 `category_regimental_support_battalions` | 대인 공격 `soft_attack` | `0` | `+0.05` | `0` | `+0.05` |
| 지원 대대 `category_support_battalions` | 조직력 회복 `default_morale` | `0` | `0` | `+0.15` | `+0.15` |
| 지원 대대 `category_support_battalions` | 방어 `defense` | `0` | `+0.05` | `0` | `+0.05` |
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `0` | `+10` | `+15` | `+25` |
| 전차 `category_tanks` | 돌파 `breakthrough` | `0` | `+0.1` | `+0.15` | `+0.25` |
| 전차 `category_tanks` | 조직력 회복 `default_morale` | `0` | `0` | `+0.1` | `+0.1` |
| 전차 `category_tanks` | 방어 `defense` | `0` | `0` | `+0.1` | `+0.1` |
| 전차 `category_tanks` | 대전차 공격 `hard_attack` | `0` | `+0.1` | `+0.05` | `+0.15` |
| 전차 `category_tanks` | 선제권 `initiative` | `0` | `+0.02` | `+0.02` | `+0.04` |
| 전차 `category_tanks` | 최대 조직력 `max_organisation` | `0` | `0` | `+5` | `+5` |
| 전차 `category_tanks` | 대인 공격 `soft_attack` | `0` | `+0.05` | `+0.15` | `+0.2` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 돌파 `breakthrough` | `+0.05` | `0` | `0` | `+0.05` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 조직력 회복 `default_morale` | `0` | `+0.1` | `+0.25` | `+0.35` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 방어 `defense` | `0` | `+0.05` | `0` | `+0.05` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 대전차 공격 `hard_attack` | `0` | `0` | `+0.05` | `+0.05` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 선제권 `initiative` | `0` | `+0.02` | `0` | `+0.02` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 최대 조직력 `max_organisation` | `+10` | `+15` | `+20` | `+45` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 최대 속도 `maximum_speed` | `+0.1` | `0` | `+0.05` | `+0.15` |
| 차량화·기계화 보병 범주 `category_vehicle_infantry` | 대인 공격 `soft_attack` | `+0.05` | `0` | `+0.1` | `+0.15` |
| `equipment_bonus[armored_car_equipment; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `0` | `+0.05` |
| `equipment_bonus[armored_car_equipment; instant=yes]` | 방어 `defense` | `0` | `+0.05` | `0` | `+0.05` |
| `equipment_bonus[armored_car_equipment; instant=yes]` | 최대 속도 `maximum_speed` | `0` | `0` | `+0.05` | `+0.05` |
| `equipment_bonus[heavy_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.05` | `+0.1` | `0` | `+0.15` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.05` | `+0.1` | `0` | `+0.15` |
| `equipment_bonus[mechanized_equipment; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `0` | `+0.05` |
| `equipment_bonus[mechanized_equipment; instant=yes]` | 방어 `defense` | `0` | `+0.05` | `0` | `+0.05` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.05` | `+0.1` | `0` | `+0.15` |
| `equipment_bonus[modern_tank_chassis; instant=yes]` | 최대 속도 `maximum_speed` | `+0.05` | `+0.1` | `0` | `+0.15` |
| 중전차 `heavy_armor` | 돌파 `breakthrough` | `0` | `0` | `+0.15` | `+0.15` |
| 중전차 `heavy_armor` | 방어 `defense` | `0` | `0` | `+0.05` | `+0.05` |
| 중전차 `heavy_armor` | 대전차 공격 `hard_attack` | `0` | `0` | `+0.1` | `+0.1` |
| 정비중대 `maintenance_company` | 최대 조직력 `max_organisation` | `0` | `+10` | `+10` | `+20` |
| 기계화 보병 `mechanized` | 돌파 `breakthrough` | `0` | `+0.1` | `+0.1` | `+0.2` |
| 기계화 보병 `mechanized` | 대전차 공격 `hard_attack` | `0` | `+0.05` | `+0.05` | `+0.1` |
| 기계화 보병 `mechanized` | 최대 속도 `maximum_speed` | `0` | `+0.15` | `+0.1` | `+0.25` |
| 기계화 보병 `mechanized` | 대인 공격 `soft_attack` | `0` | `+0.1` | `+0.1` | `+0.2` |
| 중형전차 `medium_armor` | 관통 `ap_attack` | `0` | `0` | `+0.05` | `+0.05` |
| 중형전차 `medium_armor` | 돌파 `breakthrough` | `0` | `0` | `+0.1` | `+0.1` |
| 중형전차 `medium_armor` | 대전차 공격 `hard_attack` | `0` | `0` | `+0.1` | `+0.1` |
| 중형전차 `medium_armor` | 대인 공격 `soft_attack` | `0` | `0` | `+0.05` | `+0.05` |
| 차량화 대전차 대대 `mot_anti_tank_brigade` | 관통 `ap_attack` | `0` | `0` | `+0.1` | `+0.1` |
| 차량화 대전차 대대 `mot_anti_tank_brigade` | 대전차 공격 `hard_attack` | `0` | `0` | `+0.15` | `+0.15` |
| 차량화 포병 대대 `mot_artillery_brigade` | 최대 속도 `maximum_speed` | `0` | `0` | `+0.1` | `+0.1` |
| 차량화 포병 대대 `mot_artillery_brigade` | 대인 공격 `soft_attack` | `0` | `0` | `+0.15` | `+0.15` |
| 차량화 화력 지원 `mot_fire_support` | 최대 속도 `maximum_speed` | `0` | `+0.15` | `0` | `+0.15` |
| 차량화 화력 지원 `mot_fire_support` | 보급 소모 `supply_consumption` | `0` | `-0.02` | `0` | `-0.02` |
| 차량화 수색대 `mot_recon` | 최대 속도 `maximum_speed` | `0` | `0` | `+0.1` | `+0.1` |
| 차량화 수색대 `mot_recon` | 정찰 `recon` | `0` | `0` | `+0.25` | `+0.25` |
| 차량화 수색대 `mot_recon` | 대인 공격 `soft_attack` | `0` | `0` | `+0.15` | `+0.15` |
| 차량화 보병 `motorized` | 돌파 `breakthrough` | `0` | `+0.05` | `0` | `+0.05` |
| 차량화 보병 `motorized` | 대전차 공격 `hard_attack` | `0` | `+0.05` | `0` | `+0.05` |
| 차량화 보병 `motorized` | 최대 속도 `maximum_speed` | `0` | `+0.15` | `+0.1` | `+0.25` |
| 차량화 보병 `motorized` | 대인 공격 `soft_attack` | `0` | `+0.1` | `0` | `+0.1` |
| 통신중대 `signal_company` | 최대 조직력 `max_organisation` | `0` | `0` | `+10` | `+10` |

**해금 전술(중복 제거):** `tactic_unexpected_thrust`, `tactic_delay`, `tactic_overwhelming_fire`, `tactic_breakthrough`, `tactic_blitz`, `tactic_tactical_withdrawal`, `tactic_backhand_blow`.

<a id="doctrine-2"></a>

## 2. 화력 우세 — `superior_firepower`

### 대교리 기본 효과

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_overwhelming_fire` |
| 국가 전체 | 포병 공격 계수 `army_artillery_attack_factor` | `+0.1` |
| 국가 전체 | CAS 존재 보너스 계수 `air_cas_present_factor` | `+0.1` |
| 국가 전체 | 제공권 보너스 계수 `army_bonus_air_superiority_factor` | `+0.1` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.05` |
| 전열 포병 `category_line_artillery` | 대인 공격 `soft_attack` | `+0.15` |
| 지원 포병 `category_support_artillery` | 대인 공격 `soft_attack` | `+0.1` |
| 보병포 `field_guns` | 대인 공격 `soft_attack` | `+0.1` |
| 전차 `category_tanks` | 관통 `ap_attack` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대인 공격 `soft_attack` | `+0.03` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대전차 공격 `hard_attack` | `+0.03` |

### 대교리 마일스톤

#### 보병 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `+0.1` |
| 모든 보병 `category_all_infantry` | 돌파 `breakthrough` | `+0.1` |
| 보병포 `field_guns` | 대인 공격 `soft_attack` | `+0.25` |

#### 보병 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_elastic_defense` |
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `+15` |
| 모든 보병 `category_all_infantry` | 방어 `defense` | `+0.15` |
| 국가 전체 | CAS 피해 감소 `cas_damage_reduction` | `+0.1` |

#### 보병 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `-0.05` |
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.03` |

#### 보병 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `+1` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.1` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 보병 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 전투 지원 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_barrage` |
| 전열 포병 `category_line_artillery` | 대인 공격 `soft_attack` | `+0.2` |
| 로켓포 `category_rocket_artillery` | 대인 공격 `soft_attack` | `+0.2` |
| 대전차 `category_anti_tank` | 대전차 공격 `hard_attack` | `+0.2` |
| 대전차 `category_anti_tank` | 관통 `ap_attack` | `+0.15` |
| 기동 대전차 `category_mobile_anti_tank` | 대전차 공격 `hard_attack` | `+0.1` |
| 기동 대전차 `category_mobile_anti_tank` | 관통 `ap_attack` | `+0.05` |

#### 전투 지원 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `+15` |
| 포병 `category_artillery` | 방어 `defense` | `+0.1` |
| 대공포 포대 `anti_air_battery` | 대공 공격 `air_attack` | `+0.2` |
| 대공포 포대 `anti_air_battery` | 최대 조직력 `max_organisation` | `+5` |

#### 전투 지원 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 포병 `category_artillery` | 보급 소모 `supply_consumption` | `-0.03` |
| 포병 대대 `artillery_brigade` | 최대 속도 `maximum_speed` | `+0.1` |

#### 전투 지원 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 포병 공격 계수 `army_artillery_attack_factor` | `+0.1` |
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `+1` |
| 국가 전체 | CAS 조직력 피해 계수 `air_close_air_support_org_damage_factor` | `+0.15` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 전투 지원 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 기갑 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 자주포 `category_self_propelled_artillery` | 대인 공격 `soft_attack` | `+0.25` |
| 전차 `category_tanks` | 대인 공격 `soft_attack` | `+0.2` |
| 전차 `category_tanks` | 대전차 공격 `hard_attack` | `+0.2` |
| 전차 `category_tanks` | 관통 `ap_attack` | `+0.1` |
| 구축전차 `category_tank_destroyers` | 대전차 공격 `hard_attack` | `+0.2` |
| 구축전차 `category_tank_destroyers` | 관통 `ap_attack` | `+0.15` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대인 공격 `soft_attack` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대전차 공격 `hard_attack` | `+0.05` |

#### 기갑 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_delay` |
| 전군 `category_army` | 조직력 회복 `default_morale` | `+0.2` |
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `+12` |
| 모든 기갑 `category_all_armor` | 방어 `defense` | `+0.1` |

#### 기갑 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.02` |
| 모든 기갑 `category_all_armor` | 신뢰성 `reliability` | `+0.1` |
| 자주대공포 `category_self_propelled_anti_air` | 대공 공격 `air_attack` | `+0.2` |

#### 기갑 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_infantry_charge` |
| 화력 지원 `fire_support` | 대인 공격 `soft_attack` | `+0.2` |
| 화력 지원 `fire_support` | 대전차 공격 `hard_attack` | `+0.1` |
| 모든 기갑 `category_all_armor` | 돌파 `breakthrough` | `+0.1` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[heavy_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[modern_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대인 공격 `soft_attack` | `+0.05` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 기갑 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 작전 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `+0.1` |
| 국가 전체 | 공격 중 이동 속도 계수 `army_attack_speed_factor` | `+0.1` |
| 국가 전체 | 기갑 공격 계수 `army_armor_attack_factor` | `+0.05` |
| 국가 전체 | CAS 존재 보너스 계수 `air_cas_present_factor` | `+0.1` |

#### 작전 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_tactical_withdrawal` |
| 국가 전체 | 낮은 조직력 상태의 조직력 손실 계수 `org_loss_at_low_org_factor` | `-0.15` |
| 국가 전체 | 핵심 영토 방어 계수 `army_core_defence_factor` | `+0.1` |
| 전군 `category_army` | 조직력 회복 `default_morale` | `+0.2` |

#### 작전 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `-0.05` |
| 국가 전체 | 경험치 손실 계수 `experience_loss_factor` | `-0.1` |
| 국가 전체 | 적 제공권 보너스 계수 `enemy_army_bonus_air_superiority_factor` | `-0.1` |

#### 작전 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_relentless_assault` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `+25` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.1` |
| 국가 전체 | 제공권 보너스 계수 `army_bonus_air_superiority_factor` | `+0.15` |
| 국가 전체 | CAS 조직력 피해 계수 `air_close_air_support_org_damage_factor` | `+0.15` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 작전 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

### 전용 하위교리

#### 보병 직협 화력 — 보병 / `gdo_infantry_gun_support`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 연대 지원 포병 `category_regimental_support_artillery` | 대인 공격 `soft_attack` | `+0.1` |

**1단계: 편제 포대** — `organic_gun_batteries`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 보병포 `field_guns` | 대인 공격 `soft_attack` | `+0.2` |
| 보병포 `field_guns` | 최대 조직력 `max_organisation` | `+5` |

**2단계: 중화기 소대** — `heavy_weapons_platoons`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 화력 지원 `fire_support` | 대인 공격 `soft_attack` | `+0.2` |
| 화력 지원 `fire_support` | 방어 `defense` | `+0.1` |

**3단계: 이동 탄막** — `walking_barrage`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 보병 `category_all_infantry` | 돌파 `breakthrough` | `+0.15` |

**4단계: 전방 관측반** — `forward_observers`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 포병 공격 계수 `army_artillery_attack_factor` | `+0.05` |
| 국가 전체 | CAS 존재 보너스 계수 `air_cas_present_factor` | `+0.05` |
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `+0.1` |

**5단계: 방어 사격 계획** — `defensive_fire_plan`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 보병 `category_all_infantry` | 방어 `defense` | `+0.15` |
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `+10` |

#### 포병 집중 — 전투 지원 / `gdo_massed_battery`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 전열 포병 `category_line_artillery` | 대인 공격 `soft_attack` | `+0.1` |

**1단계: 포대 집결** — `battery_massing`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 포병 대대 `artillery_brigade` | 대인 공격 `soft_attack` | `+0.2` |

**2단계: 이동 탄막** — `rolling_barrage`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 로켓포 `category_rocket_artillery` | 대인 공격 `soft_attack` | `+0.2` |
| 전열 포병 `category_line_artillery` | 대인 공격 `soft_attack` | `+0.1` |

**3단계: 포반 숙달 훈련** — `gun_crew_drill`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 포병 `category_artillery` | 최대 조직력 `max_organisation` | `+10` |
| 포병 `category_artillery` | 방어 `defense` | `+0.1` |
| 대전차 `category_anti_tank` | 대전차 공격 `hard_attack` | `+0.15` |
| 대전차 `category_anti_tank` | 관통 `ap_attack` | `+0.1` |

**4단계: 탄약 종대** — `ammunition_columns`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 포병 `category_artillery` | 보급 소모 `supply_consumption` | `-0.03` |

**5단계: 집중 사격 계획** — `concentrated_fireplan`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 포병 공격 계수 `army_artillery_attack_factor` | `+0.1` |
| 국가 전체 | CAS 존재 보너스 계수 `air_cas_present_factor` | `+0.05` |
| 전열 포병 `category_line_artillery` | 대인 공격 `soft_attack` | `+0.15` |

#### 돌격포 포대 — 기갑 / `gdo_assault_gun_battery`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 자주포 `category_self_propelled_artillery` | 대인 공격 `soft_attack` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대전차 공격 `hard_attack` | `+0.03` |

**1단계: 직접 조준 지원** — `direct_fire_support`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 경자주포 대대 `light_sp_artillery_brigade` | 대인 공격 `soft_attack` | `+0.2` |
| 중형 자주포 대대 `medium_sp_artillery_brigade` | 대인 공격 `soft_attack` | `+0.2` |

**2단계: 중돌격포** — `heavy_assault_guns`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 중자주포 대대 `heavy_sp_artillery_brigade` | 대인 공격 `soft_attack` | `+0.25` |
| 중자주포 대대 `heavy_sp_artillery_brigade` | 돌파 `breakthrough` | `+0.1` |

**3단계: 전차·보병 사격조** — `tank_infantry_fire_teams`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 전차 `category_tanks` | 대인 공격 `soft_attack` | `+0.2` |
| 전차 `category_tanks` | 대전차 공격 `hard_attack` | `+0.1` |
| 구축전차 `category_tank_destroyers` | 대전차 공격 `hard_attack` | `+0.2` |
| 구축전차 `category_tank_destroyers` | 관통 `ap_attack` | `+0.15` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대인 공격 `soft_attack` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대전차 공격 `hard_attack` | `+0.05` |

**4단계: 기동 대공 우산** — `mobile_flak_umbrella`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | CAS 피해 감소 `cas_damage_reduction` | `+0.1` |
| 자주대공포 `category_self_propelled_anti_air` | 대공 공격 `air_attack` | `+0.2` |
| 자주대공포 `category_self_propelled_anti_air` | 최대 조직력 `max_organisation` | `+5` |

**5단계: 장갑 포열** — `armored_gun_line`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 자주포 `category_self_propelled_artillery` | 최대 조직력 `max_organisation` | `+10` |
| 자주포 `category_self_propelled_artillery` | 방어 `defense` | `+0.15` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[heavy_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[modern_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |

#### 사격 지휘소 — 작전 / `gdo_fire_direction_center`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 포병 공격 계수 `army_artillery_attack_factor` | `+0.05` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.05` |
| 국가 전체 | CAS 존재 보너스 계수 `air_cas_present_factor` | `+0.05` |

**1단계: 전방 관측반** — `forward_observers`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | CAS 존재 보너스 계수 `air_cas_present_factor` | `+0.1` |
| 지원 포병 `category_support_artillery` | 대인 공격 `soft_attack` | `+0.2` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |

**2단계: 측지반** — `survey_sections`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 포병 공격 계수 `army_artillery_attack_factor` | `+0.05` |
| 포병 `category_artillery` | 대인 공격 `soft_attack` | `+0.1` |

**3단계: 중앙 통제** — `centralised_control`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.1` |
| 국가 전체 | 제공권 보너스 계수 `army_bonus_air_superiority_factor` | `+0.1` |

**4단계: 대포병 사격** — `counter_battery_fire`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | CAS 피해 감소 `cas_damage_reduction` | `+0.1` |
| 전열 포병 `category_line_artillery` | 방어 `defense` | `+0.15` |
| 전군 `category_army` | 조직력 회복 `default_morale` | `+0.1` |

**5단계: 사격 계획 통합** — `fire_plan_integration`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 포병 공격 계수 `army_artillery_attack_factor` | `+0.1` |
| 국가 전체 | CAS 조직력 피해 계수 `air_close_air_support_org_damage_factor` | `+0.15` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `+20` |

### 전부 완료 시 누적표

대교리 기본 + 전체 마일스톤 + 전용 하위교리 4개의 즉시 효과·전체 보상. 공통 하위교리는 포함하지 않았다.

| 적용 대상·경로 | 변동치 | 대교리 기본 | 마일스톤 합계 | 전용 하위교리 합계 | 전체 합계 |
|---|---|---:|---:|---:|---:|
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `0` | `+2` | `0` | `+2` |
| 국가 전체 | CAS 존재 보너스 계수 `air_cas_present_factor` | `+0.1` | `+0.1` | `+0.25` | `+0.45` |
| 국가 전체 | CAS 조직력 피해 계수 `air_close_air_support_org_damage_factor` | `0` | `+0.3` | `+0.15` | `+0.45` |
| 국가 전체 | 기갑 공격 계수 `army_armor_attack_factor` | `0` | `+0.05` | `0` | `+0.05` |
| 국가 전체 | 포병 공격 계수 `army_artillery_attack_factor` | `+0.1` | `+0.1` | `+0.35` | `+0.55` |
| 국가 전체 | 공격 중 이동 속도 계수 `army_attack_speed_factor` | `0` | `+0.1` | `0` | `+0.1` |
| 국가 전체 | 제공권 보너스 계수 `army_bonus_air_superiority_factor` | `+0.1` | `+0.15` | `+0.1` | `+0.35` |
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `0` | `+0.1` | `0` | `+0.1` |
| 국가 전체 | 핵심 영토 방어 계수 `army_core_defence_factor` | `0` | `+0.1` | `0` | `+0.1` |
| 국가 전체 | CAS 피해 감소 `cas_damage_reduction` | `0` | `+0.1` | `+0.2` | `+0.3` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.05` | `+0.2` | `+0.15` | `+0.4` |
| 국가 전체 | 적 제공권 보너스 계수 `enemy_army_bonus_air_superiority_factor` | `0` | `-0.1` | `0` | `-0.1` |
| 국가 전체 | 경험치 손실 계수 `experience_loss_factor` | `0` | `-0.1` | `0` | `-0.1` |
| 국가 전체 | 충원율 `land_reinforce_rate` | `0` | `+0.05` | `0` | `+0.05` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `0` | `+25` | `+20` | `+45` |
| 국가 전체 | 낮은 조직력 상태의 조직력 손실 계수 `org_loss_at_low_org_factor` | `0` | `-0.15` | `0` | `-0.15` |
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `0` | `-0.1` | `0` | `-0.1` |
| 대공포 포대 `anti_air_battery` | 대공 공격 `air_attack` | `0` | `+0.2` | `0` | `+0.2` |
| 대공포 포대 `anti_air_battery` | 최대 조직력 `max_organisation` | `0` | `+5` | `0` | `+5` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `0` | `0` | `+0.25` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대전차 공격 `hard_attack` | `+0.03` | `+0.05` | `+0.08` | `+0.16` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 대인 공격 `soft_attack` | `+0.03` | `+0.1` | `+0.05` | `+0.18` |
| 포병 대대 `artillery_brigade` | 최대 속도 `maximum_speed` | `0` | `+0.1` | `0` | `+0.1` |
| 포병 대대 `artillery_brigade` | 대인 공격 `soft_attack` | `0` | `0` | `+0.2` | `+0.2` |
| 모든 기갑 `category_all_armor` | 돌파 `breakthrough` | `0` | `+0.1` | `0` | `+0.1` |
| 모든 기갑 `category_all_armor` | 방어 `defense` | `0` | `+0.1` | `0` | `+0.1` |
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `0` | `+12` | `0` | `+12` |
| 모든 기갑 `category_all_armor` | 신뢰성 `reliability` | `0` | `+0.1` | `0` | `+0.1` |
| 모든 보병 `category_all_infantry` | 돌파 `breakthrough` | `0` | `+0.1` | `+0.15` | `+0.25` |
| 모든 보병 `category_all_infantry` | 방어 `defense` | `0` | `+0.15` | `+0.15` | `+0.3` |
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `0` | `+15` | `+10` | `+25` |
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `0` | `+0.1` | `+0.1` | `+0.2` |
| 대전차 `category_anti_tank` | 관통 `ap_attack` | `0` | `+0.15` | `+0.1` | `+0.25` |
| 대전차 `category_anti_tank` | 대전차 공격 `hard_attack` | `0` | `+0.2` | `+0.15` | `+0.35` |
| 전군 `category_army` | 조직력 회복 `default_morale` | `0` | `+0.4` | `+0.1` | `+0.5` |
| 포병 `category_artillery` | 방어 `defense` | `0` | `+0.1` | `+0.1` | `+0.2` |
| 포병 `category_artillery` | 최대 조직력 `max_organisation` | `0` | `0` | `+10` | `+10` |
| 포병 `category_artillery` | 대인 공격 `soft_attack` | `0` | `0` | `+0.1` | `+0.1` |
| 포병 `category_artillery` | 보급 소모 `supply_consumption` | `0` | `-0.03` | `-0.03` | `-0.06` |
| 전열 포병 `category_line_artillery` | 방어 `defense` | `0` | `0` | `+0.15` | `+0.15` |
| 전열 포병 `category_line_artillery` | 대인 공격 `soft_attack` | `+0.15` | `+0.2` | `+0.35` | `+0.7` |
| 기동 대전차 `category_mobile_anti_tank` | 관통 `ap_attack` | `0` | `+0.05` | `0` | `+0.05` |
| 기동 대전차 `category_mobile_anti_tank` | 대전차 공격 `hard_attack` | `0` | `+0.1` | `0` | `+0.1` |
| 연대 지원 포병 `category_regimental_support_artillery` | 대인 공격 `soft_attack` | `0` | `0` | `+0.1` | `+0.1` |
| 로켓포 `category_rocket_artillery` | 대인 공격 `soft_attack` | `0` | `+0.2` | `+0.2` | `+0.4` |
| 자주대공포 `category_self_propelled_anti_air` | 대공 공격 `air_attack` | `0` | `+0.2` | `+0.2` | `+0.4` |
| 자주대공포 `category_self_propelled_anti_air` | 최대 조직력 `max_organisation` | `0` | `0` | `+5` | `+5` |
| 자주포 `category_self_propelled_artillery` | 방어 `defense` | `0` | `0` | `+0.15` | `+0.15` |
| 자주포 `category_self_propelled_artillery` | 최대 조직력 `max_organisation` | `0` | `0` | `+10` | `+10` |
| 자주포 `category_self_propelled_artillery` | 대인 공격 `soft_attack` | `0` | `+0.25` | `+0.1` | `+0.35` |
| 지원 포병 `category_support_artillery` | 대인 공격 `soft_attack` | `+0.1` | `0` | `+0.2` | `+0.3` |
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `0` | `+15` | `0` | `+15` |
| 구축전차 `category_tank_destroyers` | 관통 `ap_attack` | `0` | `+0.15` | `+0.15` | `+0.3` |
| 구축전차 `category_tank_destroyers` | 대전차 공격 `hard_attack` | `0` | `+0.2` | `+0.2` | `+0.4` |
| 전차 `category_tanks` | 관통 `ap_attack` | `+0.05` | `+0.1` | `0` | `+0.15` |
| 전차 `category_tanks` | 대전차 공격 `hard_attack` | `0` | `+0.2` | `+0.1` | `+0.3` |
| 전차 `category_tanks` | 대인 공격 `soft_attack` | `0` | `+0.2` | `+0.2` | `+0.4` |
| `equipment_bonus[heavy_tank_chassis; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `+0.05` | `+0.1` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `+0.05` | `+0.1` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `+0.05` | `+0.1` |
| `equipment_bonus[modern_tank_chassis; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `+0.05` | `+0.1` |
| 보병포 `field_guns` | 최대 조직력 `max_organisation` | `0` | `0` | `+5` | `+5` |
| 보병포 `field_guns` | 대인 공격 `soft_attack` | `+0.1` | `+0.25` | `+0.2` | `+0.55` |
| 화력 지원 `fire_support` | 방어 `defense` | `0` | `0` | `+0.1` | `+0.1` |
| 화력 지원 `fire_support` | 대전차 공격 `hard_attack` | `0` | `+0.1` | `0` | `+0.1` |
| 화력 지원 `fire_support` | 대인 공격 `soft_attack` | `0` | `+0.2` | `+0.2` | `+0.4` |
| 중자주포 대대 `heavy_sp_artillery_brigade` | 돌파 `breakthrough` | `0` | `0` | `+0.1` | `+0.1` |
| 중자주포 대대 `heavy_sp_artillery_brigade` | 대인 공격 `soft_attack` | `0` | `0` | `+0.25` | `+0.25` |
| 경자주포 대대 `light_sp_artillery_brigade` | 대인 공격 `soft_attack` | `0` | `0` | `+0.2` | `+0.2` |
| 중형 자주포 대대 `medium_sp_artillery_brigade` | 대인 공격 `soft_attack` | `0` | `0` | `+0.2` | `+0.2` |

**해금 전술(중복 제거):** `tactic_overwhelming_fire`, `tactic_elastic_defense`, `tactic_barrage`, `tactic_delay`, `tactic_infantry_charge`, `tactic_tactical_withdrawal`, `tactic_relentless_assault`.

<a id="doctrine-3"></a>

## 3. 대전략 — `grand_battleplan`

### 대교리 기본 효과

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_planned_attack` |
| 국가 전체 | 최대 계획 `max_planning` | `+0.1` |
| 국가 전체 | 계획 속도 `planning_speed` | `+0.15` |
| 국가 전체 | 계획 감소율 계수 `planning_decay_rate_factor` | `-0.1` |
| 국가 전체 | 지휘력 획득 `command_power_gain` | `+0.3` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.1` |
| 수색 `category_recon` | 정찰 `recon` | `+0.15` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 돌파 `breakthrough` | `+0.03` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 방어 `defense` | `+0.03` |

### 대교리 마일스톤

#### 보병 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_infantry_charge` |
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `+1` |
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `+0.1` |
| 모든 보병 `category_all_infantry` | 돌파 `breakthrough` | `+0.1` |

#### 보병 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_elastic_defense` |
| 국가 전체 | 최대 참호 계수 `max_dig_in_factor` | `+0.1` |
| 국가 전체 | 최대 참호 `max_dig_in` | `+2` |
| 모든 보병 `category_all_infantry` | 참호 `entrenchment` | `+0.25` |
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `+10` |

#### 보병 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 참호 구축 속도 계수 `dig_in_speed_factor` | `+0.15` |
| 국가 전체 | 이동 중 조직력 손실 `org_loss_when_moving` | `-0.1` |

#### 보병 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 최대 계획 `max_planning` | `+0.05` |
| 국가 전체 | 계획 속도 `planning_speed` | `+0.15` |
| 모든 보병 `category_all_infantry` | 선제권 `initiative` | `+0.02` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 보병 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 전투 지원 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_overwhelming_fire` |
| 연대 지원 대대 `category_regimental_support_battalions` | 대인 공격 `soft_attack` | `+0.15` |
| 연대 지원 대대 `category_regimental_support_battalions` | 대전차 공격 `hard_attack` | `+0.1` |

#### 전투 지원 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 지원 대대 `category_support_battalions` | 방어 `defense` | `+0.15` |
| 지원 대대 `category_support_battalions` | 참호 `entrenchment` | `+0.2` |
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `+12` |

#### 전투 지원 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.02` |
| 지원 대대 `category_support_battalions` | 보급 소모 `supply_consumption` | `-0.03` |

#### 전투 지원 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.1` |
| 국가 전체 | 계획 감소율 계수 `planning_decay_rate_factor` | `-0.15` |
| 수색 `category_recon` | 정찰 `recon` | `+0.3` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.5` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 전투 지원 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 기갑 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_breakthrough` |
| 전차 `category_tanks` | 돌파 `breakthrough` | `+0.15` |
| 전차 `category_tanks` | 대전차 공격 `hard_attack` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 돌파 `breakthrough` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 방어 `defense` | `+0.03` |

#### 기갑 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `+20` |
| 모든 기갑 `category_all_armor` | 조직력 회복 `default_morale` | `+0.2` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[heavy_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[modern_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |

#### 기갑 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.03` |
| 모든 기갑 `category_all_armor` | 최대 속도 `maximum_speed` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 방어 `defense` | `+0.05` |

#### 기갑 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `+0.1` |
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `+1` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 기갑 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 작전 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `+0.15` |
| 국가 전체 | 공격 중 이동 속도 계수 `army_attack_speed_factor` | `+0.1` |

#### 작전 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_tactical_withdrawal` |
| 국가 전체 | 핵심 영토 방어 계수 `army_core_defence_factor` | `+0.15` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 방어 `defense` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_infantry; 기본 모드]` | 방어 `defense` | `+0.03` |

#### 작전 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.03` |
| 국가 전체 | 이동 중 조직력 손실 `org_loss_when_moving` | `-0.1` |
| 국가 전체 | 낮은 조직력 상태의 조직력 손실 계수 `org_loss_at_low_org_factor` | `-0.15` |

#### 작전 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_delay` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `+40` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.15` |
| 국가 전체 | 최대 계획 `max_planning` | `+0.05` |
| 국가 전체 | 계획 감소율 계수 `planning_decay_rate_factor` | `-0.15` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 작전 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

### 전용 하위교리

#### 준비된 공세 — 보병 / `gdo_prepared_offensive`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 보병 `category_all_infantry` | 참호 `entrenchment` | `+0.1` |

**1단계: 정찰된 접근로** — `surveyed_approaches`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 최대 계획 `max_planning` | `+0.05` |
| 국가 전체 | 계획 속도 `planning_speed` | `+0.15` |
| 수색 `category_recon` | 정찰 `recon` | `+0.3` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.5` |

**2단계: 전방 집적소** — `forward_depots`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 보병 `category_all_infantry` | 방어 `defense` | `+0.15` |

**3단계: 집결 참호** — `assembly_trenches`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 참호 구축 속도 계수 `dig_in_speed_factor` | `+0.1` |
| 모든 보병 `category_all_infantry` | 참호 `entrenchment` | `+0.2` |

**4단계: 예행 강습** — `rehearsed_assault`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `+0.15` |
| 모든 보병 `category_all_infantry` | 돌파 `breakthrough` | `+0.1` |

**5단계: 단계별 공세** — `staged_offensive`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 최대 계획 `max_planning` | `+0.05` |
| 국가 전체 | 계획 감소율 계수 `planning_decay_rate_factor` | `-0.1` |
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `+10` |
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `+0.1` |

#### 공병 병과 — 전투 지원 / `gdo_engineer_corps`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 참호 구축 속도 계수 `dig_in_speed_factor` | `+0.1` |
| 공병 `engineer` | 최대 조직력 `max_organisation` | `+10` |

**1단계: 준비된 진지** — `prepared_positions`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 보병 `category_all_infantry` | 참호 `entrenchment` | `+0.15` |

**2단계: 돌격 공병** — `assault_pioneers`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 돌격공병 `assault_engineer` | 돌파 `breakthrough` | `+0.2` |
| 돌격공병 `assault_engineer` | 대인 공격 `soft_attack` | `+0.1` |

**3단계: 가교 종대** — `bridging_columns`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 육군 속도 계수 `army_speed_factor` | `+0.05` |
| 공병 `engineer` | 최대 조직력 `max_organisation` | `+10` |

**4단계: 통신 규율** — `signal_discipline`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 계획 감소율 계수 `planning_decay_rate_factor` | `-0.1` |
| 통신중대 `signal_company` | 최대 조직력 `max_organisation` | `+10` |

**5단계: 야전 축성 계획** — `field_works_program`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 최대 참호 계수 `max_dig_in_factor` | `+0.1` |
| 지원 대대 `category_support_battalions` | 방어 `defense` | `+0.15` |

#### 제병협동 계획 — 기갑 / `gdo_combined_arms_plan`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.05` |
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `+5` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `+0.25` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 돌파 `breakthrough` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 방어 `defense` | `+0.03` |

**1단계: 보전 협동조** — `infantry_tank_teams`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 전차 `category_tanks` | 돌파 `breakthrough` | `+0.15` |
| 모든 보병 `category_all_infantry` | 돌파 `breakthrough` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 돌파 `breakthrough` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_infantry; 기본 모드]` | 돌파 `breakthrough` | `+0.03` |

**2단계: 정형화된 공세** — `set_piece_assault`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `+0.1` |
| 국가 전체 | 계획 속도 `planning_speed` | `+0.15` |

**3단계: 기갑 예비 제대** — `armored_reserve_echelon`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `+15` |
| 모든 기갑 `category_all_armor` | 조직력 회복 `default_morale` | `+0.2` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; add=yes]` | 최대 조직력 `max_organisation` | `+3` |

**4단계: 예행 연습된 공격** — `rehearsed_attack`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `+0.1` |

**5단계: 통제선 관리** — `phase_line_control`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 계획 감소율 계수 `planning_decay_rate_factor` | `-0.1` |
| 모든 기갑 `category_all_armor` | 방어 `defense` | `+0.15` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[heavy_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| `equipment_bonus[modern_tank_chassis; instant=yes]` | 장갑 `armor_value` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 방어 `defense` | `+0.05` |

#### 전역 참모부 — 작전 / `gdo_theater_staff`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_barrage` |
| 국가 전체 | 지휘력 획득 `command_power_gain` | `+0.05` |

**1단계: 참모대학** — `staff_college`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 최대 지휘력 `max_command_power` | `+20` |

**2단계: 통신망** — `signal_networks`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.05` |
| 본부 통신 `hq_signal` | 최대 조직력 `max_organisation` | `+10` |

**3단계: 전역 병참** — `theatre_logistics`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `-0.05` |
| 본부 군수 `hq_logistics` | 보급 소모 `supply_consumption` | `-0.05` |

**4단계: 작전 예비대** — `operational_reserves`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 전군 `category_army` | 조직력 회복 `default_morale` | `+0.15` |

**5단계: 통합 지휘** — `unified_command`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_masterful_blitz` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.1` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `+20` |

### 전부 완료 시 누적표

대교리 기본 + 전체 마일스톤 + 전용 하위교리 4개의 즉시 효과·전체 보상. 공통 하위교리는 포함하지 않았다.

| 적용 대상·경로 | 변동치 | 대교리 기본 | 마일스톤 합계 | 전용 하위교리 합계 | 전체 합계 |
|---|---|---:|---:|---:|---:|
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `0` | `+2` | `0` | `+2` |
| 국가 전체 | 공격 중 이동 속도 계수 `army_attack_speed_factor` | `0` | `+0.1` | `0` | `+0.1` |
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `0` | `+0.25` | `+0.2` | `+0.45` |
| 국가 전체 | 핵심 영토 방어 계수 `army_core_defence_factor` | `0` | `+0.15` | `0` | `+0.15` |
| 국가 전체 | 육군 속도 계수 `army_speed_factor` | `0` | `0` | `+0.05` | `+0.05` |
| 국가 전체 | 지휘력 획득 `command_power_gain` | `+0.3` | `0` | `+0.05` | `+0.35` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.1` | `+0.25` | `+0.2` | `+0.55` |
| 국가 전체 | 참호 구축 속도 계수 `dig_in_speed_factor` | `0` | `+0.15` | `+0.2` | `+0.35` |
| 국가 전체 | 충원율 `land_reinforce_rate` | `0` | `+0.08` | `0` | `+0.08` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `0` | `+40` | `+40` | `+80` |
| 국가 전체 | 최대 참호 `max_dig_in` | `0` | `+2` | `0` | `+2` |
| 국가 전체 | 최대 참호 계수 `max_dig_in_factor` | `0` | `+0.1` | `+0.1` | `+0.2` |
| 국가 전체 | 최대 계획 `max_planning` | `+0.1` | `+0.1` | `+0.1` | `+0.3` |
| 국가 전체 | 낮은 조직력 상태의 조직력 손실 계수 `org_loss_at_low_org_factor` | `0` | `-0.15` | `0` | `-0.15` |
| 국가 전체 | 이동 중 조직력 손실 `org_loss_when_moving` | `0` | `-0.2` | `0` | `-0.2` |
| 국가 전체 | 계획 감소율 계수 `planning_decay_rate_factor` | `-0.1` | `-0.3` | `-0.3` | `-0.7` |
| 국가 전체 | 계획 속도 `planning_speed` | `+0.15` | `+0.15` | `+0.3` | `+0.6` |
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `0` | `0` | `-0.05` | `-0.05` |
| 장갑차 수색대 `armored_car_recon` | 정찰 `recon` | `0` | `+0.5` | `+0.75` | `+1.25` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; add=yes]` | 최대 조직력 `max_organisation` | `0` | `0` | `+3` | `+3` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 돌파 `breakthrough` | `+0.03` | `+0.05` | `+0.1` | `+0.18` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 방어 `defense` | `+0.03` | `+0.13` | `+0.08` | `+0.24` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_infantry; 기본 모드]` | 돌파 `breakthrough` | `0` | `0` | `+0.03` | `+0.03` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_infantry; 기본 모드]` | 방어 `defense` | `0` | `+0.03` | `0` | `+0.03` |
| 돌격공병 `assault_engineer` | 돌파 `breakthrough` | `0` | `0` | `+0.2` | `+0.2` |
| 돌격공병 `assault_engineer` | 대인 공격 `soft_attack` | `0` | `0` | `+0.1` | `+0.1` |
| 모든 기갑 `category_all_armor` | 조직력 회복 `default_morale` | `0` | `+0.2` | `+0.2` | `+0.4` |
| 모든 기갑 `category_all_armor` | 방어 `defense` | `0` | `0` | `+0.15` | `+0.15` |
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `0` | `+20` | `+20` | `+40` |
| 모든 기갑 `category_all_armor` | 최대 속도 `maximum_speed` | `0` | `+0.1` | `0` | `+0.1` |
| 모든 보병 `category_all_infantry` | 돌파 `breakthrough` | `0` | `+0.1` | `+0.15` | `+0.25` |
| 모든 보병 `category_all_infantry` | 방어 `defense` | `0` | `0` | `+0.15` | `+0.15` |
| 모든 보병 `category_all_infantry` | 참호 `entrenchment` | `0` | `+0.25` | `+0.45` | `+0.7` |
| 모든 보병 `category_all_infantry` | 선제권 `initiative` | `0` | `+0.02` | `0` | `+0.02` |
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `0` | `+10` | `+10` | `+20` |
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `0` | `+0.1` | `+0.25` | `+0.35` |
| 전군 `category_army` | 조직력 회복 `default_morale` | `0` | `0` | `+0.15` | `+0.15` |
| 수색 `category_recon` | 정찰 `recon` | `+0.15` | `+0.3` | `+0.3` | `+0.75` |
| 연대 지원 대대 `category_regimental_support_battalions` | 대전차 공격 `hard_attack` | `0` | `+0.1` | `0` | `+0.1` |
| 연대 지원 대대 `category_regimental_support_battalions` | 대인 공격 `soft_attack` | `0` | `+0.15` | `0` | `+0.15` |
| 지원 대대 `category_support_battalions` | 방어 `defense` | `0` | `+0.15` | `+0.15` | `+0.3` |
| 지원 대대 `category_support_battalions` | 참호 `entrenchment` | `0` | `+0.2` | `0` | `+0.2` |
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `0` | `+12` | `0` | `+12` |
| 지원 대대 `category_support_battalions` | 보급 소모 `supply_consumption` | `0` | `-0.03` | `0` | `-0.03` |
| 전차 `category_tanks` | 돌파 `breakthrough` | `0` | `+0.15` | `+0.15` | `+0.3` |
| 전차 `category_tanks` | 대전차 공격 `hard_attack` | `0` | `+0.1` | `0` | `+0.1` |
| 공병 `engineer` | 최대 조직력 `max_organisation` | `0` | `0` | `+20` | `+20` |
| `equipment_bonus[heavy_tank_chassis; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `+0.05` | `+0.1` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `+0.05` | `+0.1` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `+0.05` | `+0.1` |
| `equipment_bonus[modern_tank_chassis; instant=yes]` | 장갑 `armor_value` | `0` | `+0.05` | `+0.05` | `+0.1` |
| 본부 군수 `hq_logistics` | 보급 소모 `supply_consumption` | `0` | `0` | `-0.05` | `-0.05` |
| 본부 통신 `hq_signal` | 최대 조직력 `max_organisation` | `0` | `0` | `+10` | `+10` |
| 통신중대 `signal_company` | 최대 조직력 `max_organisation` | `0` | `0` | `+10` | `+10` |

**해금 전술(중복 제거):** `tactic_planned_attack`, `tactic_infantry_charge`, `tactic_elastic_defense`, `tactic_overwhelming_fire`, `tactic_breakthrough`, `tactic_tactical_withdrawal`, `tactic_delay`, `tactic_barrage`, `tactic_masterful_blitz`.

<a id="doctrine-4"></a>

## 4. 대규모 돌격 — `mass_assault`

### 대교리 기본 효과

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_relentless_assault` |
| 국가 전체 | 보급 유예 시간 `no_supply_grace` | `+72` |
| 국가 전체 | 보급 부족 불이익 계수 `out_of_supply_factor` | `-0.2` |
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `-0.1` |
| 국가 전체 | 징병 가능 인구 비율 `conscription` | `+0.02` |
| 국가 전체 | 전장 너비 계수 `combat_width_factor` | `-0.05` |
| 장갑차 `armored_car` | 제압 계수 `suppression_factor` | `+0.25` |

### 대교리 마일스톤

#### 보병 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전장 너비 계수 `combat_width_factor` | `-0.05` |
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `+0.15` |

#### 보병 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `+15` |
| 모든 보병 `category_all_infantry` | 조직력 회복 `default_morale` | `+0.2` |

#### 보병 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 훈련 시간 계수 `training_time_factor` | `-0.15` |
| 국가 전체 | 최소 훈련 수준 `minimum_training_level` | `-0.05` |

#### 보병 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_human_wave_tactics` |
| 국가 전체 | 징병 가능 인구 비율 `conscription` | `+0.02` |
| 국가 전체 | 주간 인력 `weekly_manpower` | `+200` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 보병 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 전투 지원 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_barrage` |
| 보병포 `field_guns` | 대인 공격 `soft_attack` | `+0.25` |
| 화력 지원 `fire_support` | 대인 공격 `soft_attack` | `+0.2` |

#### 전투 지원 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_elastic_defense` |
| 보병포 `field_guns` | 최대 조직력 `max_organisation` | `+15` |
| 보병포 `field_guns` | 방어 `defense` | `+0.1` |
| 화력 지원 `fire_support` | 최대 조직력 `max_organisation` | `+15` |
| 화력 지원 `fire_support` | 방어 `defense` | `+0.1` |

#### 전투 지원 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 포병 대대 `artillery_brigade` | 전장 너비 `combat_width` | `-0.5` |
| 로켓포 대대 `rocket_artillery_brigade` | 전장 너비 `combat_width` | `-0.5` |

#### 전투 지원 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 포병 대대 편제 설계 비용 계수 `unit_artillery_brigade_design_cost_factor` | `-0.1` |
| 지원 대대 `category_support_battalions` | 보급 소모 `supply_consumption` | `-0.03` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 전투 지원 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 기갑 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 기갑 `category_all_armor` | 대인 공격 `soft_attack` | `+0.2` |
| 모든 기갑 `category_all_armor` | 대전차 공격 `hard_attack` | `+0.15` |

#### 기갑 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `+15` |
| 모든 기갑 `category_all_armor` | 신뢰성 `reliability` | `+0.2` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 조직력 회복 `default_morale` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; add=yes]` | 최대 조직력 `max_organisation` | `+3` |

#### 기갑 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.03` |
| 모든 기갑 `category_all_armor` | 보급 소모 `supply_consumption` | `-0.03` |

#### 기갑 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_overwhelming_fire` |
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `+1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 조직력 회복 `default_morale` | `+0.05` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 기갑 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

#### 작전 1 — 공격

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `+0.1` |

#### 작전 2 — 방어·조직력

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_guerrilla_tactics` |
| 국가 전체 | 핵심 영토 방어 계수 `army_core_defence_factor` | `+0.1` |
| 국가 전체 | 경험치 손실 계수 `experience_loss_factor` | `-0.1` |

#### 작전 3 — 기동·보급

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 핵심 영토 보급 전투 불이익 계수 `supply_combat_penalties_on_core_factor` | `-0.25` |
| 국가 전체 | 보급 부족 불이익 계수 `out_of_supply_factor` | `-0.1` |

#### 작전 4 — 지휘·전술

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_backhand_blow` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `+25` |
| 국가 전체 | 동원 속도 `mobilization_speed` | `+0.15` |

완료 시 해당 분야 마일스톤 변수에 1회 반영(공통 구조 참조).

#### 작전 5~8 — 추가 슬롯

4개 모두 추가 변동치·전술·변수 변경 없음.

### 전용 하위교리

#### 인해 보병 — 보병 / `gdo_human_wave_infantry`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 징병 가능 인구 비율 `conscription` | `+0.01` |
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `+10` |
| 모든 보병 `category_all_infantry` | 사상자 환류 `casualty_trickleback` | `+0.1` |

**1단계: 대량 징집 연대** — `mass_conscript_regiments`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전장 너비 계수 `combat_width_factor` | `-0.05` |
| 보병 `infantry` | 최대 내구도(HP) `max_strength` | `+0.1` |
| 민병대 `militia` | 최대 내구도(HP) `max_strength` | `+0.1` |

**2단계: 보충 파이프라인** — `replacement_pipeline`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.05` |
| 국가 전체 | 훈련 시간 계수 `training_time_factor` | `-0.15` |
| 모든 보병 `category_all_infantry` | 사상자 환류 `casualty_trickleback` | `+0.1` |

**3단계: 압도적 숫자** — `sheer_numbers`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `+0.15` |
| 모든 보병 `category_all_infantry` | 최대 내구도(HP) `max_strength` | `+0.1` |

**4단계: 정치장교 독전** — `commissar_stiffening`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 경험치 손실 계수 `experience_loss_factor` | `-0.15` |
| 모든 보병 `category_all_infantry` | 조직력 회복 `default_morale` | `+0.2` |
| 모든 보병 `category_all_infantry` | 방어 `defense` | `+0.1` |

**5단계: 포탄보다 사람** — `bodies_over_shells`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 주간 인력 `weekly_manpower` | `+300` |
| 국가 전체 | 징병 가능 인구 비율 `conscription` | `+0.01` |
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `+10` |

#### 급조 병참 — 전투 지원 / `gdo_expedient_logistics`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 소모율 `attrition` | `-0.1` |
| 지원 대대 `category_support_battalions` | 보급 소모 `supply_consumption` | `-0.02` |
| 지원 대대 `category_support_battalions` | 장비 노획 계수 `equipment_capture_factor` | `+0.05` |

**1단계: 임시 수송** — `improvised_transport`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `-0.1` |
| 국가 전체 | 육군 연료 소모 계수 `army_fuel_consumption_factor` | `-0.15` |

**2단계: 노획 화포** — `salvaged_guns`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 보병포 `field_guns` | 대인 공격 `soft_attack` | `+0.2` |
| 보병포 `field_guns` | 장비 노획 계수 `equipment_capture_factor` | `+0.1` |
| 전열 포병 `category_line_artillery` | 장비 노획 계수 `equipment_capture_factor` | `+0.1` |

**3단계: 중화기 집중 운용** — `heavy_weapons_pool`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 화력 지원 `fire_support` | 대인 공격 `soft_attack` | `+0.2` |
| 화력 지원 `fire_support` | 대전차 공격 `hard_attack` | `+0.1` |
| 화력 지원 `fire_support` | 최대 조직력 `max_organisation` | `+10` |

**4단계: 보급소 통제** — `depot_discipline`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 소모율 `attrition` | `-0.15` |
| 군수중대 `logistics_company` | 보급 소모 `supply_consumption` | `-0.1` |
| 군수중대 `logistics_company` | 최대 조직력 `max_organisation` | `+10` |
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `+10` |

**5단계: 현지 조달** — `forage_and_requisition`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 보급 부족 불이익 계수 `out_of_supply_factor` | `-0.15` |
| 국가 전체 | 보급 유예 시간 `no_supply_grace` | `+48` |
| 모든 보병 `category_all_infantry` | 장비 노획 계수 `equipment_capture_factor` | `+0.1` |

#### 대량 기갑 운용 — 기갑 / `gdo_mass_armor_pool`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 경전차 `light_armor` | 최대 조직력 `max_organisation` | `+5` |
| 경전차 `light_armor` | 최대 내구도(HP) `max_strength` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 조직력 회복 `default_morale` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; add=yes]` | 최대 조직력 `max_organisation` | `+2` |

**1단계: 단순화 차체** — `simplified_hulls`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 경전차 대대 편제 설계 비용 계수 `unit_light_armor_design_cost_factor` | `-0.15` |
| 국가 전체 | 중형전차 대대 편제 설계 비용 계수 `unit_medium_armor_design_cost_factor` | `-0.1` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 생산 비용 `build_cost_ic` | `-0.1` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 생산 비용 `build_cost_ic` | `-0.1` |

**2단계: 승무원 예비 인력** — `crew_pools`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `+10` |
| 모든 기갑 `category_all_armor` | 사상자 환류 `casualty_trickleback` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 사상자 환류 `casualty_trickleback` | `+0.03` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; add=yes]` | 최대 조직력 `max_organisation` | `+3` |

**3단계: 야전 수리반** — `field_repair_teams`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 기갑 `category_all_armor` | 신뢰성 `reliability` | `+0.2` |
| 모든 기갑 `category_all_armor` | 최대 내구도(HP) `max_strength` | `+0.1` |

**4단계: 차폐 장갑차** — `screening_cars`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 장갑차 `armored_car` | 최대 조직력 `max_organisation` | `+10` |
| 장갑차 `armored_car` | 방어 `defense` | `+0.1` |
| 장갑차 `armored_car` | 대인 공격 `soft_attack` | `+0.1` |
| 장갑차 `armored_car` | 제압 계수 `suppression_factor` | `+0.25` |
| 장갑차 `armored_car` | 장비 노획 계수 `equipment_capture_factor` | `+0.1` |

**5단계: 질보다 양** — `numbers_over_quality`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 모든 기갑 `category_all_armor` | 대인 공격 `soft_attack` | `+0.15` |
| 모든 기갑 `category_all_armor` | 대전차 공격 `hard_attack` | `+0.1` |
| 모든 기갑 `category_all_armor` | 최대 내구도(HP) `max_strength` | `+0.1` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 조직력 회복 `default_morale` | `+0.05` |

#### 종심 작전 — 작전 / `gdo_deep_operations`

**선택 즉시 효과**

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 전술 해금 `enable_tactic` | `tactic_planned_attack` |
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.02` |
| 국가 전체 | 보급 부족 불이익 계수 `out_of_supply_factor` | `-0.1` |
| 국가 전체 | 적 제공권 보너스 계수 `enemy_army_bonus_air_superiority_factor` | `-0.1` |

**1단계: 연속 제대** — `successive_echelons`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 전군 `category_army` | 최대 조직력 `max_organisation` | `+10` |
| 전군 `category_army` | 사상자 환류 `casualty_trickleback` | `+0.05` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; add=yes]` | 최대 조직력 `max_organisation` | `+3` |

**2단계: 전방 보급집적소** — `forward_supply_dumps`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `-0.05` |
| 국가 전체 | 보급 유예 시간 `no_supply_grace` | `+48` |
| 국가 전체 | 소모율 `attrition` | `-0.1` |

**3단계: 대량 돌파 정면** — `mass_breakthrough_front`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `+0.15` |
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `+1` |

**4단계: 작전 예비대** — `operational_reserves`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 충원율 `land_reinforce_rate` | `+0.05` |
| 국가 전체 | 낮은 조직력 상태의 조직력 손실 계수 `org_loss_at_low_org_factor` | `-0.2` |

**5단계: 종심 전투 지휘** — `deep_battle_command`

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 최대 지휘력 `max_command_power` | `+20` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `+0.1` |
| 국가 전체 | CAS 피해 감소 `cas_damage_reduction` | `+0.15` |
| 국가 전체 | 적 제공권 보너스 계수 `enemy_army_bonus_air_superiority_factor` | `-0.1` |

### 전부 완료 시 누적표

대교리 기본 + 전체 마일스톤 + 전용 하위교리 4개의 즉시 효과·전체 보상. 공통 하위교리는 포함하지 않았다.

| 적용 대상·경로 | 변동치 | 대교리 기본 | 마일스톤 합계 | 전용 하위교리 합계 | 전체 합계 |
|---|---|---:|---:|---:|---:|
| 국가 전체 | 편제 열 추가 크기 `additional_brigade_column_size` | `0` | `+1` | `+1` | `+2` |
| 국가 전체 | 핵심 영토 공격 계수 `army_core_attack_factor` | `0` | `+0.1` | `+0.15` | `+0.25` |
| 국가 전체 | 핵심 영토 방어 계수 `army_core_defence_factor` | `0` | `+0.1` | `0` | `+0.1` |
| 국가 전체 | 육군 연료 소모 계수 `army_fuel_consumption_factor` | `0` | `0` | `-0.15` | `-0.15` |
| 국가 전체 | 소모율 `attrition` | `0` | `0` | `-0.35` | `-0.35` |
| 국가 전체 | CAS 피해 감소 `cas_damage_reduction` | `0` | `0` | `+0.15` | `+0.15` |
| 국가 전체 | 전장 너비 계수 `combat_width_factor` | `-0.05` | `-0.05` | `-0.05` | `-0.15` |
| 국가 전체 | 징병 가능 인구 비율 `conscription` | `+0.02` | `+0.02` | `+0.02` | `+0.06` |
| 국가 전체 | 협조성 보너스 `coordination_bonus` | `0` | `0` | `+0.1` | `+0.1` |
| 국가 전체 | 적 제공권 보너스 계수 `enemy_army_bonus_air_superiority_factor` | `0` | `0` | `-0.2` | `-0.2` |
| 국가 전체 | 경험치 손실 계수 `experience_loss_factor` | `0` | `-0.1` | `-0.15` | `-0.25` |
| 국가 전체 | 충원율 `land_reinforce_rate` | `0` | `+0.03` | `+0.12` | `+0.15` |
| 국가 전체 | 최대 지휘력 `max_command_power` | `0` | `+25` | `+20` | `+45` |
| 국가 전체 | 최소 훈련 수준 `minimum_training_level` | `0` | `-0.05` | `0` | `-0.05` |
| 국가 전체 | 동원 속도 `mobilization_speed` | `0` | `+0.15` | `0` | `+0.15` |
| 국가 전체 | 보급 유예 시간 `no_supply_grace` | `+72` | `0` | `+96` | `+168` |
| 국가 전체 | 낮은 조직력 상태의 조직력 손실 계수 `org_loss_at_low_org_factor` | `0` | `0` | `-0.2` | `-0.2` |
| 국가 전체 | 보급 부족 불이익 계수 `out_of_supply_factor` | `-0.2` | `-0.1` | `-0.25` | `-0.55` |
| 국가 전체 | 핵심 영토 보급 전투 불이익 계수 `supply_combat_penalties_on_core_factor` | `0` | `-0.25` | `0` | `-0.25` |
| 국가 전체 | 보급 소모 계수 `supply_consumption_factor` | `-0.1` | `0` | `-0.15` | `-0.25` |
| 국가 전체 | 훈련 시간 계수 `training_time_factor` | `0` | `-0.15` | `-0.15` | `-0.3` |
| 국가 전체 | 포병 대대 편제 설계 비용 계수 `unit_artillery_brigade_design_cost_factor` | `0` | `-0.1` | `0` | `-0.1` |
| 국가 전체 | 경전차 대대 편제 설계 비용 계수 `unit_light_armor_design_cost_factor` | `0` | `0` | `-0.15` | `-0.15` |
| 국가 전체 | 중형전차 대대 편제 설계 비용 계수 `unit_medium_armor_design_cost_factor` | `0` | `0` | `-0.1` | `-0.1` |
| 국가 전체 | 주간 인력 `weekly_manpower` | `0` | `+200` | `+300` | `+500` |
| 장갑차 `armored_car` | 방어 `defense` | `0` | `0` | `+0.1` | `+0.1` |
| 장갑차 `armored_car` | 장비 노획 계수 `equipment_capture_factor` | `0` | `0` | `+0.1` | `+0.1` |
| 장갑차 `armored_car` | 최대 조직력 `max_organisation` | `0` | `0` | `+10` | `+10` |
| 장갑차 `armored_car` | 대인 공격 `soft_attack` | `0` | `0` | `+0.1` | `+0.1` |
| 장갑차 `armored_car` | 제압 계수 `suppression_factor` | `+0.25` | `0` | `+0.25` | `+0.5` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; add=yes]` | 최대 조직력 `max_organisation` | `0` | `+3` | `+8` | `+11` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 사상자 환류 `casualty_trickleback` | `0` | `0` | `+0.03` | `+0.03` |
| 장갑차 수색대 `armored_car_recon` → `battalion_mult[category_all_armor; 기본 모드]` | 조직력 회복 `default_morale` | `0` | `+0.1` | `+0.1` | `+0.2` |
| 포병 대대 `artillery_brigade` | 전장 너비 `combat_width` | `0` | `-0.5` | `0` | `-0.5` |
| 모든 기갑 `category_all_armor` | 사상자 환류 `casualty_trickleback` | `0` | `0` | `+0.1` | `+0.1` |
| 모든 기갑 `category_all_armor` | 대전차 공격 `hard_attack` | `0` | `+0.15` | `+0.1` | `+0.25` |
| 모든 기갑 `category_all_armor` | 최대 조직력 `max_organisation` | `0` | `+15` | `+10` | `+25` |
| 모든 기갑 `category_all_armor` | 최대 내구도(HP) `max_strength` | `0` | `0` | `+0.2` | `+0.2` |
| 모든 기갑 `category_all_armor` | 신뢰성 `reliability` | `0` | `+0.2` | `+0.2` | `+0.4` |
| 모든 기갑 `category_all_armor` | 대인 공격 `soft_attack` | `0` | `+0.2` | `+0.15` | `+0.35` |
| 모든 기갑 `category_all_armor` | 보급 소모 `supply_consumption` | `0` | `-0.03` | `0` | `-0.03` |
| 모든 보병 `category_all_infantry` | 사상자 환류 `casualty_trickleback` | `0` | `0` | `+0.2` | `+0.2` |
| 모든 보병 `category_all_infantry` | 조직력 회복 `default_morale` | `0` | `+0.2` | `+0.2` | `+0.4` |
| 모든 보병 `category_all_infantry` | 방어 `defense` | `0` | `0` | `+0.1` | `+0.1` |
| 모든 보병 `category_all_infantry` | 장비 노획 계수 `equipment_capture_factor` | `0` | `0` | `+0.1` | `+0.1` |
| 모든 보병 `category_all_infantry` | 최대 조직력 `max_organisation` | `0` | `+15` | `+20` | `+35` |
| 모든 보병 `category_all_infantry` | 최대 내구도(HP) `max_strength` | `0` | `0` | `+0.1` | `+0.1` |
| 모든 보병 `category_all_infantry` | 대인 공격 `soft_attack` | `0` | `+0.15` | `+0.15` | `+0.3` |
| 전군 `category_army` | 사상자 환류 `casualty_trickleback` | `0` | `0` | `+0.05` | `+0.05` |
| 전군 `category_army` | 최대 조직력 `max_organisation` | `0` | `0` | `+10` | `+10` |
| 전열 포병 `category_line_artillery` | 장비 노획 계수 `equipment_capture_factor` | `0` | `0` | `+0.1` | `+0.1` |
| 지원 대대 `category_support_battalions` | 장비 노획 계수 `equipment_capture_factor` | `0` | `0` | `+0.05` | `+0.05` |
| 지원 대대 `category_support_battalions` | 최대 조직력 `max_organisation` | `0` | `0` | `+10` | `+10` |
| 지원 대대 `category_support_battalions` | 보급 소모 `supply_consumption` | `0` | `-0.03` | `-0.02` | `-0.05` |
| `equipment_bonus[light_tank_chassis; instant=yes]` | 생산 비용 `build_cost_ic` | `0` | `0` | `-0.1` | `-0.1` |
| `equipment_bonus[medium_tank_chassis; instant=yes]` | 생산 비용 `build_cost_ic` | `0` | `0` | `-0.1` | `-0.1` |
| 보병포 `field_guns` | 방어 `defense` | `0` | `+0.1` | `0` | `+0.1` |
| 보병포 `field_guns` | 장비 노획 계수 `equipment_capture_factor` | `0` | `0` | `+0.1` | `+0.1` |
| 보병포 `field_guns` | 최대 조직력 `max_organisation` | `0` | `+15` | `0` | `+15` |
| 보병포 `field_guns` | 대인 공격 `soft_attack` | `0` | `+0.25` | `+0.2` | `+0.45` |
| 화력 지원 `fire_support` | 방어 `defense` | `0` | `+0.1` | `0` | `+0.1` |
| 화력 지원 `fire_support` | 대전차 공격 `hard_attack` | `0` | `0` | `+0.1` | `+0.1` |
| 화력 지원 `fire_support` | 최대 조직력 `max_organisation` | `0` | `+15` | `+10` | `+25` |
| 화력 지원 `fire_support` | 대인 공격 `soft_attack` | `0` | `+0.2` | `+0.2` | `+0.4` |
| 보병 `infantry` | 최대 내구도(HP) `max_strength` | `0` | `0` | `+0.1` | `+0.1` |
| 경전차 `light_armor` | 최대 조직력 `max_organisation` | `0` | `0` | `+5` | `+5` |
| 경전차 `light_armor` | 최대 내구도(HP) `max_strength` | `0` | `0` | `+0.1` | `+0.1` |
| 군수중대 `logistics_company` | 최대 조직력 `max_organisation` | `0` | `0` | `+10` | `+10` |
| 군수중대 `logistics_company` | 보급 소모 `supply_consumption` | `0` | `0` | `-0.1` | `-0.1` |
| 민병대 `militia` | 최대 내구도(HP) `max_strength` | `0` | `0` | `+0.1` | `+0.1` |
| 로켓포 대대 `rocket_artillery_brigade` | 전장 너비 `combat_width` | `0` | `-0.5` | `0` | `-0.5` |

**해금 전술(중복 제거):** `tactic_relentless_assault`, `tactic_human_wave_tactics`, `tactic_barrage`, `tactic_elastic_defense`, `tactic_overwhelming_fire`, `tactic_guerrilla_tactics`, `tactic_backhand_blow`, `tactic_planned_attack`.

## 원본·검증 기록

- 대교리 4개, 마일스톤 128개(효과 보유 64개·빈 슬롯 64개), 전용 하위교리 16개, 하위교리 보상 80단계를 확인했다.
- 단계별 표에 수록한 변동치·전술 항목은 총 613개다. 누적표의 재표시는 이 수에 포함하지 않는다.
- [common/doctrines/grand_doctrines/land_grand_doctrines.txt](common/doctrines/grand_doctrines/land_grand_doctrines.txt) — SHA-256: `a07b676bac8752ee4f6a7ee008a231b74643f852368ee2d1534df29a63b6516f`
- [common/doctrines/subdoctrines/land/gdo_land_subdoctrines.txt](common/doctrines/subdoctrines/land/gdo_land_subdoctrines.txt) — SHA-256: `ffe8a7e0263fbcfaf787acd2c02062a4e2bda2d3ce7d8b0f8b884f5f84c40ab2`
- [localisation/korean/gdo_l_korean.yml](localisation/korean/gdo_l_korean.yml) — SHA-256: `52f290a0adc8401ed4cafe37f7aa06e2e7a016e5ec8b4e6e61377a7ba3cb27a8`
