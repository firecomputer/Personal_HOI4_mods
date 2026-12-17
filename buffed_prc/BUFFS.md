# Buffed PRC 버프 정리

중국 공산당(PRC) 강화 모드. 선언된 지원 버전은 HOI4 1.19.2.0이며, 아래 내용은 모드 파일과 설치된 기본 게임 파일을 비교한 결과다.
수치는 별도 언급이 없으면 개별 효과이며, 법률·중점·다른 국민정신까지 합산한 최종 능력치는 아니다.

## 시작 국민정신

세 국민정신 모두 PRC 국가 역사에서 시작 시 부여하며, 직접 제거할 수 없다.

### 전 중국의 지지

| 효과 | 설정값 | 스크립트 키 |
|---|---:|---|
| 징병 가능 인구 배율 | +120% | `conscription_factor` |
| 징병 가능 인구 비율 | +10%p | `conscription` |
| 주간 인력 | +10,000 | `weekly_manpower` |
| 군수공장 생산량 | +30% | `industrial_capacity_factory` |
| 생산 효율 한도 | +75% | `production_factory_max_efficiency_factor` |
| 생산 효율 성장 | +15% | `production_factory_efficiency_gain_factor` |
| 기본 생산 효율 | +10% | `production_factory_start_efficiency_factor` |
| 건설 속도 | +25% | `construction_speed_factor` |
| 육군 조직력 | +50% | `army_org_factor` |
| 사단 내구도 | +75% | `army_strength_factor` |
| 연구 속도 | +10% | `research_speed_factor` |
| 특별 프로젝트 속도 | +5% | `special_project_speed_factor` |

보급 소비량 감소는 아래 새 국민정신으로 이전했다. 중복 적용하지 않는다.

### 인민해방군 보급망

| 효과 | 설정값 | 스크립트 키 |
|---|---:|---|
| 보급 소비량 | −20% | `supply_consumption_factor = -0.20` |
| 비전투 보급 불이익 | −30% | `out_of_supply_factor = -0.30` |
| 조직력 25% 미만일 때 조직력 손실 | −25% | `org_loss_at_low_org_factor = -0.25` |
| 보급 유예 | +72시간(3일) | `no_supply_grace = 72` |
| 보급 허브 건설 속도 | +250% | `production_speed_supply_node_factor = 2.50` |
| 철도 건설 속도 | +125% | `production_speed_rail_way_factor = 1.25` |

조직력 손실 감소는 낮은 조직력에 대한 효과다. 보급 부족 시에만 적용되는 효과가 아니다.
건설 속도 수치는 새 국민정신 자체의 추가 보너스이며, 다른 건설 관련 효과는 별도로 적용된다.

### 풍부한 중국의 자원

| 효과 | 설정값 |
|---|---:|
| 자원 획득 효율 (`local_resources_factor`) | +100% |
| 석유 | +50 |
| 고무 | +75 |
| 알루미늄 | +150 |
| 크롬 | +60 |
| 텅스텐 | +50 |
| 강철 | +250 |
| 석탄 | +250 |

## 시작 국가 강화

1936년 시작 기준이다. 장비 수량은 기본 편제 장비와 별개로 비축량에 추가한다.

| 항목 | 변경 내용 |
|---|---|
| 연구 슬롯 | 5개로 설정 |
| 합성 정제소 | 건물당 고무 생산량 +2 |
| 기초 보병 장비 (`infantry_equipment_0`) | +1,500 |
| 지원 장비 (`support_equipment_1`) | +200 |
| 차량 (`motorized_equipment_1`) | +100 |
| 열차 (`train_equipment_1`) | +5 |
| 안정도 | 43% → 55% |
| 전쟁 지지도 | 50% → 60% |
| 정치력 | +100 |
| 육군 경험치 | 25로 설정 |

1939년 시작 시에는 기존 날짜별 국가 역사도 적용된다. 특히 `No Compromise, No Surrender` DLC가 없으면 연구 슬롯을 3개로 다시 설정하는 기존 분기가 있다.

## 초기 불이익 완화

`No Compromise, No Surrender` DLC가 활성화된 경우의 시작 동적 변동치 변경이다.

| 대상 | 효과 | 기본 게임 → 모드 |
|---|---|---:|
| 중국 홍군 | 조직력 | −10% → −5% |
| 중국 홍군 | 육군 경험치 획득 | −15% → −5% |
| 중국 홍군 | 육군 공격 | −10% → −5% |
| 농업 사회 | 건설 속도 | −10% → −5% |
| 농업 사회 | 연구 속도 | −15% → −5% |
| 농업 사회 | 군수공장 생산량 | −10% → −5% |
| 농업 사회 | 자원 획득 효율 | 0% → +50% |

## 시작 지역 강화

622번 주의 시작 건물을 변경한다.

| 항목 | 기본 게임 → 모드 |
|---|---:|
| 군수공장 | 1 → 3 |
| 민간공장 | 1 → 3 |
| 추가 공유 건물 슬롯 | +4 |

## 국가중점 기간 단축

`common/national_focus/china_communist_sea.txt`의 중점 비용을 절반으로 줄였다.

| 중점 비용 | 기본 게임 → 모드 | 변경된 항목 수 |
|---|---:|---:|
| 장기 중점 | 10 → 5 | 125 |
| 일반 중점 | 5 → 2.5 | 77 |
| 단기 중점 | 2 → 1 | 2 |

위 개수는 파일의 변경된 `cost` 항목 수다. 보상에 포함된 중점 완료 비용 할인도 21 → 10.5(3곳), 35 → 17.5(4곳)로 줄여 비율을 유지했다.
이 파일 외의 중점 트리는 변경하지 않는다.

## 적용 파일과 확인 범위

- 국민정신: `common/ideas/buffed_prc.txt`
- 한국어 이름: `localisation/korean/buffed_prc_l_korean.yml`
- 시작 설정: `history/countries/PRC - ComChina.txt`
- 시작 지역: `history/states/622-China 19.txt`
- 중점 기간: `common/national_focus/china_communist_sea.txt`

새 국민정신의 자동 부여는 새 게임 시작 기준이다. 기존 저장에는 국가 역사 변경이 소급 적용되지 않는다.
파일 구조·수치·부여 연결을 정적으로 확인했으며, 게임 실행 후 표시와 실제 효과는 별도 확인이 필요하다.
