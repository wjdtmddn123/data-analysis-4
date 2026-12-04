# 10 실전 레시피 최적화 - DOE부터 평가 의뢰까지

> 이 장의 데이터는 전부 **가상(synthetic)** 이다. 실제 장비 식이 아니라 "그럴듯한 경향"만 흉내 낸 시뮬레이터에서 나온 숫자라, 숫자 자체보다 **판단의 흐름**을 본다.
> 코드는 **위에서부터 이어서** 실행한다(앞 블록의 변수를 뒤에서 쓴다). 파일을 만들지 않고, 그래프 대신 숫자를 출력한다. 출력은 numpy 2.5.4 / scipy 1.18.1 / scikit-learn 1.9.1 에서 실제로 실행한 결과다. 버전이 다르면 끝자리가 조금 다를 수 있다.
> 참고: 외부 강의 자료(세미콘부트캠프)의 작업 흐름을 참고해 재구성했다. 시나리오·데이터·코드·수치는 이 가이드에서 새로 만든 것이다.

## [0] 이 장의 시나리오

**하는 것 / 왜**: 07~09장은 "ML 을 이런 데 쓸 수 있다" 는 지도였다. 이 장은 한 과제를 처음부터 끝까지, 현업에서 레시피 변경 평가를 올리는 순서 그대로 따라간다.

- 장비: 매엽식(웨이퍼 한 장씩) PECVD, 산화막(SiO2) 1000 Å 증착 스텝
- 문제: 이 스텝이 라인의 병목이라 웨이퍼 처리량(WPH)을 올리고 싶다 → **증착 시간을 줄이고 싶다**
- 딜레마: 시간을 줄이려면 증착 속도를 올려야 하고(RF 파워·SiH4 유량 ↑), 속도를 올리면 가장자리가 두꺼워져 **균일도가 나빠진다**
- 목표: 스펙(평균 두께 1000 ± 30 Å, 균일도 1.0 % 이하)을 지키면서 증착 시간을 최소로

**읽는 법**
- 장 전체가 한 줄로 이어진다: 문제 정의 → DOE → 데이터 → 주요 인자 → 모델 비교 → 판정 → 문제 재정의 → 해석 → 최적화 → 검증 → 평가 의뢰.
- 각 섹션의 질문은 면접 꼬리질문과 거의 같다(11장 [11]). 섹션마다 "왜 이렇게 했나" 를 한 문장으로 말할 수 있으면 된다.

**비유**: 이 장은 "새 김밥 가게 메뉴 개발" 과 같다. 빨리 말고 싶지만(생산성) 김밥이 터지면 안 된다(스펙). 재료 비율을 몇십 번 바꿔 말아 보고(DOE), 그 기록으로 규칙을 배워(모델), 가장 빠르면서 안 터지는 비율을 찾은 뒤, 사장님께 "이렇게 바꿔 봐도 될까요" 를 올린다(평가 의뢰).

- 용어: PECVD = 플라즈마의 힘을 빌려 비교적 낮은 온도에서 막을 쌓는 화학 기상 증착
- 용어: 균일도(여기서는) = (최대 두께 - 최소 두께) / (2 × 평균 두께) × 100 %. 작을수록 고르다

## [1] AX 관점 - AI 를 도구로 쓰는 공정 엔지니어

**하는 것 / 왜**: 코드를 보기 전에 역할 분담을 정한다. 요즘 회사가 말하는 AX(AI 전환)는 "AI 가 엔지니어를 대신한다" 가 아니라 "엔지니어가 AI 로 더 많은 판단을 더 빨리 한다" 에 가깝다.

**읽는 법**
- 반도체 공정 최적화 과제의 대부분은 **지도학습 회귀**다. 레시피(입력)와 계측 결과(정답)가 짝지어진 데이터가 있고, 숫자(두께·균일도)를 맞히기 때문이다.
- 생성형 AI 에 맡길 것: 코드 작성, 반복 계산, 표 정리, 초안 쓰기.
- 엔지니어가 쥐고 있을 것: 무엇을 타깃으로 둘지, 어떤 변수를 어디까지 바꿀지, 모델 결과가 물리적으로 말이 되는지, 실제로 평가할지 말지.

**비유**: AI 는 "아주 빠르고 성실한 신입 사원" 이다. 시키는 계산은 밤새 해 오지만, 무엇을 시켜야 할지와 결과가 이상한지는 선배(엔지니어)가 봐야 한다.

**함정**: "AI 가 최적 조건을 찾아줬다" 라고 말하면 면접에서 바로 "그럼 당신은 뭘 했나" 가 돌아온다. 항상 "내가 이렇게 판단했고, 그 계산을 AI 로 빠르게 했다" 순서로 말한다.

- 용어: AX(AI Transformation) = 업무 방식을 AI 중심으로 바꾸는 것
- 용어: 지도학습 회귀 = 정답이 숫자인 지도학습(01장)

## [2] 문제 정의 - 목표, 제약, 조절 변수

**하는 것 / 왜**: 목표(무엇을 최대/최소로)와 제약(무엇은 꼭 지켜야)을 분리해 적는다. 이 둘을 섞으면 "균일도도 좋고 시간도 짧은" 애매한 목표가 되어 최적화가 안 된다.

- 목표: 증착 시간 최소화(= WPH 최대화)
- 제약 1: 평균 두께 1000 ± 30 Å (운영은 안쪽 1000 ± 10 Å 을 노린다)
- 제약 2: 균일도 1.0 % 이하
- 고정: 히터 기본 온도 400 °C (막질 때문에 건드리지 않는다고 가정)

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 20)
import scipy
from scipy.stats import qmc

# 조절 변수: 이름 -> (하한, 상한, 현행값)
VARS = {
    "rf_w":        (380, 620, 450),    # RF 파워 (W)
    "sih4_sccm":   (170, 250, 200),    # SiH4 유량 (sccm)
    "press_torr":  (2.6, 3.4, 3.0),    # 챔버 압력 (Torr)
    "spacing_mil": (400, 500, 450),    # 샤워헤드-히터 간격 (mil)
    "edge_off_c":  (-4, 4, 0),         # 가장자리 히터존 온도 보정 (°C)
    "time_s":      (45, 72, 67),       # 증착 시간 (s)
    "he_sccm":     (1000, 3000, 2000), # He 운반 가스 (sccm)
}
NAMES = list(VARS)
LO = np.array([v[0] for v in VARS.values()], dtype=float)
HI = np.array([v[1] for v in VARS.values()], dtype=float)
CUR = pd.DataFrame([{k: v[2] for k, v in VARS.items()}])
print("scipy", scipy.__version__, "/ qmc.LatinHypercube 사용 가능")
print(pd.DataFrame(VARS, index=["하한", "상한", "현행"]).T)
```

```text
scipy 1.18.1 / qmc.LatinHypercube 사용 가능
                 하한      상한      현행
rf_w          380.0   620.0   450.0
sih4_sccm     170.0   250.0   200.0
press_torr      2.6     3.4     3.0
spacing_mil   400.0   500.0   450.0
edge_off_c     -4.0     4.0     0.0
time_s         45.0    72.0    67.0
he_sccm      1000.0  3000.0  2000.0
```

**읽는 법**
- 범위는 "장비가 안전하게 낼 수 있고, 막질이 크게 변하지 않을 것 같은" 구간으로 잡는다. 현업에서는 장비 엔지니어·이전 평가 이력과 함께 정한다.
- `he_sccm` 은 일부러 넣은 "영향이 거의 없을 것 같은" 변수다. [5]에서 이 변수를 어떻게 다루는지 본다.
- 현행값이 범위 한가운데가 아닌 변수(`time_s`)도 있다. 시간을 줄이는 쪽이 관심이라 아래쪽을 넓게 잡았다.

**비유**: 문제 정의는 "여행 계획" 이다. "최대한 싸게(목표), 단 금요일까지는 돌아와야(제약)" 처럼 적어야 표를 고를 수 있다. "싸고 빠르고 편하게" 는 계획이 아니라 희망이다.

**함정**: 변수 범위를 너무 좁게 잡으면 최적점이 범위 끝에 붙어 버리고([11]), 너무 넓게 잡으면 장비 알람·막질 이상 run 이 섞여 데이터가 망가진다. 범위는 처음부터 완벽할 수 없고, 1차 DOE 를 본 뒤 좁히거나 넓히는 것이 보통이다.

- 용어: 샤워헤드 간격(spacing) = 가스가 나오는 판과 웨이퍼 받침(히터) 사이 거리. 단위 mil = 1/1000 인치

## [3] DOE - 라틴 하이퍼큐브 샘플링(LHS)

**하는 것 / 왜**: 실험(run)은 웨이퍼·장비 시간이 드는 비싼 자원이다. 한정된 run 으로 변수 범위 전체를 골고루 밟아야 모델이 "안 가 본 동네" 없이 배운다.

**읽는 법**
- 단순 랜덤: 그냥 무작위로 찍는다. 운이 나쁘면 어떤 구간에는 몰리고 어떤 구간은 비어 있다.
- LHS: 변수마다 범위를 run 수만큼 칸으로 나누고, **칸마다 정확히 한 번씩** 들어가게 찍는다(칸 안의 위치는 무작위). 그래서 변수 하나씩 보면 빈 구간이 없다.
- LHS 는 "변수 하나씩" 의 고르기를 보장할 뿐, 두 변수 조합까지 보장하지는 않는다. scipy 의 `optimization="random-cd"` 는 여러 변수 조합까지 더 고르게 섞어 준다 [1].

```python
N_RUN = 160
designs = {
    "단순랜덤": np.random.default_rng(0).random((N_RUN, len(NAMES))),
    "LHS": qmc.LatinHypercube(d=len(NAMES), seed=0).random(N_RUN),
    "LHS+CD최적화": qmc.LatinHypercube(d=len(NAMES), optimization="random-cd", seed=0).random(N_RUN),
}
for name, u in designs.items():
    c = np.stack([np.bincount((u[:, j] * 10).astype(int), minlength=10) for j in range(u.shape[1])])
    print(f"{name:9s} 변수별 10칸 run 수 최소 {c.min():2d} 최대 {c.max():2d} | 고르기 점수(CD, 낮을수록 고름) {qmc.discrepancy(u):.4f}")

X = pd.DataFrame(qmc.scale(designs["LHS+CD최적화"], LO, HI), columns=NAMES)
print(X.round(1).head(3))
```

```text
단순랜덤      변수별 10칸 run 수 최소  9 최대 25 | 고르기 점수(CD, 낮을수록 고름) 0.0149
LHS       변수별 10칸 run 수 최소 16 최대 16 | 고르기 점수(CD, 낮을수록 고름) 0.0085
LHS+CD최적화 변수별 10칸 run 수 최소 16 최대 16 | 고르기 점수(CD, 낮을수록 고름) 0.0023
    rf_w  sih4_sccm  press_torr  spacing_mil  edge_off_c  time_s  he_sccm
0  433.0      241.3         2.6        473.4        -2.5    62.1   2849.9
1  584.4      178.7         3.0        443.0         3.0    58.4   2651.7
2  514.4      244.2         2.8        499.3        -1.4    66.2   2443.3
```

**읽는 법**
- 10칸으로 나눠 세면 LHS 는 모든 변수가 칸마다 정확히 16 run 이다. 단순 랜덤은 9~25 run 으로 들쭉날쭉하다.
- CD(centered discrepancy)는 "점들이 공간을 얼마나 고르게 채웠나" 를 재는 값으로, 낮을수록 고르다 [2]. LHS+CD최적화가 가장 낮아서 이 설계를 DOE 로 쓴다.
- 160 run 을 한 번에 돌리는 대신, 먼저 넓게 일부를 돌리고 결과를 본 뒤 좋은 동네를 좁혀 추가하는 2단계 DOE 도 흔하다.

**비유**: 단순 랜덤은 "눈 감고 다트 던지기", LHS 는 "바둑판 줄마다 돌 하나씩 놓기" 다. 다트는 한쪽에 몰릴 수 있지만, 줄마다 하나씩 놓으면 빈 줄이 없다.

**함정**: DOE 표를 장비에 그대로 넣기 전에, 조합이 장비에서 실제로 가능한지(예: 높은 파워 + 낮은 압력에서 플라즈마가 불안정하지 않은지) 장비 담당과 확인한다. 코드는 "가능한 조합" 을 모른다.

- 용어: DOE(실험계획법) = 적은 실험으로 최대 정보를 얻도록 조건을 미리 설계하는 방법

## [4] 가상 공정 시뮬레이터로 DOE 결과 만들기

**하는 것 / 왜**: 실제라면 160 run 을 장비에서 진행하고 웨이퍼마다 9 site 두께를 잰다. 여기서는 물리적으로 그럴듯한 규칙을 가진 함수로 대신한다. 이 규칙은 **정답지** 라서, 나중에 모델이 이걸 제대로 배웠는지 확인하는 데도 쓴다.

시뮬레이터에 넣은 규칙(가정)은 아래와 같다.
- 증착 속도: RF 파워·SiH4 유량 ↑ → 속도 ↑, 압력은 약간, He 는 거의 영향 없음. 두께 = 속도 × 시간
- 가장자리-중심 모양(bowl): RF 파워 ↑ → 가장자리 두꺼워짐(높은 파워에서 더 급격히), 간격 ↑ → 가장자리 얇아짐, 가장자리 히터 보정 ↑ → 가장자리 두꺼워짐, SiH4 ↑ → 중심 쪽이 상대적으로 두꺼워짐
- 기울기(tilt): 압력이 기준(3.0 Torr)에서 벗어나면 0° 쪽(배기 쪽이라고 가정)과 180° 쪽 두께 차이가 생긴다
- 노이즈: site 마다 약 0.15 %, run 마다 기울기 흔들림

```python
# 9 site: 중심 1, 중간(r=0.5) 4, 가장자리(r=0.93) 4
SITES = ["C", "M0", "M90", "M180", "M270", "E0", "E90", "E180", "E270"]
R = np.array([0, .5, .5, .5, .5, .93, .93, .93, .93])
ANG = np.deg2rad([0, 0, 90, 180, 270, 0, 90, 180, 270])
SX = R * np.cos(ANG)                       # 0° 방향(가스 배기 쪽 가정) 좌표

def simulate(df, rng):
    """가상 PECVD 산화막 시뮬레이터. 실제 장비 식이 아니라 '그럴듯한 경향'만 흉내 낸다."""
    rf, si, p, sp, eo, t, he = (df[c].to_numpy() for c in NAMES)
    rate = 15 * (rf / 450) ** 0.6 * (si / 200) ** 0.8 * (1 + 0.04 * (p - 3)) * (1 + 0.004 * (he - 2000) / 1000)
    bowl = (0.006 + 0.035 * (rf - 450) / 150 + 0.03 * ((rf - 450) / 150) ** 2 - 0.03 * (sp - 450) / 100
            + 0.025 * eo / 8 - 0.02 * (si - 200) / 80)              # +면 가장자리 두꺼움
    tilt = 0.012 * (p - 3) / 0.4 + rng.normal(0, 0.0005, len(df))   # 압력이 한쪽 기울기를 만든다
    thk = (rate * t)[:, None] * (1 + bowl[:, None] * (R**2 - 0.45) + tilt[:, None] * SX)
    thk = thk * (1 + rng.normal(0, 0.0015, thk.shape))              # 계측·공정 노이즈
    return pd.DataFrame(thk, columns=SITES)

def unif(thk):
    t = np.asarray(thk)
    return (t.max(1) - t.min(1)) / (2 * t.mean(1)) * 100            # 균일도(%)

rng = np.random.default_rng(1)
Y = simulate(X, rng)
U = unif(Y)
M = Y.mean(1).to_numpy()
cur = simulate(CUR, rng)
print("현행 조건: 평균", cur.mean(1).round(1).item(), "Å / 균일도", unif(cur).round(2).item(), "%")
print("DOE 평균두께 범위", M.min().round(0), "~", M.max().round(0), "Å")
print("DOE 균일도 범위", U.min().round(2), "~", U.max().round(2), "% / 스펙(1.0%) 합격 run", int((U <= 1.0).sum()), "개")
```

```text
현행 조건: 평균 1004.8 Å / 균일도 0.27 %
DOE 평균두께 범위 612.0 ~ 1412.0 Å
DOE 균일도 범위 0.25 ~ 4.34 % / 스펙(1.0%) 합격 run 57 개
```

**읽는 법**
- 현행 조건은 균일도 0.27 % 로 여유가 있다. 즉 "균일도를 조금 쓰고 시간을 사 오는" 여지가 있다.
- DOE 평균 두께가 612~1412 Å 로 넓다. 시간·파워를 다 같이 바꿨기 때문이고, 그래서 1000 Å 근처만 따로 모아 볼 수 없다. 모델이 필요한 이유다.
- 160 run 중 균일도 스펙 합격은 57 개뿐이다. 무작정 조건을 바꾸면 절반 넘게 스펙아웃이라는 뜻이다.

**함정**: 이 시뮬레이터 식은 실제 PECVD 물리 모델이 아니다. 경향(파워↑ 가장자리↑ 등)은 흔히 거론되는 방향으로 넣었지만, 실제 장비에서 어느 쪽으로 얼마나 움직이는지는 장비·챔버 구조마다 다르다(확인 필요).

- 용어: site = 웨이퍼 위에서 두께를 재는 지점. 여기서는 중심 1 + 중간 원 4 + 가장자리 원 4 = 9 site
- 용어: bowl / dome = 가장자리가 두꺼우면 그릇(bowl), 중심이 두꺼우면 돔(dome) 모양이라고 부른다

## [5] 주요 인자 찾기 - 변수 중요도

**하는 것 / 왜**: 모델을 고르기 전에 "어떤 변수가 결과를 크게 흔드는가" 를 본다. 랜덤포레스트의 `feature_importances_` 와, 변수 값을 섞어 성능이 얼마나 떨어지는지 보는 `permutation_importance` 를 같이 본다 [3][4].

```python
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance

idx_tr, idx_te = train_test_split(np.arange(N_RUN), test_size=0.3, random_state=42)
X_tr, X_te = X.iloc[idx_tr], X.iloc[idx_te]

rows = {}
for tname, y in [("평균두께", M), ("균일도", U)]:
    rf = RandomForestRegressor(n_estimators=300, random_state=0).fit(X_tr, y[idx_tr])
    pi = permutation_importance(rf, X_te, y[idx_te], n_repeats=10, random_state=0)
    rows[tname + "_imp"] = rf.feature_importances_
    rows[tname + "_perm"] = pi.importances_mean
print(pd.DataFrame(rows, index=NAMES).round(3))
```

```text
             평균두께_imp  평균두께_perm  균일도_imp  균일도_perm
rf_w            0.155      0.313    0.867     1.717
sih4_sccm       0.212      0.313    0.017     0.012
press_torr      0.017     -0.000    0.020     0.023
spacing_mil     0.014     -0.002    0.036     0.092
edge_off_c      0.022     -0.006    0.036     0.103
time_s          0.564      0.914    0.011    -0.001
he_sccm         0.017     -0.001    0.012    -0.000
```

**읽는 법**
- 같은 변수라도 **타깃에 따라 순위가 완전히 바뀐다**. `time_s` 는 평균 두께에서는 1위인데 균일도에서는 거의 0 이다. 시간은 모든 site 를 똑같이 늘리니 모양(균일도)은 안 바꾸기 때문이다.
- 균일도에서는 `rf_w` 가 압도적이고, `spacing_mil`·`edge_off_c` 는 작게 나온다. 하지만 이 둘은 나중에 균일도를 되돌리는 핵심 손잡이가 된다([11]). 중요도가 작다고 쓸모없는 게 아니다.
- `he_sccm` 은 두 타깃 모두 거의 0 이다. permutation 값이 0 근처 음수인 것은 "섞어도 성능이 안 떨어진다", 즉 정보가 없다는 뜻이다.

**비유**: 변수 중요도는 "팀 프로젝트 기여도 투표" 와 같다. 발표 점수(평균 두께) 기준이면 발표자가 1등이지만, 보고서 완성도(균일도) 기준이면 편집 담당이 1등일 수 있다. 무엇으로 평가하느냐가 먼저다.

**함정**: 중요도가 낮은 변수를 바로 버리지 않는다. (1) 범위를 좁게 잡아서 영향이 안 보였을 수 있고, (2) 다른 변수와 상관이 있으면 중요도가 나눠져 작게 나올 수 있으며 [4], (3) 물리적으로 관련이 있다고 판단되면 넣은 모델과 뺀 모델을 둘 다 돌려 비교한다. 중요도 순위는 "버릴 근거" 보다 **나중 최적화 결과와 맞춰 볼 잣대** 로 쓴다. 최적 조건이 중요도 1위 변수를 크게 바꾸지 않았다면 뭔가 이상하다는 신호다.

- 용어: 불순도 기반 중요도(`feature_importances_`) = 나무가 그 변수로 나눌 때 오차가 얼마나 줄었는지의 합. 계산은 빠르지만 값 종류가 많은 변수 쪽으로 치우칠 수 있다 [3]
- 용어: 순열 중요도(permutation importance) = 시험 데이터에서 한 변수만 섞었을 때 점수가 얼마나 떨어지는지 [4]

## [6] 여러 모델을 같은 조건으로 비교

**하는 것 / 왜**: 모델을 먼저 정해 놓고 시작하지 않는다. 후보 여러 개를 **같은 분할·같은 지표** 로 비교하고 고른다. 먼저 가장 직관적인 방법, 즉 균일도(%) 숫자 하나를 바로 맞히는 방법으로 해 본다.

- 후보: 선형(Linear·Ridge, 계수를 0 으로 만들어 변수를 골라내는 Lasso·ElasticNet [5][6]), 곡선(Poly2+Ridge = 2차·곱 항 + Ridge), 트리(DecisionTree·RandomForest·GradientBoosting)
- 지표: `cv_rmse`(학습 데이터 5겹 교차검증), `test_rmse`·`test_r2`(한 번도 안 본 30 %), `train_r2`, `overfit_gap` = train_r2 - test_r2. 오른쪽 세 칸은 [7]에서 읽는다

```python
from sklearn.base import clone
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import KFold, cross_val_score
from sklearn.metrics import mean_squared_error, r2_score

MODELS = {
    "LinearRegression": make_pipeline(StandardScaler(), LinearRegression()),
    "Ridge":            make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
    "Lasso":            make_pipeline(StandardScaler(), Lasso(alpha=0.05, max_iter=50000)),
    "ElasticNet":       make_pipeline(StandardScaler(), ElasticNet(alpha=0.05, l1_ratio=0.5, max_iter=50000)),
    "Poly2+Ridge":      make_pipeline(StandardScaler(), PolynomialFeatures(2), Ridge(alpha=0.3)),
    "DecisionTree":     DecisionTreeRegressor(random_state=0),
    "RandomForest":     RandomForestRegressor(n_estimators=300, random_state=0),
    "GradientBoosting": GradientBoostingRegressor(random_state=0),
}
KF = KFold(n_splits=5, shuffle=True, random_state=0)
rmse = lambda a, b: float(np.sqrt(mean_squared_error(a, b)))

def compare(y):
    out = []
    for name, model in MODELS.items():
        m = clone(model).fit(X_tr, y[idx_tr])
        cv = -cross_val_score(clone(model), X_tr, y[idx_tr], cv=KF, scoring="neg_root_mean_squared_error").mean()
        tr2, te2 = r2_score(y[idx_tr], m.predict(X_tr)), r2_score(y[idx_te], m.predict(X_te))
        out.append([name, cv, rmse(y[idx_te], m.predict(X_te)), tr2, te2, tr2 - te2])
    return pd.DataFrame(out, columns=["model", "cv_rmse", "test_rmse", "train_r2", "test_r2", "overfit_gap"]).set_index("model")

SPEC_U = 1.0        # 균일도 스펙: 1.0 % 이하
SPEC_M = 30.0       # 평균두께 스펙: 1000 ± 30 Å
direct = compare(U)
direct["스펙대비"] = direct["test_rmse"] / SPEC_U                     # 판정 칸은 [7]에서 설명
direct["cv/test차"] = (direct["cv_rmse"] - direct["test_rmse"]).abs() / direct["test_rmse"]
ok = (direct["test_r2"] >= 0.8) & (direct["overfit_gap"] <= 0.2) & (direct["cv/test차"] <= 0.3)
direct["경험칙"] = np.where(ok, "O", "X")
print("[타깃 = 균일도(%) 직접 예측]")
print(direct.round(3))
```

```text
[타깃 = 균일도(%) 직접 예측]
                  cv_rmse  test_rmse  train_r2  test_r2  overfit_gap   스펙대비  cv/test차 경험칙
model                                                                                    
LinearRegression    0.518      0.497     0.786    0.719        0.067  0.497     0.043   X
Ridge               0.517      0.494     0.786    0.722        0.064  0.494     0.048   X
Lasso               0.519      0.483     0.775    0.734        0.041  0.483     0.074   X
ElasticNet          0.515      0.481     0.781    0.737        0.044  0.481     0.070   X
Poly2+Ridge         0.225      0.206     0.984    0.952        0.032  0.206     0.096   O
DecisionTree        0.558      0.705     1.000    0.434        0.566  0.705     0.208   X
RandomForest        0.404      0.476     0.982    0.742        0.240  0.476     0.152   X
GradientBoosting    0.400      0.411     0.999    0.808        0.191  0.411     0.026   O
```

**읽는 법**
- Poly2+Ridge 가 test_rmse 0.206 %p, test_r2 0.952 로 가장 좋고, gap 도 0.032 로 작다.
- 트리 계열은 train_r2 가 0.98~1.0 인데 test_r2 는 0.43~0.81 이다. 160 run 이라는 적은 데이터와 매끄러운 물리 관계에서는 계단 모양으로 예측하는 트리가 불리하다. 데이터가 많고 관계가 울퉁불퉁하면 반대가 될 수 있다. **모델은 문제에 맞춰 고른다.**
- 직선 계열(Linear·Ridge·Lasso·ElasticNet)은 test_r2 0.72~0.74 로 비슷하다. 균일도는 rf 에 따라 휘어서 늘어나는데 직선은 휨을 못 그린다.

**비유**: 모델 비교는 "같은 시험지로 보는 모의고사" 다. 학생마다 다른 시험지를 주면(분할이 다르면) 점수를 비교할 수 없다.

**함정**: train_r2 1.000 인 DecisionTree 를 보고 "완벽하다" 고 하면 안 된다. 연습 문제 답을 외운 것이고, 처음 보는 문제(test)에서 0.434 다. 진짜 볼 것은 test 점수와 gap 이다.

- 용어: RMSE·R² = 04장 참고. RMSE 는 타깃과 같은 단위(%p)라 스펙과 바로 비교할 수 있다

## [7] 판정 기준과 "RMSE 를 공정 스펙과 비교" 하기

**하는 것 / 왜**: 지표 숫자를 "쓸 수 있다/없다" 판정으로 바꾼다. [6] 표의 오른쪽 세 칸(`스펙대비`, `cv/test차`, `경험칙`)이 그 계산이다. 현업 경험칙으로 흔히 쓰이는 기준은 아래와 같다. **데이터·공정·회사마다 다르고 정답이 아니다.** 출발점으로만 쓴다.

| 확인 항목 | 흔히 쓰는 경험칙 | 뜻 |
|---|---|---|
| test_r2 | 0.8 이상 | 변동의 대부분을 설명하나 |
| overfit_gap | 0.2 이하 | 외운 게 아닌가 |
| cv_rmse 와 test_rmse 차이 | 30 % 이내 | 분할 운이 아닌가 |
| test_rmse ÷ 스펙 폭 | 1/3 ~ 1/5 이하면 양호 | 현장에서 쓸 만큼 정밀한가 |

**읽는 법**
- 경험칙을 모두 통과한 것은 Poly2+Ridge 와 GradientBoosting 이다. 다만 GradientBoosting 의 `스펙대비` 는 0.41, 즉 오차가 스펙(1.0 %)의 약 40 % 다. 1/3 기준에도 못 미친다.
- Poly2+Ridge 는 0.206 으로 약 1/5 수준이다. 그래도 "균일도 0.8 % 로 예측된 조건" 이 실제로는 1.0 % 를 넘을 수 있는 정도의 오차다. 이 오차를 [11]에서 안전 마진으로 쓴다.
- 스펙 비교는 단위를 맞춰서 한다. 균일도 스펙이 % 이고 모델이 % 를 예측하면 그대로 나누면 되지만, 모델이 두께(Å)를 예측하면 스펙도 Å 로 바꿔야 한다([8]).

다음으로, 선형 후보 중 Lasso 가 변수를 어떻게 골랐는지, 그리고 "모델을 고르는 순서" 가 왜 중요한지 확인한다.

```python
lasso = clone(MODELS["Lasso"]).fit(X_tr, U[idx_tr])
print("Lasso 계수(표준화 기준, 0 = 버린 변수):", ", ".join(f"{n} {c + 0.0:.3f}" for n, c in zip(NAMES, lasso[-1].coef_)))

wrong = {name: r2_score(U, clone(m).fit(X, U).predict(X)) for name, m in MODELS.items()}   # 잘못된 순서
print("[잘못된 순서] 전체로 학습하고 같은 데이터로 채점한 R² 상위 3:",
      ", ".join(f"{k} {v:.3f}" for k, v in sorted(wrong.items(), key=lambda kv: -kv[1])[:3]))
```

```text
Lasso 계수(표준화 기준, 0 = 버린 변수): rf_w 0.838, sih4_sccm -0.110, press_torr 0.000, spacing_mil -0.178, edge_off_c 0.102, time_s 0.000, he_sccm 0.000
[잘못된 순서] 전체로 학습하고 같은 데이터로 채점한 R² 상위 3: DecisionTree 1.000, GradientBoosting 0.995, RandomForest 0.982
```

**읽는 법**
- Lasso 는 `press_torr`·`time_s`·`he_sccm` 계수를 0 으로 만들었다. time·He 는 맞게 버렸지만, **압력은 실제로 균일도를 바꾼다**(기울기를 만든다). 압력은 3.0 에서 어느 쪽으로 벗어나도 나빠지는 V 자 관계라, 직선 모델 눈에는 "효과 없음" 으로 보인 것이다. 규제 모델의 변수 선택도 물리 지식으로 다시 본다.
- 둘째 줄은 일부러 **잘못된 순서** 로 한 것이다. 전체 데이터로 학습하고 같은 데이터로 채점하면 DecisionTree 가 1.000 으로 1등이다. 정답을 외운 모델이 1등을 하는 것이다.
- 올바른 순서: (1) 분할해서 test 로 모델을 **고르고**, (2) 고른 모델을 **전체 데이터로 다시 학습** 해서 최적화에 쓴다. 고른 뒤에는 데이터를 한 점이라도 더 쓰는 게 낫기 때문이다([10]의 `final`).

**함정**: 경험칙을 통과했다고 그 모델의 예측을 믿고 바로 평가에 들어가면 안 된다. 이 장 [8]에서 보듯, 경험칙을 통과한 GradientBoosting 도 "무엇을 타깃으로 뒀느냐" 를 바꾸면 쓸 수 없는 모델이 된다.

- 용어: 규제(regularization) = 계수가 너무 커지지 않게 벌점을 주는 것. Ridge 는 계수를 작게, Lasso 는 일부를 0 으로 만든다 [5]
- 용어: ElasticNet = Ridge 와 Lasso 벌점을 섞은 모델 [6]

## [8] 핵심 교훈 - 위치별 값을 예측한 뒤 균일도를 계산

**하는 것 / 왜**: 여기까지 결론은 "균일도 직접 예측 + Poly2+Ridge" 다. 그런데 균일도 = (최대 - 최소) / (2 × 평균) 은 9 site 중 **딱 2개** 로 정해지는 요약값이고, 어느 site 가 최대·최소가 되는지는 조건에 따라 바뀐다(가장자리가 최대였다가, 압력이 바뀌면 0° 가장자리가 최대가 되는 식). 그래서 조건에 따라 **꺾이는** 숫자라 배우기 어렵다. 반면 site 두께 하나하나는 비교적 매끄럽게 변한다. 그래서 타깃을 균일도 1개 → 9 site 두께로 바꾼다(다중출력 회귀). 예측한 9개 두께로 균일도를 계산해서, [6]의 직접 예측과 **같은 test 데이터** 에서 비교한다. 스펙도 두께 단위로 바꾼다: 균일도 1.0 % 이하 @ 1000 Å 는 max-min 20 Å 이하와 같다.

```python
from sklearn.model_selection import cross_val_predict
from sklearn.multioutput import MultiOutputRegressor

def site_model(name):
    m = clone(MODELS[name])
    return MultiOutputRegressor(m) if name == "GradientBoosting" else m   # GBM 은 출력 1개짜리라 감싼다

out = []
for name in MODELS:
    m = site_model(name).fit(X_tr, Y.iloc[idx_tr])
    P = m.predict(X_te)
    cvp = cross_val_predict(site_model(name), X_tr, Y.iloc[idx_tr], cv=KF)
    out.append([name, rmse(Y.iloc[idx_te], P), rmse(U[idx_tr], unif(cvp)), rmse(U[idx_te], unif(P)), r2_score(U[idx_te], unif(P))])
site = pd.DataFrame(out, columns=["model", "site_rmse", "u_cv_rmse", "u_test_rmse", "u_test_r2"]).set_index("model")
site["직접예측_u_test_rmse"] = direct["test_rmse"]
RANGE_A = 2 * SPEC_U / 100 * 1000          # 균일도 1.0% @1000Å → max-min 허용폭 20 Å
site["site오차/허용폭"] = (site["site_rmse"] / RANGE_A).round(2)
print("[타깃 = 9 site 두께(Å) → 예측값으로 균일도 계산]  max-min 허용폭", RANGE_A, "Å")
print(site.round(3))
```

```text
[타깃 = 9 site 두께(Å) → 예측값으로 균일도 계산]  max-min 허용폭 20.0 Å
                  site_rmse  u_cv_rmse  u_test_rmse  u_test_r2  직접예측_u_test_rmse  site오차/허용폭
model                                                                                       
LinearRegression     20.247      0.486        0.473      0.745             0.497        1.01
Ridge                20.899      0.475        0.467      0.752             0.494        1.04
Lasso                20.290      0.483        0.472      0.746             0.483        1.01
ElasticNet           22.369      0.463        0.456      0.763             0.481        1.12
Poly2+Ridge           2.783      0.148        0.160      0.971             0.206        0.14
DecisionTree         94.086      0.956        1.068     -0.298             0.705        4.70
RandomForest         67.171      0.743        0.753      0.354             0.476        3.36
GradientBoosting     40.951      1.343        1.136     -0.467             0.411        2.05
```

**읽는 법**
- Poly2+Ridge 로 site 를 예측해 계산한 균일도 오차 `u_test_rmse` 는 0.160 %p 로, 직접 예측(0.206 %p)보다 약 22 % 작다. test_r2 도 0.952 → 0.971.
- site 두께 오차는 2.783 Å, 허용폭 20 Å 의 0.14(= 약 1/7)다. 두께 단위로 봐도 양호하다.
- 트리 계열은 반대로 **훨씬 나빠졌다**(RandomForest 0.476 → 0.753). 트리는 site 마다 따로 계단을 만들어서, site 사이의 작은 차이(=균일도)가 계단 오차에 묻혀 버린다. 위치별 예측은 매끄러운 모델과 짝일 때 힘을 낸다.
- 결론: 이 과제의 모델은 **"9 site 두께를 예측하는 Poly2+Ridge"** 로 정한다. 직접 예측 표만 봤다면 GradientBoosting 도 후보였겠지만, 문제를 다시 정의하자 차이가 분명해졌다.

**비유**: 반 학생의 "최고 키 - 최저 키" 는 누가 전학 오고 가느냐에 따라 확 바뀌지만, 학생 한 명 한 명의 키를 알면 그 차이는 언제든 계산할 수 있다. 사진의 "밝기 차이" 만 외운 사람과 "픽셀 하나하나" 를 아는 사람의 차이다. 픽셀을 알면 밝기 차이든 평균 밝기든 어떤 요약도 다시 계산할 수 있다.

**함정**: 현업에서 이 교훈은 종종 **실패를 거쳐** 얻는다. 요약값 모델이 지표상 훌륭해서 추천 조건으로 평가했는데 실제 결과가 예측과 크게 다르고, 그제야 타깃 정의를 의심하게 되는 식이다. 포트폴리오에서는 이 "실패 → 문제 재정의" 과정이 오히려 가장 강한 이야기가 된다(11장 [11]).

- 용어: 다중출력 회귀(multi-output regression) = 입력 하나로 숫자 여러 개를 동시에 예측. 선형 모델은 기본으로 지원하고, GradientBoosting 처럼 출력 1개짜리 모델은 `MultiOutputRegressor` 로 감싸 출력마다 하나씩 만든다 [7]

## [9] 트리 모델은 학습 범위 밖(외삽)을 예측하지 못한다

**하는 것 / 왜**: 생산성을 더 올리고 싶으면 "RF 파워를 DOE 범위(380~620 W)보다 더 올리면?" 이 궁금해진다. 이때 모델이 무엇을 말하는지 본다. 다른 조건은 현행으로 두고 rf_w 만 바꿔 평균 두께를 예측한다.

```python
grid = pd.concat([CUR] * 7, ignore_index=True)
grid["rf_w"] = [400, 450, 500, 550, 580, 620, 660]      # 620·660 은 DOE 범위(380~580) 밖
true_m = simulate(grid, np.random.default_rng(7)).mean(1)
rf_m = RandomForestRegressor(n_estimators=300, random_state=0).fit(X, M)
pl_m = clone(MODELS["Poly2+Ridge"]).fit(X, M)
print(pd.DataFrame({"rf_w": grid["rf_w"], "실제(시뮬)": true_m, "RF예측": rf_m.predict(grid), "Poly2예측": pl_m.predict(grid)}).round(0))
```

```text
   rf_w  실제(시뮬)    RF예측  Poly2예측
0   400   936.0   973.0    936.0
1   450  1004.0  1044.0   1004.0
2   500  1070.0  1071.0   1071.0
3   550  1136.0  1146.0   1136.0
4   580  1174.0  1164.0   1173.0
5   620  1223.0  1166.0   1223.0
6   660  1271.0  1166.0   1271.0
```

**읽는 법**
- 실제(시뮬레이터)는 620·660 W 에서도 계속 두꺼워지는데, RandomForest 는 580 W 부근부터 1166 Å 에서 멈춘다. 트리는 학습에서 본 값들의 평균만 내놓을 수 있어서 범위 밖에서는 평평해진다.
- 이 예에서 Poly2 는 범위 밖도 잘 따라갔지만, 시뮬레이터가 매끄러운 식이라 운이 좋은 것이다. 다항식은 범위 밖에서 엉뚱하게 휘어질 수 있다. 결론: **어떤 모델이든 범위 밖 예측은 믿지 않는다.** 범위 밖이 궁금하면 그 구간으로 추가 DOE 를 돌린다.

**비유**: 트리 모델은 "가 본 동네 지도만 가진 택시 기사" 다. 지도 끝에 도착하면 더 못 가고 그 자리에 선다. 다항 모델은 지도 밖도 "길이 이렇게 이어지겠지" 하고 상상으로 달리는데, 맞을 때도 있지만 절벽일 수도 있다.

**함정**: 범위 밖 조건은 모델 문제 이전에 **장비 문제** 일 수 있다. 파워를 올리면 아킹(arcing)·파티클·부품 수명 같은 리스크가 생길 수 있어, 범위를 넓히기 전에 장비 담당과 먼저 상의한다.

- 용어: 외삽(extrapolation) = 학습 데이터 범위 밖을 예측하는 것. 반대는 내삽(interpolation)

## [10] 모델 해석 - SHAP 개념과 부분 의존(PD)

**하는 것 / 왜**: 채택한 모델이 "물리적으로 말이 되는 방향" 으로 배웠는지 확인한다. 성능 지표가 좋아도 방향이 틀리면 최적화 결과를 믿을 수 없다. 먼저 [7]에서 말한 대로 채택 모델을 **전체 160 run 으로 다시 학습** 한다.

**읽는 법**
- SHAP: 예측 하나를 "기준값 + 변수별 기여" 로 나눠 보여 주는 해석 도구다. 게임 이론의 섀플리 값에서 나왔고, 모델이 아니라 이미 학습한 모델을 설명하는 도구다 [8][9]. 예(숫자는 설명용): "이 조건의 균일도 예측 0.9 % = 전체 평균 0.6 % + rf 기여 +0.4 + spacing 기여 -0.1".
- 이 환경에는 `shap` 패키지가 설치되어 있지 않아, 같은 질문("이 변수를 올리면 예측이 어느 쪽으로 가나")을 scikit-learn 의 `partial_dependence` 로 대신 본다 [10].
- PD: 한 변수만 격자로 바꾸고 나머지는 데이터 그대로 둔 채 예측을 평균 낸다. 모델이 배운 "그 변수의 평균 효과" 다.

```python
from sklearn.inspection import partial_dependence

final = clone(MODELS["Poly2+Ridge"]).fit(X, Y)          # 채택 모델: 전체 DOE 로 다시 학습
for var in ["rf_w", "spacing_mil", "he_sccm"]:
    pd_res = partial_dependence(final, X, [var], grid_resolution=5, kind="average")
    avg = pd_res["average"]                              # 모양: (site 9개, 격자 5개)
    edge_minus_c = avg[5:9].mean(0) - avg[0]             # 가장자리 평균 - 중심
    print(f"{var:12s} 값 {np.round(pd_res['grid_values'][0], 0)}")
    print(f"{'':12s} 평균두께 {np.round(avg.mean(0), 0)} / 가장자리-중심 {np.round(edge_minus_c, 1)}")
```

```text
rf_w         값 [392. 446. 500. 554. 608.]
             평균두께 [ 839.  907.  972. 1035. 1096.] / 가장자리-중심 [-4.6  1.1 15.3 38.  69.1]
spacing_mil  값 [405. 427. 450. 472. 495.]
             평균두께 [971. 970. 970. 970. 969.] / 가장자리-중심 [34.1 27.9 22.  16.3 10.9]
he_sccm      값 [1097. 1548. 1999. 2450. 2901.]
             평균두께 [967. 968. 970. 972. 974.] / 가장자리-중심 [22.2 22.2 22.2 22.1 22. ]
```

**읽는 법**
- rf_w ↑ → 평균 두께 ↑, 가장자리-중심 차이가 -4.6 → 69.1 Å 로 커지고 높은 파워에서 더 가파르다. 넣어 둔 규칙(파워↑ 가장자리↑, 고파워에서 급격)과 같은 방향이다.
- spacing_mil ↑ → 가장자리-중심 차이 34.1 → 10.9 Å 로 줄고, 평균 두께는 거의 그대로다. "간격은 모양만 바꾸는 손잡이" 라는 뜻이다.
- he_sccm 은 두께·모양 모두 거의 평평하다. [5]의 중요도와 맞는다. 실제 데이터에서 방향이 상식과 반대인 변수가 있으면 데이터 문제(계측 오류·장비 이상 run)부터 의심한다.

**비유**: PD 는 "다른 반찬은 그대로 두고 소금만 한 꼬집씩 늘려 가며 맛보기" 다. 소금을 늘릴수록 짜지는지(방향), 어디서부터 확 짜지는지(휨)가 보인다.

**함정**: 변수끼리 강하게 묶여 있으면(예: 파워를 올릴 때 항상 유량도 같이 올린 데이터) PD 는 현실에 없는 조합까지 평균에 넣어 왜곡될 수 있다 [10]. LHS 로 변수를 독립적으로 흔든 DOE 데이터는 이 문제가 상대적으로 작다.

- 용어: SHAP 값 = 예측값에 대한 변수별 기여도. 다 더하면 "예측 - 기준값" 이 된다 [9]

## [11] 최적 조건 찾기 - 후보를 많이 넣어 묻기

**하는 것 / 왜**: 모델은 "레시피 → 결과" 방향만 알려 준다. "원하는 결과 → 레시피" 를 바로 주지는 않는다. 그래서 후보 레시피를 아주 많이 만들어 모델에 물어보고, 그중 가장 좋은 것을 고른다.

탐색 설계는 네 가지다.
- 점수 = 증착 시간 + 벌점. 평균 두께가 1000 ± 10 Å 를 벗어나거나 균일도가 한계를 넘으면 큰 벌점을 더한다. 스펙을 목적함수 안의 벌점으로 넣는 방식이다.
- 2단계 탐색: 1단계는 범위 전체에 후보 2만 개를 성기게, 2단계는 1등 주변(범위의 ±5 %)에 5천 개를 촘촘히. 변수가 많아 모든 조합을 다 보면 수억 개가 되기 때문이다.
- 설비 해상도 반올림: 장비에 넣을 수 없는 값(예: 517.37 W)이 나오지 않게 미리 반올림한다(가정: 파워 1 W, 유량 1 sccm, 압력 0.01 Torr, 히터 0.5 °C, 시간 0.1 s, He 100 sccm).
- 안전 마진: 균일도 한계를 "스펙 - 모델 오차 × k" 로 낮춘다. k = 0, 1, 2 를 비교하고, 고른 조건을 시뮬레이터로 10번씩 "실제로" 돌려 본다.

```python
RES = {"rf_w": 1, "sih4_sccm": 1, "press_torr": 0.01, "spacing_mil": 1, "edge_off_c": 0.5, "time_s": 0.1, "he_sccm": 100}
TARGET_WIN = 10.0   # 평균두께는 스펙(±30) 안쪽 1000±10 Å 을 운영 목표로 잡는다

def score(c, limit_u):
    """낮을수록 좋다. 시간이 짧을수록 좋고, 두께·균일도 창을 벗어나면 벌점."""
    P = final.predict(c[NAMES])
    m, u = P.mean(1), unif(P)
    pen = 50 * np.clip(np.abs(m - 1000) - TARGET_WIN, 0, None) + 500 * np.clip(u - limit_u, 0, None)
    return c["time_s"].to_numpy() + pen, m, u

def snap(c):                               # 설비가 실제로 넣을 수 있는 값으로 반올림
    for k, r in RES.items():
        c[k] = (c[k] / r).round() * r
    return c.clip(LO, HI, axis=1)

def search(limit_u, seed):
    c1 = snap(pd.DataFrame(qmc.scale(qmc.LatinHypercube(d=len(NAMES), seed=seed).random(20000), LO, HI), columns=NAMES))
    s1, _, _ = score(c1, limit_u)
    b1 = c1.iloc[s1.argmin()].to_numpy()               # 1단계: 넓고 성기게
    r = np.random.default_rng(seed).uniform(-0.05, 0.05, (5000, len(NAMES))) * (HI - LO)
    c2 = snap(pd.DataFrame(b1 + r, columns=NAMES))      # 2단계: 1등 주변 ±5% 촘촘히
    s2, m2, u2 = score(c2, limit_u)
    i = s2.argmin()
    return c2.iloc[[i]], m2[i], u2[i]

err_u = site.loc["Poly2+Ridge", "u_test_rmse"]
print(f"모델 오차(균일도): {err_u:.3f} %p")
picks = {}
for k in [0, 1, 2]:                                     # 안전 마진 = 모델 오차 × k
    best, pm, pu = search(SPEC_U - k * err_u, seed=3)
    picks[k] = best
    real = unif(simulate(pd.concat([best] * 10, ignore_index=True), np.random.default_rng(100 + k)))
    b = best.iloc[0]
    edge = [n for n in NAMES if b[n] in (VARS[n][0], VARS[n][1])]
    print(f"마진 {k}배: {b['time_s']:.1f}s rf {b['rf_w']:.0f} sih4 {b['sih4_sccm']:.0f} spacing {b['spacing_mil']:.0f} "
          f"edge {b['edge_off_c']:+.1f} | 예측 {pm:.0f}Å {pu:.2f}% → 10회 실측 균일도 평균 {real.mean():.2f}% "
          f"스펙아웃 {int((real > SPEC_U).sum())}회 | 범위 끝 변수 {edge}")

doe_ok = (U <= SPEC_U) & (np.abs(M - 1000) <= TARGET_WIN)
print("비교) DOE 에서 창을 통과한 run:", int(doe_ok.sum()), "개, 그중 최단 시간", X.loc[doe_ok, "time_s"].min().round(1), "s")
```

```text
모델 오차(균일도): 0.160 %p
마진 0배: 50.9s rf 518 sih4 250 spacing 440 edge -1.5 | 예측 991Å 0.84% → 10회 실측 균일도 평균 0.87% 스펙아웃 1회 | 범위 끝 변수 ['sih4_sccm']
마진 1배: 50.9s rf 518 sih4 250 spacing 440 edge -1.5 | 예측 991Å 0.84% → 10회 실측 균일도 평균 0.93% 스펙아웃 3회 | 범위 끝 변수 ['sih4_sccm']
마진 2배: 52.2s rf 505 sih4 246 spacing 465 edge -1.0 | 예측 991Å 0.29% → 10회 실측 균일도 평균 0.35% 스펙아웃 0회 | 범위 끝 변수 []
비교) DOE 에서 창을 통과한 run: 3 개, 그중 최단 시간 61.2 s
```

**읽는 법**
- 마진 0배: 예측 균일도 0.84 % 로 스펙 안이지만, 10회 실측 평균 0.87 %, 스펙아웃 1회. 모델 오차(0.160 %p)만큼만 틀려도 스펙 근처에 닿는다.
- 마진 1배: 한계 0.84 % 에 딱 걸쳐 같은 조건이 뽑혔고, 다른 10회에서는 스펙아웃 3회가 나왔다. **마진이 모델 오차와 비슷하거나 작으면 그 조건은 믿을 수 없다.**
- 마진 2배: 52.2 s 로 1.3 s 손해지만, 예측 0.29 % → 실측 0.35 %, 스펙아웃 0회. 이 조건을 To-be 로 쓴다.
- 마진 0·1배 조건은 `sih4_sccm` 이 범위 끝(250)에 붙었다. 최적점이 범위 끝에 붙으면 "범위를 넓히면 더 좋은 곳이 있을 수 있다" 는 신호다. 다만 [9]의 외삽 위험 때문에 넓힐 때는 추가 DOE 가 먼저다.
- DOE 에서 운영 창(1000 ± 10 Å, 1.0 % 이하)을 통과한 run 은 3개뿐이고 그중 최단이 61.2 s 다. 모델은 직접 돌려 보지 않은 조합에서 52.2 s 를 찾았다. "DOE 중 제일 좋은 run 을 고르면 되지 않나?" 에 대한 답이다. DOE run 은 우연히 밟은 점일 뿐이고, ML 을 쓰는 이유는 **안 돌려 본 조건까지 예측해서** 찾는 데 있다.

**비유**: 안전 마진은 "다리 하중 설계" 와 같다. 계산상 10톤까지 버티는 다리에 "10톤 트럭 통행 가능" 이라고 붙이지 않는다. 계산 오차를 생각해 5톤 제한 표지판을 단다.

**함정**: 벌점 크기를 너무 작게 주면 "스펙은 살짝 넘지만 시간이 훨씬 짧은" 조건이 1등이 된다. 고른 조건의 예측 두께·균일도가 실제로 창 안에 있는지 출력해서 반드시 눈으로 확인한다(위 표의 `예측 991Å`).

- 용어: 벌점법(penalty method) = 제약을 어기면 목적함수에 큰 값을 더해, 제약을 따로 처리하지 않고도 지키게 하는 방법

## [12] 검증 - 물리 타당성, 재현성, 리스크, 양산 적용

**하는 것 / 왜**: 모델이 고른 조건을 바로 양산 웨이퍼에 쓰지 않는다. 사람이 메커니즘을 설명할 수 있는지, 반복해도 같은 결과인지, 장비·막질에 부작용이 없는지 확인한다. 먼저 As-is 와 To-be 를 각각 10회 반복해 비교한다(실제라면 확인 run).

```python
pick = picks[2][NAMES]
rep_rng = np.random.default_rng(2026)
for label, cond in [("As-is", CUR), ("To-be", pick)]:
    runs = simulate(pd.concat([cond] * 10, ignore_index=True), rep_rng)   # 같은 조건 10회 반복
    mu, uu = runs.mean(1), unif(runs)
    wph = 3600 / (cond["time_s"].item() + 35)                               # 웨이퍼당 부대시간 35s 가정
    print(f"{label}: 시간 {cond['time_s'].item():.1f}s, WPH {wph:.1f} | 평균두께 {mu.mean():.1f}±{mu.std():.1f}Å "
          f"| 균일도 평균 {uu.mean():.2f}% 최대 {uu.max():.2f}%")
print(pick.to_string(index=False))
```

```text
As-is: 시간 67.0s, WPH 35.3 | 평균두께 1005.4±0.7Å | 균일도 평균 0.38% 최대 0.50%
To-be: 시간 52.2s, WPH 41.3 | 평균두께 991.7±0.4Å | 균일도 평균 0.37% 최대 0.50%
 rf_w  sih4_sccm  press_torr  spacing_mil  edge_off_c  time_s  he_sccm
505.0      246.0        3.06        465.0        -1.0    52.2   1700.0
```

**읽는 법**
- 증착 시간 67.0 → 52.2 s, WPH 35.3 → 41.3(약 17 % ↑, 웨이퍼당 부대시간 35 s 가정). 균일도는 평균 0.38 → 0.37 %, 최대 0.50 → 0.50 % 로 열화 없음.
- 평균 두께는 991.7 Å 로 운영 창(±10) 안이지만 중심(1000)보다 아래다. 실제 평가에서는 시간을 0.1~0.2 s 단위로 미세 조정해 중심에 맞춘다.

물리 타당성 검토(모델이 바꾼 것 → 왜 말이 되나):

| 변수 | As-is → To-be | 의도(해석) |
|---|---|---|
| rf_w | 450 → 505 W | 증착 속도 ↑ (대신 가장자리 두꺼워짐) |
| sih4_sccm | 200 → 246 sccm | 증착 속도 ↑, 중심 쪽을 상대적으로 두껍게 해 bowl 일부 상쇄 |
| spacing_mil | 450 → 465 mil | 간격 ↑ 로 가장자리 두께를 낮춤 |
| edge_off_c | 0 → -1.0 °C | 가장자리 히터를 살짝 낮춰 가장자리 두께를 낮춤 |
| press_torr | 3.0 → 3.06 Torr | 거의 그대로(기울기 안 만들게) |
| he_sccm | 2000 → 1700 sccm | 영향 없는 변수가 우연히 바뀐 것. **현행 2000 유지가 맞다** |

- 마지막 줄이 중요하다. 모델은 영향 없는 변수를 아무 값으로나 바꿀 수 있다. 근거 없는 변경은 평가 항목만 늘리므로 현행 유지로 되돌린다.
- 리스크 체크(실제 평가라면 확인할 것): 파워·SiH4 ↑ 에 따른 막질 변화(굴절률, 습식 식각 속도, 막 응력), 기상 반응에 의한 파티클, 챔버 벽 증착 증가로 인한 세정 주기 변화, RF 부품 부하. 이 항목들은 이 장의 시뮬레이터에 없다(확인 필요).

양산 적용까지의 일반적인 흐름(회사·공정마다 다름):

1. 확인 run: 테스트 웨이퍼로 To-be 를 여러 번 진행해 예측과 맞는지 본다. 웨이퍼 맵(두께 분포 모양)도 같이 본다.
2. 반복성: 날짜·배치를 바꿔 여러 번(예: 여러 lot, 여러 날) 같은 결과가 나오는지, 장비 상태(PM 전후)에 민감하지 않은지 본다. 장비 담당과 장비 로그·알람도 점검한다.
3. 제품 웨이퍼 보정: 테스트 웨이퍼는 평평하지만, 패턴이 있는 제품 웨이퍼는 표면적이 넓어 증착 속도가 달라질 수 있다(loading effect). 제품별로 시간을 보정한다.
4. 변경 심의: 데이터와 평가 계획을 공정 변경 관리 절차(회의체)에 올려 승인을 받는다.
5. 제품 평가: 제품 lot 일부를 할당받아 후속 공정·전기적 특성·수율까지 확인한 뒤 전면 적용한다.

**함정**: 시뮬레이터 10회 반복은 "같은 날 같은 장비" 만 흉내 낸다. 실제 반복성의 적은 장비 간 차이, PM 후 변화, 소모품 수명 같은 **시간에 따른 변화** 다. 확인 run 이 좋았다고 끝이 아니다.

- 용어: loading effect = 웨이퍼 표면 상태(패턴 밀도·면적)에 따라 증착·식각 속도가 달라지는 현상

## [13] 평가 의뢰 1장 요약서

**하는 것 / 왜**: 결재자와 협업 부서는 노트북을 열어 보지 않는다. 한 장에 "무엇을, 왜, 얼마나 믿을 수 있게, 무슨 리스크로" 를 담는다. 아래는 이 장의 가상 시나리오로 쓴 예시다.

구성 요소는 목적 / As-is·To-be / 근거 / 모델 선택 근거 / 예상 리스크 / 요청 평가 항목 여섯 칸이다. 예시(가상):

```text
[평가 의뢰] PECVD 산화막 1000Å 스텝 증착 시간 단축

1. 목적: 균일도·두께 스펙(1000±30Å, 1.0% 이하)을 지키면서 증착 시간을 줄여 WPH 를 올린다.
2. As-is → To-be
   - RF 450→505W, SiH4 200→246sccm, 간격 450→465mil, 가장자리 히터 0→-1.0°C, 시간 67.0→52.2s
   - 기대: WPH 35.3→41.3, 균일도 0.38→0.37%(10회 평균), 두께 1000Å 중심으로 시간 미세조정 예정
3. 근거: 7변수 LHS DOE 160 run, 9 site 두께. 확인 run 10회 스펙아웃 0회.
4. 모델 선택: 8개 모델을 같은 분할로 비교. 균일도 직접 예측보다 9 site 두께 예측 후 계산이
   오차가 작아(0.206→0.160%p) site 예측 Poly2+Ridge 채택. 안전 마진 = 모델 오차 2배.
5. 리스크: 막질(굴절률·식각 속도·응력), 파티클, 챔버 세정 주기, 제품 웨이퍼 loading 보정 필요.
6. 요청: 테스트 웨이퍼 반복성(다른 날 포함), 막질 계측, 파티클 측정, 제품 lot 일부 평가.
```

**읽는 법**
- 숫자는 전부 이 장의 출력에서 왔다. 모든 숫자는 "어디서 나온 값이냐" 에 바로 답할 수 있어야 한다. 모델 이름보다 "왜 이 타깃·이 모델인가" 를 한 줄로 쓰는 것이 핵심이다.

**비유**: 요약서는 "영화 예고편" 이다. 2시간짜리 영화(분석 전체)를 다 보여 주지 않고, 볼지 말지 결정할 만큼만 핵심 장면을 보여 준다.

**함정**: 좋은 점만 쓰고 리스크 칸을 비우면 신뢰를 잃는다. "확인 필요" 를 정직하게 적는 쪽이 승인이 빠르다(일반적인 경험담).

## [14] 대장의 포트폴리오로 확장하는 법

**하는 것 / 왜**: 이 장의 흐름은 증착에만 해당하지 않는다. 연구실·실험 과목·인턴에서 "조건을 바꿔 결과를 잰" 경험이면 같은 틀에 넣을 수 있다.

**읽는 법**
- 1~2단계: 평가 목적 한 줄 + 조절 변수·범위 표 → DOE(새 실험이면 LHS, 기존 데이터면 "어떤 조건 공간을 덮었나" 부터 진단).
- 3~4단계: 요약값과 위치별 값 두 타깃을 모두 시도 → 모델 여러 개를 같은 분할로 비교하고 스펙과 같은 단위로 판정.
- 5~6단계: 후보 대량 예측(벌점·안전 마진·해상도 반올림) + 물리 타당성 표 → 가능하면 한 번 더 실험해 예측과 비교, 못 하면 "검증 못 함" 을 한계에 적는다.
- 가상 데이터만으로 만든 프로젝트는 반드시 "시뮬레이션" 이라고 밝힌다. 실제 데이터처럼 보이게 쓰면 면접에서 가장 크게 무너진다.

예시 주제(적용 아이디어): 스퍼터 실습(파워·압력·시간 → 여러 지점 두께), 어닐 실험(온도·시간 → 여러 지점 면저항), 식각 실습(파워·가스비 → 여러 지점 식각량).

**함정**: 코드와 표만 남기고 "왜 그렇게 판단했는지" 를 안 적으면 11장에서 말하는 '딸깍' 프로젝트로 보인다. 각 단계의 판단 이유를 한 줄씩 README 에 남긴다.

## 30초 복습 OX 퀴즈

1. 반도체 공정 레시피 최적화 과제는 대부분 정답(계측값)이 있는 지도학습 회귀로 푼다. ( O / X )
2. LHS 는 변수 두 개의 모든 조합 칸까지 빈틈없이 채우는 것을 보장한다. ( O / X )
3. 같은 변수라도 타깃이 평균 두께냐 균일도냐에 따라 중요도 순위가 크게 달라질 수 있다. ( O / X )
4. 중요도가 낮게 나온 변수는 물리적 관련이 있어도 바로 버리는 것이 원칙이다. ( O / X )
5. train_r2 가 1.0 인 모델은 test 점수와 상관없이 가장 믿을 만하다. ( O / X )
6. 모델 오차는 스펙과 같은 단위로 바꿔서 비교해야 한다(예: 균일도 % → 두께 Å 허용폭). ( O / X )
7. 이 장의 데이터에서는 9 site 두께를 예측한 뒤 균일도를 계산한 Poly2+Ridge 가 균일도를 직접 예측한 것보다 오차가 작았다. ( O / X )
8. 랜덤포레스트는 학습 범위 밖에서도 추세를 이어 그려 준다. ( O / X )
9. 안전 마진이 모델 오차보다 작으면 그 최적 조건은 실제로 스펙아웃이 날 수 있다. ( O / X )
10. 모델이 바꾼 변수는 영향이 없다고 확인된 변수라도 모두 그대로 평가에 넣는다. ( O / X )

### OX 정답

1. O
2. X - 변수 하나씩의 칸만 보장한다. 조합까지 고르게 하려면 CD 최적화 같은 옵션을 쓴다
3. O
4. X - 중요도는 범위·상관에 따라 작게 나올 수 있어, 넣은 모델과 뺀 모델을 비교해 보고 판단한다
5. X - 외운 것일 수 있다. test 점수와 overfit_gap 을 본다
6. O
7. O
8. X - 학습에서 본 값들의 평균만 내놓아 범위 밖에서는 평평해진다
9. O
10. X - 근거 없는 변경은 현행 유지로 되돌려 평가 항목을 줄인다

## 출처

1. SciPy 문서, "scipy.stats.qmc.LatinHypercube" (optimization="random-cd" 옵션 포함) - https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.LatinHypercube.html
2. SciPy 문서, "scipy.stats.qmc.discrepancy" (centered discrepancy) - https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.discrepancy.html
3. scikit-learn 문서, "RandomForestRegressor" (feature_importances_ 설명과 주의) - https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html
4. scikit-learn 사용자 가이드, "Permutation feature importance" - https://scikit-learn.org/stable/modules/permutation_importance.html
5. scikit-learn 문서, "Lasso" - https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Lasso.html
6. scikit-learn 문서, "ElasticNet" - https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.ElasticNet.html
7. scikit-learn 문서, "MultiOutputRegressor" - https://scikit-learn.org/stable/modules/generated/sklearn.multioutput.MultiOutputRegressor.html
8. SHAP 공식 문서 - https://shap.readthedocs.io/en/latest/
9. S. Lundberg, S.-I. Lee, "A Unified Approach to Interpreting Model Predictions" (NeurIPS 2017, arXiv 1705.07874) - https://arxiv.org/abs/1705.07874
10. scikit-learn 사용자 가이드, "Partial Dependence and Individual Conditional Expectation plots" - https://scikit-learn.org/stable/modules/partial_dependence.html
11. scikit-learn 사용자 가이드, "Cross-validation: evaluating estimator performance" - https://scikit-learn.org/stable/modules/cross_validation.html
12. NIST/SEMATECH e-Handbook of Statistical Methods, Chapter 5 "Process Improvement" (실험계획법 일반) - https://www.itl.nist.gov/div898/handbook/pri/pri.htm
13. 참고: 외부 강의 자료(세미콘부트캠프)의 작업 흐름(DOE → 주요 인자 → 모델 비교 → 문제 재정의 → 최적화 → 평가)을 참고해 재구성. 시나리오·데이터·수치는 이 가이드에서 새로 만듦.
