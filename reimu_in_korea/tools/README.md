# Reimu in Korea — 도구

중점 생성기는 korea_mod `tools/focus_gen`을 이식했다.

```
python3 tools/focus_gen/gen.py       # KOR_focus.txt 병합 + 부속 파일 생성
python3 tools/focus_gen/validate.py  # 바닐라 키 대조 검증, 오류 있으면 exit 1
```

| 조각 | 출처 | 관리 |
|---|---|---|
| `parts/political.txt` | 신규 (레이무 정치 트리) | 수작업 |
| `parts/industry.txt`, `army.txt`, `navy.txt`, `air.txt` | korea_mod (`data_industry.py`, `data_military.py`) | 생성 |
| `common/national_focus/KPR_focus.txt` | 신규 | 수작업 |

정치 트리가 다른 조각에 제공해야 하는 관문 중점:
`KOR_proclaim_unified_government`, `KOR_navy_supremacy`, `KOR_air_supremacy`

`python3 tools/popsim.py`: 실제 주 인구와 중점·국민정신 정의를 읽는 인구 추정기.
인구 정책은 기존 19개를 유지하며 각 `monthly_population = 2.50`이다.
13개는 완료일부터 1,024일 한시, 6개는 영구로 중첩된다.
영구 정책은 남한 제헌의회·농지개혁·국군 창설, 북한 인민위원회·숙청 종식·주체다.

가정: 월 증가 = 인구 × 0.015/12 × (1 + monthly_population), 매월 1일 적용.
남한은 개혁 분기 후 국방 분기를 진행하고, 북한도 양 분기를 순서대로 완료한다.
정치 중점을 중단 없이 진행하며 통일정부 완료일인 1938.3.16에 합병한다고 가정한다.
북한의 전쟁 항복 조건이 이때까지 충족된다는 가정이며, 실제 전쟁 결과를 시뮬레이션하지 않는다.
합병 후 북쪽 지역에도 남한 국민정신이 적용되고 북한 국민정신은 이전되지 않는다.
농지개혁의 기존 +0.10과 북한 인해전술의 +0.20을 포함한다.

1940.12.31 기준 통일 경로 **68,989,075명**, 분단 유지 **74,832,299명**으로 추정한다.
전쟁 손실·해외 정복·선택적 지역 개발은 제외한다. 게임 내 보장 목표나 인구 보정 기능은 아니다.

`python3 -m unittest discover -s tools -p 'test_popsim.py'`: 보상 개수·지속시간,
획득·만료 경계, 중첩, 월간 틱, 통일 전후 적용 국가와 예상 인구를 검증한다.

남한 정치 중점 17곳의 특수 국민정신은 야간전·노획·보급 단절·인력 회수·면허 생산 등의
조합으로 구성한다. 북진 국민정신만 기존대로 365일이며 나머지는 영구다.
기존 중점을 이미 완료한 저장에는 새 국민정신이 소급 지급되지 않으며,
기존 한시 정신의 남은 기간도 자동으로 1,024일로 바뀌지 않는다. 새 게임 기준으로 검증한다.
