# 공용 마일스톤 (슬롯 5~8) 설계안

> 상태: 이 문서는 2026-09-22의 8→3 마일스톤 압축 전 설계안이다. 5~8번 슬롯은 더 이상 존재하지 않는다.

작성 기준: 2026-09-09. 육군 대교리 4개(`new_mobile_warfare`, `superior_firepower`, `grand_battleplan`, `mass_assault`)의 각 분야 5~8번 슬롯에 동일하게 적용할 공용 효과 16종이다. 기존에 이 슬롯들은 선택 가능하지만 변동치가 없었다.

## 범위와 읽는 방법

- 대상: 보병·전투 지원·기갑·작전 각 분야의 5~8번 슬롯, 대교리 4개 × 16슬롯 = 64곳.
- 4개 대교리에 동일한 내용을 넣는다. 어느 대교리를 골라도 같은 값을 받는 것이 목적이다.
- 각 분야 4번째 마일스톤이 설정하는 `infantry_milestone_var` 등 대응 변수는 5~8번에서 건드리지 않는다. "분야 완료 = 변수 1회 반영" 판정을 유지한다.
- 비율형 값의 `+0.10`은 보통 +10%에 해당한다. `max_organisation` 등 고정 수치, `conscription`·`land_reinforce_rate` 등 %p 가산 값과 구분한다.
- `battalion_mult[...]`는 지정 중대를 편성했을 때만 적용되는 조건부 보너스다. 무조건 적용되는 국가 보너스·부대 범주 보너스와 구분했다.
- 배율 모드와 `add=yes`는 서로 다른 층이다. `combat_width`에 `add=yes` 없이 `-0.2`를 주면 대대 기본 폭의 −20%이며, 국가층 `combat_width_factor`와는 곱연산으로 합쳐진다.
- 아래 "충돌 검토"의 판정 기준은 [LAND_DOCTRINE_MODIFIERS_KO.md](LAND_DOCTRINE_MODIFIERS_KO.md)의 4개 대교리 누적표다.

## 보병 분야

### 보병 5 — 총력전

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 군수공장 생산량 `industrial_capacity_factory` | `+0.15` |
| 국가 전체 | 생산 효율 성장 `production_factory_efficiency_gain_factor` | `+0.05` |

### 보병 6 — 숙련된 보병

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 숙련병 손실률 `experience_loss_factor` | `-0.2` |
| 국가 전체 | 육군 부대 경험치 획득 `experience_gain_army_unit_factor` | `+0.15` |

### 보병 7 — 전선 방어

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 강대국 상대 방어 `army_defence_against_major_factor` | `+0.05` |
| 국가 전체 | 보병 방어 계수 `army_infantry_defence_factor` | `+0.15` |

### 보병 8 — 빠른 보병 충원

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 주간 인력 `weekly_manpower` | `+100` |
| `equipment_bonus[infantry_equipment; instant=yes]` | 생산 비용 `build_cost_ic` | `-0.05` |
| `equipment_bonus[support_equipment; instant=yes]` | 생산 비용 `build_cost_ic` | `-0.02` |
| `equipment_bonus[artillery_equipment; instant=yes]` | 생산 비용 `build_cost_ic` | `-0.02` |

## 전투 지원 분야

### 전투 지원 5 — 열차포 지원

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| `equipment_bonus[railway_gun_equipment; instant=yes]` | 열차포 공격 `railway_gun_attack` | `+0.1` |
| `equipment_bonus[super_heavy_railway_gun_equipment; instant=yes]` | 열차포 공격 `railway_gun_attack` | `+0.1` |

### 전투 지원 6 — 전선 로켓

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 연대 로켓 포대 `rocket_battery` | 대인 공격 `soft_attack` | `+0.05` |
| 연대 로켓 포대 `rocket_battery` | 대전차 공격 `hard_attack` | `+0.15` |
| 로켓포 지원 중대 `rocket_artillery` | 대인 공격 `soft_attack` | `+0.05` |
| 로켓포 지원 중대 `rocket_artillery` | 대전차 공격 `hard_attack` | `+0.15` |
| 로켓포 대대 `rocket_artillery_brigade` | 대인 공격 `soft_attack` | `+0.05` |
| 로켓포 대대 `rocket_artillery_brigade` | 대전차 공격 `hard_attack` | `+0.15` |

### 전투 지원 7 — 육군 연계성

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 통신중대 `signal_company` → `battalion_mult[category_all_infantry; 기본 모드]` | 대인 공격 `soft_attack` | `+0.05` |
| 통신중대 `signal_company` → `battalion_mult[category_all_infantry; 기본 모드]` | 방어 `defense` | `+0.1` |
| 통신중대 `signal_company` → `battalion_mult[category_all_infantry; 기본 모드]` | 돌파 `breakthrough` | `+0.1` |
| 통신중대 `signal_company` → `battalion_mult[category_line_artillery; 기본 모드]` | 대인 공격 `soft_attack` | `+0.05` |
| 통신중대 `signal_company` → `battalion_mult[category_line_artillery; 기본 모드]` | 신뢰성 `reliability` | `+0.05` |

### 전투 지원 8 — 정비된 포병

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 정비중대 `maintenance_company` → `battalion_mult[category_line_artillery; 기본 모드]` | 대인 공격 `soft_attack` | `+0.05` |
| 공병중대 `engineer` → `battalion_mult[category_line_artillery; 기본 모드]` | 대인 공격 `soft_attack` | `+0.05` |

## 기갑 분야

### 기갑 5 — 강철의 홍수

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화 보병 `motorized` | 기갑 비율 `hardness` | `+0.05` |
| 기계화 보병 `mechanized` | 기갑 비율 `hardness` | `+0.2` |
| 중전차 대대 `heavy_armor` | 전장 너비 `combat_width` (배율 모드) | `-0.2` |

### 기갑 6 — 화방 지원

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 경화염방사전차중대 → `battalion_mult[category_all_armor; 기본 모드]` | 대인 공격 `soft_attack` | `+0.02` |
| 중형 화염방사전차중대 → `battalion_mult[category_all_armor; 기본 모드]` | 대인 공격 `soft_attack` | `+0.1` |
| 중(重) 화염방사전차중대 → `battalion_mult[category_all_armor; 기본 모드]` | 대인 공격 `soft_attack` | `+0.1` |

### 기갑 7 — 이동하는 요새

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 중전차 `heavy_armor` | 신뢰성 `reliability` | `+0.05` |
| 중전차 `heavy_armor` | 대인 공격 `soft_attack` | `+0.05` |
| 중전차 `heavy_armor` | 최대 조직력 `max_organisation` (고정 수치) | `+5` |

### 기갑 8 — 장갑화된 제압부대

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 차량화 헌병대 `motorized_military_police` → `battalion_mult[category_mobile_and_mobile_combat_sup; 기본 모드]` | 기갑 비율 `hardness` | `+0.1` |
| 경기갑수색중대 `armored_car_recon` → `battalion_mult[category_mobile_and_mobile_combat_sup; 기본 모드]` | 기갑 비율 `hardness` | `+0.1` |

## 작전 분야

### 작전 5 — 기술 지상주의

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 연구 속도 `research_speed_factor` | `+0.07` |
| 국가 전체 | 특별 프로젝트 속도 `special_project_speed_factor` | `+0.03` |

### 작전 6 — 설계사 보조금

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 설계사 자금 획득 | `+0.25` |
| 국가 전체 | 설계사 보너스 | `+0.15` |

### 작전 7 — 암호학 폭탄

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 육군 정보 `army_intel_factor` | `+0.05` |
| 국가 전체 | 유출 육군 정보 `army_intel_to_others` | `-0.03` |
| 국가 전체 | 첩보원 슬롯 `operative_slot` | `+1` |
| 국가 전체 | 암호화 `encryption_factor` | `+0.15` |
| 국가 전체 | 복호화 `decryption_factor` | `+0.1` |

### 작전 8 — 적응하는 군대

| 적용 대상·경로 | 변동치 | 원문 값 |
|---|---|---:|
| 국가 전체 | 조직력 계수 `army_morale_factor` | `+0.1` |
| 국가 전체 | 더위 적응 `acclimatization_hot_climate_gain_factor` | `+0.15` |
| 국가 전체 | 추위 적응 `acclimatization_cold_climate_gain_factor` | `+0.15` |

## 충돌 검토

4개 대교리 누적표와 대조한 결과다. 공용 효과는 4개 대교리에 동일하게 들어가므로, 같은 버킷의 가산 보너스는 어느 대교리에서든 절대 증가량이 동일하다. 아래는 기존 값과 합산되는 지점을 기록한 것이며, 대부분 파리티 문제를 일으키지 않는다.

| 키 | 기존 보유 대교리 | 판정 |
|---|---|---|
| `industrial_capacity_factory` | 없음 | 신규 |
| `production_factory_efficiency_gain_factor` | 없음 | 신규 |
| `experience_loss_factor` | 대규모 돌격 `-0.25`, 화력 우세 `-0.1` | 합산, 파리티 유지 |
| `army_defence_against_major_factor` | 없음 | 신규 |
| `army_infantry_defence_factor` | 없음 | 신규. 부대 범주 `defense`와 다른 층 |
| `weekly_manpower` | 대규모 돌격 `+500` | 합산. `+100`이라 영향 경미 |
| `build_cost_ic` (보병·지원·포) | 없음 | 신규. 전차 섀시(`-0.1`)와 다른 장비 |
| `railway_gun` 계열 | 없음 | 신규 |
| `rocket_artillery_*` `hard_attack` | 없음 | 신규 |
| `rocket_artillery_*` `soft_attack` | 화력 우세 `+0.4` | 합산, 파리티 유지 |
| `signal_company` 경유 보너스 | 없음 (`max_organisation`만 존재) | 신규 경로 |
| `category_line_artillery` `soft_attack` | 화력 우세 `+0.7` | 합산, 파리티 유지. 중대 편성 조건부 |
| `hardness` | 없음 | 신규 |
| `heavy_armor` `combat_width` | 없음 | 신규. 배율 모드라 국가층 `combat_width_factor`와 곱연산 |
| `research_speed_factor` | 없음 | 신규 |
| `special_project_speed_factor` | 없음 | 신규 |
| 설계사·정보·암호 계열 | 없음 | 신규 |
| `army_morale_factor` | 없음 | 신규 |
| `acclimatization_*` | 없음 | 신규 |

## 구현 시 확인 결과

1. **보병 6** — 병과 한정 경험치 키는 없어 국가층 `experience_gain_army_unit_factor`로 적용했다.
2. **작전 6** — `military_industrial_organization_funds_gain`, `military_industrial_organization_research_bonus`를 확인했다.
3. **작전 7** — 계획의 정보·암호 키와 `operative_slot`을 게임 파일에서 확인했다.
4. **기갑 6** — 실제 식별자는 `light_flame_tank`, `medium_flame_tank`, `heavy_flame_tank`이다.
5. **기갑 8** — `armored_car`는 대대 ID이지 유효한 범주가 아니다. 전용 범주가 없어 가장 가까운 `category_mobile_and_mobile_combat_sup`를 사용했으며, 두 지원중대를 모두 편성하면 해당 범주에 `+0.2`가 적용된다.
6. **전투 지원 5~6** — 현행 키에 맞춰 열차포는 장비층 `railway_gun_attack`, 로켓포는 `rocket_battery`, `rocket_artillery`, `rocket_artillery_brigade`로 적용했다.

## 밸런스 검토 사항

- **경제 효과의 비중**: 보병 5(공장·효율), 작전 5(연구·특별 프로젝트), 작전 6(설계사)이 경제 계열이다. 이 슬롯들은 원래 XP를 소모하는 선택 슬롯이었으나, 경제 보너스가 붙으면 사실상 필수 선택이 된다. 대교리 완주 비용이 고정 비용화되는 것이 의도인지 확인이 필요하다.
- **AI 적용**: 마일스톤에는 전용 하위교리와 달리 `ai_will_do = { base = 0 }` 제한이 없다. 공용 효과는 AI 국가에도 적용된다. `buffed_ai`가 AI에 연구 속도 `-0.7`을 부여하는 상황에서 연구 `+0.07`은 영향이 미미하나, 공장 생산량 `+0.15`는 그대로 반영된다.
- **중전차 편제 폭**: 대규모 돌격(`combat_width_factor -0.15`) + `BAI_player_army_buff`(`combat_width_factor -0.5`) + 기갑 5(대대 배율 `-0.2`)를 모두 적용하면 중전차 대대 폭이 기본값의 약 34%가 된다. `combat_width_factor -0.5`는 플레이어 전용이므로 AI와의 전선 투입량 비대칭이 커진다.
- **기갑 분야의 서사**: 기갑 5의 중전차 폭 감소와 기갑 7의 중전차 신뢰성·조직력 보강이 연결되어, 기갑 분야를 모두 선택하면 중전차 편제가 성립하는 구조가 된다. 의도된 설계라면 유지한다.

## 구현 메모

- 대상 파일: `common/doctrines/grand_doctrines/land_grand_doctrines.txt`
- 마일스톤은 별도 이름 필드를 지원하지 않으므로 16개 현지화 항목은 추가하지 않는다.
- 효과는 교리 정의 한 파일에서만 유지되므로 별도 생성 스크립트 없이 4개 대교리에 직접 기입한다.
- 배율 모드와 `add=yes`를 출력 단계에서 구분해 표기한다.
