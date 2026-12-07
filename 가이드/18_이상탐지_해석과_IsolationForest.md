# 18 이상탐지 해석과 IsolationForest (교재 26단원)

원본: `18_이상탐지_해석과_IsolationForest.py` (약 1,290줄) / 이 가이드는 원본 섹션 [1]~[21]을 **같은 순서로 전부** 담았다.

> 출력 표기: "실제 화면"은 원본의 `[실제 화면]` 상자에서 옮긴 것이다. 원본 코드를 이 컴퓨터(윈도우, pandas 3.1.2, scikit-learn 1.9.1)에서 다시 돌려 같은 숫자가 나오는 것을 확인했다. 코드는 따라 치기 쉽게 나누고 안내용 print 는 줄였으므로, 화면에 코드에 없는 줄이 더 보일 수 있다.

---

## 머리말

### 이 단원에서 배우는 것
- ① Z-score 다시 보기 [1]~[8]: 기준선·임계값·정비 문장·놓친 이상
- ② IsolationForest [9]~[16]: 고립의 원리·fit/predict·점수·설정값·새 데이터
- ③ 라벨과 그림 [17]~[21]: 라벨 붙이기·산점도·기준선·미니 리포트

### 앞 단원에서 뭐가 불편했나
- 17 의 소리 표는 정상과 이상이 전혀 안 겹쳐서 만점이 나왔다. 현장은 그렇지 않다. 이 단원의 표는 **겹친다**.
- Z-score 는 특징을 **하나씩 따로** 본다. 여러 특징을 **한꺼번에** 보는 방법은 없을까? → IsolationForest

### 기억할 문장
> **"'더 좋은 방법' 이라는 말을 들으면, 무엇과 비교했는지부터 묻는다."**
> 교재가 "IsolationForest 가 낫다" 고 할 때 비교 상대는 rms 하나만 본 Z-score(맞춤 23)였다. 세 특징을 다 보면 Z-score 가 맞춤 37 이다 ([6]·[16]).

### 쓰는 데이터
| 파일 | 크기 | 설명 |
|---|---|---|
| `data/26_mimii_features.csv` | 220행 4열, 빈 칸 0 | rms(소리 세기) 0.0144~0.1599 · spectral_centroid(톤, 높낮이) 1401.4~3055.9 · zero_crossing_rate(거칠기) 0.0387~0.1722 · label(0 정상 180 / 1 이상 40) |
| `data/26_mimii_new.csv` | 40행 3열 | 같은 특징 셋, label 없음 ([15]) |

- 17 단원의 104줄 표와는 다른 표다. 숫자를 섞지 않는다. 시각 열이 없어 줄 순서가 시간 순서인지 모른다.
- 원본이 만드는 파일: `outputs/18_이상탐지/` 의 그림 다섯 장([2]·[8]·[18]·[19]·[20]). 그림 창을 닫아야 다음 줄로 간다.

### 준비 코드
```python
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest       # 이 단원의 주인공 [10]부터
from sklearn.preprocessing import StandardScaler   # 특징 범위 맞추기 [14]

SOUND = dp("26_mimii_features.csv")     # dp 는 앞 단원과 같은 data 폴더 찾기 도우미
NEW = dp("26_mimii_new.csv")
OUT = os.path.join("outputs", "18_이상탐지")   # 그림을 저장할 폴더
os.makedirs(OUT, exist_ok=True)                # 이미 있어도 에러 내지 말기
plt.rcParams["font.family"] = "Malgun Gothic"  # 윈도우 한글 글꼴 (맥은 AppleGothic)
plt.rcParams["axes.unicode_minus"] = False     # 빼기 기호 깨짐 방지

FEATURES = ["rms", "spectral_centroid", "zero_crossing_rate"]   # 특징 셋
LABEL = "label"      # 정답 열. 정상 고르기와 채점에만 쓴다
SEED = 42            # 무작위 고정값
```

---

# ① Z-score 다시 보기

## [1] 표를 열고 정답 분포 보기

**하는 것 / 왜:** 크기와 정답 분포를 보고, 정상과 이상이 특징마다 **겹치는지** 센다. 17 의 표와 무엇이 다른지가 여기서 갈린다.

```python
df = pd.read_csv(SOUND, encoding="utf-8-sig")
normal = df[df[LABEL] == 0]       # 정상 180줄
anomaly = df[df[LABEL] == 1]      # 이상 40줄
print(df.shape)
print(df[LABEL].value_counts().to_dict())

all_normal = (df[LABEL] == 0).mean()           # 정상의 비율 = "전부 정상" 이라고 찍은 정확도
print(round(all_normal * 100, 1), "%")

for col in FEATURES:
    low = normal[col].min()                    # 정상의 최솟값
    high = normal[col].max()                   # 정상의 최댓값
    inside = anomaly[col].between(low, high)   # between = 그 사이에 들어 있나
    print(col, "이상 중 정상 범위 안:", inside.sum(), "줄")
```

**실제 화면**
```text
[1] 표를 열고 정답 분포를 봅니다
    크기: (220, 4) / 빈 칸: 0 / 중복 줄: 0
    label 분포: {0: 180, 1: 40}
    전부 '정상' 이라고만 찍어도 정확도: 81.8 %
    rms                  0.0144 ~ 0.1599 | 이상 40줄 중 정상 범위 안: 15 줄
    spectral_centroid    1401.4 ~ 3055.9 | 이상 40줄 중 정상 범위 안: 27 줄
    zero_crossing_rate   0.0387 ~ 0.1722 | 이상 40줄 중 정상 범위 안: 36 줄
```

**읽는 법**
- 220줄, 정상 180·이상 40. "전부 정상" 만 찍어도 81.8% → 정확도 대신 맞춤·놓침·헛맞춤을 센다.
- 이번에는 겹친다. 이상 40줄 중 rms 는 15줄, 톤은 27줄, 거칠기는 36줄이 정상 범위 안에 있다. 특징 하나로는 깔끔하게 못 가른다. 그래서 방법끼리 비교할 수 있다.
- 용어: **이상탐지의 발상** = 이상을 정의하지 않고 **정상** 을 정의한 뒤 거기서 먼 것을 찾는다(17 [10]).

**비유**: 지하철이 보통 8시에 오면 8시 2분은 평소 흔들림, 8시 30분은 벗어남이다. 그런데 10분 늦으면? 애매하다. 어디서 끊을지는 데이터가 아니라 내가 정한다.

---

## [2] 특징 분포를 정상·이상으로 나눠 보기 + 그림 ①

**하는 것 / 왜:** 세 특징의 평균을 두 무리로 나눠 찍고, 히스토그램에 겹쳐 그린다. 어디서 갈리고 어디서 겹치는지 눈으로 본다.

```python
# label 별로 묶어서 세 특징의 평균 (06 단원 groupby)
print(df.groupby(LABEL)[FEATURES].mean())

fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))     # 가로 세 칸
for ax, col in zip(axes, FEATURES):                   # zip = 칸과 특징을 하나씩 짝짓기
    # 두 무리가 같은 칸을 써야 높이를 비교할 수 있다. 경계 21개 = 칸 20개
    bins = np.linspace(df[col].min(), df[col].max(), 21)
    ax.hist(normal[col], bins=bins, alpha=0.6, label="정상")              # alpha = 투명도
    ax.hist(anomaly[col], bins=bins, alpha=0.6, color="tab:red", label="이상")
    ax.set_title(col)
axes[0].legend()
fig.savefig(os.path.join(OUT, "그림1_특징분포.png"), dpi=110)
plt.show()
plt.close(fig)
```

**실제 화면**
```text
[2] 특징 분포 - 정상과 이상
    무리별 평균 (label 0 정상, 1 이상)
          rms  spectral_centroid  zero_crossing_rate
label
0      0.0500             1979.1               0.091
1      0.0989             2480.0               0.119
    그림 ① 저장: outputs/18_이상탐지/그림1_특징분포.png
```

**읽는 법**
- 이상 무리의 평균이 세 특징 모두 크다.
- [그림 ①] rms 칸의 빨강(이상)은 **두 덩어리**. 오른쪽은 파랑과 떨어져 있고, 왼쪽은 파란 산기슭에 겹친다. 왼쪽이 [8]의 '숨은 이상' 이다. 톤은 절반쯤, 거칠기는 대부분 겹친다.
- 용어: **rms** = 소리 세기. 마모·헐거움이면 커지고 힘을 못 내면 작아진다. **spectral_centroid** = 톤, 소리 에너지의 무게중심(클수록 날카롭다). **zero_crossing_rate** = 거칠기, 파형이 0 을 지나는 빈도.
- 용어: **np.linspace(a, b, 21)** = a 부터 b 까지 같은 간격으로 21개.

**비유**: 친구 목소리를 전화로 설명할 때 "크고, 높고, 허스키해" 세 마디면 된다. 긴 녹음을 세기·톤·거칠기 세 숫자로 줄인 것이 특징이다. 다만 세 마디로 줄이면 나머지 정보는 사라진다.

---

## [3] 정상 데이터로 기준선 세우기

**하는 것 / 왜:** 정상 180줄로 평균·표준편차(기준선)를 구하고, 이상까지 섞은 220줄과 비교한다. 섞으면 폭이 부풀어 이상이 숨는다.

```python
for f in FEATURES:
    good_std = normal[f].std()      # 정상만으로 구한 폭
    all_std = df[f].std()           # 이상까지 섞어 구한 폭
    print(f, round(normal[f].mean(), 3), round(good_std, 3))
    print("   섞으면 폭이", round(all_std / good_std, 2), "배")
```

**실제 화면**
```text
[3] 정상 데이터로 세운 기준선
    정상 개수: 180
      rms 0.05 0.012
      spectral_centroid 1979.099 239.176
      zero_crossing_rate 0.091 0.019
    같은 계산을 전체 220줄(이상 포함)로 하면
      rms 0.059 0.025 -> 표준편차가 2.08 배
      spectral_centroid 2070.175 327.815 -> 표준편차가 1.37 배
      zero_crossing_rate 0.096 0.024 -> 표준편차가 1.24 배
```

**읽는 법**
- 이상을 섞으면 rms 폭이 2.08배. 한 걸음이 두 배 길어지니 '세 걸음' 선도 멀어져 이상이 선 안쪽에 숨는다(17 [12]와 같은 일).
- 현장에는 label 이 없다. 교재는 **정상이 확실한 초기 운전 기간** 을 쓰고 정비 기록으로 확인하라고 한다.
- 용어: **기준선** = 정상일 때의 평균과 표준편차. (17 [5]의 '바닥 점수' 와 이름이 같지만 다른 뜻)

**비유**: 열이 나는 사람까지 섞어 체온을 평균 내면 "38도쯤이 보통" 이 되어 버린다. 평소 체온은 건강한 날에만 재야 한다.

---

## [4] rms 의 Z-score 와 가장 튄 값

**하는 것 / 왜:** rms 를 정상 기준 Z 로 바꾸고, 가장 튄 줄을 찾는다. Z = 평균에서 표준편차 몇 걸음인가.

```python
mu = normal["rms"].mean()     # 평균 (뮤)
sd = normal["rms"].std()      # 표준편차 (standard deviation 의 약자)
df["z_rms"] = (df["rms"] - mu) / sd        # 빼서 거리, 나눠서 걸음 수

top = df.sort_values("z_rms", ascending=False)   # 큰 것부터 (ascending=False = 내림차순)
print(top[["rms", "z_rms", "label"]].head(3))
print("가장 튄 줄 번호:", df["z_rms"].idxmax())   # idxmax = 최댓값이 있는 줄 번호
```

**실제 화면**
```text
[4] rms 의 Z-score
    교재 예 (평균 0.050 · 표준편차 0.012): [0.8, 2.0, 5.8]
   rms  z_rms  label
0.1599   9.01      1
0.1467   7.92      1
0.1380   7.21      1
    가장 튄 줄의 번호: 70 / Z 의 범위: -2.91 ~ 9.01
```

**읽는 법**
- 교재 예(평균 0.050, 표준편차 0.012): 0.060 → 0.8(평범), 0.074 → 2.0(두 걸음 위), 0.120 → 5.8(강한 의심).
- 가장 튄 줄은 70번, Z 9.01. 위 세 줄 모두 실제 이상.
- 가장 작은 Z 는 -2.91. 작은 쪽은 세 걸음까지 가지 않는다.

**비유**: 걸음 수로 거리 말하기다. 보폭(표준편차)이 다른 설비라도 "내 걸음으로 세 걸음 밖" 이라고 하면 같은 말로 비교할 수 있다.

---

## [5] 임계값 2 와 3

**하는 것 / 왜:** |Z| 가 3 을 넘으면 이상으로 표시하고, 2 로 낮추면 어떻게 달라지는지 맞춤·놓침·헛맞춤으로 비교한다.

```python
df["z_abs"] = df["z_rms"].abs()           # 부호 떼기. +3 이든 -3 이든 먼 것은 같다
df["is_anomaly"] = df["z_abs"] > 3        # 3 을 넘으면 True
truth = df[LABEL] == 1                    # 채점용 정답. 판정에는 안 쓴다

for cut in (2, 3):
    picked = df["z_abs"] > cut
    hit = (picked & truth).sum()               # 맞춤
    miss = (~picked & truth).sum()             # 놓침 (~ = 뒤집기)
    false_alarm = (picked & ~truth).sum()      # 헛맞춤
    over = false_alarm / (~truth).sum() * 100  # 정상 180줄 중 선을 넘은 비율
    print(cut, picked.sum(), hit, miss, false_alarm, round(over, 1), "%")
```

**실제 화면**
```text
[5] 임계값 2 와 3
    임계값 3: 23 / 임계값 2: 36
      임계값   잡은 줄   맞춤   놓침   헛맞춤   정상 180줄 중 넘은 비율
           2        36     26     14       10         5.6 %
           3        23     23     17        0         0.0 %
    임계값 2 의 헛맞춤 중 평균보다 '작은' 쪽: 5 줄
```

**읽는 법**
- 3 은 23줄 전부 맞춤, 헛맞춤 0. 2 로 내리면 맞춤 +3, 헛맞춤 +10. **시소다.**
- 종 모양이면 정상이 넘는 비율이 약 5%(2칸)·0.3%(3칸). 실제 5.6%·0.0% 로 거의 맞다. 내 데이터에서는 꼭 **직접 센다**.
- 헛맞춤 10줄 중 5줄은 소리가 '작아서' 걸렸다. 절댓값이라 양쪽이 다 걸린다.
- |Z| 1 안쪽은 평범, 2 근처는 살펴볼 만함, 3 넘으면 강한 의심. 핵심 설비는 2 쪽, 보조 설비는 3 쪽, 보통 3 에서 시작.
- 교재 표 하나에 임계값 2 가 "약 34개" 로 적혀 있지만 36 이 맞다.

**비유**: 체로 콩에서 돌을 거르는 일. 구멍이 촘촘하면(임계값 2) 작은 돌도 걸리지만 멀쩡한 콩도 걸린다. 구멍이 크면(3) 콩은 안 걸리지만 작은 돌이 빠져나간다.

---

## [6] 세 특징 종합 판정

**하는 것 / 왜:** 특징마다 자기 기준으로 Z 를 구하고, **하나라도** 3 을 넘으면 이상으로 합친다. rms 혼자 놓친 이상을 다른 특징이 잡는다.

```python
is_any = pd.Series(False, index=df.index)      # 220칸이 전부 False 인 빈 판
for f in FEATURES:
    z = (df[f] - normal[f].mean()) / normal[f].std()   # 특징마다 자기 기준선으로
    df["z_" + f] = z                           # 뒤에서 쓰려고 열로 남긴다
    over = z.abs() > 3                         # 이 특징에서 넘은 줄
    is_any = is_any | over                     # | = 또는. 한 번이라도 True 면 True
    print(f, over.sum(), "줄")
print("종합:", is_any.sum())
print("맞춤", (is_any & truth).sum(), "헛맞춤", (is_any & ~truth).sum())
```

**실제 화면**
```text
[6] 세 특징 종합 판정
    rms                  |Z| > 3 : 23 줄
    spectral_centroid    |Z| > 3 : 16 줄
    zero_crossing_rate   |Z| > 3 : 5 줄
    종합 이상: 39
      맞춤 37 · 놓침 3 · 헛맞춤 2
```

**읽는 법**
- 23 + 16 + 5 = 44 인데 39 인 것은 두 특징에서 함께 넘은 줄이 있어서다.
- rms 하나로는 맞춤 23, 셋이면 **37** (헛맞춤 2). 이 37·2 를 기억하자. [16]에서 다시 쓴다.
- 16 단원 [10]은 '넘은 센서의 수' 를 셌고(합의), 여기는 '하나라도' 다.
- 용어: **OR 결합** = 여러 조건 중 하나만 참이어도 참. 기호 `|`.

**비유**: 문구점의 감시 카메라 세 대. 한 대라도 수상한 장면을 찍으면 주인이 나온다. 카메라를 늘리면 놓침은 줄지만 헛걸음도 조금 는다.

---

## [7] 탐지 결과를 정비 문장으로

**하는 것 / 왜:** |Z| 가 큰 세 줄을 사람이 읽는 문장으로 바꾼다. 문장에는 넷을 담는다: **대상 · 특징 · 정도 · 방향**.

```python
found = df[df["is_anomaly"]]                           # 이상으로 표시된 줄만
found = found.sort_values("z_abs", ascending=False)    # 많이 벗어난 순
hits = found.head(3)                                   # 앞 3줄

# iterrows = 한 줄씩 (줄 번호, 그 줄의 값들) 짝으로 꺼낸다
for i, row in hits.iterrows():
    direction = "위" if row["z_rms"] > 0 else "아래"    # 양수면 위, 아니면 아래
    # f"..." 안의 {값:.1f} = 값을 소수 첫째 자리까지 끼워 넣기
    print(f"{i}번: 소리 세기가 표준편차 {row['z_abs']:.1f}배 {direction}로 벗어남, 점검 권장")
```

**실제 화면**
```text
[7] 정비 문장
    70번: 소리 세기가 표준편차 9.0배 위로 벗어남, 점검 권장
    108번: 소리 세기가 표준편차 7.9배 위로 벗어남, 점검 권장
    192번: 소리 세기가 표준편차 7.2배 위로 벗어남, 점검 권장
```

**읽는 법**
- "70번 · 소리 세기 · 9.0배 · 위로" 넷이 다 있다. 끝은 '고장' 이 아니라 **'점검 권장'**.
- 나쁜 표현: "고장입니다", 무작위 나열, 과장, 숫자만 던지기. 좋은 표현: "점검을 권합니다", 큰 순서, 숫자가 말하는 만큼만.
- 이 문장은 rms 만 말한다. 톤으로 걸린 줄은 특징 칸을 바꿔야 한다([20]).

**비유**: 보건 선생님의 말투다. "너 병이야" 가 아니라 "열이 평소보다 높으니 병원에 가 보자". 진단은 의사(정비 담당자)가 한다.

---

## [8] Z-score 가 놓친 이상 17개의 정체 + 그림 ②

**하는 것 / 왜:** rms Z-score 가 놓친 이상 17줄이 어떤 줄인지 가르고, 산점도에서 위치를 본다.

```python
# 선을 안 넘었는데(<= 3) 실제로는 이상인 줄
missed = df[(df["z_abs"] <= 3) & (df["label"] == 1)]
print("놓친 이상:", len(missed))

tone_high = missed["z_spectral_centroid"] > 2      # 톤이 두 걸음 넘게 높은 줄
print("숨은 이상:", tone_high.sum())
print("나머지:", missed.index[~tone_high].tolist(), "번")

others = missed[["z_spectral_centroid", "z_zero_crossing_rate"]]
other_over = (others.abs() > 3).any(axis=1)        # any(axis=1) = 한 줄 안에서 하나라도 True 인가
print("톤이나 거칠기가 3 을 넘는 줄:", other_over.sum())

fig, ax = plt.subplots(figsize=(7.5, 5))
ax.scatter(normal["rms"], normal["zero_crossing_rate"], color="tab:blue", label="정상")
ax.scatter(anomaly["rms"], anomaly["zero_crossing_rate"], color="tab:red", label="이상")
# facecolors="none" = 속이 빈 동그라미. 놓친 점 위에 검은 테두리만 씌운다
ax.scatter(missed["rms"], missed["zero_crossing_rate"], s=90, facecolors="none",
           edgecolors="black", label="놓친 이상")
ax.axvline(mu + 3 * sd, color="gray", linestyle="--")    # rms 임계선
ax.legend()
fig.savefig(os.path.join(OUT, "그림2_놓친_이상.png"), dpi=110)
plt.show()
plt.close(fig)
```

**실제 화면**
```text
[8] Z-score(rms) 가 놓친 이상
    놓친 이상: 17
    그중 톤이 평소보다 2칸 넘게 높은 줄(숨은 이상): 16
      나머지: [137] 번, rms Z [2.98]
      숨은 이상의 rms Z 범위: 0.36 ~ 2.32
    톤이나 거칠기의 |Z| 가 3 을 넘는 줄: 14 -> [6] 종합 판정이 잡은 줄
    세 특징 모두 |Z| 3 이하인 이상: [137, 168, 178] 번
    rms 임계선: 0.0866 / 그림 ② 저장: outputs/18_이상탐지/그림2_놓친_이상.png
```

**읽는 법**
- 놓친 17 = 톤이 높은 **숨은 이상 16** + 3 에 살짝 못 미친 **경계 줄 1**(137번, Z 2.98). 교재의 17 과 16 은 세는 대상이 다를 뿐 둘 다 맞다.
- 17줄 중 14줄은 톤이나 거칠기에서 3 을 넘는다. 조합만 이상한 줄이 아니라 **rms 에서만 숨은** 이상이다. 그래서 [6]이 37(23+14)을 냈다.
- 세 특징 모두 3 이하인 이상은 137·168·178번 세 줄뿐. '조합 이상' 에 가까운 것은 168·178번.
- [그림 ②] 회색 점선(0.0866) 오른쪽이 rms 로 잡은 무리, 왼쪽 위에 모인 검은 테두리가 숨은 이상, 점선에 걸친 하나가 137번.
- Z-score 의 한계 셋: ① 특징을 하나씩 본다 ② 95%·99.7% 는 종 모양일 때만 ③ 평균·표준편차는 극단값에 끌린다.

**비유**: 키 175cm 는 평범하고 몸무게 50kg 도 평범하다. 그런데 둘을 같이 보면 꽤 말랐다. 하나씩 재는 자로는 못 잡는다. 다만 이 표의 숨은 이상은 대부분 톤이나 거칠기 하나만 봐도 이상하다.

---

# ② IsolationForest

## [9] 고립의 원리 - 무작위로 잘라 혼자 남기기 (실행 확인)

**하는 것 / 왜:** 숫자 7개를 무작위로 잘라, 떨어진 점(9.0)이 무리 속 점(1.5)보다 **빨리 혼자 남는** 것을 100번씩 확인한다. IsolationForest 의 원리 전부다.

```python
rng = np.random.default_rng(0)       # 씨앗 0 으로 고정한 무작위 뽑기 기계
points = np.array([1.0, 1.2, 1.5, 1.7, 2.0, 2.2, 9.0])   # 9.0 만 멀리 있다


def cuts_to_isolate(target, pts):
    """target 이 혼자 남을 때까지 몇 번 잘랐는지 센다"""
    for count in range(1, 100):
        cut = rng.uniform(pts.min(), pts.max())   # 최소~최대 사이 아무 데나 자른다
        if target < cut:
            pts = pts[pts < cut]       # target 이 왼쪽이면 왼쪽 무리만 남긴다
        else:
            pts = pts[pts >= cut]      # 오른쪽이면 오른쪽 무리만 남긴다
        if len(pts) == 1:              # 혼자 남았으면
            return count               # 자른 횟수를 돌려준다


for target in (9.0, 1.5):
    counts = []
    for _ in range(100):               # 100번 반복. 번호를 안 쓸 때는 이름을 _ 로
        counts.append(cuts_to_isolate(target, points))
    print(target, "평균", round(np.mean(counts), 2), "최소", min(counts), "최대", max(counts))
```

**실제 화면**
```text
[9] 무작위로 잘라 혼자 남기기 - 100번씩 해 본 결과
     9.0 평균 1.17 번 / 가장 적게 1 번 / 가장 많이 3 번
     1.5 평균 4.27 번 / 가장 적게 2 번 / 가장 많이 6 번
```

**읽는 법**
- 9.0 은 평균 1.17번, 1.5 는 4.27번. 멀리 떨어진 점은 몇 번만 잘라도 혼자 남는다. 거리를 안 쟀는데 '떨어진 정도' 가 나왔다.
- 1.5 도 운이 좋으면 2번에 끝난다. 그래서 나무 한 그루는 안 믿고 여러 그루(숲)를 평균 낸다.
- 순서: ① 특징 하나를 무작위로 고른다 ② 최소~최대 사이 아무 데나 자른다 ③ 혼자 남을 때까지 반복 ④ 자른 횟수가 적으면 이상, 많으면 정상.
- Z-score 는 '정상의 모양' 을 그리고, IsolationForest 는 그리지 않고 **떼어 내기 쉬운 점** 을 찾는다.
- 용어: **고립(isolation)** = 한 점이 혼자 남는 것. **트리(tree)** = 예/아니오로 둘씩 나누는 구조, **포레스트(forest)** = 나무 여러 그루.

**비유**: 반 친구 맞히기 스무고개. 키 2m 인 친구는 "190cm 넘어?" 한 번이면 혼자 남지만 평범한 친구는 한참 물어야 한다. 다만 스무고개는 좋은 질문을 고르는데 IsolationForest 는 질문도 무작위다.

---

## [10] IsolationForest 첫 적용 - 만들기 · fit · predict

**하는 것 / 왜:** 모델을 만들어 학습하고 예측한다. 17 [4]의 세 동사 그대로. 입력은 특징 셋뿐, **label 은 넣지 않는다**(비지도).

```python
X = df[FEATURES]                # 특징 셋만. label 은 안 넣는다
# ① 만들기: contamination = 이상이 전체의 18% 쯤일 거라고 사람이 알려 준다
iso = IsolationForest(contamination=0.18, random_state=SEED)
iso.fit(X)                      # ② 학습 (y 가 없다!)
pred = iso.predict(X)           # ③ 예측

print(pred[:10].tolist())             # 앞 10개
print(sorted(set(pred.tolist())))     # 어떤 값들이 들었나 (set = 중복 없애기)
```

**실제 화면**
```text
[10] IsolationForest 첫 적용
    X 의 크기: (220, 3) / 나무 수(n_estimators): 100
    pred 앞 10개: [1, 1, 1, 1, 1, 1, -1, 1, 1, -1]
    pred 에 든 값: [-1, 1]
```

**읽는 법**
- 나온 값은 -1 과 1 뿐. **-1 이 이상, 1 이 정상.** label(이상 = 1)과 반대다.
- 외우는 법: 무리 **바깥** 은 -1, 무리 **안** 은 1.
- 용어: **contamination(오염 비율)** = 이상이 전체의 몇 % 쯤인지 사람이 정하는 다이얼. 교재는 40/220 = 약 0.18.
- 용어: **n_estimators** = 나무 수. 기본 100그루. **random_state** = 무작위 고정.

**비유**: 수행평가를 선생님 100분이 채점해 평균 내는 것. 한 분이 유난히 깐깐해도 평균이 그 운을 덮는다. 다만 모두 같은 방식으로 배운 선생님이면 다 같이 같은 쪽으로 틀릴 수 있다. 평균은 운을 덮지만 버릇은 못 덮는다([16]).

---

## [11] -1 과 1 을 label 표기로, 그리고 채점

**하는 것 / 왜:** -1/1 을 1/0 으로 바꿔 label 과 교차표로 채점한다. 빼먹으면 결과가 통째로 뒤집히는데 **에러가 안 난다**.

```python
# 이 줄을 안쪽부터 읽으면: -1 인가? -> True/False -> 1/0 으로
df["pred_anom"] = (pred == -1).astype(int)
print("이상 개수:", df["pred_anom"].sum())
print(pd.crosstab(df["label"], df["pred_anom"]))      # 세로 정답, 가로 모델

picked = df["pred_anom"] == 1
hit = (picked & truth).sum()                          # 맞춤. 뒤에서 다시 쓴다
print("맞춤", hit, "놓침", (~picked & truth).sum(), "헛맞춤", (picked & ~truth).sum())

wrong = (pred == 1).astype(int)                       # 일부러 거꾸로 바꿔 보기
print("거꾸로:", wrong.sum())                         # 180 - 이상하다는 신호
```

**실제 화면**
```text
[11] -1/1 을 1/0 으로 바꾸고 채점
    이상 개수: 40
pred_anom    0   1
label
0          166  14
1           14  26
    맞춤 26 · 놓침 14 · 헛맞춤 14
    거꾸로 바꾸면 - 이상 개수: 180 / 맞춤: 14
```

**읽는 법**
- 교차표: 166(정상을 정상으로) · 14(헛맞춤, 오른쪽 위) · 14(놓침, 왼쪽 아래) · 26(맞춤).
- 이상이 40개인 것은 contamination 0.18 (220 x 0.18 = 39.6) 때문이다.
- rms Z-score 는 맞춤 23·헛맞춤 0 이었다. 맞춤은 3 늘었지만 헛맞춤이 14 생겼다.
- 교재는 맞춤 약 27 이라고 하지만 원본이 확인한 판(scikit-learn 1.7.2·1.8.0·1.9.1)에서는 26 이다.

**비유**: 나라마다 고개 끄덕임의 뜻이 다른 것과 같다. 어떤 나라에서는 끄덕이면 '아니오' 다. 사이킷런 나라에서는 -1 이 "이상 있음". 통역(변환)을 빼먹으면 대화가 전부 뒤집힌다.

**함정**: 거꾸로 바꾸면 이상이 180개가 되는데 에러가 없다. "이상 개수가 예상(40) 근처인가" 를 꼭 세어 본다.

---

## [12] 점수와 점검 순위 Top 10

**하는 것 / 왜:** predict 는 -1/1 만 준다. **얼마나** 이상한지는 점수가 알려 준다. 점수로 줄을 세우면 그대로 점검 순서가 된다.

```python
df["score"] = iso.score_samples(X)         # 이상 점수. 작을수록 이상!
decision = iso.decision_function(X)        # 점수에서 경계값을 뺀 것. 0 보다 작으면 이상
print("경계값:", round(iso.offset_, 3))    # offset_ = 학습해서 정해진 경계

same = np.allclose(decision, df["score"] - iso.offset_)   # 두 묶음이 (거의) 같은가
print(same)

top10 = df.sort_values("score").head(10)   # 작은 것부터 = 이상한 것부터
print(top10[FEATURES + ["label", "score"]])
print("그중 실제 이상:", top10["label"].sum())
```

**실제 화면**
```text
[12] 이상 점수와 Top 10
    점수 범위: -0.678 ~ -0.372 / 경계값 offset_: -0.511
    decision_function = score_samples - offset_ : True
    (decision_function < 0) 과 (predict == -1) 이 같은 줄: 220 / 220
        rms  spectral_centroid  zero_crossing_rate  label  score
70   0.1599             1947.0              0.0891      1 -0.678
54   0.0144             1864.1              0.1384      0 -0.639
108  0.1467             2674.4              0.1037      1 -0.625
157  0.1273             1577.0              0.0811      1 -0.614
149  0.1303             2126.7              0.1419      1 -0.611
81   0.0757             3055.9              0.1451      1 -0.609
159  0.0670             2703.1              0.1722      1 -0.601
23   0.1250             2846.4              0.0687      1 -0.599
90   0.1259             2910.5              0.1078      1 -0.598
218  0.1247             2783.3              0.0794      1 -0.584
    상위 10개 중 실제 이상(label 1): 9
```

**읽는 법**
- 점수가 경계값 -0.511 보다 작으면 이상. 220줄 전부 predict 와 일치한다. 점수와 판정은 한 뿌리.
- Top 10 중 9개가 실제 이상. 1순위 70번은 [7]의 1순위와 같다.
- 2순위 54번은 **정상** 이다. 소리가 가장 작은(0.0144) 줄. '평소와 다름' 은 맞지만 고장은 아니다. **점수는 드문 정도이지 고장 확률이 아니다.**
- 81번(톤 최대)·159번(거칠기 최대)은 rms 로는 안 걸렸는데 10위 안에 들었다.
- 용어: **score_samples** = 이상 점수(작을수록 이상). **decision_function** = 점수 - 경계값.

**비유**: 달리기 기록표다. 기록(점수)은 **작을수록** 1등. 여기서 1등은 '가장 이상한 줄' 이고, 1등부터 점검하러 간다. 다만 점수는 고장의 급한 정도가 아니라 '드문 정도' 다.

---

## [13] contamination 다이얼

**하는 것 / 왜:** contamination 을 0.05·0.10·0.18·0.25 로 바꿔 가며 무엇이 바뀌고 무엇이 그대로인지 본다.

```python
for c in (0.05, 0.10, 0.18, 0.25):
    model = IsolationForest(contamination=c, random_state=SEED)
    model.fit(X)
    picked = model.predict(X) == -1                   # 이상이라 한 줄
    new_score = model.score_samples(X)
    # array_equal = 한 칸도 빠짐없이 똑같은가
    same = np.array_equal(new_score, df["score"].to_numpy())
    print(c, picked.sum(), (picked & truth).sum(), (picked & ~truth).sum(), same)
```

**실제 화면**
```text
[13] contamination 을 바꿔 가며
    contamination   잡은 줄   맞춤   놓침   헛맞춤   점수가 0.18 때와 같나
             0.05        11     10     30        1        True
             0.10        22     14     26        8        True
             0.18        40     26     14       14        True
             0.25        55     35      5       20        True
```

**읽는 법**
- 다이얼을 올리면 놓침 30 → 5, 헛맞춤 1 → 20. [5]의 시소와 같다.
- 점수는 네 번 다 똑같다(True). contamination 은 점수가 아니라 **자르는 선만** 옮긴다. 단, random_state 를 고정했을 때.
- 현장에서는 실제 비율을 모르니 작게 시작해 결과를 보며 조정한다.

**비유**: 시험 점수는 그대로 두고 상을 '상위 5%' 에게 줄지 '상위 25%' 에게 줄지 정하는 것. 다만 시험은 볼 때마다 비율을 다시 맞추지만 contamination 은 학습할 때 한 번만 맞춘다([15]).

---

## [14] StandardScaler 를 하면 달라지나

**하는 것 / 왜:** 세 특징의 크기가 많이 다르다(rms 0.1 / 톤 2000). 범위를 맞춘 뒤 다시 돌려 결과가 바뀌는지 확인한다.

```python
scaler = StandardScaler()             # 특징마다 평균 0, 표준편차 1 로 맞추는 도구
X_scaled = scaler.fit_transform(X)    # fit = 평균·표준편차 구하기, transform = 그걸로 바꾸기

iso_scaled = IsolationForest(contamination=0.18, random_state=SEED)
iso_scaled.fit(X_scaled)
pred_scaled = iso_scaled.predict(X_scaled)
print("판정이 다른 줄:", (pred_scaled != pred).sum())   # != 는 '다르다'

gap = iso_scaled.score_samples(X_scaled) - df["score"]  # 점수 차이
print("가장 큰 차이:", gap.abs().max())
```

**실제 화면**
```text
[14] 스케일링 전과 후
    첫 줄 원본: [0.0659, 1982.7, 0.1171] -> 바꾼 뒤: [0.28, -0.27, 0.9]
    바꾼 뒤 세 열의 평균이 0 인가: True / 표준편차가 1 인가: True
    맞춤 - 원본: 26 / 스케일링 후: 26
    판정이 다른 줄: 0
    점수 차이의 최댓값: 0.0
```

**읽는 법**
- 판정이 다른 줄 0, 점수 차이 0.0. 이 표에서는 **완전히 같다**.
- 나무는 "이 특징 안에서 이 값보다 크냐" 만 묻는다. 자를 자리를 최소~최대 사이 비율로 고르니, 늘이거나 옮겨도 같은 점들이 같은 쪽으로 갈린다.
- 거리를 재는 방법에는 스케일링이 거의 필수다. 전처리는 효과를 확인하고 쓴다.
- 용어: **StandardScaler** = (값 - 평균) / 표준편차. Z-score 와 거의 같지만 기준이 정상 180줄이 아니라 넣어 준 전체다. 나누는 수도 달라(220 / pandas 는 219) pandas 로 재면 1.0023.

**비유**: 키를 cm 로 적든 m 로 적든 **줄 서는 순서** 는 같다. 나무는 순서와 비율만 보니 단위를 바꿔도 답이 같다.

---

## [15] 학습한 모델을 새 데이터에

**하는 것 / 왜:** 학습해 둔 모델로 label 없는 새 40줄을 판정한다. 실제 운영은 **한 번 학습, 여러 번 예측**.

```python
new = pd.read_csv(NEW, encoding="utf-8-sig")
X_new = new[FEATURES]                    # 학습 때와 같은 특징, 같은 순서
new_pred = iso.predict(X_new)            # fit 은 다시 하지 않는다! predict 만
new["anomaly"] = (new_pred == -1).astype(int)
new["score"] = iso.score_samples(X_new)
print(new["anomaly"].sum(), "/", len(new))
print(new.sort_values("score").head(3))  # 가장 이상한 세 줄
```

**실제 화면**
```text
[15] 새 데이터 40줄에 적용
    크기: (40, 3) / 열: ['rms', 'spectral_centroid', 'zero_crossing_rate']
    이상으로 잡힌 개수: 8 / 40 -> 20.0 %
    점수가 경계값(-0.511)보다 작은 줄: 8
       rms  spectral_centroid  zero_crossing_rate  anomaly  score
13  0.1285             2974.6              0.1216        1 -0.634
31  0.0629             3028.4              0.1203        1 -0.573
6   0.1229             2668.5              0.0964        1 -0.558
```

**읽는 법**
- 40줄 중 8줄(20.0%). 18% 를 다시 맞추는 게 아니라 학습 때 정한 선(-0.511)을 그대로 쓴다.
- label 이 없어 채점은 못 한다. 현장과 같은 상황. 교재 예상은 '약 10개' 지만 원본이 확인한 판에서는 8개.
- 1순위 13번은 rms 와 톤이 둘 다 높고, 31번은 rms 는 평범한데 톤이 높은 '숨은 이상' 모양.

**비유**: 시험을 칠 때마다 채점 기준을 바꾸면 성적을 비교할 수 없다. 새 데이터가 와도 채점 기준(학습한 선)은 그대로 둔다.

**함정**: 새 데이터로 다시 `fit` 하면 이상한 날의 데이터가 '정상' 기준이 된다. 새 데이터에는 `predict` 만.

---

## [16] Z-score 와 교차 확인 - 무엇과 비교했나

**하는 것 / 왜:** 두 방법의 판정을 한 표에 놓고, 같은 **40개** 를 고를 때 누가 더 맞히는지 본다. 개수를 맞춰야 공정하다.

```python
df["z_anom"] = df["is_anomaly"].astype(int)     # rms Z-score 판정
df["if_anom"] = df["pred_anom"]                 # IsolationForest 판정
print(pd.crosstab(df["z_anom"], df["if_anom"]))

# 한쪽만 잡은 줄의 정답을 본다
only_if = df[(df["if_anom"] == 1) & (df["z_anom"] == 0)]
print(only_if["label"].value_counts().to_dict())

# 공정한 비교: 둘 다 "가장 이상한 40줄" 을 고른다
z_cols = ["z_rms", "z_spectral_centroid", "z_zero_crossing_rate"]
max_z = df[z_cols].abs().max(axis=1)            # axis=1 = 한 줄 안에서 가장 큰 |Z|

top_if = df.nsmallest(40, "score")              # 점수가 가장 작은 40줄
top_z_index = max_z.nlargest(40).index          # |Z| 가 가장 큰 40줄의 번호
print("IsolationForest:", top_if["label"].sum())
print("세 특징 Z:", df.loc[top_z_index, "label"].sum())
```

**실제 화면**
```text
[16] Z-score 와 IsolationForest 교차 확인
if_anom    0   1
z_anom
0        175  22
1          5  18
    Z-score 만 잡은 5 줄의 label: {1: 5}
    IsolationForest 만 잡은 22 줄의 label: {0: 14, 1: 8}
      그중 label 1 은 전부 톤이 2칸 넘게 높은 줄인가: True
      label 0 중 어느 특징이 평균보다 2칸 넘게 '작은' 줄: 8
    같은 40개를 고르면 (점수가 나쁜 순으로 40개 중 실제 이상 수)
      IsolationForest            (label 안 씀) 26
      세 특징 Z, 기준 정상 180줄 (label 씀)    38
      세 특징 Z, 기준 전체 220줄 (label 안 씀) 32
    세 특징 모두 3칸 안인 이상 3 줄을 IsolationForest 가 잡았나: [0, 0, 0]
```

**읽는 법**
- 둘 다 이상인 18줄 = **강한 의심**. 한쪽만 잡은 줄 = 추가 확인 대상.
- Z 만 잡은 5줄은 전부 진짜 이상. IsolationForest 만 잡은 22줄은 진짜 8 + 헛맞춤 14. 헛맞춤 중 8줄은 '평균보다 **작은** 쪽으로 드문' 정상 줄이다. 방향 없이 드문 줄을 잡는 **버릇** 이다.
- 같은 40개: IsolationForest **26** · 세 특징 Z(정상 기준) **38** · 세 특징 Z(전체 기준, label 안 씀) **32**. 교재의 'IsolationForest 가 개선' 은 rms 하나만 본 Z 와 비교한 결과였다.
- Z(정상 기준)만 맞힌 12줄 = 숨은 이상 6 + rms 가 큰 이상 5 + 경계 137번. 거꾸로 IsolationForest 만 맞힌 줄은 없다.
- 세 특징 모두 3 이하인 이상 3줄은 IsolationForest 도 못 잡았다(0·0·0). '조합 이상을 잡는다' 는 장점은 이 표로는 확인되지 않는다.
- 성격 비교: Z-score 는 빠르고 설명이 쉽다 / IsolationForest 는 여러 특징을 한꺼번에 보고 오염을 어느 정도 견디지만 설정값 부담이 있다. 우열이 아니라 **보완**.
- 용어: **회색 지대** = 정상과 이상이 겹쳐 특징 하나에 선 하나로는 놓침과 헛맞춤을 함께 0 으로 못 만드는 구간.

**비유**: 운동회에서 한 명은 100m, 한 명은 50m 를 뛰고 "내가 더 빨랐다" 고 하면 안 된다. 출발선(같은 특징)과 거리(같은 40개)를 맞춘 뒤에 비교한다.

---

# ③ 라벨과 그림

## [17] 라벨을 붙이고 점검 목록 만들기

**하는 것 / 왜:** 모델 판정을 숫자·글자 라벨로 붙이고, 이상만 점수 순으로 모은다. 220줄이 **점검할 40줄** 로 줄어든다.

```python
df["anomaly"] = (pred == -1).astype(int)                # 숫자 라벨: 합계·교차표에
# map = 짝지은 글자로 바꾸기. 1 은 "이상", 0 은 "정상"
df["label_name"] = df["anomaly"].map({1: "이상", 0: "정상"})   # 글자 라벨: 그림·보고서에

anom_df = df[df["anomaly"] == 1]          # 이상만 남기고
anom_df = anom_df.sort_values("score")    # 가장 이상한 순으로
print("점검 대상:", len(anom_df))
print("상위 5개:", anom_df.index[:5].tolist())

# 놓친 이상: 정답은 1 인데 모델은 0
missed_if = df[(df["label"] == 1) & (df["anomaly"] == 0)]
print("놓친 줄:", len(missed_if))
```

**실제 화면**
```text
[17] 라벨 붙이기와 점검 목록
      rms  spectral_centroid  zero_crossing_rate  label  anomaly label_name  score
0  0.0659             1982.7              0.1171      0        0         정상 -0.417
6  0.0518             2367.9              0.0387      0        1         이상 -0.555
    점검 대상: 40 줄 (전체 220 줄)
    점수 순 상위 5개: [70, 54, 108, 157, 149] 번
anomaly    0   1
label
0        166  14
1         14  26
    놓친 14 줄 - rms Z 3 이하: 9 줄 / rms Z 3 넘음: 5 줄, 그중 가장 큰 rms Z 5.44
```

**읽는 법**
- 한 줄에서 특징값·판정·점수를 같이 읽는다. 6번은 거칠기가 최솟값이라 걸린 정상 줄.
- 놓친 14줄 = rms 로도 평범한 9줄(숨은 이상 8 + 경계 137번) + rms 가 큰데 놓친 5줄(Z 가 5.44 까지). 뒤의 5줄은 Z-score 라면 잡았다.
- 교차표는 [11]과 같은 표다(166·14·14·26).

**비유**: 택배 상자에 송장을 붙이는 일. 상자(데이터)만 쌓여 있으면 못 찾지만 송장(라벨·점수)이 붙으면 급한 것부터 뺄 수 있다.

**함정**: `label` 은 정답, `anomaly`·`label_name` 은 **모델의 의견** 이다. 이름이 비슷해도 다른 열이다.

---

## [18] 산점도 세 조합 + 그림 ③

**하는 것 / 왜:** 모델 라벨로 색을 나눠 두 특징씩 세 가지 산점도를 그린다. 어느 조합에서 어떤 이상이 보이는지 본다.

```python
NAMES = {"z_rms": "세기(rms)", "z_spectral_centroid": "톤", "z_zero_crossing_rate": "거칠기"}
# idxmax(axis=1) = 한 줄 안에서 가장 큰 칸의 '열 이름'
main_col = anom_df[z_cols].abs().idxmax(axis=1)
main_col = main_col.map(NAMES)                    # 열 이름을 쉬운 말로
print(main_col.value_counts().to_dict())

pairs = [("rms", "zero_crossing_rate"),           # 그릴 조합 세 가지 (가로, 세로)
         ("rms", "spectral_centroid"),
         ("spectral_centroid", "zero_crossing_rate")]
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
for ax, (x_col, y_col) in zip(axes, pairs):       # 칸과 조합을 하나씩 짝지어
    for name, color in (("정상", "tab:blue"), ("이상", "tab:red")):
        part = df[df["label_name"] == name]       # 그 무리만 골라
        ax.scatter(part[x_col], part[y_col], alpha=0.6, color=color, label=name)
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
axes[0].legend()
fig.savefig(os.path.join(OUT, "그림3_산점도_세조합.png"), dpi=110)
plt.show()
plt.close(fig)
```

**실제 화면**
```text
[18] 산점도 세 조합
    모델이 이상이라 한 40줄 - 가장 많이 벗어난 특징: {'세기(rms)': 22, '톤': 11, '거칠기': 7}
    그림 ③ 저장: outputs/18_이상탐지/그림3_산점도_세조합.png
```

**읽는 법**
- 빨간 40줄이 가장 많이 벗어난 특징: 세기 22 · 톤 11 · 거칠기 7.
- [그림 ③] rms 가 든 두 조합에서는 오른쪽에 떨어진 세기 이상이 또렷하고, 톤 x 거칠기에서는 오른쪽 위 구석에 숨은 이상이 모인다. 그 구석의 파란 점은 대부분 모델이 놓친 이상.
- 구름의 왼쪽·아래 테두리 빨간 점은 대부분 '작은 쪽으로 드문 정상 줄'([16]의 버릇).
- 투명도 `alpha` 를 낮추면 겹친 곳의 진하기(밀도)가 보인다. 범례는 0/1 이 아니라 글자 라벨로.

**비유**: 같은 물건도 앞·옆·위에서 찍은 사진이 다르다. 앞에서는 가려진 것이 옆에서는 보인다. 조합을 바꿔 그리는 것은 사진 각도를 바꾸는 일이다.

**함정**: 이 그림의 빨강은 **모델의 판정** 이다. 그림 ①·②의 빨강(정답의 이상)과 다르다.

---

## [19] 기준선 · 색 농담 · 점수 분포 + 그림 ④

**하는 것 / 왜:** 의심을 강조하는 방법 셋. ① 기준선 긋기 ② 점수로 색 농담 주기 ③ 점수 히스토그램. 기준선을 교재 방식(전체)과 원칙(정상만) 두 개로 긋고 비교한다.

```python
thr = df["rms"].mean() + 3 * df["rms"].std()                   # 교재 코드: 이상까지 섞음
thr_normal = normal["rms"].mean() + 3 * normal["rms"].std()    # 원칙: 정상만
print(round(thr, 4), (df["rms"] > thr).sum())
print(round(thr_normal, 4), (df["rms"] > thr_normal).sum())

# 줄 번호를 55 로 나눈 몫(//) = 0, 1, 2, 3 -> 네 토막
quarter = df.index // 55
print(df.groupby(quarter)["label"].sum().tolist())             # 토막마다 실제 이상 수

fig, axes = plt.subplots(1, 3, figsize=(16, 4.6))
axes[0].scatter(range(len(df)), df["rms"], s=12)               # ① 줄 순서대로
axes[0].axhline(thr, color="red", linestyle="--")              #    가로 기준선 두 개
axes[0].axhline(thr_normal, color="green", linestyle="--")
# ② c= 에 점수를 주면 점수에 따라 색이 바뀐다
sc = axes[1].scatter(df["rms"], df["zero_crossing_rate"], c=df["score"], cmap="viridis")
fig.colorbar(sc, ax=axes[1], label="이상 점수 (작을수록 이상)")  # 색과 점수를 짝지은 막대
axes[2].hist(df["score"], bins=30)                             # ③ 점수 분포
axes[2].axvline(iso.offset_, color="red", linestyle="--")      #    경계값
fig.savefig(os.path.join(OUT, "그림4_기준선_색농담.png"), dpi=110)
plt.show()
plt.close(fig)
```

**실제 화면**
```text
[19] 기준선 두 개와 점수 분포
    교재 기준선(전체 220줄): 0.1351 -> 넘는 점 5 개
    정상 기준선(정상 180줄): 0.0866 -> 넘는 점 23 개
    줄 순서 네 토막의 실제 이상 수: [6, 13, 10, 11]
    그림 ④ 저장: outputs/18_이상탐지/그림4_기준선_색농담.png
```

**읽는 법**
- 이상을 섞은 선 0.1351 은 5개, 정상만의 선 0.0866 은 23개. **정상 기준선을 쓴다.**
- 네 토막 6·13·10·11. 뒤로 몰리지 않았다. 교재의 '후반 의심 구간' 은 이 표에서 안 보인다. 시각 열이 없으니 줄 순서를 시간으로 읽지 않는다.
- [그림 ④] 가운데: 진한 보라(점수가 작음 = 이상)가 오른쪽 무리와 테두리에, 노랑이 한가운데. 왼쪽 위 끝 진한 점이 54번.
- [그림 ④] 오른쪽: 높은 봉우리와 이상 쪽으로 긴 꼬리. 점선(-0.511) 근처에 빈틈이 없다 = 회색 지대.
- 용어: **cmap** = 색 지도. viridis 는 작은 값 보라, 큰 값 노랑.

**비유**: 놀이공원의 "키 120cm 이상" 선이다. 선 하나만 그어 두면 누가 넘는지 한눈에 보인다. 그런데 그 선을 거인 몇 명까지 섞어 정하면 너무 높아져서 거의 아무도 못 넘는다(넘는 점 5개).

---

## [20] 정비 판단과 미니 리포트 + 그림 ⑤

**하는 것 / 왜:** 리포트 한 장에 넷을 담는다: **① 한 줄 요약 ② 그림 ③ 우선순위 표 ④ 한계 한 줄**. 탐지는 끝이 아니라 점검의 출발점이다.

```python
top5 = anom_df.head(5)
first = top5.index[0]                         # 1순위 줄 번호
print(f"요약: 전체 {len(df)}줄 중 이상 {len(anom_df)}줄, 1순위는 {first}번 - 점검 권유")

# enumerate(..., start=1) = 1 부터 번호를 붙여 준다
for rank, (i, row) in enumerate(top5.iterrows(), start=1):
    z_values = row[z_cols].astype(float)      # 그 줄의 Z 세 개
    key = z_values.abs().idxmax()             # 가장 많이 벗어난 특징의 열 이름
    way = "높음" if row[key] > 0 else "낮음"
    print(f"{rank}. {i}번 {NAMES[key]} {way} (|Z| {abs(row[key]):.1f}) 점수 {row['score']:.3f}")

fig, ax = plt.subplots(figsize=(8, 5.5))
for name, color in (("정상", "tab:blue"), ("이상", "tab:red")):
    part = df[df["label_name"] == name]
    ax.scatter(part["rms"], part["zero_crossing_rate"], alpha=0.6, color=color, label=name)
ax.axvline(thr_normal, color="green", linestyle="--")
for i in top5.index:                          # annotate = 그 자리에 글자 쓰기
    ax.annotate(str(i), (df.loc[i, "rms"], df.loc[i, "zero_crossing_rate"]))
ax.legend()
fig.savefig(os.path.join(OUT, "그림5_리포트.png"), dpi=150, bbox_inches="tight")  # 저장 먼저!
plt.show()
plt.close(fig)
```

**실제 화면**
```text
[20] 미니 리포트
    요약: 전체 220줄 중 이상 40줄, 1순위는 70번 - 점검 권유
    점검 우선순위 TOP 5
      1. 70번  세기(rms) 높음 (|Z| 9.0)  점수 -0.678  label 1
      2. 54번  세기(rms) 낮음 (|Z| 2.9)  점수 -0.639  label 0
      3. 108번  세기(rms) 높음 (|Z| 7.9)  점수 -0.625  label 1
      4. 157번  세기(rms) 높음 (|Z| 6.3)  점수 -0.614  label 1
      5. 149번  세기(rms) 높음 (|Z| 6.6)  점수 -0.611  label 1
    한계: 모델이 놓칠 수 있어 사람 점검을 같이 합니다. 채점은 label 이 있는 이 표에서만 됩니다
    교재 예시 번호 [70, 142, 203, 58, 185] -> 점수 순위 [1, 38, 88, 118, 138] / label [1, 0, 0, 0, 0]
    그림 ⑤ 저장: outputs/18_이상탐지/그림5_리포트.png
```

**읽는 법**
- 요약·TOP 5·한계·그림, 넷이 다 있다. 주요 특징과 방향은 손으로 쓰지 않고 **계산** 했다.
- 1·3·4·5순위는 소리가 커진 줄, 2순위 54번만 작은 줄이고 정상이다.
- 교재 리포트 예시 번호(70·142·203·58·185)는 70 말고 넷이 정상 줄(점수 순위 38·88·118·138)이다. 모양만 참고한다.
- 네 단계: **탐지 → 해석 → 우선순위 → 점검**. 우선순위는 점수에서 출발해 설비 중요도·추세를 보고 사람이 보정한다.
- 용어: **dpi** = 그림 해상도. **bbox_inches="tight"** = 바깥 여백을 잘라 글자가 안 잘리게.

**비유**: 선생님께 드리는 관찰 일지다. "오늘 요약 한 줄, 사진 한 장, 먼저 볼 친구 다섯, 그리고 제가 못 본 것도 있어요". 마지막 한 줄(한계)이 있어야 믿을 만한 일지다.

**함정**: `savefig` 는 `show` 보다 **먼저**. 순서가 바뀌면 빈 그림이 저장될 수 있다.

---

## [21] 정리 - 외울 것 여섯을 숫자로

**하는 것 / 왜:** 외울 것 여섯을 앞에서 계산한 숫자로 다시 확인한다.

```python
# 앞에서 만든 변수를 다시 꺼내 찍기만 한다
print("① 정상 기준선", round(thr_normal, 4), "/ 전체 기준선", round(thr, 4))
print("② 임계값 3 은", df["is_anomaly"].sum(), "줄, 2 는", (df["z_abs"] > 2).sum(), "줄")
print("③ rms 하나는", len(missed), "개 놓침, 세 특징이면 맞춤", (is_any & truth).sum())
print("④ IsolationForest", df["anomaly"].sum(), "줄 중 맞춤", hit)
print("⑤ 같은 40개:", top_if["label"].sum(), "대", df.loc[top_z_index, "label"].sum())
print("⑥ 2순위", anom_df.index[1], "번의 정답:", anom_df["label"].iloc[1])   # 0 = 정상
```

**실제 화면**
```text
[21] 정리
    ① 기준선은 정상만으로    rms 기준선 정상 0.0866 / 전체 0.1351 -> 넘는 점 23 대 5
    ② 임계값은 다이얼        임계값 3 은 23 줄 · 2 는 36 줄
    ③ 한 특징의 한계         rms 하나는 이상 17 개를 놓침 · 세 특징이면 맞춤 37
    ④ IsolationForest        label 없이 40 줄 중 맞춤 26 · -1 이 이상 · 점수는 작을수록 이상
    ⑤ 같은 조건에서 비교     40개씩 - IsolationForest 26 · 세 특징 Z 38
    ⑥ 이상은 고장이 아니다  2순위 54 번은 label 0 (소리가 가장 작은 줄)
```

**읽는 법**
- ① **기준선은 정상만으로** - 이상이 섞이면 선이 높아져 이상이 숨는다.
- ② **임계값은 다이얼** - 낮추면 놓침이 줄고 헛맞춤이 는다.
- ③ **한 특징의 한계** - 특징을 늘리면 대부분 잡힌다.
- ④ **IsolationForest** - -1 이 이상, 점수는 작을수록 이상, contamination 은 선만 옮긴다.
- ⑤ **같은 조건에서 비교** - 이 표에서는 세 특징 Z 가 더 맞혔다. 다른 표에서는 다를 수 있다.
- ⑥ **이상은 고장이 아니다** - '평소와 다름' 이라 '점검 권유' 로 전한다.
- 다음 19 단원은 RUL 로 정답을 직접 만들어 랜덤 포레스트를 학습시킨다(지도학습).

**비유**: 여행 가방을 닫기 전 체크리스트다. 여섯 개를 손가락으로 꼽아 보고, 안 떠오르는 번호가 있으면 그 섹션만 다시 편다.

---

# 맨 끝 정리

## 핵심 문법 표

| 문법 | 뜻 | 이 단원 예 |
|---|---|---|
| `s.between(a, b)` | a 이상 b 이하인가 | 정상 범위 안 15줄 |
| `(df[f] - normal[f].mean()) / normal[f].std()` | 정상 기준 Z | 최대 9.01 |
| `s.idxmax()` | 최댓값의 줄 번호 | 70 |
| `is_any = is_any \| over` | 하나라도 넘으면(OR) | 39줄 |
| `.any(axis=1)` | 한 줄 안에 True 가 있나 | 14줄 |
| `for i, row in df.iterrows()` | 한 줄씩 꺼내기 | 정비 문장 |
| `IsolationForest(contamination=0.18, random_state=42)` | 모델 만들기 | 나무 100그루 |
| `iso.fit(X)` | 학습 (정답 없이) | 220줄 3열 |
| `iso.predict(X)` | -1 이상 / 1 정상 | 40줄이 -1 |
| `(pred == -1).astype(int)` | 이상 1 / 정상 0 으로 | pred_anom 열 |
| `iso.score_samples(X)` | 점수, 작을수록 이상 | -0.678 ~ -0.372 |
| `iso.offset_` | 점수 경계값 | -0.511 |
| `iso.decision_function(X)` | 점수 - 경계값 (0 미만이 이상) | 220/220 일치 |
| `StandardScaler().fit_transform(X)` | 평균 0·표준편차 1 로 | 결과 같음 |
| `df.nsmallest(40, "score")` | 작은 순 40줄 | 공정 비교 |
| `s.map({1: "이상", 0: "정상"})` | 값을 글자로 | label_name 열 |
| `df.idxmax(axis=1)` | 줄마다 가장 큰 칸의 열 이름 | 주요 특징 |
| `scatter(c=점수, cmap=)` + `colorbar` | 점수로 색 농담 | 그림 ④ |

## 함정 모음 (한 줄씩)
- -1/1 을 안 바꾸고 채점 → 에러 없이 전부 뒤집힌다(이상 180개).
- 점수를 큰 순으로 정렬 → 가장 **정상** 인 줄이 나온다. 작을수록 이상.
- contamination 을 올리면 '실력' 이 좋아진다? → 선만 옮긴다. 점수는 그대로.
- 새 데이터에 다시 fit → 기준이 흐트러진다. predict 만.
- 새 데이터에서도 18% 가 나올 것이다? → 학습 때 정한 선을 쓰니 20.0% 가 나왔다.
- 이상까지 섞어 기준선 긋기 → 0.1351. 정상만이면 0.0866.
- 절댓값을 빼먹기 → 작은 쪽으로 튄 이상을 못 잡는다.
- 정답 `label` 과 모델 의견 `anomaly` 섞기.
- 점수를 고장 확률로 읽기 → 2순위 54번은 정상이었다. 드문 정도일 뿐.
- 비교 상대를 안 맞추고 "더 좋다" 고 하기 → 특징 수와 고르는 개수를 맞춘다.
- 줄 순서를 시간 순서로 읽기 → 시각 열이 없다.
- `show` 다음에 `savefig` → 빈 그림.
- "고장입니다" 라고 쓰기 → "점검을 권합니다".

## 30초 복습 OX 퀴즈

1. 기준선은 정상 데이터만으로 세우는 것이 좋다. ( O / X )
2. 임계값을 3 에서 2 로 낮추면 놓침이 늘어난다. ( O / X )
3. OR 결합은 세 특징이 모두 넘어야 이상이다. ( O / X )
4. 무리에서 떨어진 점은 몇 번만 잘라도 혼자 남는다. ( O / X )
5. IsolationForest 를 학습할 때 label 을 꼭 넣어야 한다. ( O / X )
6. predict 결과에서 -1 이 이상이다. ( O / X )
7. score_samples 는 클수록 이상하다. ( O / X )
8. contamination 을 바꿔도 점수는 그대로다(random_state 고정). ( O / X )
9. 새 데이터가 오면 매번 다시 fit 해야 한다. ( O / X )
10. 이 표에서는 스케일링 전후 판정이 똑같았다. ( O / X )
11. 같은 40개를 고르면 IsolationForest 가 세 특징 Z 보다 잘 맞혔다. ( O / X )
12. 이상탐지 결과는 "점검 권유" 로 전하는 것이 맞다. ( O / X )

### OX 정답

1. O
2. X - 놓침은 줄고 헛맞춤이 는다 (23줄에서 36줄로)
3. X - 하나라도 넘으면 이상이다
4. O
5. X - 비지도라 특징만 넣는다
6. O
7. X - 작을수록 이상하다
8. O
9. X - 한 번 학습하고 predict 만 다시 한다
10. O
11. X - 26 대 38 로 세 특징 Z 가 더 맞혔다
12. O
