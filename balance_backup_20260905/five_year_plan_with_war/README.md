# anytime five-year plan faster soviet

Hearts of Iron IV 1.19용 로컬 모드입니다.

## 국가중점 (`common/national_focus/soviet.txt`)
- 모든 소련 국가중점 소요 시간을 기존 조정값보다 5일 더 줄입니다.
  (`5` -> `4.285`, `2.428` -> `1.714`, `6.857` -> `6.142`)
- 5개년 계획 중점의 시기 제한(`SOV_third/fourth_five_year_plan_available`)을 제거해 언제든지 선택할 수 있습니다.
- 집단농장 축소(`SOV_curtailment_of_the_collective_farms`)와의 상호 배타 조건을 제거했습니다.
- 생산 산업 분기의 15개 중점이 별도 국가정신 **계획경제의 성과**를 영구 강화합니다.
- 핵심 계획 중점은 오프맵 민간공장 2개와 군수공장 2개를 단계적으로 추가합니다.

### 계획경제의 성과 (`common/dynamic_modifiers/zz_sov_five_year_plan_rewards.txt`)
- 기반시설·민간/군수공장·철도·보급 중심지·합성 정제소 건설속도
- 소비재, 생산효율, 공장/조선소 생산량, 연구속도, 현지 자원과 연료 생산
- 공장 수리속도를 선택한 산업 중점에 따라 누적 강화
- 기존 **5개년 계획 추진력** 및 바닐라 5개년 계획 국가정신과 별도로 적용

## 국가 기록 (`history/countries/SOV - Soviet union.txt`)
- 1936년 소련 시작 연구 슬롯을 `3` -> `5`로 올립니다.
  (플레이세트의 `+2 Research Slots` 모드와 합쳐지면 플레이어는 7칸에서 시작합니다.)
- 소련 전용 국가 정신 2개를 시작 시 부여합니다.

## 1936년 시작 사단 (`history/units/SOV_1936*.txt`)
- 일반 및 No Step Back 편제 파일 모두에서 시작 사단의 장비 충원율을
  `start_equipment_factor = 1.0`으로 설정합니다.
- 사단 수와 편제 구성은 그대로 유지하며, 모든 소련 사단이 편제 장비 상한인 100%로 시작합니다.
- BBA 및 레거시 항공 편제의 기존 비행단 15개도 각각 정원 100대로 시작합니다.
  총 배치 항공기는 1,078대에서 편제 상한인 1,500대로 증가하며 별도 예비기는 지급하지 않습니다.

## 국가 정신 수정 (`common/ideas/SOV.txt`, 바닐라 파일 덮어쓰기)
- `trotskyite_plot_nsb` (트로츠키파 음모): `stability_factor -0.2`, `political_power_factor -0.15` 제거.
  아이콘과 대숙청 중점 체인은 그대로 유지됩니다.
- `SOV_politicized_military` 계열 7종: `land/naval/air_doctrine_cost_factor`,
  `command_abilities_cost_factor` 제거. 방어 보너스 등 나머지 효과는 유지.

## 신규 국가 정신 (`common/ideas/zz_sov_national_buffs.txt`)
- **5개년 계획 추진력** (`SOV_five_year_plan_momentum`)
  - 민간공장 건설속도 +20%
  - 인프라 건설속도 +20%
  - 소비재 -5%
  - 연구속도 +10%
- **총동원 태세** (`SOV_mass_mobilization_readiness`)
  - 징병가능인구 +10%
  - 훈련 시간 -15%
  - 육군 보충률 +2%

로컬라이제이션: `localisation/english`, `localisation/korean`

## 호환성
소련 국가 기록·1936년 시작 육군/항공 편제, 소련 국가중점, `common/ideas/SOV.txt`를 덮어쓰는 모드와는 호환되지 않습니다.
현재 활성 플레이세트에서 충돌하는 모드는 없습니다.
(`The Road to 56`은 `common/ideas/SOV.txt`를 덮어쓰지만 비활성 상태입니다.)
