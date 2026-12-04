# 07 공정별 활용 1 - 포토 식각 증착 CMP

> 이 장의 코드는 전부 **가상(synthetic) 데이터**다. 실제 공장 데이터가 아니라, 공정의 "느낌"만 흉내 내도록 numpy 로 만든 숫자다. 각 코드 블록은 혼자서 실행된다(앞 블록 변수에 기대지 않음).
> 출력은 numpy 2.5.4 / scikit-learn 1.9.1 에서 실제로 실행한 결과다.
> 본문의 [번호]는 맨 끝 "출처" 목록 번호다. 출처를 못 찾은 내용은 "(확인 필요)"로 표시했다.

## [0] 이 장을 읽는 법

**하는 것 / 왜**: 06장에서 FDC·VM·R2R·SPC 같은 용어를 배웠다. 이 장은 그 도구들이 **실제 공정 4개(포토·식각·증착·CMP)** 에서 각각 어떻게 쓰이는지 본다. 공정기술(양산기술) 면접에서 "ML을 우리 공정에 어떻게 쓸 수 있겠냐"는 질문에 공정 이름을 넣어서 답할 수 있게 하는 것이 목표다.

**읽는 법**
- 공정마다 같은 순서로 나온다: 공정 설명 → 관리 항목 → 나오는 데이터 → 양산 문제 → ML 사례 → 미니 예제 → 엔지니어 관점.
- 관리 항목 표는 "이 숫자가 틀어지면 불량"인 것들이다. 이게 곧 ML의 **y(정답)** 후보다.
- 나오는 데이터는 대부분 **X(입력)** 후보다.
- 미니 예제는 10~25줄짜리 장난감이다. 개념 확인용이지, 그대로 현장에 쓸 수 있는 코드가 아니다.

06장 용어 짧은 복습:

- 용어: FDC = 설비 센서값을 실시간으로 보고 "이 웨이퍼 진행 중 뭔가 이상하다"를 잡는 이상탐지
- 용어: VM(가상계측) = 센서값으로 계측값(두께, 식각량 등)을 **예측**해서 실제 계측을 대신하거나 보완
- 용어: R2R(Run-to-Run) = 앞 웨이퍼/로트 결과를 보고 다음 진행의 레시피를 조금씩 보정
- 용어: SPC = 관리도로 계측값이 관리한계 안에 있는지 보는 통계적 공정관리

**비유**: 공정 4개는 "그림 그리기(포토) → 깎기(식각) → 쌓기(증착) → 갈아서 평평하게(CMP)"다. 집 짓기로 치면 설계도 대고 선 긋기, 필요 없는 부분 파내기, 벽돌 쌓기, 바닥 고르게 미장하기다. ML은 각 단계에서 "감독관이 일일이 줄자로 재지 않아도, 작업자 손놀림(센서)만 보고 결과를 짐작하는 눈"이다.

## [1] 포토 (리소그래피)

### 1-1. 포토 공정이 뭔가

**하는 것 / 왜**: 웨이퍼에 빛에 반응하는 감광액(PR)을 바르고, 회로 패턴이 담긴 마스크에 빛을 통과시켜 웨이퍼에 회로를 찍은 다음, 현상액으로 빛 받은 부분/안 받은 부분을 골라 없애 패턴을 만든다 [1]. 이후 식각·이온주입이 이 패턴을 "틀"로 쓰기 때문에, 포토에서 선폭이나 위치가 틀어지면 뒤 공정이 아무리 잘해도 소용없다.

**비유**: 삼성전자 설명 그대로, 흑백 필름 사진을 인화지에 인화하는 것과 비슷하다 [1]. 마스크가 필름, 감광액 바른 웨이퍼가 인화지, 노광이 빛 쬐기, 현상이 현상액에 담그기다. 초점이 안 맞으면 사진이 흐려지고, 빛을 너무 오래 쬐면 사진이 하얗게 날아간다. 포토의 Focus/Dose가 바로 그 "초점"과 "노출"이다.

- 용어: PR(Photo Resist, 감광액) = 빛을 받으면 성질이 바뀌는 액체. 인화지의 약품 역할
- 용어: 노광(Exposure) = 마스크를 통해 빛을 선택적으로 쬐는 단계 [1]
- 용어: 현상(Develop) = 노광된/안 된 영역을 골라 녹여 패턴을 남기는 단계 [1]

### 1-2. 핵심 관리 항목

| 항목 | 뜻 | 틀어지면 |
|---|---|---|
| CD (Critical Dimension) | 찍힌 패턴의 선폭 | 트랜지스터·배선 특성 변화, 끊김/붙음 |
| Overlay | 이번 층 패턴이 아래층 패턴과 얼마나 정확히 겹쳤나(위치 오차) | 콘택이 비껴 맞아 단선·단락 |
| Focus | 렌즈 초점이 웨이퍼 표면에 맞는 정도 | CD 변화, 패턴 무너짐 |
| Dose | 쬔 빛의 양(노광 에너지) | CD가 굵어지거나 가늘어짐 |
| 결함(Defect) | 파티클, 패턴 불량 등 | 해당 칩 불량 |

**읽는 법**
- Focus와 Dose는 "손잡이(조절 변수)", CD와 Overlay는 "결과(계측값)"다.
- Focus·Dose를 격자로 바꿔 가며 CD를 재면(FEM), Focus에 대한 CD 그래프가 보통 2차 곡선 모양의 **Bossung 곡선**이 된다 [7].
- CD를 규격 안에 유지해 주는 Focus·Dose 범위를 **공정 윈도(process window)** 라고 한다 [7]. 윈도가 넓을수록 양산이 편하다.

**함정**: CD만 보고 "괜찮다"고 하면 안 된다. CD가 규격 안이어도 Overlay가 틀어지면 층끼리 안 맞아서 불량이 난다. 포토는 "크기(CD)"와 "위치(Overlay)" 두 가지를 같이 본다.

- 용어: FEM(Focus Exposure Matrix) = Focus와 Dose를 바둑판처럼 바꿔 찍어 보는 실험
- 용어: 공정 윈도 = 규격을 만족하는 Focus·Dose 조합의 범위 [7]

### 1-3. 나오는 데이터

| 종류 | 예시 | ML에서의 역할 |
|---|---|---|
| 설비(스캐너) 데이터 | 스테이지 위치·레벨링(높이) 센서, 렌즈 온도, 노광량 로그, 정렬(alignment) 마크 측정값 | X |
| 트랙(코터/현상기) 데이터 | PR 도포 회전수, 베이크 온도·시간, 현상 시간 | X |
| 계측 데이터 | CD-SEM 선폭, Overlay 계측값 | y |
| 맥락(context) 데이터 | 어느 스캐너·척·레티클, 앞 공정(식각·증착) 어느 챔버를 거쳤나 | X |

**읽는 법**
- 맥락 데이터가 생각보다 중요하다. 포토 외부 공정(식각·막질 등)의 맥락이 Overlay 오차에 영향을 준다는 연구가 있다 [10].

### 1-4. 양산에서 자주 생기는 문제

- 스캐너 간 차이: 같은 레시피라도 스캐너마다 Overlay 특성이 다르다. 여러 스캐너를 섞어 쓰는 "mix-run"이 어렵다.
- 앞 공정 영향: 앞에서 막이 휘거나(stress) CMP로 표면 높이가 달라지면 초점과 Overlay가 같이 흔들린다 [10].
- 계측 부담: Overlay·CD를 모든 웨이퍼에서 다 재기는 시간이 너무 든다. 그래서 일부만 샘플링해서 잰다 [9].
- 드리프트: 렌즈 발열, PR 로트 변경 등으로 CD가 시간에 따라 서서히 움직인다(구체 메커니즘은 설비별로 다름, 확인 필요).

### 1-5. ML 적용 사례

| 문제 | X(입력) | y(정답) | 모델 종류 | 기대 효과 |
|---|---|---|---|---|
| Overlay 실시간 보정 [8] | 스캐너 센서 데이터 | 노광 후 Overlay 계측값 | 실시간 학습 알고리즘 | R2R 보정 정밀화 |
| 가상 Overlay 계측 [9] | 스캐너·공정 데이터 | Overlay | 신경망(비선형 회귀) | 실측 웨이퍼 수 줄여 사이클타임 단축 |
| Overlay 원인 찾기 [10] | 포토 외 공정 맥락(식각·막질 챔버 등) | Overlay 오차 | ML 기반 변수 중요도 | 어느 앞 공정이 Overlay를 망치는지 파악 |
| CD 예측 + Dose 보정 | Focus, Dose, 트랙 조건 | CD | 다항 회귀 등 | 목표 CD 맞추는 Dose 추천(아래 예제) |

**읽는 법**
- [8]은 ASML 등이 SPIE에 발표한 "실시간 머신러닝 알고리즘으로 Overlay 개선" 연구다. 성능 수치는 원문 전문을 확인하지 못해 적지 않는다.
- 마지막 줄은 개념 설명용 예시이고, 특정 논문 사례가 아니다.

### 1-6. 미니 예제: Focus/Dose로 CD 예측하고 Dose 역산하기 (가상 데이터)

**하는 것 / 왜**: Bossung 곡선 모양(초점이 벗어나면 CD가 2차식으로 변함)을 흉내 낸 **가상 데이터**를 만든다. 2차 다항 회귀로 CD를 예측하는 모델을 만들고, "오늘 초점이 0.05 벗어났을 때 목표 CD 45nm를 맞추려면 Dose를 얼마로 해야 하나"를 거꾸로 계산한다. R2R 보정의 기본 아이디어다.

```python
# [가상 데이터] 포토: Focus/Dose -> CD 예측 후, 목표 CD를 맞추는 Dose 역산 (R2R 흉내)
import numpy as np
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(0)
n = 300
focus = rng.uniform(-0.10, 0.10, n)      # um, 최적 초점에서 벗어난 정도
dose = rng.uniform(28, 32, n)            # mJ/cm2
cd = 45 - 1.5 * (dose - 30) - 300 * focus**2 + rng.normal(0, 0.3, n)  # nm, Bossung 모양

X = np.column_stack([focus, dose])
model = make_pipeline(PolynomialFeatures(2), LinearRegression()).fit(X[:250], cd[:250])
print(f"테스트 R2 = {model.score(X[250:], cd[250:]):.3f}")

target, f_now = 45.0, 0.05               # 목표 CD, 오늘 측정된 focus 오프셋
doses = np.linspace(28, 32, 401)
pred = model.predict(np.column_stack([np.full_like(doses, f_now), doses]))
best = doses[np.argmin(abs(pred - target))]
print(f"focus={f_now} 일 때 CD {target}nm 를 맞추는 추천 dose = {best:.2f} mJ/cm2")
```

```text
테스트 R2 = 0.983
focus=0.05 일 때 CD 45.0nm 를 맞추는 추천 dose = 29.49 mJ/cm2
```

**읽는 법**
- R2 0.983: 가상 데이터라 식을 우리가 직접 정했기 때문에 높게 나온 것이다. 실제 공장 데이터에서 이 정도 나온다는 뜻이 아니다.
- 초점이 벗어나면 CD가 가늘어지도록 만들었으니, 모델은 Dose를 30보다 약간 낮춰(29.49) CD를 다시 굵게 맞추라고 추천한다. 물리적 방향이 맞는지 확인하는 습관이 중요하다.
- 실제 R2R은 이렇게 한 번에 계산하지 않고, 보정량을 조금씩만 반영해 과보정을 막는다(06장 R2R 참고).

**함정**: 이 예제에서 Dose를 올리면 CD가 줄어들게 정했지만, 실제로는 PR 종류(포지티브/네거티브)와 패턴(라인/스페이스)에 따라 방향이 다르다. "모델이 시키는 방향"이 공정 물리와 맞는지 먼저 확인한다.

### 1-7. 양산기술 엔지니어 관점

- 현장 사용: VM·예측 Overlay는 "모든 웨이퍼를 재지 않아도 이상 로트를 빨리 걸러내는 1차 필터"로 쓰고, 실측은 의심 로트에 집중한다 [9].
- 설명가능성: Overlay가 틀어졌을 때 "어느 스캐너·척·앞 공정 챔버 때문인가"를 말할 수 있어야 조치가 된다. 그래서 정확도만큼 변수 중요도 해석이 중요하다 [10].
- 재학습: 레티클 교체, 스캐너 PM, 새 제품 투입 때 데이터 분포가 바뀐다. 이 시점마다 모델 성능을 다시 확인한다.

## [2] 식각 (Etch)

### 2-1. 식각 공정이 뭔가

**하는 것 / 왜**: 포토에서 남긴 감광액 패턴을 보호막 삼아, 그 아래 막의 필요 없는 부분을 액체나 기체로 걷어내 회로 모양을 완성한다 [2]. 액체(용액)를 쓰면 습식(wet), 반응성 기체·이온(플라즈마)을 쓰면 건식(dry)이다 [2][3]. 습식은 선택성이 높지만 대부분 모든 방향으로 깎이는(등방성) 반면, 건식 플라즈마 식각은 방향성을 줄 수 있어 미세 패턴에 쓰인다 [3]. 회로가 미세해지면서 건식 식각 비중이 늘었다 [2].

**비유**: 판화의 에칭과 같다 [2]. 동판에 밀랍(감광액)을 바르고 그림 부분만 긁어낸 뒤 산(식각액)에 담그면, 밀랍 없는 부분만 파인다. 습식은 "물에 담가 사방으로 녹이기", 건식은 "모래 분사기로 위에서 아래로만 깎기"에 가깝다.

- 용어: 플라즈마 = 진공 챔버 속 가스에 전기 에너지를 걸어 만든 이온·전자·라디칼 덩어리 [2]
- 용어: 등방성/이방성 = 모든 방향으로 같이 깎임 / 방향마다 깎이는 속도가 다름 [3]

### 2-2. 핵심 관리 항목

| 항목 | 뜻 | 틀어지면 |
|---|---|---|
| Etch rate (식각 속도) | 단위 시간당 깎인 두께. 보통 식각 전후 두께 차 / 시간 | 덜 깎이면 패턴 안 열림, 더 깎이면 아래층 손상 |
| 균일도 (Uniformity) | 웨이퍼 안에서 식각 속도가 얼마나 고른가 [3] | 웨이퍼 가장자리 칩만 불량 |
| Selectivity (선택비) | 깎을 막의 식각 속도 / 마스크(또는 아래 막)의 식각 속도 [3] | 마스크가 먼저 닳거나 아래층 뚫림 |
| Endpoint (종말점) | 깎을 막이 다 없어지는 순간 | 과식각·미식각 |
| CD / 프로파일 | 식각 후 선폭, 옆벽 각도 | 전기 특성 변화 |

**읽는 법**
- Selectivity가 10이면 "깎을 막이 10 깎일 때 마스크는 1만 깎인다"는 뜻이다. 클수록 좋다.
- 균일도는 웨이퍼 여러 점의 식각 속도를 재서 최대·최소 차이를 평균으로 나눈 식으로 자주 표현한다(정의는 회사·문헌마다 조금씩 다름, 확인 필요).

**함정**: Etch rate가 평균적으로 맞아도 균일도가 나쁘면 가장자리 칩이 줄줄이 죽는다. "평균"만 보지 말고 "웨이퍼 맵(위치별 값)"을 같이 본다.

### 2-3. 나오는 데이터

| 종류 | 예시 | ML에서의 역할 |
|---|---|---|
| 설비 센서(trace) | RF power(정방향/반사), 챔버 압력, 가스 유량(CF4, O2, Ar 등), 정전척 온도, 쓰로틀 밸브 위치 | X |
| OES 스펙트럼 | 플라즈마가 내는 빛을 파장별로 잰 값. 수백~수천 개 파장이 시간마다 쌓임 | X (Endpoint, VM) |
| 설비 상태 | PM 후 누적 RF 시간, 부품(포커스링 등) 사용 시간 | X |
| 계측 | 식각 전후 두께(→ Etch rate), CD-SEM, 단면 프로파일 | y |

### 2-4. 양산에서 자주 생기는 문제

- 드리프트: 플라즈마·설비 거동은 비선형이고 시간에 따라 변한다 [11]. 챔버 벽에 부산물이 쌓이면 같은 레시피여도 식각 속도가 서서히 바뀐다.
- PM 후 변화: 챔버를 세정·부품 교체(PM)하면 상태가 확 바뀐다. 한 VM 모델이 여러 PM 주기를 버티는 게 어렵다 [11].
- Chamber 간 차이: 같은 기종·같은 레시피라도 챔버마다 결과가 조금씩 다르다(chamber matching 문제).
- 작은 Endpoint 신호: 노출 면적이 작은 웨이퍼(low open area)는 Endpoint 때 OES 신호 변화가 아주 작아, 특정 파장 하나만 보면 잡음에 묻힌다 [13].
- 소모품 수명: 포커스링 등 플라즈마에 닳는 부품이 닳으면서 가장자리 균일도가 변한다(확인 필요).

### 2-5. ML 적용 사례

| 문제 | X(입력) | y(정답) | 모델 종류 | 기대 효과 |
|---|---|---|---|---|
| 식각 속도 VM [11] | 산업용 플라즈마 식각 챔버 센서 데이터 | Etch rate | PLS, 신경망, 가우시안 프로세스 회귀(윈도 방식) | 여러 PM 주기에 걸쳐 식각 속도 추정 |
| 식각 계측 딥러닝 회귀 [12] | 플라즈마 식각 센서 데이터 | 계측값 | 딥러닝 회귀 | 센서→계측 직접 매핑 |
| OES Endpoint 검출 [13] | 다파장 OES 시계열 | (라벨 없음) Endpoint 전/후 | PCA + 군집(BIRCH), 비지도 | 신호가 약한 웨이퍼도 Endpoint 후보 자동 탐지 |
| 챔버 이상탐지(FDC) [20][21] | 센서 trace 요약값 | (라벨 없음) 정상/이상 | PCA, 잔차 기반 이상탐지 | 이상 웨이퍼 조기 발견 |

**읽는 법**
- [11]은 IEEE TSM 2012 논문(Lynn 등)이다. 비교한 방법 중 "최근 데이터만 창문처럼 잘라 학습하는 윈도 가우시안 프로세스 회귀"가 가장 좋았다고 보고했다 [11]. 핵심 교훈은 "식각 챔버는 계속 변하니 모델도 최근 데이터로 계속 갱신해야 한다"이다.
- [13]은 IMEC 연구진의 ICPRAM 2020 논문이다. OES 데이터를 PCA로 줄인 뒤 두 무리(Endpoint 전/후)로 나누는 비지도 방식을 썼다 [13]. 저자 스스로 일부 결과는 "추정" 수준이라고 밝혔다.

**비유**: OES Endpoint는 라면 끓일 때 "물 색이 바뀌는 순간"을 보는 것과 같다. 냄비가 크고 면이 적으면(open area 작음) 색 변화가 너무 미미해서 눈으로 잡기 어렵다. 그래서 색 하나(파장 하나)만 보지 않고 전체 색 분포(전체 스펙트럼)를 한꺼번에 보는 것이다.

- 용어: OES(Optical Emission Spectroscopy) = 플라즈마가 내는 빛을 파장별로 쪼개서 세기를 재는 장치 [13]
- 용어: PM(Preventive Maintenance) = 정기 예방정비. 챔버 세정·부품 교체

### 2-6. 미니 예제: Etch rate VM, 그리고 "랜덤 분할의 착각" (가상 데이터)

**하는 것 / 왜**: RF power, 압력, CF4 유량으로 Etch rate를 예측하는 VM을 만든다. 그런데 **가상 데이터**에 "PM 후 RF 시간이 쌓일수록 식각 속도가 떨어지는 드리프트"를 숨겨 두고, 모델 입력에서는 일부러 뺐다. 이때 평가를 랜덤 분할로 하느냐, 시간순 분할로 하느냐에 따라 성적이 얼마나 달라지는지 본다.

```python
# [가상 데이터] 식각: 센서값 -> Etch rate 가상계측(VM), 랜덤 분할 vs 시간순 분할 비교
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

rng = np.random.default_rng(1)
n = 600                                   # 웨이퍼 순서 = 시간 순서
rf_power = rng.normal(500, 10, n)         # W
pressure = rng.normal(30, 1, n)           # mTorr
cf4 = rng.normal(100, 3, n)               # sccm
rf_hours = np.arange(n) * 0.2             # PM 후 누적 RF 시간 (챔버 벽 오염 -> 드리프트)
er = 2.0*rf_power + 15*cf4 - 8*pressure - 0.8*rf_hours + rng.normal(0, 5, n)  # A/min

X = np.column_stack([rf_power, pressure, cf4])   # 일부러 rf_hours 를 빼 둠(현장에서 흔한 누락)
idx = rng.permutation(n)
for name, tr, te in [("랜덤 분할", idx[:450], idx[450:]),
                     ("시간순 분할", np.arange(450), np.arange(450, n))]:
    m = RandomForestRegressor(n_estimators=200, random_state=0).fit(X[tr], er[tr])
    print(f"{name}: MAE = {mean_absolute_error(er[te], m.predict(X[te])):.1f} A/min")

X2 = np.column_stack([X, rf_hours])              # 드리프트 원인 변수 추가
m = RandomForestRegressor(n_estimators=200, random_state=0).fit(X2[:450], er[:450])
print(f"시간순 + rf_hours 추가: MAE = {mean_absolute_error(er[450:], m.predict(X2[450:])):.1f} A/min")
```

```text
랜덤 분할: MAE = 27.9 A/min
시간순 분할: MAE = 46.7 A/min
시간순 + rf_hours 추가: MAE = 25.0 A/min
```

**읽는 법**
- 랜덤 분할(27.9)은 "미래 웨이퍼"가 학습에 섞여 들어가 실제보다 좋아 보인다.
- 시간순 분할(46.7)이 현장 상황과 같다. 과거로 배우고 미래를 맞혀야 하니까. 오차가 거의 1.7배로 커졌다.
- 드리프트의 원인(RF 누적 시간)을 입력에 넣자 25.0으로 좋아졌다. 성능은 모델 종류보다 **"물리적으로 의미 있는 변수를 넣었나"** 에서 더 크게 갈린다.

**함정**: 랜덤 포레스트는 학습 때 본 범위 밖(더 긴 RF 시간)으로는 예측을 잘 늘려 주지 못한다. 이 예제에서도 PM 주기가 더 길어지면 오차가 다시 커질 수 있다. 그래서 실제로는 PM 주기마다 재학습하거나, 최근 데이터 창문으로 학습하는 방식을 쓴다 [11].

### 2-7. 양산기술 엔지니어 관점

- 현장 사용: VM 예측값을 SPC 관리도에 올려 "실측 안 한 웨이퍼"도 감시하고, 예측이 튀면 그 웨이퍼를 실측 샘플로 우선 보낸다.
- 물리적 의미 확인: 모델이 "압력이 오르면 식각 속도가 오른다"고 말하면, 그 레시피 영역에서 물리적으로 말이 되는지 공정 담당자가 판단해야 한다. 데이터 상관이 우연일 수 있다.
- 재학습 주기: PM, 부품 교체, 레시피 변경이 사실상 "재학습 트리거"다. 날짜 기준보다 이벤트 기준으로 관리하는 것이 자연스럽다.
- Endpoint는 안전장치를 둔다: ML Endpoint가 실패해도 최대 식각 시간 같은 상한이 있어야 웨이퍼를 날리지 않는다.

## [3] 증착 (CVD / PVD / ALD)

### 3-1. 증착 공정이 뭔가

**하는 것 / 왜**: 웨이퍼 위에 절연막·금속막 같은 얇은 막(박막)을 입힌다. 방법은 크게 셋이다.

- CVD(화학적 기상증착): 챔버에 원료 기체를 넣고 화학 반응을 일으켜 웨이퍼 표면에 막을 만든다. 핵심 변수는 진공 압력, 온도, 가스 농도이고, 열로 반응시키는 LPCVD 등과 플라즈마를 쓰는 PECVD 등으로 나뉜다 [4].
- PVD(물리적 기상증착): 스퍼터링처럼 물리적인 방법으로 막을 입힌다. CVD보다 낮은 온도에서 가능하고, 주로 금속 배선 등에 쓰인다 [5].
- ALD(원자층 증착): 원료를 순서대로 번갈아 넣어 한 사이클에 원자층 한 층씩 쌓는다. 두께를 정밀하게 맞추고 단차를 고르게 덮지만(단차피복성), 막 쌓는 속도가 느리다 [6]. DRAM 커패시터, 게이트 산화막, 금속 배리어, 3D NAND 적층 구조 등에 쓰인다 [6].

**비유**: CVD는 "분무기로 페인트 뿌리기"(기체가 표면에서 반응해 굳음), PVD는 "모래를 던져 벽에 붙이기"(물리적으로 떼어 내 날려 보냄), ALD는 "얇은 종이를 한 장씩 풀칠해 붙이기"다. 종이 한 장씩이라 느리지만, 구불구불한 벽 틈까지 똑같은 두께로 덮인다.

- 용어: 박막 = 수 nm~수백 nm 두께의 얇은 막
- 용어: 단차피복성(Step Coverage) = 울퉁불퉁한 구조의 바닥·옆벽까지 고르게 덮는 능력 [6]
- 용어: 전구체(precursor) = 막의 원료가 되는 기체 분자

### 3-2. 핵심 관리 항목

| 항목 | 뜻 | 틀어지면 |
|---|---|---|
| 두께 (Thickness) | 막의 두께 | 전기 특성 변화, 뒤 공정(식각·CMP) 조건 불일치 |
| 균일도 | 웨이퍼 안·웨이퍼 간 두께가 얼마나 고른가 | 위치별 불량 |
| Stress (응력) | 막이 당기거나 미는 힘 | 웨이퍼 휨 → 포토 초점·Overlay 악화, 막 들뜸 |
| Particle (이물) | 막 속·위에 떨어진 먼지 | 단락·결함 |
| 막질 | 굴절률, 밀도, 조성 등 | 절연 성능·식각 속도 변화 |

**읽는 법**
- 증착 Stress는 포토(1-4절)와 이어진다. 막이 웨이퍼를 휘게 하면 다음 포토의 Overlay가 흔들린다 [10]. 공정은 혼자가 아니다.

**함정**: 두께 평균이 규격 안이라도, 웨이퍼 간 편차(챔버 A와 B의 차이)가 크면 다음 공정 레시피 하나로 둘 다 맞추기 어렵다.

### 3-3. 나오는 데이터

| 종류 | 예시 | ML에서의 역할 |
|---|---|---|
| 설비 센서(trace) | 히터/서셉터 온도, 챔버 압력, 원료 가스 유량(MFC), RF power(PECVD), 증착 시간 | X |
| 설비 상태 | 마지막 챔버 세정 후 누적 증착 두께, 타깃 사용량(PVD) | X |
| 계측 | 엘립소미터 두께, 굴절률, 웨이퍼 휨(Stress), 파티클 수 | y |

### 3-4. 양산에서 자주 생기는 문제

- 챔버 세정 주기에 따른 변화: 챔버 벽에 막이 쌓이면 두께·파티클이 변한다. 세정 직후와 직전이 다르다(정도는 공정마다 다름, 확인 필요).
- 결측 데이터: 실제 양산 CVD 데이터에서 VM에 쓸 데이터가 다 갖춰진 비율이 낮아 결측치 처리가 성능에 크게 영향을 준다 [15].
- 다층 막: 산화막·질화막을 번갈아 쌓는(예: 3D NAND) 경우 층마다 두께를 따로 봐야 한다.
- 소모품: PVD 타깃이 닳으면 증착 속도가 변한다(확인 필요).

### 3-5. ML 적용 사례

| 문제 | X(입력) | y(정답) | 모델 종류 | 기대 효과 |
|---|---|---|---|---|
| PECVD 질화막 두께 VM [14] | 설비 센서 특성값 | Si3N4 막 두께 | 여러 회귀 비교, SVR이 강건 | 실측 축소 |
| 양산 CVD VM [15] | 공정 데이터(결측 포함) | CVD 계측값 | 결측 대체 + 특성 선택 + 회귀 조합 벤치마크 | 결측 많은 실데이터 VM |
| 증착 챔버 FDC [20][21] | 온도·압력·유량 trace 요약 | (라벨 없음) 정상/이상 | PCA, Isolation Forest 등 | 이상 웨이퍼 조기 발견 |

**읽는 법**
- [14]는 PECVD Si3N4 두께 예측에서 여러 회귀를 비교한 연구(Purwins 등)로, SVR이 특성 수가 적을 때도 잘 버틴다고 보고했다 [14].
- [15]는 양산 CVD 데이터에서 "비선형 특성 선택 + 비선형 회귀 + 최근접 이웃 결측 대체" 조합을 제안했다 [15]. 이 논문의 정확도 지표는 초록에서 정의가 명확하지 않아 수치는 옮기지 않는다.

### 3-6. 미니 예제: 라벨 없이 이상 웨이퍼 찾기 (가상 데이터)

**하는 것 / 왜**: 실제 FDC에서 가장 큰 어려움은 "이상 라벨이 거의 없다"는 것이다 [21]. 그래서 정상 패턴에서 벗어난 것을 찾는 **비지도 이상탐지**를 쓴다. **가상 데이터**로 CVD 챔버 500장 중 10장에 히터 이상(온도 +4도) 또는 MFC 이상(유량 부족)을 심고, Isolation Forest가 얼마나 찾는지 본다.

```python
# [가상 데이터] 증착(CVD): 챔버 센서 요약값으로 이상 웨이퍼 찾기 (FDC 흉내, 정답 라벨 없이)
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(2)
n = 500
temp = rng.normal(400, 1.0, n)            # 히터 온도 C
press = rng.normal(2.0, 0.02, n)          # Torr
sih4 = rng.normal(50, 0.5, n)             # SiH4 유량 sccm
rf = 0.5 * (sih4 - 50) + rng.normal(300, 1.0, n)   # RF power, 유량과 상관
bad = rng.choice(n, 10, replace=False)    # 진짜 이상 10장
temp[bad[:5]] += 4                        # 히터 이상
sih4[bad[5:]] -= 2.5                      # MFC 이상(유량 부족)

X = StandardScaler().fit_transform(np.column_stack([temp, press, sih4, rf]))
iso = IsolationForest(contamination=0.02, random_state=0).fit(X)
flag = np.where(iso.predict(X) == -1)[0]
print("알람 웨이퍼 수:", len(flag))
print("그중 진짜 이상:", len(set(flag) & set(bad)), "/ 10")
```

```text
알람 웨이퍼 수: 10
그중 진짜 이상: 7 / 10
```

**읽는 법**
- 알람 10장 중 7장이 진짜 이상이다. 나머지 3장은 정상인데 우연히 튄 웨이퍼(오알람)이고, 진짜 이상 3장은 놓쳤다.
- `contamination=0.02`는 "전체의 2%쯤 이상일 것"이라고 사람이 정해 준 값이다. 이 값을 올리면 더 많이 잡지만 오알람도 늘어난다. 현장에서는 이 균형을 엔지니어가 정한다.
- 이상 크기를 더 작게 하면 탐지율은 더 떨어진다. 미세한 이상일수록 어렵다.

**함정**: Isolation Forest는 "이상하다"까지만 말한다. "히터 문제인지 MFC 문제인지"는 알려 주지 않는다. 원인 분류는 어느 센서가 튀었는지 따로 봐야 한다. 그래서 처음엔 라벨 없이 이상을 찾고, 쌓인 판정 결과로 라벨을 만들어 분류로 넘어가는 접근이 제안된다 [21].

- 용어: Isolation Forest = 데이터를 무작위로 자르다 보면 외톨이(이상치)는 빨리 혼자 떨어진다는 아이디어의 이상탐지 모델
- 용어: MFC(Mass Flow Controller) = 가스 유량을 정해진 값으로 맞춰 주는 장치

### 3-7. 양산기술 엔지니어 관점

- 현장 사용: FDC 알람이 뜨면 해당 웨이퍼를 홀드하고 계측으로 확인한다. 알람이 너무 많으면 현장이 무시하기 시작하므로, 오알람 관리가 모델 정확도만큼 중요하다.
- 설명가능성: "어느 센서가, 공정 어느 스텝에서" 벗어났는지를 같이 보여 줘야 설비 엔지니어가 조치한다. PCA 기반 감시는 정상 공정으로 기준 모델을 만들고 거기서 벗어난 정도를 본다 [20]. 벗어남에 어느 변수가 크게 기여했는지 같이 보여 주는 화면이 현장에선 필수다(구현은 시스템마다 다름, 확인 필요).
- 재학습 주기: 챔버 세정, 히터·MFC 교체 후에는 "정상"의 기준 자체가 바뀐다. 정상 기준 데이터를 이벤트마다 다시 잡는다.
- 연결: 증착 두께 VM 예측값은 다음 공정(식각 시간, CMP 연마량)의 R2R 입력으로도 쓸 수 있다(구체 적용 방식은 회사마다 다름, 확인 필요).

## [4] CMP (화학적 기계적 연마)

### 4-1. CMP 공정이 뭔가

**하는 것 / 왜**: 웨이퍼 표면을 화학 반응(슬러리 속 약품)과 기계적 마찰(패드와 연마 입자)을 함께 써서 평평하게 갈아낸다. 층을 계속 쌓다 보면 표면이 울퉁불퉁해져 다음 포토의 초점이 안 맞기 때문에 평탄화가 필요하다. 구리 배선처럼 홈에 금속을 채운 뒤 넘친 부분을 깎아낼 때도 쓴다 [17].

**비유**: 사포질과 비슷한데, 사포에 "나무를 조금 무르게 만드는 약"을 같이 바르는 셈이다. 약이 표면을 무르게 하고(화학), 사포가 쓸어낸다(기계). 사포(패드)는 쓸수록 닳아서 같은 힘으로 문질러도 덜 깎인다.

- 용어: 슬러리(slurry) = 연마 입자와 약품이 섞인 연마액
- 용어: 패드(pad) = 웨이퍼를 문지르는 연마 판. 가장 많이 쓰이는 CMP 소모품 중 하나
- 용어: 컨디셔너(conditioner) = 패드 표면을 다시 거칠게 긁어 연마 성능을 살려 주는 장치

### 4-2. 핵심 관리 항목

| 항목 | 뜻 | 틀어지면 |
|---|---|---|
| 제거율 (MRR, Removal rate) | 단위 시간당 깎인 두께. 연마 전후 두께 차로 계산 [19] | 덜 깎이면 잔막, 더 깎이면 과연마 |
| 잔막 두께·균일도 | 연마 후 남은 두께와 위치별 차이 | 뒤 공정 조건 불일치 |
| Dishing | 넓은 금속 선 안에서 금속이 주변 절연막보다 오목하게 더 깎인 것. 선폭이 넓을수록 커진다 [17] | 배선 저항 증가 |
| Erosion | 패턴이 빽빽한 영역에서 절연막 자체가 얇아지는 것. 패턴 밀도가 높을수록 커진다 [17] | 높이 차 → 다음 층 문제 |
| Endpoint | 넘친 금속(배리어 포함)을 다 걷어낸 순간 [18] | 과연마 시 Dishing·Erosion 악화 [18] |
| 스크래치·결함 | 긁힘, 잔류 입자 | 단락·결함 |

**읽는 법**
- CMP 제거율의 1차 근사는 Preston 식: 제거율 = k x 압력 x 상대속도 [16]. k(Preston 계수)는 패드, 입자 크기, 슬러리 조성에 따라 바뀐다 [16].
- 실제 데이터는 압력·속도에 정확히 비례하지 않는 경우가 많아, 지수를 바꾼 수정 식들이 제안되어 왔다 [16].

**함정**: 제거율만 맞추면 끝이 아니다. 같은 제거율이라도 과연마 시간이 길면 Dishing·Erosion이 커진다 [18]. "얼마나 깎였나"와 "어디가 더 깎였나"를 같이 본다.

### 4-3. 나오는 데이터

| 종류 | 예시 | ML에서의 역할 |
|---|---|---|
| 설비 센서 | 헤드 압력(존별), 정반·헤드 회전수, 슬러리 유량, 패드 온도, 모터 전류(토크) | X |
| 소모품 상태 | 패드 사용 시간, 컨디셔너 사용 시간, 리테이너 링 사용량 | X |
| In-situ 신호 | 모터 전류, 광학(반사율) Endpoint 신호 | X (Endpoint) |
| 계측 | 연마 전후 두께 → 제거율, 잔막, Dishing/Erosion 단차 | y |

**읽는 법**
- 막이 바뀌는 순간(금속이 다 깎이고 절연막이 드러남) 마찰이 변해 모터 전류가 변한다. 이것이 Endpoint 신호가 된다 [18].
- 소모품 사용 시간이 핵심 X다. 공개 경진대회(PHM 2016 Data Challenge) 데이터도 CMP 설비 부품 상태 데이터로 제거율을 예측하는 문제였다 [19].

### 4-4. 양산에서 자주 생기는 문제

- 소모품 수명: 패드·컨디셔너가 닳으면서 제거율이 서서히 변한다. 교체 직후에는 또 확 바뀐다.
- 헤드·정반 간 차이: 한 설비 안에도 여러 헤드가 있어 헤드별로 Endpoint를 따로 잡는 방식이 제안되어 있다 [18]. 헤드 간 결과 차이의 크기는 설비마다 다르다(확인 필요).
- 패턴 밀도 의존: 같은 조건이어도 제품(패턴 밀도)에 따라 Dishing·Erosion이 다르다 [17].
- Endpoint 어려움: 모터 전류 Endpoint는 금속 막에 비해 STI(절연막끼리) 공정에서는 신호가 약해 더 어렵다는 지적이 있다 [18].

### 4-5. ML 적용 사례

| 문제 | X(입력) | y(정답) | 모델 종류 | 기대 효과 |
|---|---|---|---|---|
| 제거율(MRR) 예측 [19] | CMP 설비 상태·센서 데이터(PHM 2016) | MRR | 랜덤 포레스트 + 부스팅 + Extra Trees 앙상블(스태킹) | 실측 없이 제거율 추정, 소모품 교체 판단 |
| 물리+데이터 결합 | Preston 식 특성(압력 x 속도) + 소모품 시간 | MRR | 선형 회귀 등 | 적은 데이터로도 안정적 예측(아래 예제) |
| Endpoint 검출 [18] | 모터 전류 시계열 | 막 전환 시점 | 신호처리(주기 성분 제거) + 규칙/모델 | 과연마 줄여 Dishing·Erosion 감소 |

**읽는 법**
- [19]는 PHM 2016 CMP 데이터로 트리 기반 앙상블을 쌓아(stacking) 제거율을 예측한 연구다. 수치 성능은 원문 확인 범위를 넘어서 옮기지 않는다.
- 둘째 줄은 개념 설명용이며 특정 논문 사례가 아니다.

### 4-6. 미니 예제: Preston 식을 특성으로 쓰면 (가상 데이터)

**하는 것 / 왜**: Preston 식(제거율 ∝ 압력 x 속도)에 "패드가 닳을수록 덜 깎인다"를 더한 **가상 데이터**를 만든다. 같은 데이터로 (1) 원본 변수 그대로 선형 회귀, (2) 물리 지식으로 만든 특성(압력 x 속도)으로 선형 회귀, (3) 원본 변수로 부스팅 모델을 비교한다.

```python
# [가상 데이터] CMP: 압력·속도·패드 사용시간 -> 제거율(MRR) 예측, Preston 식 아이디어 활용
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import cross_val_score

rng = np.random.default_rng(3)
n = 400
P = rng.uniform(2, 5, n)                  # 압력 psi
V = rng.uniform(60, 120, n)               # 상대속도 rpm
pad = rng.uniform(0, 30, n)               # 패드 사용 시간 h
mrr = 12 * P * V * (1 - 0.01 * pad) + rng.normal(0, 150, n)   # A/min, 패드 마모로 감소

X_raw = np.column_stack([P, V, pad])
X_phys = np.column_stack([P * V, P * V * pad])        # 물리 지식으로 만든 특성
for name, model, X in [("선형(원본 특성)", LinearRegression(), X_raw),
                       ("선형(Preston 특성)", LinearRegression(), X_phys),
                       ("GBM(원본 특성)", GradientBoostingRegressor(random_state=0), X_raw)]:
    r2 = cross_val_score(model, X, mrr, cv=5, scoring="r2").mean()
    print(f"{name}: 5-fold R2 = {r2:.3f}")
```

```text
선형(원본 특성): 5-fold R2 = 0.946
선형(Preston 특성): 5-fold R2 = 0.981
GBM(원본 특성): 5-fold R2 = 0.957
```

**읽는 법**
- 가장 단순한 선형 회귀도 **물리적으로 맞는 특성**을 넣어 주자 복잡한 부스팅(GBM)보다 좋아졌다(0.981 > 0.957).
- 선형(Preston 특성) 모델은 계수 2개만 보면 "압력 x 속도 1 단위당 제거율이 얼마, 패드 1시간당 얼마 감소"로 바로 해석된다. 현장에 설명하기 쉽다.
- 이 결과는 가상 데이터를 Preston 식으로 만들었으니 당연한 면이 있다. 실제 CMP는 Preston 식에서 벗어나는 경우가 많다는 점을 잊지 말자 [16].

**함정**: 5-fold 교차검증은 데이터를 섞어서 나눈다. 패드 마모처럼 시간에 따라 변하는 요인이 있으면, 2-6절처럼 시간순 분할로 한 번 더 확인해야 현장 성능에 가까운 숫자가 나온다.

### 4-7. 양산기술 엔지니어 관점

- 현장 사용: 제거율 예측값으로 다음 웨이퍼의 연마 시간을 정하는 R2R에 쓰거나, 예측 제거율이 일정 수준 밑으로 떨어지면 패드·컨디셔너 교체 시점을 잡는 데 쓴다.
- 물리적 의미 확인: 모델이 "압력을 올렸는데 제거율이 떨어진다"고 하면 의심부터 한다. 데이터 범위 밖이거나 다른 변수(패드 교체)가 섞였을 가능성이 크다.
- 설명가능성: 블랙박스 모델보다 Preston 식 같은 물리 특성을 넣은 단순 모델이 현장 설득에 유리할 때가 많다.
- 재학습 주기: 패드·컨디셔너·슬러리 로트 교체가 재학습(또는 최소한 성능 점검) 트리거다.

## [5] 네 공정 한눈에 비교

| 공정 | 대표 y | 대표 X | 대표 ML 문제 | 제일 큰 적 |
|---|---|---|---|---|
| 포토 | CD, Overlay | 스캐너 센서, Focus/Dose, 맥락 | Overlay 예측·보정, 가상 Overlay 계측 [8][9] | 스캐너 간 차이, 앞 공정 영향 |
| 식각 | Etch rate, CD, Endpoint | RF·압력·가스, OES | VM [11], OES Endpoint [13], FDC | 챔버 드리프트, PM 후 변화 |
| 증착 | 두께, 균일도, Stress | 온도·압력·유량 | 두께 VM [14][15], FDC | 세정 주기 변화, 결측 데이터 |
| CMP | 제거율, Dishing/Erosion | 압력·속도·소모품 시간 | MRR 예측 [19], Endpoint [18] | 패드·컨디셔너 마모 |

**읽는 법**
- 네 공정 모두 "설비가 시간이 지나며 변한다"는 공통 적이 있다. 그래서 어느 공정이든 **시간순 평가, 이벤트(PM·교체) 기준 재학습**이 기본이다.
- 공정은 서로 이어진다: 증착 Stress → 포토 Overlay [10], 증착 두께 → 식각·CMP 조건. 한 공정만 보는 모델보다 앞뒤 공정 맥락을 넣은 모델이 더 많은 걸 설명할 수 있다.

**비유**: 네 공정은 릴레이 경주다. 앞 주자가 바통을 삐딱하게 넘기면(증착 막이 휨) 뒤 주자(포토)가 아무리 빨라도 기록이 나빠진다. 양산기술 엔지니어는 자기 구간만이 아니라 바통 넘기는 순간까지 봐야 한다.

## [6] 면접에서 이렇게 말해 보자

**하는 것 / 왜**: 이 장 내용을 "지원자 한 마디"로 압축해 둔다. 숫자를 지어내지 말고, 구조와 주의점으로 말하는 것이 신뢰를 준다.

- 식각: "식각 챔버는 PM 사이에 계속 드리프트하니, VM을 만든다면 랜덤 분할이 아니라 시간순으로 검증하고, PM 같은 이벤트마다 재학습하는 구조로 만들겠습니다."
- 포토: "Overlay는 포토만의 문제가 아니라 앞 공정 맥락에도 영향을 받는다는 연구가 있어서, 앞 공정 챔버 정보까지 넣어 원인을 좁혀 보고 싶습니다."
- 증착: "FDC는 라벨이 거의 없으니 비지도 이상탐지로 시작하고, 오알람을 현장과 함께 줄여 가는 게 중요하다고 생각합니다."
- CMP: "제거율 예측에 Preston 식 같은 물리 특성을 넣으면 해석이 쉬워 현장 설득에 유리합니다."

**함정**: "딥러닝으로 수율을 몇 % 올리겠다" 같은 근거 없는 숫자는 역효과다. 현업 면접관은 데이터가 얼마나 지저분한지 안다.

## 30초 복습 OX 퀴즈

1. 포토 공정에서 Focus와 Dose는 조절하는 손잡이이고, CD와 Overlay는 결과로 재는 값이다. ( O / X )
2. CD가 규격 안에 들어오면 Overlay는 따로 볼 필요가 없다. ( O / X )
3. Selectivity는 깎을 막의 식각 속도를 마스크(또는 아래 막)의 식각 속도로 나눈 값이다. ( O / X )
4. 습식 식각은 플라즈마를 이용해 한 방향으로만 깎는 방식이다. ( O / X )
5. OES Endpoint는 노출 면적이 작은 웨이퍼일수록 신호 변화가 작아 더 어렵다. ( O / X )
6. 식각 VM을 평가할 때는 랜덤 분할이 시간순 분할보다 현장 성능을 더 정확히 보여 준다. ( O / X )
7. ALD는 원자층을 한 층씩 쌓아 두께 조절과 단차피복성이 좋지만 속도가 느리다. ( O / X )
8. Isolation Forest는 이상 웨이퍼를 찾을 뿐 아니라 원인이 히터인지 MFC인지도 알려 준다. ( O / X )
9. Preston 식에 따르면 CMP 제거율은 압력과 상대속도의 곱에 비례한다(1차 근사). ( O / X )
10. Erosion은 넓은 금속 선 안에서 금속만 오목하게 더 깎인 현상이다. ( O / X )

### OX 정답

1. O
2. X - CD가 맞아도 위치(Overlay)가 틀어지면 층끼리 안 맞아 불량이 난다.
3. O
4. X - 습식은 용액을 쓰고 대부분 등방성이다. 플라즈마로 방향성 있게 깎는 건 건식이다.
5. O
6. X - 랜덤 분할은 미래 데이터가 학습에 섞여 성능이 부풀려진다. 현장과 같은 건 시간순 분할이다.
7. O
8. X - "이상하다"까지만 알려 준다. 원인은 어느 센서가 튀었는지 따로 봐야 한다.
9. O
10. X - 그건 Dishing이다. Erosion은 패턴이 빽빽한 영역의 절연막이 얇아지는 현상이다.

## 출처

1. 삼성반도체 뉴스룸, "반도체 8대 공정 4탄, 웨이퍼에 회로를 그려 넣는 포토 공정": https://news.samsungsemiconductor.com/kr/%EB%B0%98%EB%8F%84%EC%B2%B4-8%EB%8C%80-%EA%B3%B5%EC%A0%95-4%ED%83%84-%EC%9B%A8%EC%9D%B4%ED%8D%BC%EC%97%90-%ED%9A%8C%EB%A1%9C%EB%A5%BC-%EA%B7%B8%EB%A0%A4-%EB%84%A3%EB%8A%94-%ED%8F%AC%ED%86%A0/
2. 삼성반도체 뉴스룸, "반도체 8대 공정 5탄, 반도체 회로패턴의 완성 식각 공정": https://news.samsungsemiconductor.com/kr/%eb%b0%98%eb%8f%84%ec%b2%b4-8%eb%8c%80-%ea%b3%b5%ec%a0%95-5%ed%83%84-%eb%b0%98%eb%8f%84%ec%b2%b4-%ed%9a%8c%eb%a1%9c%ed%8c%a8%ed%84%b4%ec%9d%98-%ec%99%84%ec%84%b1-%ec%8b%9d%ea%b0%81-%ea%b3%b5/
3. EPFL Center of MicroNanoTechnology, "Etch definitions": https://www.epfl.ch/research/facilities/cmi/process/etching/etch-definitions
4. SK하이닉스 뉴스룸, 반도체 특강 - CVD(화학적 기상증착): https://news.skhynix.co.kr/chemical-film-growth/
5. SK하이닉스 뉴스룸, 반도체 특강 - PVD(물리적 기상증착): https://news.skhynix.co.kr/pvd-in-which-electrons-move/
6. SK하이닉스 뉴스룸, 반도체 특강 - ALD(원자층 증착): https://news.skhynix.co.kr/ald-using-atoms/
7. H. Kirchauer, 박사학위논문(TU Wien), Focus-Exposure Matrix / Bossung plot / process window: https://www.iue.tuwien.ac.at/phd/kirchauer/node41.html
8. E. Schmitt-Weaver et al., "Overlay improvements using a real-time machine learning algorithm," Proc. SPIE 9050 (2014): https://proceedings.spiedigitallibrary.org/conference-proceedings-of-spie/9050/90501S/Overlay-improvements-using-a-real-time-machine-learning-algorithm/10.1117/12.2046914.full
9. "Towards fab cycle time reduction by machine learning based overlay metrology," Proc. SPIE 10775 (EMLC 2018): https://biomedicaloptics.spiedigitallibrary.org/conference-proceedings-of-spie/10775/107750X/Towards-fab-cycle-time-reduction-by-machine-learning-based-overlay/10.1117/12.2500239.full
10. "Understanding overlay signatures using machine learning on non-lithography context information," Proc. SPIE 10585 (2018): https://neurophotonics.spiedigitallibrary.org/conference-proceedings-of-spie/10585/105851U/Understanding-overlay-signatures-using-machine-learning-on-non-lithography-context/10.1117/12.2303487.full
11. S. Lynn, J. Ringwood, N. MacGearailt, "Global and Local Virtual Metrology Models for a Plasma Etch Process," IEEE Trans. Semiconductor Manufacturing, 25(1), 2012: https://mural.maynoothuniversity.ie/3560
12. Kenney, Valcore, "Deep Learning Regression of VLSI Plasma Etch Metrology," arXiv:1910.10067 (2019): https://arxiv.org/pdf/1910.10067v1.pdf
13. I. Chakroun et al., "Using Unsupervised Machine Learning for Plasma Etching Endpoint Detection," ICPRAM 2020: https://www.scitepress.org/Papers/2020/88775/pdf/index.html
14. H. Purwins et al., PECVD Si3N4 막 두께 가상계측 회귀 비교 (2014): https://vbn.aau.dk/ws/files/188848102/purwins_etal_web.pdf
15. Y. Xie, R. Stearrett, "Machine Learning based CVD Virtual Metrology in Mass Produced Semiconductor Process," arXiv:2107.05071 (2021): https://arxiv.org/abs/2107.05071v2
16. Springer, CMP 제거율과 Preston 식(RR = Kp·P·V) 및 수정 모델 정리 논문: https://link.springer.com/article/10.1007/s40735-016-0041-4/fulltext.html
17. US Patent 7041599, "High through-put Cu CMP with significantly reduced erosion and dishing" (Dishing·Erosion 정의): https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7041599
18. US Patent 6293845, "System and method for end-point detection in a multi-head CMP tool using real-time monitoring of motor current": https://patents.justia.com/patent/6293845
19. Z. Li, D. Wu, T. Yu, "Prediction of Material Removal Rate for Chemical Mechanical Planarization Using Decision Tree Based Ensemble Learning": https://mae.ucf.edu/dazhongwu/wp-content/uploads/2019/06/Prediction-of-Material-Removal-Rate-for-Chemical-Mechanical-Planarization-Using-Decision-Tree-Based-Ensemble-Learning.pdf
20. US Patent 8849615, "Method and system for semiconductor process control and monitoring by using a data quality metric" (PCA 기반 공정 감시): https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8849615
21. US Patent 11609812, "Anomalous equipment trace detection and classification": https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11609812
