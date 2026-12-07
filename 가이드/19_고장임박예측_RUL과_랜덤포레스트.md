# 19 고장 임박 예측 - RUL과 랜덤 포레스트 (교재 27단원)

원본: `19_고장임박예측_RUL과_랜덤포레스트.py` (약 1,240줄) / 이 가이드는 원본 섹션 [1]~[18]을 **같은 순서로 전부** 담았다.

> 출력 표기: "실제 화면"은 원본의 `[실제 화면]` 상자에서 옮긴 것이다. 원본 코드를 이 컴퓨터(윈도우, pandas 3.1.2, scikit-learn 1.9.1)에서 다시 돌려 확인했다. **랜덤 포레스트 숫자는 컴퓨터에 따라 한두 개 다르게 나온다** - 이 컴퓨터에서는 [13]·[14] 의 두 줄이 달랐다(예: 평가 엔진 5~8 정확도 93.2 % -> 92.9 %). 틀린 것이 아니다. 코드는 따라 치기 쉽게 나누고 안내용 print 는 줄였으므로, 화면에 코드에 없는 줄이 더 보일 수 있다.

---

## 머리말

### 이 단원에서 배우는 것
- **정답을 직접 만든다.** 표에는 '남은 수명(RUL)' 숫자만 있다. RUL 이 30 이하면 1(곧 고장), 아니면 0(괜찮음).
- **나무 100그루의 다수결**로 맞힌다. 이것이 랜덤 포레스트다.
- 여섯 단계: ① 불러오기 [1]~[4] → ② 라벨 만들기 [5]~[7] → ③ X 와 y 가르기 [8] → ④ 나누기 [9] → ⑤ 학습 [10]·[11] → ⑥ 예측·해석 [12]~[18]

### 앞 단원에서 뭐가 불편했나
- 17 에서는 나무 한 그루가 질문 하나로 선을 그었다. 질문 하나로는 복잡한 고장을 못 가른다.
- 18 의 이상탐지는 '평소와 다르다' 까지만 말한다. 현장은 '**곧 고장 나나?**' 를 알고 싶다.

### 기억할 문장
> **"점수를 보면 먼저 물어라 - 아무것도 안 해도 몇 점인가?"**
> 이 표는 '전부 0(괜찮음)' 이라고만 답해도 82.8 % 를 맞힌다. 이것이 공짜 점수다.

### 쓰는 데이터
| 파일 | 크기 | 설명 |
|---|---|---|
| `data/27_cmapss_fd001_sample.csv` | 3614줄 9열 | 항공기 엔진 20대. unit_id(엔진 번호)·cycle(운전 회차)·센서 6개·RUL |
| `data/27_mimii_features_sample.csv` | 1000줄 4열 | 설비 소리를 숫자 셋으로 요약. [17] 에서만 |

- 12~16 단원의 엔진 표와 이름이 비슷하지만 **다른 표**다. 앞 단원 숫자와 비교하지 않는다.
- 단위와 센서 이름표는 파일에 없다. '기록된 숫자' 로만 본다.
- 만드는 그림 3개: 엔진 1 의 RUL 과 sensor_7([3]), 임계값별 라벨([7]), 센서 중요도([15]).

### 준비 코드
```python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier              # 아무것도 안 배우는 모델 (공짜 점수 재기)
from sklearn.ensemble import RandomForestClassifier    # 오늘의 주인공. 나무 여러 그루의 다수결
from sklearn.metrics import accuracy_score             # 정확도 = 맞힌 개수 / 전체 개수
from sklearn.model_selection import train_test_split   # 학습용·평가용 나누기
from sklearn.tree import DecisionTreeClassifier, export_text   # 나무 한 그루와 그 속 보기

CMAPSS = dp("27_cmapss_fd001_sample.csv")    # 엔진 표 (dp 는 data 폴더를 찾아 주는 도우미)
MIMII = dp("27_mimii_features_sample.csv")   # 소리 표 ([17] 에서만)
```

---

# ① 불러오기 - 엔진의 일생 보기

## [1] 표를 열고 첫 모습 보기

**하는 것 / 왜:** 표의 크기·열·앞뒤 줄을 본다. 특히 **정답 열(failure_soon)이 있는지** 확인한다. 없으면 우리가 만들어야 하기 때문이다.

```python
df = pd.read_csv(CMAPSS)
print(df.shape)                             # (줄 수, 열 수)
print(df.columns.tolist())                  # 열 이름 목록
print(df.head(3).to_string())               # 앞 3줄. to_string 은 표가 접히지 않게 한다
print(df.tail(3).to_string())               # 뒤 3줄
print(df["unit_id"].nunique())              # 엔진 번호가 몇 종류? = 엔진 대수
print("failure_soon" in df.columns)         # 이 이름의 열이 있나? True / False

engine1 = df[df["unit_id"] == 1]            # 엔진 1 의 줄만 고르고
print(engine1["cycle"].max())               # 가장 큰 cycle = 마지막 운전 회차
```

**실제 화면**

```text
[1] 표를 열고 첫 모습을 봅니다
    크기(행, 열): (3614, 9)
    열 이름: ['unit_id', 'cycle', 'sensor_2', 'sensor_3', 'sensor_4', 'sensor_7', 'sensor_11', 'sensor_15', 'RUL']
   unit_id  cycle  sensor_2  sensor_3  sensor_4  sensor_7  sensor_11  sensor_15  RUL
0        1      1   641.533  1588.007  1405.656   553.023     46.875      8.405  146
1        1      2   641.861  1584.947  1394.917   554.436     47.396      8.403  145
2        1      3   642.513  1586.896  1394.908   554.178     46.963      8.436  144
      unit_id  cycle  sensor_2  sensor_3  sensor_4  sensor_7  sensor_11  sensor_15  RUL
3611       20    177   643.936  1599.696  1423.106   551.428     48.458      8.570    2
3612       20    178   644.133  1591.473  1422.361   551.418     48.173      8.611    1
3613       20    179   643.577  1591.796  1424.141   551.387     47.721      8.594    0
    엔진 대수: 20 대
    failure_soon 열이 있나: False
    엔진 1 의 마지막 cycle: 147
```

**읽는 법**

- 3614줄 9열. 엔진 20대가 위아래로 이어 붙어 있다. 한 줄 = **엔진 한 대의 한 운전 시점**.
- 아래로 갈수록 RUL 이 줄어 0 이 된다. 고장에 가까워진다는 뜻.
- failure_soon 열은 없다(False). [5] 에서 직접 만든다.
- 열은 세 묶음: 식별(unit_id·cycle) / 관찰(sensor_) / 결과(RUL).
- 용어: **cycle(사이클)** = 설비가 한 번 작동한 운전 주기. 시간 대신 회차로 센다.

**비유**: 엔진 표는 학생 20명의 일기장을 한 권으로 묶은 것이다. unit_id 가 이름, cycle 이 몇 번째 날, 한 줄이 하루치 일기다.

**함정**: .py 파일에서 `df.head()` 만 쓰면 아무것도 안 찍힌다. `print(...)` 로 감싼다.

---

## [2] 빈 칸과 센서 값의 크기

**하는 것 / 왜:** 빈 칸이 있으면 먼저 처리해야 한다. 센서마다 값 크기가 얼마나 다른지도 본다.

```python
empty_count = df.isna().sum()               # 열마다 빈 칸 수
print((empty_count == 0).all())             # 전부 0 인가? (.all 은 '모두 참인가')
print(df["sensor_2"].describe().to_string())                         # 센서 하나의 기초 통계
print(df[["sensor_2", "sensor_4", "sensor_11"]].mean().to_string())  # 센서 셋의 평균
print(df["RUL"].min(), "~", df["RUL"].max())
```

**실제 화면**

```text
[2] 빈 칸과 센서 값의 크기
    열마다 빈 칸 수가 전부 0 인가: True
    sensor_2 하나의 기초 통계
count    3614.000000
mean      642.716319
std         0.716776
min       640.384000
25%       642.179250
50%       642.688000
75%       643.237000
max       645.006000
    센서 셋의 평균
sensor_2      642.716319
sensor_4     1408.919402
sensor_11      47.559457
    RUL 범위: 0 ~ 214
```

**읽는 법**

- 빈 칸 0. 채우기 없이 바로 간다.
- 평균이 642.7 · 1408.9 · 47.6 으로 제각각이다. 랜덤 포레스트는 크기를 안 맞추고 그대로 써도 된다(이유는 [10]).
- RUL 0 은 '바로 이 사이클에 고장' 이라는 뜻.

**비유**: 키(cm)와 몸무게(kg)와 시력은 숫자 크기가 다르다. '키 160 이 시력 1.0 보다 크다' 는 말은 뜻이 없다. 각자 기준으로만 본다.

---

## [3] 엔진 하나의 일생 + 그림 ①

**하는 것 / 왜:** 엔진 1 만 골라 시작부터 고장까지 따라간다. RUL 이 정말 '마지막 cycle - 지금 cycle' 인지 검산한다.

```python
unit1 = df[df["unit_id"] == 1]                        # 엔진 1 의 줄만

# 이 줄을 왼쪽부터 읽으면
#   엔진별로 묶고(groupby) -> cycle 을 꺼내 -> 최댓값을 줄마다 다시 붙인다(transform)
last_cycle = df.groupby("unit_id")["cycle"].transform("max")

my_rul = last_cycle - df["cycle"]                     # 남은 수명 = 마지막 - 지금
print((df["RUL"] == my_rul).all())                    # 3614줄 전부 같은가?

fig, axes = plt.subplots(2, 1, sharex=True)           # 위아래 두 칸, 가로축은 같이 쓴다
axes[0].plot(unit1["cycle"], unit1["RUL"])            # 위 칸: 남은 수명
axes[1].plot(unit1["cycle"], unit1["sensor_7"])       # 아래 칸: 센서 값
plt.show()                                            # 창을 닫아야 다음으로 넘어간다
```

**실제 화면**

```text
[3] 엔진 하나의 일생
    엔진 1 의 크기: (147, 9) -> 줄 수 = 이 엔진이 산 사이클 수
   cycle  RUL
0      1  146
1      2  145
2      3  144
     cycle  RUL
144    145    2
145    146    1
146    147    0
    3614줄 전부 RUL == 마지막 cycle - cycle 인가: True
    그림 저장: outputs/19_고장임박예측/그림1_엔진1_RUL과_센서.png
```

**읽는 법**

- 147줄 = 147 사이클을 살았다. RUL 은 146 에서 0 까지 하나씩 준다.
- 검산 True. 엔진 20대 모두 같은 규칙이다.
- 그림: RUL 은 반듯한 직선, sensor_7 은 흔들리면서 내려간다. 센서 하나로 '언제부터 위험' 을 정하기 어렵다. 그래서 여러 센서를 같이 본다.
- 용어: **RUL(Remaining Useful Life)** = 고장까지 남은 수명. 여기서는 사이클 수. `RUL = 마지막 cycle - 지금 cycle`
- 용어: **사후보전** = 고장 난 뒤 고침(갑자기 멈춤). **예방보전** = 달력대로 교체(멀쩡한 부품도 바꿈). **예지보전(PdM)** = 데이터로 고장 시점을 내다봄. 이 단원의 주제.

**비유**: RUL 은 휴대폰 배터리의 남은 %다. 쓰면(cycle 이 늘면) 남은 양이 준다. 다른 점: 배터리는 화면에 남은 양이 보이지만, 돌아가는 엔진의 RUL 은 고장 난 뒤에야 안다.

---

## [4] 엔진끼리는 cycle 로 비교할 수 없다

**하는 것 / 왜:** 엔진마다 수명이 다르다는 걸 확인한다. 그러면 'cycle 몇 이상이면 위험' 이라는 규칙을 쓸 수 없다.

```python
life = df.groupby("unit_id")["cycle"].max()      # 엔진마다 마지막 cycle = 수명
life_sorted = life.sort_values(kind="stable")    # 작은 순. stable 은 동점이면 원래 순서 유지
print(life_sorted.head(3).to_dict())             # 가장 일찍 고장 난 셋
print(life_sorted.tail(3).to_dict())             # 가장 오래 버틴 셋

is_engine1 = df["unit_id"] == 1
is_engine2 = df["unit_id"] == 2
is_cycle50 = df["cycle"] == 50
print(df[is_engine1 & is_cycle50][["unit_id", "cycle", "RUL"]].to_string())   # 둘 다 참인 줄
print(df[is_engine2 & is_cycle50][["unit_id", "cycle", "RUL"]].to_string())
```

**실제 화면**

```text
[4] 엔진끼리는 cycle 로 비교할 수 없습니다
    가장 일찍 고장 난 셋: {1: 147, 12: 149, 9: 161}
    가장 오래 버틴 셋:   {4: 205, 19: 205, 16: 215}
    수명 범위: 147 ~ 215 / 가운데값: 177.0
    unit_id  cycle  RUL
49        1     50   97
     unit_id  cycle  RUL
196        2     50  152
```

**읽는 법**

- 수명은 147 ~ 215. 같은 cycle 50 인데 엔진 1 은 RUL 97, 엔진 2 는 152.
- 그래서 cycle 이 아니라 **센서**를 봐야 한다.
- 교재의 '130 cycle, 250 cycle 에 고장' 은 예시 숫자다.

**비유**: 사람이 똑같이 50살이어도 건강은 다르다. 나이(cycle)가 아니라 건강검진 수치(센서)를 봐야 한다.

**함정**: 조건을 한 줄에 쓸 때 괄호를 빼면 `&` 가 먼저 계산되어 ValueError 가 난다. `(조건1) & (조건2)`.

---

# ② 라벨 - 정답을 직접 만든다

## [5] RUL 을 0/1 로 접기 - failure_soon

**하는 것 / 왜:** '몇 사이클 남았나'(숫자)를 '곧 고장인가'(예/아니오)로 바꾼다. 예/아니오는 바로 행동으로 옮길 수 있다.

```python
demo = pd.DataFrame({"RUL": [150, 45, 30, 8]})   # 작은 예로 먼저 연습
is_soon = demo["RUL"] <= 30                      # 30 이하인가? 줄마다 True / False
demo["failure_soon"] = is_soon.astype(int)       # True 는 1, False 는 0 으로 바꾼다

df["failure_soon"] = (df["RUL"] <= 30).astype(int)   # 진짜 표에도 똑같이

near = df["RUL"].between(28, 32)                 # 28 이상 32 이하 (양 끝 포함)
print(df.loc[(df["unit_id"] == 1) & near, ["cycle", "RUL", "failure_soon"]].to_string())
```

**실제 화면**

```text
[5] RUL 을 0/1 로 접습니다
    작은 예 - 넉넉함·여유·경계·임박
 RUL  failure_soon
 150             0
  45             0
  30             1
   8             1
    엔진 1 의 경계 근처
     cycle  RUL  failure_soon
114    115   32             0
115    116   31             0
116    117   30             1
117    118   29             1
118    119   28             1
    RUL 이 정확히 30 인 줄 (앞 다섯)
     RUL  failure_soon
116   30             1
318   30             1
515   30             1
720   30             1
918   30             1
```

**읽는 법**

- 150·45 는 0, 30·8 은 1. 경계값 **30 은 1 쪽**이다('이하').
- 엔진 1 은 RUL 31 까지 0, 30 부터 1. RUL 이 정확히 30 인 줄은 엔진마다 하나씩이고 전부 1.
- 용어: **회귀** = 이어지는 숫자를 맞히기("47 사이클 남음"). **분류** = 정해진 갈래를 고르기("곧 고장 / 괜찮음"). 이 단원은 분류, 회귀는 21 단원.
- 용어: **이진 분류** = 갈래가 둘인 분류. 찾고 싶은 쪽(곧 고장)을 1 로 둔다.
- 용어: **임계값(threshold)** = 0 과 1 을 가르는 경계 숫자. 데이터가 아니라 **사람이 정한다**.
- 용어: **파생 라벨** = 원래 있던 열에서 규칙으로 만든 새 정답.

**비유**: 시험 합격선이다. 60점 이상이면 합격(1). 합격선을 70 으로 올리면 같은 답안지인데 합격자가 준다. 다른 점: 점수는 채점하면 바로 알지만 RUL 은 고장 난 뒤에야 안다. 그래서 모델은 센서를 보고 맞혀야 한다.

---

## [6] 클래스 불균형 - 0 이 훨씬 많다

**하는 것 / 왜:** 0 과 1 이 몇 개씩인지 센다. 한쪽이 훨씬 많으면 정확도가 우리를 속인다.

```python
counts = df["failure_soon"].value_counts()       # 값마다 개수
print(counts.to_string())
print(df["failure_soon"].value_counts(normalize=True).round(4).to_string())   # 개수 대신 비율

free_score = counts[0] / len(df) * 100           # '전부 0' 이라고 찍었을 때 맞는 %
print(round(free_score, 1), "%")
```

**실제 화면**

```text
[6] 클래스 불균형
failure_soon
0    2994
1     620
failure_soon
0    0.8284
1    0.1716
    '전부 0' 이라고만 답해도 맞는 비율: 82.8 %
```

**읽는 법**

- 0 이 2994줄, 1 이 620줄(17.16 %). 엔진은 일생 대부분 멀쩡하다가 끝에서만 위험하기 때문.
- 아무것도 안 보고 '전부 0' 이라 해도 **82.8 %**. 교재의 '95 %' 는 예시 숫자다.
- 용어: **클래스(class)** = 분류의 갈래. 여기서는 0 과 1.
- 용어: **클래스 불균형** = 한쪽 갈래가 훨씬 많은 상태.

**비유**: 사막의 예보관이 매일 "맑음" 만 외쳐도 정확도가 높다. 하지만 정작 비 오는 날은 하나도 못 맞힌다.

---

## [7] 임계값을 바꾸면 라벨이 바뀐다 + 그림 ②

**하는 것 / 왜:** 30 은 정답이 아니라 선택이다. 20·30·50 으로 바꾸면 1 의 개수가 어떻게 변하는지 본다.

```python
for th in [20, 30, 50]:
    ones = int((df["RUL"] <= th).sum())          # True 를 1 로 세어 더하면 개수
    zeros = len(df) - ones
    free = round(zeros / len(df) * 100, 1)       # '전부 0' 의 공짜 점수

    danger = df[df["RUL"] <= th]                 # 1 이 되는 줄만
    per_engine = danger.groupby("unit_id").size().unique().tolist()   # 엔진별 줄 수의 종류
    print("임계값", th, "-> 1 이", ones, "줄 / 엔진마다", per_engine, "/ 전부 0 이면", free, "%")
```

**실제 화면**

```text
[7] 임계값을 바꾸면 라벨이 바뀝니다
    임계값 20 -> 1 이 420 줄 / 엔진마다 [21] 줄 / '전부 0' 이면 88.4 %
    임계값 30 -> 1 이 620 줄 / 엔진마다 [31] 줄 / '전부 0' 이면 82.8 %
    임계값 50 -> 1 이 1020 줄 / 엔진마다 [51] 줄 / '전부 0' 이면 71.8 %
    그림 저장: outputs/19_고장임박예측/그림2_임계값별_라벨.png
```

**읽는 법**

- 임계값이 커질수록 1 이 는다: 420 → 620 → 1020.
- 엔진마다 정확히 '임계값 + 1' 줄(RUL 0 도 세니까). 20대 x 31줄 = 620.
- 공짜 점수도 88.4 → 82.8 → 71.8 % 로 움직인다. 모델이 넘어야 할 기준선이 바뀐다.
- 높은 임계값(50) = 일찍·자주 경고, 헛걸음이 는다. 낮은 임계값(20) = 임박한 것만, 놓칠 위험이 커진다.
- 정하는 건 현장이다. 부품이 오는 데 2주 걸리면 적어도 2주 전에는 경고해야 한다.

**비유**: 알람을 몇 분 전에 맞출까. 1시간 전이면 지각은 없지만 잠을 손해 보고, 5분 전이면 푹 자지만 지각하기 쉽다.

---

# ③ X 와 y / ④ 나누기

## [8] 누수 체험, 그리고 X 와 y

**하는 것 / 왜:** 모델에게 줄 문제지(X)와 정답지(y)를 가른다. **RUL 을 X 에 넣으면 안 되는 이유**를 눈으로 본다.

```python
recalc = (df["RUL"] <= 30).astype(int)                   # RUL 만 가지고 정답을 다시 만들면
print((recalc == df["failure_soon"]).all())              # 전부 같다 -> 넣으면 베끼는 것

features = ["sensor_2", "sensor_3", "sensor_4", "sensor_7", "sensor_11", "sensor_15"]
X = df[features]                  # 문제지: 센서 6열. 표라서 대문자 X
y = df["failure_soon"]            # 정답지: 한 열이라서 소문자 y
print(X.shape, y.shape)           # 줄 수가 같아야 짝이 맞는다
```

**실제 화면**

```text
[8] 누수 체험, 그리고 X 와 y
    RUL 만으로 되살린 라벨이 3614줄 전부 같은가: True
   sensor_2  sensor_3  sensor_4  sensor_7  sensor_11  sensor_15
0   641.533  1588.007  1405.656   553.023     46.875      8.405
1   641.861  1584.947  1394.917   554.436     47.396      8.403
2   642.513  1586.896  1394.908   554.178     46.963      8.436
    y 앞 세 줄: [0, 0, 0]
    X 크기: (3614, 6) / y 크기: (3614,)
    X 에 RUL·unit_id·cycle 이 들어 있나: [False, False, False]
```

**읽는 법**

- True: RUL 하나로 정답이 100 % 되살아난다. 시험지에 답을 적어 준 셈이다.
- 빼는 열 셋: unit_id(이름표일 뿐) / cycle(엔진마다 뜻이 다름 [4]) / RUL(정답의 재료).
- 용어: **정답 누수(leakage)** = 정답 정보가 입력에 섞여 드는 것.
- 용어: X = 피처(feature, 특징), y = 라벨·타깃(target, 정답). 같은 말이다.

**비유**: 문제지 뒷면에 정답지를 붙여 놓고 시험을 보면 100점이 나온다. 그 100점은 실력이 아니다. 실전(새 엔진)에는 정답지가 없다.

---

## [9] 학습용과 평가용으로 나누기

**하는 것 / 왜:** 배운 문제로 시험 보면 외운 점수가 나온다. 20 % 를 떼어 두었다가 마지막에 한 번만 시험 본다.

```python
# 돌려받는 순서: 문제지 학습용, 문제지 평가용, 정답지 학습용, 정답지 평가용
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,        # 20 % 를 평가용으로
    random_state=42,      # 섞는 방법 고정. 42 에 특별한 뜻은 없다
    stratify=y,           # 0 과 1 의 비율을 양쪽에 거의 같게
)
print(X_train.shape, X_test.shape)
print(y_train.value_counts(normalize=True).round(4).to_dict())   # 학습용 비율
print(y_test.value_counts(normalize=True).round(4).to_dict())    # 평가용 비율

test_units = df.loc[X_test.index, "unit_id"]     # 평가용 줄 번호로 엔진 번호를 다시 찾기
print(test_units.nunique(), "대")                # 평가용 줄이 엔진 몇 대에서 왔나
```

**실제 화면**

```text
[9] 학습용과 평가용으로 나눕니다
    test_size=0.2 -> X_train: (2891, 6)  X_test: (723, 6)
    학습용 비율: {0: 0.8284, 1: 0.1716}
    평가용 비율: {0: 0.8285, 1: 0.1715}
    test_size=0.3 -> X_tr: (2529, 6)  X_te: (1085, 6)
    평가용 줄이 온 엔진 수: 20 대 / 학습용 줄이 온 엔진 수: 20 대
```

**읽는 법**

- 2891줄로 배우고 723줄로 시험 본다(722.8 을 올림). 1 의 비율이 0.1716 / 0.1715 로 거의 같다 - stratify 덕분.
- test_size 를 0.3 으로 하면 평가용이 1085줄로 는다.
- 엔진 20대가 **양쪽에 다** 있다. 같은 엔진의 사이클들이 양쪽으로 흩어졌다. 이게 괜찮은지는 [14] 에서 잰다.

**비유**: 문제집을 낱장으로 뜯어 섞은 뒤 80장으로 공부하고 20장으로 시험 본다. 그런데 앞뒤 문제가 이어져 있으면 바로 앞 번호를 풀어 본 셈이라 점수가 부풀 수 있다. 진짜 실력은 단원(엔진)째로 떼어 시험에 내야 안다.

**함정**: 받는 순서 `X_train, X_test, y_train, y_test` 를 틀리면 대개 ValueError 로 멈추지만, 학습용과 평가용을 통째로 바꿔 받으면 **에러 없이 틀린다**.

---

# ⑤ 학습 - 나무 한 그루에서 숲으로

## [10] 결정 트리 - 스무고개로 판단

**하는 것 / 왜:** 질문을 두 단계만 하는 작은 나무를 키워 속을 들여다본다. 숲은 이 나무를 100그루 모은 것이다.

```python
small_tree = DecisionTreeClassifier(max_depth=2, random_state=42)   # 질문은 두 단계까지만
small_tree.fit(X_train, y_train)                 # 학습용으로 키운다
print(export_text(small_tree, feature_names=features, show_weights=True))   # 나무 속을 글로

over_1400 = X_train["sensor_4"] > 1400           # 교재 예시 'sensor_4 가 1400 초과면 대부분 1' 확인
print(round(y_train[over_1400].mean() * 100, 1), "%")    # 0/1 의 평균 = 1 의 비율
print(round(y_train[~over_1400].mean() * 100, 1), "%")   # ~ 는 뒤집기: 1400 이하인 줄
```

**실제 화면**

```text
[10] 결정 트리 - 질문 두 단계까지
|--- sensor_7 <= 552.40
|   |--- sensor_11 <= 47.84
|   |   |--- weights: [159.00, 110.00] class: 0
|   |--- sensor_11 >  47.84
|   |   |--- weights: [67.00, 276.00] class: 1
|--- sensor_7 >  552.40
|   |--- sensor_15 <= 8.54
|   |   |--- weights: [2051.00, 42.00] class: 0
|   |--- sensor_15 >  8.54
|   |   |--- weights: [118.00, 68.00] class: 0

    교재 예시 확인 - 학습용에서 sensor_4 > 1400 인 줄: 2423 / 2891
        그중 곧 고장(1) 비율: 20.3 %
        1400 이하인 줄의 곧 고장(1) 비율: 0.6 %
```

**읽는 법**

- 첫 질문이 `sensor_7 <= 552.40`. 아무도 안 정해 줬는데 나무가 골랐다. **정답이 가장 깔끔하게 갈리는 질문**을 찾은 것.
- weights 는 [0 의 줄 수, 1 의 줄 수]. [159, 110] 은 아직 섞여 있다. 두 질문으로는 부족하다.
- 교재 예시는 이 표에서 안 맞는다: 1400 초과인데 1 은 20.3 % 뿐. 숫자 예시는 직접 재 본다.
- '기준보다 큰가 작은가' 만 물으므로 **센서 크기를 맞출 필요가 없다**([2] 의 답).
- 용어: **잎(leaf)** = 더 나누지 않는 가지 끝. 많은 쪽이 그 잎의 답.

**비유**: 스무고개다. "다리가 넷인가?" → 예 → "짖는가?" → 예 → 개. 여기서는 질문이 "sensor_7 이 552.4 이하인가?" 다.

---

## [11] 나무 100그루의 숲 만들고 학습

**하는 것 / 왜:** 나무 한 그루는 학습 데이터를 외워 버린다(과적합). 조금씩 다른 나무 100그루가 투표하면 한 그루의 실수가 묻힌다.

```python
model = RandomForestClassifier(n_estimators=100, random_state=42)   # 나무 100그루짜리 빈 상자
print(hasattr(model, "estimators_"))     # 나무 목록이 들어 있나? 아직 False
model.fit(X_train, y_train)              # 여기서 나무가 자란다. 학습용만 넣는다!
print(len(model.estimators_))            # 나무 수

total = 0
for tree in model.estimators_:           # 나무를 하나씩 꺼내
    total += tree.get_n_leaves() - 1     # 잎 수 - 1 = 질문 수
print(total)                             # 100그루의 질문을 다 더한 수
print(model.estimators_[0].max_features_)   # 갈림길마다 후보로 받는 센서 수
```

**실제 화면**

```text
[11] 나무 100그루의 숲
    만든 직후: RandomForestClassifier(random_state=42)
    나무가 들어 있나: False
    fit 뒤 나무가 들어 있나: True / 나무 수: 100
    100그루의 질문(갈림길) 수를 다 더하면: 15362
    가장 깊은 나무의 질문 단계: 19
    갈림길마다 후보로 받는 센서 수: 2 개 (전체 6 개 중)
    센서를 가장 적게 쓴 나무도 쓴 센서 수: 6 개
```

**읽는 법**

- 만든 직후엔 나무가 없다(False). 설정만 적힌 빈 상자. fit 뒤에 100그루가 생긴다.
- 질문이 모두 15362개, 가장 깊은 나무는 19단계. 사람이 읽을 크기가 아니다.
- 나무가 서로 달라지는 비결 둘: ① 학습용 줄을 무작위로 다시 뽑아 준다 ② 갈림길마다 센서 6개 중 **2개만** 후보로 준다.
- 갈림길이 많아 나무 하나가 결국 센서 6개를 다 쓴다.
- 용어: **랜덤 포레스트** = 조금씩 다르게 키운 결정 트리 여러 그루의 다수결.
- 용어: **n_estimators** = 나무 수. 100 이 무난하다(기본값이라 print 에 안 보인다).
- 용어: **앙상블(ensemble)** = 여러 모델을 모아 하나처럼 쓰기.

**비유**: 학급 회의 다수결이다. 서로 다르게 공부한 100명이 손을 들면 한 사람의 실수는 묻힌다. 다른 점: 나무는 서로 의논하지 못하고, 다 같이 같은 쪽으로 틀리면 다수결도 틀린다([16] 에 나온다).

---

# ⑥ 예측과 해석

## [12] 예측(predict)과 확신도(predict_proba)

**하는 것 / 왜:** 떼어 둔 평가용의 답을 받는다. 같은 '1' 이라도 간신히 1 인지 확실한 1 인지 확률로 본다.

```python
y_pred = model.predict(X_test)           # 줄마다 0 또는 1. 정답(y)은 넣지 않는다
proba = model.predict_proba(X_test)      # 줄마다 [0일 확률, 1일 확률]
print(y_pred[:10])
print(proba[:5])
print(proba[:5, 1])                      # [줄, 칸]: 앞 5줄의 1번 칸 = 1일 확률

votes = np.zeros(len(X_test))            # 표를 셀 빈 칸 723개
for tree in model.estimators_:
    votes += tree.predict(X_test.to_numpy())   # 이 나무가 1 이라 하면 한 표 더하기
print((votes / 100 == proba[:, 1]).all())      # 1일 확률 = 1 에 투표한 나무의 비율인가?
```

**실제 화면**

```text
[12] 예측과 확신도
    예측 개수: 723 / X_test 크기: (723, 6)
    앞 10개: [0 0 0 0 0 0 0 0 1 1]
    확률 앞 5줄 [0일 확률, 1일 확률]
[[1.   0.  ]
 [1.   0.  ]
 [0.86 0.14]
 [1.   0.  ]
 [1.   0.  ]]
    1일 확률만 앞 5개: [0.   0.   0.14 0.   0.  ]
    1 에 투표한 나무 수 앞 5개: [ 0.  0. 14.  0.  0.]
    투표 수 / 100 이 1일 확률과 723 줄 전부 같은가: True
    1일 확률 0.9 이상: 39 줄 / 0.4 ~ 0.6: 38 줄
```

**읽는 법**

- 셋째 줄 [0.86 0.14]: 100그루 중 14그루만 1. 다수결로 0.
- 투표 수 / 100 이 확률과 723줄 모두 같다. (정확히는 나무마다 '잎에 든 1 의 비율' 의 평균인데, 잎이 깨끗해서 같아졌다.)
- 0.9 이상 39줄은 먼저 점검, 0.4~0.6 의 38줄은 애매하니 한 번 더 지켜본다.
- 용어: **확신도** = 1 이라고 답한 나무의 비율.

**비유**: 반장 선거에서 90 대 10 으로 이긴 것과 55 대 45 로 이긴 것은 둘 다 당선이지만 무게가 다르다.

**함정**: 나무 한 그루에 표를 통째로 넣으면 '열 이름' 경고가 뜬다. `.to_numpy()` 로 이름표를 떼고 넣는다.

---

## [13] random_state 를 바꾸면

**하는 것 / 왜:** 숲은 무작위로 자란다. 번호를 바꾸면 답이 얼마나 바뀌는지, 같은 번호면 정말 똑같은지 본다.

```python
model2 = RandomForestClassifier(n_estimators=100, random_state=7)    # 번호만 7 로
model2.fit(X_train, y_train)
y_pred2 = model2.predict(X_test)

different = y_pred != y_pred2            # 답이 다른 자리마다 True
print(int(different.sum()), "줄")        # 다른 줄 수
print(np.where(different)[0][:3])        # 다른 자리 번호 중 앞 셋

model3 = RandomForestClassifier(n_estimators=100, random_state=42)   # 다시 42 로
model3.fit(X_train, y_train)
print((model3.predict(X_test) == y_pred).all())   # 전부 같은가?
```

**실제 화면**

```text
[13] random_state 를 바꾸면
    42 의 앞 10개: [0 0 0 0 0 0 0 0 1 1]
     7 의 앞 10개: [0 0 0 0 0 0 0 0 1 1]
    723줄 중 답이 다른 줄: 13 줄
    다른 자리 앞 셋(0부터 센 번호): [ 10  80 192]
    42 로 다시 만든 model3 의 답이 y_pred 와 전부 같은가: True
```

**읽는 법**

- 앞 10개만 보면 똑같지만, 전체로는 **13줄이 다르다**(첫 차이가 바로 11번째 줄).
- 42 로 다시 만들면 전부 같다. 그래서 번호를 고정한다.
- 일부만 보고 '같다' 고 하지 말고 전부 센다.

**비유**: random_state 는 카드 섞는 순서를 적어 둔 쪽지다. 같은 쪽지대로 섞으면 누가 해도 같은 패가 나온다.

---

## [14] 눈으로 비교하고, 점수는 '공짜 점수' 와 같이

**하는 것 / 왜:** 예측과 실제를 나란히 놓아 맞춤·놓침·헛맞춤을 센다. 정확도는 '전부 0' 기준선과 나란히 본다. 엔진째로 나눠도 점수가 같은지 확인한다.

```python
y_true = y_test.to_numpy()                                    # 정답 (이름표 떼기)
hit = int(((y_pred == 1) & (y_true == 1)).sum())              # 맞춤: 곧 고장을 잡았다
miss = int(((y_pred == 0) & (y_true == 1)).sum())             # 놓침: 가장 치명적
false_alarm = int(((y_pred == 1) & (y_true == 0)).sum())      # 헛맞춤: 괜한 점검
print(hit, miss, false_alarm)

lazy = DummyClassifier(strategy="most_frequent")              # 많은 쪽(0)만 외치는 게으른 모델
lazy.fit(X_train, y_train)
one_tree = DecisionTreeClassifier(random_state=42)            # 나무 한 그루
one_tree.fit(X_train, y_train)
print(round(accuracy_score(y_test, y_pred) * 100, 1))                     # 숲
print(round(accuracy_score(y_test, lazy.predict(X_test)) * 100, 1))       # 공짜 점수
print(round(accuracy_score(y_test, one_tree.predict(X_test)) * 100, 1))   # 나무 한 그루

# 엔진째로 나누기: 4대를 통째로 시험에 내고 16대로 배우기를 다섯 번
for k in range(5):
    test_units = list(range(4 * k + 1, 4 * k + 5))   # [1,2,3,4] -> [5,6,7,8] -> ...
    is_test = df["unit_id"].isin(test_units)         # 이 엔진들의 줄인가?
    fold_model = RandomForestClassifier(n_estimators=100, random_state=42)
    fold_model.fit(X[~is_test], y[~is_test])         # 나머지 16대로만 학습
    fold_pred = fold_model.predict(X[is_test])
    print(test_units, round(accuracy_score(y[is_test], fold_pred) * 100, 1), "%")
```

**실제 화면**

```text
[14] 눈으로 비교하고, 점수는 공짜 점수와 같이
    0   1   2   3   4   5   6   7   8   9   10  11  12  13  14
예측   0   0   0   0   0   0   0   0   1   1   0   0   0   0   0
실제   0   0   0   0   0   0   0   0   1   1   1   0   0   0   0
    앞 15줄 중 맞은 줄: 14
    (가) 평가용의 곧 고장 124 줄 -> 맞춤 96 / 놓침 28 / 헛맞춤(0 인데 1) 18
    (나) 정확도 (평가용 723 줄)
        숲 100그루        93.6 %
        '전부 0' 기준선   82.8 %
        나무 한 그루      89.8 % (학습용에서는 100.0 %)
    (다) 엔진째로 나누기 - 엔진 4대를 통째로 평가용으로 떼고 나머지 16대로 학습
        평가 엔진 [1, 2, 3, 4] -> 94.0 %
        평가 엔진 [5, 6, 7, 8] -> 93.2 %
        평가 엔진 [9, 10, 11, 12] -> 92.6 %
        평가 엔진 [13, 14, 15, 16] -> 93.6 %
        평가 엔진 [17, 18, 19, 20] -> 92.5 %
        처음 30사이클 sensor_7 - 엔진별 평균: 553.78 ~ 554.09 / 한 엔진 안 표준편차(평균): 0.5
```

**읽는 법**

- (가) 곧 고장 124줄 중 96줄 잡고 **28줄 놓침**. 헛맞춤 18줄.
- (나) 숲 93.6 %. 공짜 점수 82.8 % 보다 10.8 %p 위. 진짜 실력은 이 차이다.
- 나무 한 그루는 학습용 100 % 인데 평가용 89.8 % - 외운 티가 난다(과적합).
- (다) 엔진째로 떼어도 92.5 ~ 94.0 % 로 비슷하다. 이 표에서는 옆 사이클을 봐서 얻은 게 적었다. 처음 30사이클의 sensor_7 을 봐도 엔진마다 바탕값이 다르다는 근거가 없다.
- 그래도 **원칙은 엔진째로 나누기**다. 현장 엔진은 저마다 버릇이 있을 수 있다.

**비유**: 모두가 82.8점을 기본으로 받는 시험에서 93.6점을 받았다. 93.6점이 아니라 '기본보다 10.8점 더' 가 내 실력이다.

---

## [15] 어떤 센서가 크게 쓰였나 - 중요도 + 그림 ③

**하는 것 / 왜:** 숲이 어느 센서를 많이 썼는지 순위를 본다. 숲을 열 번 다시 심어도 순위가 그대로인지 확인한다.

```python
importance = pd.Series(model.feature_importances_, index=features)   # 숫자에 센서 이름 붙이기
importance = importance.sort_values(ascending=False)                 # 큰 것부터
print(importance.round(3).to_string())

orders = []                              # 열 번의 순위를 모을 빈 목록
for seed in range(10):                   # random_state 를 0~9 로 바꿔 가며
    m = RandomForestClassifier(n_estimators=100, random_state=seed)
    m.fit(X_train, y_train)
    s = pd.Series(m.feature_importances_, index=features)
    orders.append(s.sort_values(ascending=False).index.tolist())   # 센서 이름 순위

first_count = 0
for order in orders:
    if order[0] == "sensor_7":           # 1위가 sensor_7 이면
        first_count += 1
print(first_count, "/ 10")

names = importance.index[::-1].tolist()  # 거꾸로: 가로 막대는 아래부터 그려지므로
plt.barh(names, importance[names])
plt.show()
```

**실제 화면**

```text
[15] 어떤 센서가 판단에 크게 쓰였나
sensor_7     0.287
sensor_15    0.200
sensor_2     0.167
sensor_11    0.152
sensor_4     0.129
sensor_3     0.066
    합: 1.0
    random_state 0~9 로 다시 심은 순위 (큰 것부터)
        0 : s7 > s15 > s2 > s11 > s4 > s3
        1 : s7 > s15 > s2 > s11 > s4 > s3
        2 : s7 > s15 > s2 > s11 > s4 > s3
        3 : s7 > s15 > s2 > s11 > s4 > s3
        4 : s7 > s15 > s2 > s11 > s4 > s3
        5 : s7 > s15 > s2 > s11 > s4 > s3
        6 : s7 > s15 > s11 > s2 > s4 > s3
        7 : s7 > s15 > s2 > s11 > s4 > s3
        8 : s7 > s15 > s2 > s11 > s4 > s3
        9 : s7 > s15 > s11 > s4 > s2 > s3
    1위가 sensor_7 인 횟수: 10 / 10
    2위가 sensor_15 인 횟수: 10 / 10
    6위가 sensor_3 인 횟수: 10 / 10
    3~5위가 42 와 같은 순서(sensor_2 > sensor_11 > sensor_4)인 횟수: 8 / 10
    그림 저장: outputs/19_고장임박예측/그림3_센서_중요도.png
```

**읽는 법**

- sensor_7 0.287 이 1위, sensor_3 0.066 이 꼴찌. 다 더하면 1.
- 열 번 심어도 1위·2위·꼴찌는 그대로. 3~5위는 흔들린다(42 와 같은 순서 8/10).
- 100번으로 늘리면 1위·꼴찌는 100번 모두 같고, 2위 sensor_15 는 94번(6번은 sensor_2). **1위와 꼴찌만 믿고 가운데 순서는 읽지 않는다.**
- 용어: **중요도(feature importance)** = 센서가 정답을 가르는 데 쓰인 정도.

**비유**: 시험 기간 도서관 대출 순위다. 많이 빌린 책은 쓸모 있었다는 단서지만, 그 책 때문에 성적이 올랐다고 할 순 없다. 다른 점: 대출 순위는 다시 세어도 같지만 중요도는 숲을 다시 심으면 달라진다.

**함정**: 중요도는 **원인이 아니라 단서**다. '그 부위를 먼저 살펴보라' 는 힌트일 뿐, 원인은 전문가가 확인한다.

---

## [16] 예측을 점검 우선순위 표로

**하는 것 / 왜:** 0/1 만 주면 현장은 어디부터 갈지 모른다. 확률 높은 순으로 세우면 그대로 점검 순서가 된다.

```python
result = pd.DataFrame({
    "예측": y_pred,
    "실제": y_test.values,              # .values = 줄 번호를 뗀 값만
    "곧고장확률": proba[:, 1],
})
where = df.loc[X_test.index, ["unit_id", "cycle", "RUL"]]   # 어느 엔진의 몇 사이클이었나
where = where.reset_index(drop=True)                        # 줄 번호를 0부터 다시 (짝 맞추기)
both = pd.concat([where, result], axis=1)                   # 옆으로 붙이기
ranked = both.sort_values("곧고장확률", ascending=False, kind="stable")   # 확률 높은 순
print(len(result[result["예측"] == 1]), "줄")
print(ranked.head(10).to_string())
```

**실제 화면**

```text
[16] 점검 우선순위 표
   예측  실제  곧고장확률
0   0   0   0.00
1   0   0   0.00
2   0   0   0.14
3   0   0   0.00
4   0   0   0.00
    1 로 예측된 줄: 114 줄
     unit_id  cycle  RUL  예측  실제  곧고장확률
209       13    163    5   1   1   1.00
277       18    161   11   1   1   1.00
392        9    147   14   1   1   1.00
444        3    191    6   1   1   1.00
511        2    202    0   1   1   1.00
717        9    157    4   1   1   1.00
273       19    163   42   1   0   0.99
350        4    201    4   1   1   0.99
378        5    185   13   1   1   0.99
381       15    148   16   1   1   0.99
    위 10줄에 나온 엔진: [13, 18, 9, 3, 2, 9, 19, 4, 5, 15]
```

**읽는 법**

- 1 로 예측된 114줄. 예측 1 + 높은 확률 = 바로 점검 / 1 + 0.5 부근 = 지켜보기 / 0 = 정상 운전(정기 점검은 계속).
- 위 10줄에 엔진 9 가 두 번 나온다. 줄은 엔진이 아니라 '엔진의 한 시점' 이다. 실제 목록은 엔진마다 **지금 한 줄씩**만 남긴다.
- 엔진 19 의 163 사이클은 확률 0.99 인데 실제는 0(RUL 42). 99그루가 함께 틀렸다. 사람이 검토해야 한다.

**비유**: 응급실은 온 순서가 아니라 급한 순서로 본다. 확률 순 정렬이 바로 그 순서표다.

---

## [17] 소리 자료(MIMII)에도 같은 흐름

**하는 것 / 왜:** 전혀 다른 자료에도 여섯 단계가 그대로 통하는지 본다.

```python
mdf = pd.read_csv(MIMII)
mX = mdf[["rms", "spectral_centroid", "zero_crossing_rate"]]   # 소리 크기, 높이, 거칠기
my = mdf["label"]                                              # 정답이 이미 있다 (0 정상, 1 이상)
mX_train, mX_test, my_train, my_test = train_test_split(
    mX, my, test_size=0.2, random_state=42, stratify=my)
mmodel = RandomForestClassifier(n_estimators=100, random_state=42)
mmodel.fit(mX_train, my_train)
my_pred = mmodel.predict(mX_test)
print(round(accuracy_score(my_test, my_pred) * 100, 1), "%")
print(round((my_test == 0).mean() * 100, 1), "%")              # 공짜 점수
```

**실제 화면**

```text
[17] 소리 자료(MIMII)에도 같은 흐름
      rms  spectral_centroid  zero_crossing_rate  label
0  0.0456            1091.46              0.0809      0
1  0.0453            1747.22              0.0530      0
2  0.0482            1443.32              0.0688      0
3  0.0859            2566.62              0.1627      1
4  0.0504            1816.70              0.0933      0
    크기: (1000, 4) / label 개수: {0: 800, 1: 200}
    앞 10개 예측: [0 0 0 0 0 0 0 0 0 1]
    정확도: 99.5 % / '전부 0' 이면: 80.0 %
    정상 rms 범위: 0.0154 ~ 0.0741
    이상 200 줄 중 rms 가 정상 범위 안에 있는 줄: 51
```

**읽는 법**

- 정상 800 · 이상 200. 공짜 점수 80.0 %, 숲 99.5 %. 엔진보다 쉬운 문제다.
- rms 하나만 보면 이상 200줄 중 51줄이 정상 범위에 겹친다. 선 하나면 97.0 %(6줄 틀림), 셋을 같이 본 숲은 1줄만 틀린다.
- 용어: **rms** = 소리의 평균 크기. **spectral_centroid** = 소리의 무게중심 높이. **zero_crossing_rate** = 파형이 기준선을 넘는 빈도(거칠기).

**비유**: 같은 요리법이다. 재료를 엔진에서 소리로 바꿨을 뿐, 씻고 썰고 볶는 순서는 그대로다.

---

## [18] 종합 - 여섯 단계를 한 번에

**하는 것 / 왜:** 나눠 배운 여섯 단계를 이어 붙인다. 외울 것은 함수 이름이 아니라 **순서**다.

```python
df2 = pd.read_csv(CMAPSS)                                  # ① 불러오기
df2["failure_soon"] = (df2["RUL"] <= 30).astype(int)       # ② 라벨: 정답 만들기
X2 = df2[features]                                         # ③ X 와 y 가르기
y2 = df2["failure_soon"]
X2_train, X2_test, y2_train, y2_test = train_test_split(   # ④ 나누기
    X2, y2, test_size=0.2, random_state=42, stratify=y2)
model_all = RandomForestClassifier(n_estimators=100, random_state=42)
model_all.fit(X2_train, y2_train)                          # ⑤ 학습
y2_pred = model_all.predict(X2_test)                       # ⑥ 예측
print((y2_pred == y_pred).all())                           # 앞에서 나눠 한 것과 같은가?
```

**실제 화면**

```text
[18] 종합 - 여섯 단계를 한 번에
    앞에서 나눠 한 예측과 723 줄 전부 같은가: True
    정리 - 숫자로 기억할 것 넷
    ① 정답은 직접 만든다: RUL <= 30 이면 1. 3614 줄 중 620 줄 = 17.2 %
    ② 점수는 공짜 점수와 같이: 숲 93.6 % / '전부 0' 82.8 %
    ③ 나누기 원칙은 엔진째로: 이 표는 엔진째로 해도 비슷했다([14] 의 (다))
    ④ 중요도는 위 둘과 맨 아래만: sensor_7 · sensor_15 / 맨 아래 sensor_3
```

**읽는 법**

- 723줄 전부 같다. random_state 를 모두 고정했기 때문.
- 기억할 넷: 정답은 직접 만든다(17.2 %) / 점수는 공짜 점수와 같이(93.6 vs 82.8) / 나누기는 엔진째로가 원칙 / 중요도는 1위와 맨 아래만.
- 다음 20 단원에서 맞춤·놓침·헛맞춤을 표 하나(혼동행렬)로 정리한다.

**비유**: 시험 준비 순서와 같다. 책 펴기 → 정답지 만들기 → 문제와 답 가르기 → 시험 문제 떼어 놓기 → 공부 → 시험.

---

# 맨 끝 정리

## 핵심 문법 표

| 문법 | 뜻 | 이 단원 숫자 |
|---|---|---|
| `df.groupby("unit_id")["cycle"].transform("max")` | 엔진별 최댓값을 줄마다 붙이기 | RUL = 이것 - cycle |
| `(df["RUL"] <= 30).astype(int)` | 조건을 0/1 정답으로 | 1 이 620줄 |
| `value_counts(normalize=True)` | 값별 비율 | 0.8284 / 0.1716 |
| `train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)` | 학습용·평가용 나누기 | 2891 / 723 |
| `DecisionTreeClassifier(max_depth=2)` | 나무 한 그루 | 첫 질문 sensor_7 |
| `export_text(나무, feature_names=...)` | 나무 속을 글로 | - |
| `RandomForestClassifier(n_estimators=100, random_state=42)` | 나무 100그루 숲 | 93.6 % |
| `model.fit(X_train, y_train)` | 학습 | 질문 15362개 |
| `model.predict(X_test)` | 0/1 예측 | 723개 |
| `model.predict_proba(X_test)[:, 1]` | 1일 확률 | 0.14 = 14그루 |
| `model.feature_importances_` | 센서 중요도(합 1) | sensor_7 0.287 |
| `DummyClassifier(strategy="most_frequent")` | 공짜 점수 재기 | 82.8 % |
| `df["unit_id"].isin(목록)` / `~조건` | 목록에 있나 / 뒤집기 | 엔진째 나누기 |

## 함정 모음 (한 줄씩)
- 정확도만 보고 좋아하기 → 공짜 점수(82.8 %)부터 확인.
- RUL 을 X 에 넣기 → 정답 누수. 100 점이 나와도 가짜.
- '이하' 와 '미만' 헷갈리기 → RUL 30 은 1 이다(`<=`).
- cycle 로 위험을 판단하기 → 엔진마다 수명이 다르다.
- fit 에 평가용을 넣기 → 시험 문제로 공부한 것.
- 앞 10개만 비교하고 '같다' 고 하기 → 전체를 센다(13줄 달랐다).
- 중요도를 원인이라고 말하기 → 단서일 뿐. 가운데 순위는 흔들린다.
- 확률 0.99 를 무조건 믿기 → 99그루가 함께 틀린 줄이 있었다.
- 줄을 엔진으로 착각하기 → 한 줄은 엔진의 한 시점.

## 30초 복습 OX 퀴즈

1. RUL 은 고장까지 남은 수명이다. ( O / X )
2. 이 표에는 failure_soon 열이 처음부터 있었다. ( O / X )
3. RUL 이 정확히 30 이면 failure_soon 은 0 이다. ( O / X )
4. '전부 0' 이라고만 답해도 82.8 % 를 맞힌다. ( O / X )
5. 임계값을 30 에서 50 으로 올리면 1 이 늘어난다. ( O / X )
6. RUL 을 X 에 넣으면 정답 누수다. ( O / X )
7. stratify=y 는 0 과 1 의 비율을 양쪽에 맞춰 준다. ( O / X )
8. 랜덤 포레스트는 센서 크기를 꼭 맞춰야 쓸 수 있다. ( O / X )
9. 모델을 만들기만 하고 fit 을 안 해도 나무가 들어 있다. ( O / X )
10. 확률 0.14 는 100그루 중 14그루가 1 이라는 뜻이다. ( O / X )
11. 중요도 1위 센서는 고장의 원인이다. ( O / X )
12. random_state 가 같으면 같은 결과가 나온다. ( O / X )

### OX 정답

1. O
2. X - 없어서 [5] 에서 직접 만들었다
3. X - '이하' 라서 1 이다
4. O
5. O
6. O
7. O
8. X - 큰가 작은가만 물어서 안 맞춰도 된다
9. X - fit 을 해야 나무가 자란다
10. O
11. X - 원인이 아니라 단서다
12. O
