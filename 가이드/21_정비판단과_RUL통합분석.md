# 21 정비 판단과 RUL 통합 분석 (교재 29단원)

원본: `21_정비판단과_RUL통합분석.py` (약 1,310줄) / 이 가이드는 원본 섹션 [1]~[20]과 마지막 정리를 **같은 순서로 전부** 담았다.

> 출력 표기: "실제 화면"은 원본의 `[실제 화면]` 상자에서 옮긴 것이다. 원본 코드를 이 컴퓨터(윈도우, pandas 3.1.2, scikit-learn 1.9.1)에서 다시 돌려 확인했다. **랜덤 포레스트 숫자는 컴퓨터에 따라 조금 다르게 나온다** - 이 컴퓨터에서는 [9] 의 헛맞춤 25 -> 27, 정밀도 0.906 -> 0.899, F1 0.884 -> 0.881 이었다. 틀린 것이 아니고 결론은 같다. 코드는 따라 치기 쉽게 나누고 안내용 print 는 줄였으므로, 화면에 코드에 없는 줄이 더 보일 수 있다.

---

## 머리말

### 이 단원에서 배우는 것
- ① 판단 문장의 틀 [1] → ② 이상탐지 다시 [2]~[5] → ③ 고장 분류 다시 [6]~[11]
- ④ **RUL 회귀**: '몇 사이클 남았나' 를 숫자로 맞히기 [12]~[17] → ⑤ 통합 리포트 [18]~[20]

### 앞 단원에서 뭐가 불편했나
- 18~20 의 모델은 숫자만 냈다. "점수 -0.12" 를 받은 정비사는 **무엇을 해야 할지 모른다.**
- 19·20 의 분류는 '곧 고장' 까지만 말한다. 3 사이클 남은 것과 29 사이클 남은 것을 구별하지 못한다.

### 기억할 문장
> **"모델은 도구일 뿐, 무엇을 판단하고 어떤 행동을 이끄느냐가 진짜 실력이다."**

꼭 가져갈 결론 둘:

- 'MAE 만큼 여유를 두면 안전하다' 는 말은 틀렸다. 그 안에 드는 예측은 **59.6 %** 뿐이다([17]).
- 스냅샷 30줄은 **새 엔진이 아니다**. 학습 표에 이미 있던 줄이다([19]).

### 쓰는 데이터
| 파일 | 크기 | 설명 |
|---|---|---|
| `data/29_mimii_features.csv` | 220줄 5열 | 설비 6대의 소리(machine_id·rms·spectral_centroid·zero_crossing_rate·label) |
| `data/29_cmapss_fd001_sample.csv` | 5419줄 10열 | 엔진 30대(unit_id·cycle·s2·s3·s4·s7·s11·s15·RUL·failure_soon) |
| `data/29_cmapss_snapshot.csv` | 30줄 10열 | 엔진 30대의 '지금' 한 줄씩([18]~[20]) |

- 19 의 엔진 표, 18 의 소리 표와 **다른 표**다. 숫자를 섞어 비교하지 않는다.
- 만드는 그림 3개: 소리 판정([4]), 실제와 예측 RUL([16]), 스냅샷 등급([20]).

### 준비 코드
```python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LinearRegression      # 새로 쓰는 것: 직선으로 숫자를 맞히는 모델
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score   # 회귀 채점 도구
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

MIMII = dp("29_mimii_features.csv")
CMAPSS = dp("29_cmapss_fd001_sample.csv")
SNAPSHOT = dp("29_cmapss_snapshot.csv")

FEATURES = ["rms", "spectral_centroid", "zero_crossing_rate"]   # 소리 특징 셋
SENSORS = ["s2", "s3", "s4", "s7", "s11", "s15"]                # 엔진 센서 여섯
GRADES = ["즉시정비", "계획정비", "정상운영"]                     # 등급 이름
BINS = [-np.inf, 30, 60, np.inf]                                # 등급 경계. np.inf = 무한대
```

---

# ① 판단 문장의 틀

## [1] 숫자를 정비 판단으로 - 네 요소

**하는 것 / 왜:** 모델이 낸 숫자를 사람이 바로 움직일 수 있는 한 문장으로 옮기는 틀을 만든다.

```python
def judgement(target, evidence, status, action):           # 대상, 근거, 판단, 조치 네 칸을 받아
    return f"{target}: {evidence} -> {status}. {action}"   # 문장 한 줄로 만든다

print("모델 출력:", "M03 | anomaly_score = -0.12 | flag = 1")
print("판단 문장:", judgement("M03", "음향 특징이 정상 범위를 크게 벗어남",
                          "이상 판정", "다음 정기 점검 때 베어링 상태부터 확인"))
```

**실제 화면**

```text
[1] 숫자를 정비 판단으로
    모델 출력 그대로: M03 | anomaly_score = -0.12 | flag = 1
    판단 문장       : M03: 음향 특징이 정상 범위를 크게 벗어남 -> 이상 판정. 다음 정기 점검 때 베어링 상태부터 확인
```

**읽는 법**

- 네 요소: **대상**(어느 설비) · **근거**(숫자!) · **판단**(상태 한마디) · **조치**(무엇을 할지).
- 위 예는 근거에 숫자가 없다. '크게' 가 얼마인지 모른다. [5] 에서 숫자를 넣는다.
- 네 칸 중 하나를 빼고 부르면 TypeError. 빠뜨리지 않게 막아 준다.
- 용어: **정비 판단 문장** = 대상·근거·판단·조치가 다 든 한 문장.

**비유**: 일기예보다. "서울은(대상) 강수확률 70 %로(근거) 비가 오겠습니다(판단). 우산을 챙기세요(조치)." 다른 점: 비는 곧 맞았는지 알지만, 정비는 미리 고치면 고장이 안 나서 판단이 맞았는지 모를 때가 많다. 그래서 근거 숫자를 남긴다.

---

# ② 이상탐지 다시

## [2] 소리 자료 표 열기

**하는 것 / 왜:** 정상과 이상의 소리 평균을 비교하고, **한 줄이 설비인지 녹음인지** 확인한다.

```python
sound = pd.read_csv(MIMII)
sound.info()                                                     # 열마다 빈 칸·자료형 보기
print(sound.shape, sound["label"].value_counts().to_dict())      # 크기와 라벨별 개수
print(sound.groupby("label")[FEATURES].mean().round(4).to_string())   # 라벨별 평균

normal_mean = sound[sound["label"] == 0][FEATURES].mean()        # 정상의 평균
bad_mean = sound[sound["label"] == 1][FEATURES].mean()           # 이상의 평균
print((bad_mean / normal_mean).round(2).to_dict())               # 이상이 몇 배인가
print(sound["machine_id"].value_counts().sort_index().to_dict()) # 설비별 줄 수
```

**실제 화면**

```text
[2] 소리 자료 표 열기
  machine_id     rms  spectral_centroid  zero_crossing_rate  label
0        M01  0.4657             1637.9              0.0671      0
1        M02  0.3597             1618.3              0.0807      0
2        M03  0.2476             1919.5              0.0869      0
<class 'pandas.DataFrame'>
RangeIndex: 220 entries, 0 to 219
Data columns (total 5 columns):
 #   Column              Non-Null Count  Dtype
---  ------              --------------  -----
 0   machine_id          220 non-null    str
 1   rms                 220 non-null    float64
 2   spectral_centroid   220 non-null    float64
 3   zero_crossing_rate  220 non-null    float64
 4   label               220 non-null    int64
dtypes: float64(3), int64(1), str(1)
memory usage: 8.7 KB
    크기: (220, 5)
    라벨별 줄 수: {0: 180, 1: 40}
    라벨별 평균
          rms  spectral_centroid  zero_crossing_rate
label
0      0.3172          1856.8933              0.0848
1      0.5734          2538.7300              0.1504
    이상 평균 / 정상 평균 (배): {'rms': 1.81, 'spectral_centroid': 1.37, 'zero_crossing_rate': 1.77}
    machine_id: 6 종류 -> {'M01': 37, 'M02': 37, 'M03': 37, 'M04': 37, 'M05': 36, 'M06': 36}
```

**읽는 법**

- 220줄, 정상 180 · 이상 40. 이상은 소리 세기 1.81배, 높이 1.37배, 거칠기 1.77배. 교재의 '0.30 → 0.58(약 2배)', '1850 → 2600' 과는 조금 다르다.
- machine_id 는 6종류뿐. 220줄은 설비 220대가 아니라 **설비 6대의 녹음 220조각**이다. 이게 [5] 의 판단을 바꾼다.

**비유**: 병원 기록 220장이 있다고 환자가 220명은 아니다. 환자 6명이 36~37번씩 온 기록일 수 있다. 한 줄이 무엇인지부터 본다.

---

## [3] IsolationForest 로 이상 판정

**하는 것 / 왜:** 정답 없이 세 특징만으로 '외톨이' 줄을 찾는다(18 단원 복습).

```python
X_sound = sound[FEATURES]                        # 특징 셋만. label 은 넣지 않는다
iso = IsolationForest(contamination=0.18, random_state=42)   # 이상이 18 % 쯤이라고 정해 준다
iso.fit(X_sound)
raw = iso.predict(X_sound)                       # 이상 -1, 정상 1

# 이 줄을 왼쪽부터 읽으면: raw 가 -1 이면 1, 아니면 0 -> 새 열 anomaly 에
sound["anomaly"] = np.where(raw == -1, 1, 0)
print(sound["anomaly"].value_counts().to_dict())
```

**실제 화면**

```text
[3] IsolationForest 판정
    X 의 열: ['rms', 'spectral_centroid', 'zero_crossing_rate'] / label 이 들어 있나: False
    predict 가 준 값: {1: 180, -1: 40}
    anomaly 열: {0: 180, 1: 40} / 이상 비율 18.2 %
```

**읽는 법**

- 이상 40줄(18.2 %). contamination 0.18 이 '나쁜 쪽 18 %' 를 자른 결과. 이 값부터가 사람의 판단이다.
- X 에 label 이 없다(False). 비지도 학습이라 정답을 안 보여 준다.

**비유**: 운동장에 선을 그어 사람을 나눌 때 구석에 혼자 선 사람은 몇 번만 그어도 혼자 남는다. 빨리 혼자 남을수록 이상이다.

---

## [4] 판정을 정답과 맞춰 보기 + 그림 ①

**하는 것 / 왜:** 정답은 채점할 때만 꺼낸다. 틀린 줄이 **어떤 줄인지**까지 들여다본다.

```python
print(pd.crosstab(sound["label"], sound["anomaly"]).to_string())   # 세로 정답, 가로 판정
same = sound["anomaly"] == sound["label"]
print(round(same.mean(), 3))                                       # 일치율 (True 의 비율)

miss_rows = sound[(sound["anomaly"] == 0) & (sound["label"] == 1)]    # 놓침
false_rows = sound[(sound["anomaly"] == 1) & (sound["label"] == 0)]   # 헛맞춤
low_10 = sound[FEATURES].quantile(0.10)               # 특징마다 아래 10 % 경계값
is_low = (false_rows[FEATURES] < low_10).any(axis=1)  # 한 줄의 세 칸 중 하나라도 작은가
print(int(is_low.sum()), "/", len(false_rows))

normal = sound[sound["anomaly"] == 0]                 # 정상이라고 한 줄
flagged = sound[sound["anomaly"] == 1]                # 이상이라고 한 줄
plt.scatter(normal["rms"], normal["spectral_centroid"], color="tab:blue")
plt.scatter(flagged["rms"], flagged["spectral_centroid"], color="tab:red")
plt.scatter(miss_rows["rms"], miss_rows["spectral_centroid"], color="black", marker="x")   # 놓친 줄
plt.show()
```

**실제 화면**

```text
[4] 판정과 정답 비교
anomaly    0   1
label
0        171   9
1          9  31
    일치율: 0.918
    맞춤 31 / 놓침 9 / 헛맞춤 9 -> 틀린 줄 18 개, 8.2 %
    헛맞춤 중 한 특징이라도 아래 10 % 안인 줄: 9 / 9
    놓친 줄의 rms: 0.5056 ~ 0.5983 / 정상(라벨 0) rms 평균 0.3172
    그림 저장: outputs/21_정비판단_RUL/그림1_소리_판정.png
```

**읽는 법**

- 일치율 0.918. 맞춤 31 · 놓침 9 · 헛맞춤 9. 틀린 줄 8.2 %(교재의 '약 10 %' 와 조금 다름).
- 헛맞춤 9줄은 전부 값이 **작아서** 드문 줄. IsolationForest 는 큰 쪽·작은 쪽을 안 가린다.
- 놓친 9줄은 소리가 큰데도(rms 0.5056~0.5983) 놓쳤다. **이상 녹음끼리 모여 있어** 혼자가 아니었기 때문.
- 용어: **일치율** = 판정과 정답이 같은 줄의 비율(정확도와 같은 계산).

**비유**: 교실에서 혼자 빨간 옷이면 눈에 띄지만, 빨간 옷끼리 모여 있으면 안 띈다. 놓친 9줄이 그렇다.

---

## [5] 이상탐지 결과로 판단 문장 쓰기

**하는 것 / 왜:** 숫자를 뽑아 [1] 의 틀에 넣는다. '가장 시끄러운 녹음' 과 '이상이 잦은 설비' 중 누구를 대상으로 삼을지 정한다.

```python
base_rms = normal["rms"].mean()                          # 정상 판정 줄의 소리 세기 평균
loudest = flagged.loc[flagged["rms"].idxmax()]           # CASE 1: 가장 시끄러운 이상 줄
print(loudest["machine_id"], round(loudest["rms"] / base_rms, 2), "배")

top_25 = sound[FEATURES].quantile(0.75)                  # 특징마다 위 25 % 경계
all_high = sound[(sound[FEATURES] > top_25).all(axis=1)] # CASE 2: 세 칸이 모두 큰 줄
print(len(all_high), int(all_high["anomaly"].sum()), int(all_high["label"].sum()))

per_machine = sound.groupby("machine_id")["anomaly"].agg(["sum", "count"])   # 설비별 이상 수, 녹음 수
worst = per_machine["sum"].idxmax()                      # 이상이 가장 많은 설비
worst_rms = flagged[flagged["machine_id"] == worst]["rms"].mean()
n_bad = per_machine.loc[worst, "sum"]
n_all = per_machine.loc[worst, "count"]
evidence = f"녹음 {n_all}개 중 {n_bad}개 이상 판정, 그 rms 평균이 정상 판정의 {worst_rms / base_rms:.2f}배"
print(judgement(worst, evidence, "이상 상태", "다음 정기 점검 때 이 설비부터 소리 원인 확인"))
```

**실제 화면**

```text
[5] 이상탐지 판단 문장
    CASE 1 - rms 가 가장 큰 이상 줄: M02 / rms 0.7632 / 정상 판정 평균의 2.32 배
    CASE 2 - 세 특징이 모두 위 25 % 인 줄: 35 개 / 그중 이상 판정 26 개 / 정답이 이상 35 개
    CASE 2 에서 판정이 0 인 줄 = [4] 의 놓친 줄인가: True
    설비별로 모으면
            sum  count  비율(%)
machine_id
M03           9     37   24.3
M01           8     37   21.6
M06           7     36   19.4
M04           6     37   16.2
M05           6     36   16.7
M02           4     37   10.8
    판단 문장: M03: 녹음 37개 중 9개 이상 판정, 그 rms 평균이 정상 판정의 1.53배 -> 이상 상태. 다음 정기 점검 때 이 설비부터 소리 원인 확인
```

**읽는 법**

- 가장 시끄러운 한 녹음은 M02(2.32배), 이상이 가장 **잦은** 설비는 M03(37개 중 9개). 보는 법에 따라 대상이 뒤집힌다.
- 판단의 대상은 설비이므로 설비별로 센 **M03** 을 쓴다. 이제 근거에 숫자가 들어갔다.
- CASE 2 의 35줄은 전부 진짜 이상. 모델은 26개만 잡았고, 못 잡은 9개가 바로 [4] 의 놓친 9줄. **간단한 사람 규칙이 모델의 빈틈을 메웠다.**
- 정상 평균은 '모델이 정상이라 한 줄' 로 잡는다. 현장에는 정답이 없기 때문.

**비유**: 한 번 크게 소리 지른 학생(M02)보다 매일 떠드는 학생(M03)과 먼저 상담한다.

---

# ③ 고장 분류 다시

## [6] 엔진 표와 failure_soon 확인

**하는 것 / 왜:** 이미 들어 있는 정답 열이 정말 'RUL 30 이하' 규칙인지 검산한다.

```python
engines = pd.read_csv(CMAPSS)
life = engines.groupby("unit_id")["cycle"].max()      # 엔진마다 수명
print(engines.shape, life.min(), life.max(), life.median())
print(engines["failure_soon"].value_counts().to_dict())

rule = (engines["RUL"] <= 30).astype(int)             # 규칙으로 다시 만들어
print((engines["failure_soon"] == rule).all())        # 전부 같은지 확인
```

**실제 화면**

```text
[6] 엔진 표와 failure_soon
    크기: (5419, 10)
    열: ['unit_id', 'cycle', 's2', 's3', 's4', 's7', 's11', 's15', 'RUL', 'failure_soon']
    엔진 수: 30 / 수명: 130 ~ 219 / 가운데값: 182.5 / 엔진 1: 209
    failure_soon: {0: 4489, 1: 930} / 1 의 비율 17.2 % / 0 은 1 의 4.8 배
    전부 5419 줄에서 failure_soon == (RUL <= 30) 인가: True
    엔진마다 1 인 줄 수: [31]
```

**읽는 법**

- 엔진 30대, 수명 130~219. 0 이 4489 · 1 이 930(17.2 %), 약 1 대 5.
- 검산 True. 엔진마다 1 이 정확히 31줄(RUL 0~30) → 30대 x 31줄 = 930.

**비유**: 받은 거스름돈은 믿더라도 한 번 세어 본다. 남이 만든 라벨도 그렇다.

---

## [7] X 와 y 를 가르고 나누기

**하는 것 / 왜:** 센서 6개를 X, failure_soon 을 y 로. 이번에는 평가용을 30 % 로 뗀다.

```python
X = engines[SENSORS]             # 문제지: 센서 6개 (RUL 은 넣지 않는다)
y = engines["failure_soon"]      # 정답지: 곧 고장인가
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y)   # 1 의 비율을 양쪽에 같게
print(X_train.shape, X_test.shape)
print(round(y_train.mean(), 4), round(y_test.mean(), 4), int(y_test.sum()))
```

**실제 화면**

```text
[7] X 와 y 를 가르고 나누기
    X 의 열: ['s2', 's3', 's4', 's7', 's11', 's15'] / RUL 이 들어 있나: False
    학습용: (3793, 6) / 평가용: (1626, 6)
    1 의 비율 - 학습용 0.1716 / 평가용 0.1716 / 평가용의 1: 279 줄
```

**읽는 법**

- 3793줄로 배우고 1626줄로 시험. 1 의 비율이 양쪽 0.1716 으로 같다. 평가용의 곧 고장은 279줄.

**비유**: 반을 두 팀으로 나눌 때 달리기 빠른 학생이 한쪽에 몰리지 않게 골고루 나누는 것이 stratify 다.

---

## [8] 숲을 학습시키고 예측하기

**하는 것 / 왜:** 랜덤 포레스트를 학습하고 예측한 뒤, 어느 센서가 많이 쓰였는지 본다.

```python
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
print(pd.Series(y_pred).value_counts().to_dict())                  # 0 과 1 이 다 나왔나

importance = pd.Series(model.feature_importances_, index=SENSORS)  # 중요도에 이름 붙이기
print(importance.sort_values(ascending=False).round(3).to_string())
```

**실제 화면**

```text
[8] 숲 학습·예측·중요도
    예측 개수: {0: 1360, 1: 266}
    중요도 (큰 순)
s7     0.310
s2     0.279
s15    0.189
s11    0.113
s4     0.065
s3     0.044
```

**읽는 법**

- 0 이 1360, 1 이 266. 둘 다 나왔으니 성공.
- 중요도 1위 s7(0.310), 2위 s2(0.279), 꼴찌 s3. 숲을 100번 다시 심으면 **14번은 s2 가 1위**다. 확실한 건 맨 아래 s3 뿐.

**비유**: 100번 뽑으면 14번은 1등이 바뀌는 반장 선거다. 1등을 너무 믿지 말고, 매번 꼴찌인 후보만 확실하다고 본다.

---

## [9] 정확도의 함정과 혼동행렬

**하는 것 / 왜:** '전부 정상' 과 숲을 나란히 놓고, 네 칸으로 놓침을 센다(20 단원 복습).

```python
all_zero = np.zeros(len(y_test), dtype=int)       # '전부 정상' 이라고만 답하는 답안지
print(round(accuracy_score(y_test, all_zero) * 100, 1))   # 공짜 점수
print(round(accuracy_score(y_test, y_pred) * 100, 1))     # 숲의 점수

cm = confusion_matrix(y_test, y_pred)
tn, fp, fn, tp = cm.ravel()                       # 통과, 헛맞춤, 놓침, 맞춤
print("맞춤", tp, "/ 놓침", fn, "/ 헛맞춤", fp)
print(round(precision_score(y_test, y_pred), 3))  # 경보 중 진짜
print(round(recall_score(y_test, y_pred), 3))     # 진짜 중 잡은 것
print(round(f1_score(y_test, y_pred), 3))         # 둘의 조화평균
print(classification_report(y_test, y_pred, digits=3))
```

**실제 화면**

```text
[9] 정확도의 함정과 혼동행렬
    정확도 - '전부 정상' 82.8 % / 숲 96.1 %
      예측 0  예측 1
실제 0  1322    25
실제 1    38   241
    맞춤 241 / 놓침 38 / 헛맞춤 25
    정밀도 0.906 / 재현율 0.864 / F1 0.884
              precision    recall  f1-score   support

           0      0.972     0.981     0.977      1347
           1      0.906     0.864     0.884       279

    accuracy                          0.961      1626
   macro avg      0.939     0.923     0.931      1626
weighted avg      0.961     0.961     0.961      1626
```

**읽는 법**

- '전부 정상' 82.8 % 대 숲 96.1 %. 13.3 %p 위.
- 곧 고장 279줄 중 241줄 잡고 **38줄 놓침**. 재현율 0.864(100건 중 86건쯤), 정밀도 0.906(경보 266번 중 241번이 진짜).
- 용어: **정밀도** = 경보를 얼마나 믿나. **재현율** = 얼마나 안 놓치나. **F1** = 둘의 조화평균. (20 단원 복습)

**비유**: 그물로 물고기 잡기. 재현율은 연못의 물고기 중 몇 마리를 건졌나, 정밀도는 그물에 든 것 중 쓰레기 말고 진짜 물고기가 얼마인가.

---

## [10] 임계값 0.3 · 0.5 · 0.7 - 두 공장의 선택

**하는 것 / 왜:** 확률을 자르는 선을 옮기며 놓침과 헛맞춤이 어떻게 맞바뀌는지 본다.

```python
proba = model.predict_proba(X_test)[:, 1]                # 줄마다 '1 일 확률'
for t in (0.3, 0.5, 0.7):
    pred_t = (proba > t).astype(int)                     # t 를 '넘으면' 1 (predict 와 같은 방식)
    r = round(recall_score(y_test, pred_t), 3)
    p = round(precision_score(y_test, pred_t), 3)
    n_miss = int(((pred_t == 0) & (y_test == 1)).sum())    # 놓침
    n_false = int(((pred_t == 1) & (y_test == 0)).sum())   # 헛맞춤
    print(t, r, p, n_miss, n_false)
```

**실제 화면**

```text
[10] 임계값 0.3 · 0.5 · 0.7
 임계값   재현율   정밀도    F1  놓침  헛맞춤
 0.3 0.950 0.820 0.880  14   58
 0.5 0.864 0.906 0.884  38   25
 0.7 0.774 0.943 0.850  63   13
    0.5 초과로 자른 것 = predict 인가: True / 확률이 딱 0.5 인 줄: 4
```

**읽는 법**

- 0.3: 놓침 14 · 헛맞춤 58 / 0.5: 38 · 25 / 0.7: 63 · 13. **한쪽을 줄이면 다른 쪽이 는다.** F1 은 0.5 가 가장 높다.
- 24시간 라인(놓침이 비쌈) → 0.3 쪽. 인력이 적은 작은 공장(헛걸음이 비쌈) → 0.7 쪽. 정답이 아니라 공장 사정이 정한다.
- 확률이 딱 0.5 인 줄이 4개. predict 는 '초과' 라서 0 으로 둔다.

**비유**: 학교 보건실의 열 기준이다. 37.5도를 37.0도로 내리면 아픈 학생을 덜 놓치지만 멀쩡한 학생도 집에 간다. 다른 점: 놓친 엔진은 멈춘 뒤에야 안다. 그래서 선을 미리 정한다.

---

## [11] 두 모델을 함께 보기

**하는 것 / 왜:** 이상탐지('지금 이상한가')와 고장분류('곧 고장인가')를 하나의 판단으로 묶는다.

```python
def combine(anomaly, soon):              # 두 모델의 0/1 을 받아
    if anomaly == 1 and soon == 1:       # 둘 다 경고
        return "최우선 점검"
    if anomaly == 1 or soon == 1:        # 한쪽만 경고해도 무시하지 않는다
        return "관찰 대상"
    return "정상 운영"

for a in (1, 0):                         # 네 가지 경우를 다 만들어 본다
    for s in (1, 0):
        print(a, s, combine(a, s))
```

**실제 화면**

```text
[11] 두 모델 함께 보기
 이상탐지  고장분류  정비 판단
    1     1 최우선 점검
    1     0  관찰 대상
    0     1  관찰 대상
    0     0  정상 운영
             모델          데이터                         결과               시사점
IsolationForest      소리 220줄        이상 40줄, 정답 일치 0.918 작게 튄 정상도 이상으로 잡는다
   RandomForest 엔진 평가용 1626줄 재현율 0.864, F1 0.884, 놓침 38     놓친 줄은 따로 관찰한다
    설비 - 소리 자료: ['M01', 'M02', 'M03', 'M04', 'M05', 'M06'] / 엔진 자료: 엔진 1 ~ 30
```

**읽는 법**

- 셋째 줄(이상탐지 0 · 고장분류 1)이 교재 표에 없던 칸. '한쪽만 경고해도 무시 금지' 규칙대로 관찰 대상.
- 이상탐지는 정답이 필요 없어 새 설비에도 바로 쓴다. 고장분류는 과거 고장 기록이 있어야 한다.
- 소리 설비(M01~M06)와 엔진(1~30)은 **같은 설비가 아니다**. 그래서 설비마다 채울 수는 없고, 같은 엔진에 붙이는 일은 [20] 에서 한다.

**비유**: 연기 감지기와 열 감지기다. 둘 다 울리면 바로 대피, 하나만 울려도 가서 확인한다.

---

# ④ RUL 회귀 - 몇 사이클 남았나

## [12] 분류는 '언제' 를 모른다

**하는 것 / 왜:** 같은 '1(곧 고장)' 안에도 급한 정도가 다르다는 걸 보고, 숫자를 맞히는 회귀로 넘어간다.

```python
is_engine1 = engines["unit_id"] == 1
is_3_or_29 = engines["RUL"].isin([3, 29])         # RUL 이 3 이거나 29 인 줄
print(engines[is_engine1 & is_3_or_29][["unit_id", "cycle", "RUL", "failure_soon"]].to_string())

soon_index = X_test.index[y_pred == 1]            # 숲이 1 이라 한 줄의 번호
soon_rows = engines.loc[soon_index]               # 그 번호로 원래 표에서 꺼내기
print(soon_rows["RUL"].min(), soon_rows["RUL"].max(), soon_rows["RUL"].median())
```

**실제 화면**

```text
[12] 분류는 '언제' 를 모릅니다
     unit_id  cycle  RUL  failure_soon
179        1    180   29             1
205        1    206    3             1
    숲이 1 이라 한 266 줄의 실제 RUL: 0 ~ 47 / 가운데값 15.5
    전부 5419 줄에서 RUL == 마지막 cycle - cycle 인가: True
```

**읽는 법**

- RUL 3 도 29 도 똑같이 1. 하나는 당장 멈춰야 하고 하나는 부품을 주문할 여유가 있다.
- 숲이 1 이라 한 266줄의 실제 RUL 은 0~47 로 제각각.
- 용어: **분류** = 정해진 갈래 고르기(객관식). **회귀** = 이어지는 숫자 맞히기(숫자 주관식).

**비유**: 분류는 객관식, 회귀는 숫자 주관식이다. 다른 점: 시험 주관식은 맞다/틀리다로 채점하지만 회귀는 '얼마나 가깝나' 로 채점한다. 몸무게 60kg 을 61 이라고 하면 거의 맞은 것이다.

---

## [13] 회귀 채점 - MAE · RMSE · r2

**하는 것 / 왜:** 회귀에는 정밀도·재현율이 없다. 대신 **빗나간 거리**를 잰다. 숫자 3개로 손 계산부터 한다. (실행 확인)

```python
actual = np.array([80, 50, 100])        # 실제 남은 수명
guess = np.array([78, 60, 95])          # 예측
gap = np.abs(actual - guess)            # 차이의 절대값 (부호를 없앤 거리)
print(gap, round(gap.mean(), 2))        # 평균 = MAE
print(round(mean_absolute_error(actual, guess), 2))     # 함수로도 같은 값

mse = mean_squared_error(actual, guess)                 # 차이를 제곱해서 평균
print(mse, round(np.sqrt(mse), 2))                      # 제곱근 = RMSE

guess_big = np.array([80, 50, 117])     # 둘은 딱 맞고 하나만 17 빗나감
big_mse = mean_squared_error(actual, guess_big)
print(round(mean_absolute_error(actual, guess_big), 2), round(np.sqrt(big_mse), 2))
print(round(r2_score(actual, guess), 3))
```

**실제 화면**

```text
[13] 회귀 채점 - MAE · RMSE · r2
    차이(절대값): [ 2 10  5] -> MAE 5.67 / 함수로 5.67
    MSE 43.0 -> RMSE 6.56
    하나만 크게 빗나가면 - 차이 [ 0  0 17] -> MAE 5.67 / RMSE 9.81
    r2 - 이 예측 0.898 / 평균만 찍으면 0.0
```

**읽는 법**

- 차이 2·10·5 → MAE 5.67. 제곱 평균 43.0 → RMSE 6.56.
- 차이 0·0·17 은 MAE 가 똑같이 5.67 인데 **RMSE 는 9.81** 로 뛴다. RMSE 는 크게 빗나간 것을 더 혼낸다.
- RMSE 는 늘 MAE 이상. 둘의 차이가 크면 '가끔 크게 빗나간다' 는 신호.
- 용어: **MAE** = 빗나간 거리의 평균(단위가 cycle 그대로라 읽기 쉽다). **MSE** = 차이의 제곱 평균. **RMSE** = MSE 의 제곱근.
- 용어: **r2(결정계수)** = 평균만 찍는 것보다 얼마나 나은가. 1 완벽, 0 은 평균 찍기와 같음.

**비유**: 과녁 맞히기. MAE 는 화살이 가운데서 평균 몇 칸 떨어졌나, RMSE 는 멀리 날아간 화살에 벌점을 더 매기는 채점. 다른 점: RUL 은 길게 빗나가면 사고, 짧게 빗나가면 비용이다([16]).

---

## [14] 선형회귀로 RUL 맞히기

**하는 것 / 왜:** 센서 6개로 남은 수명을 맞히는 가장 단순한 모델. 정답(y)만 RUL 로 바꾸면 나머지는 같다.

```python
y_rul = engines["RUL"]                       # 정답이 0/1 이 아니라 숫자 RUL
Xr_train, Xr_test, yr_train, yr_test = train_test_split(
    X, y_rul, test_size=0.3, random_state=42)    # 회귀라서 stratify 는 쓰지 않는다
reg = LinearRegression()
reg.fit(Xr_train, yr_train)
rul_pred = reg.predict(Xr_test)
print(rul_pred[:5].round(1))                 # 소수가 붙은 숫자가 나온다

print(pd.Series(reg.coef_, index=SENSORS).round(3).to_string())   # 센서별 기울기 6개
print(round(reg.intercept_, 2))              # 절편 1개

scaler = StandardScaler().fit(Xr_train)      # 크기 맞추기: 기준은 학습용에서만 잰다
train_scaled = scaler.transform(Xr_train)    # 학습용도 평가용도 같은 기준으로 바꾼다
test_scaled = scaler.transform(Xr_test)
scaled_model = LinearRegression().fit(train_scaled, yr_train)
rul_pred_scaled = scaled_model.predict(test_scaled)
print(np.abs(rul_pred - rul_pred_scaled).max() < 1e-6)   # 예측이 같은가 (1e-6 = 0.000001)
```

**실제 화면**

```text
[14] 선형회귀로 RUL 맞히기
    예측 앞 5개: [ 57.7  60.3 107.4  97.1 130.2]
    기울기 (다른 센서는 그대로 두고 이 센서만 1 오르면 RUL 이 바뀌는 양)
s2     -6.388
s3     -0.407
s4     -0.600
s7      7.539
s11   -15.448
s15   -63.253
    절편: 2856.99
    센서마다 값이 움직이는 폭(가장 큰 값 - 가장 작은 값): {'s2': 8.82, 's3': 44.37, 's4': 35.98, 's7': 11.26, 's11': 2.79, 's15': 0.85}
    스케일링 한 예측과의 차이가 0.000001 보다 작은가: True
```

**읽는 법**

- 예측이 57.7, 60.3 처럼 이어지는 숫자. 모델의 전부는 **숫자 7개**(기울기 6 + 절편 1).
- `예측 = 절편 + 기울기1 x 센서1 + ... + 기울기6 x 센서6`
- 기울기가 양수인 건 s7 뿐 - s7 이 크면 RUL 이 길다.
- 스케일링을 해도 예측이 같다(True). 선형회귀에서는 선택 사항.
- 용어: **선형회귀** = 가장 잘 맞는 직선(입력이 여럿이면 판)을 긋는 모델.

**비유**: 키로 신발 크기를 맞히는 식 '신발 = 기본값 + 키 x 얼마' 를 데이터에서 찾아내는 것이다. 여기서는 키 대신 센서가 여섯 개다.

**함정**: s15 의 기울기 -63 이 가장 커 보여도 '가장 중요' 가 아니다. s15 는 전체에서 0.85 만 움직인다. 폭이 다른 센서의 기울기는 바로 비교 못 한다. 그리고 스케일러의 fit 에 평가용을 넣으면 그것도 누수다.

---

## [15] MAE · RMSE · r2 로 채점

**하는 것 / 왜:** 평가용 1626줄을 채점한다. '평균만 찍기'(공짜 점수)와 비교하고, 엔진째로 나눠도 같은지 본다.

```python
mae = mean_absolute_error(yr_test, rul_pred)
rmse = np.sqrt(mean_squared_error(yr_test, rul_pred))
print(round(mae, 2), round(rmse, 2), round(r2_score(yr_test, rul_pred), 3))

mean_guess = np.full(len(yr_test), yr_train.mean())   # 학습용 평균 하나로 다 채운 답안지
print(round(mean_absolute_error(yr_test, mean_guess), 2))

block_pred = pd.Series(0.0, index=engines.index)      # 예측을 채울 빈 칸
for k in range(5):
    test_units = list(range(6 * k + 1, 6 * k + 7))    # 엔진 6대씩: 1~6, 7~12, ...
    is_test = engines["unit_id"].isin(test_units)
    m = LinearRegression().fit(X[~is_test], y_rul[~is_test])   # 나머지 24대로만 학습
    block_pred[is_test] = m.predict(X[is_test])                # 이 6대를 맞힌다
print(round(mean_absolute_error(y_rul, block_pred), 2))
```

**실제 화면**

```text
[15] MAE · RMSE · r2 로 채점
           0     1      2      3      4     5     6      7
실제 RUL  58.0  71.0  109.0  127.0  140.0  67.0  78.0  158.0
예측 RUL  57.7  60.3  107.4   97.1  130.2  58.1  55.8  119.8
    MAE 12.87 / RMSE 16.73 / r2 0.909
    (가) 평균만 찍으면 - MAE 47.18 / RMSE 55.48
    (나) 엔진째로 나누면 - MAE 12.98 / RMSE 16.77
```

**읽는 법**

- MAE 12.87 = 평균 13 사이클쯤 빗나간다. RMSE 16.73, r2 0.909.
- 평균만 찍으면 MAE 47.18. 모델이 빗나감을 크게 줄였다.
- 엔진째로 나눠도 MAE 12.98 로 비슷. 숫자 7개짜리 모델은 옆 사이클을 **외울 자리가 없다**. 그래도 원칙은 엔진째로 나누기.

**비유**: 급식 대기 시간을 맞힐 때 '늘 10분' 이라고만 하는 친구가 공짜 점수다. 줄 길이를 보고 맞히는 내가 그 친구보다 얼마나 나은지가 실력.

---

## [16] 길게 빗나가면 위험 - 과대예측과 과소예측 + 그림 ②

**하는 것 / 왜:** 같은 크기의 오차라도 **방향**에 따라 위험이 다르다. MAE 는 방향을 지우므로 따로 센다.

```python
real = yr_test.to_numpy()                  # 실제 RUL (이름표 떼기)
err = rul_pred - real                      # + 면 실제보다 길게 봄(과대), - 면 짧게 봄(과소)
print(int((err > 0).sum()), int((err < 0).sum()))

near_end = real <= 30                      # 실제로 곧 고장인 줄
over = err > 0                             # 과대예측인 줄
print(round(over[near_end].mean() * 100, 1), "%")           # 곧 고장인 줄 중 과대예측 비율
print(int((near_end & (rul_pred > 30)).sum()))              # 위험한데 안전하다고 본 줄

plt.scatter(real, rul_pred, s=6)              # 가로 실제, 세로 예측
plt.plot([0, 220], [0, 220], color="black")   # 대각선 = 딱 맞은 자리
plt.show()
```

**실제 화면**

```text
[16] 과대예측과 과소예측
    과대예측 781 줄 / 과소예측 845 줄 / 딱 맞음 0 줄
    실제 RUL 30 이하 287 줄 중 과대예측 163 줄, 56.8 %
    실제 RUL 100 초과 720 줄 중 과대예측 274 줄, 38.1 %
    실제는 30 이하인데 예측은 30 을 넘은 줄: 36 / 287
    30 넘게 빗나간 줄: 129 / 가장 길게 본 것 + 65.6 / 가장 짧게 본 것 -47.2
    그림 저장: outputs/21_정비판단_RUL/그림2_RUL_실제와_예측.png
```

**읽는 법**

- 과대 781 · 과소 845. 그런데 **실제 RUL 30 이하에서는 과대가 56.8 %**, 끝 무렵에 위험한 쪽으로 기운다. 100 초과에서는 38.1 %.
- 실제 30 이하인데 30 을 넘게 예측해 즉시정비에서 빠진 줄이 287줄 중 36줄. 가장 길게 본 줄은 +65.6.
- 그림에서 대각선 위 = 과대예측(위험). 점 구름이 휘는 건 직선 하나로는 못 따라가기 때문.
- 용어: **과대예측** = 예측이 실제보다 긺(정비를 미룸 → 사고). **과소예측** = 짧음(일찍 정비 → 비용만).

**비유**: 버스가 5분 뒤 오는데 10분 뒤라고 믿으면(과대) 버스를 놓치고, 10분 뒤인데 5분이라 믿으면(과소) 조금 일찍 나가 기다릴 뿐이다.

---

## [17] 등급 정책과 MAE 안전 여유

**하는 것 / 왜:** 예측 RUL 을 세 등급으로 바꾼다. 'MAE 만큼 여유를 두면 안전하다' 는 말이 맞는지 잰다.

```python
rul_clip = np.clip(rul_pred, 0, None)      # 0 보다 작은 예측은 0 으로 (남은 수명은 음수일 수 없다)

# pd.cut = 숫자를 구간 이름으로 바꾸기. 구간의 오른쪽 끝을 포함한다
#   30 이하 -> 즉시정비 / 30 초과 60 이하 -> 계획정비 / 60 초과 -> 정상운영
grade = pd.cut(rul_clip, bins=BINS, labels=GRADES)
print(pd.Series(grade).value_counts().reindex(GRADES).to_dict())   # reindex = 순서 고정

inside = np.abs(err) <= mae                # 오차가 MAE 안에 드는 줄
print(round(inside.mean() * 100, 1), "%")
print(round(np.quantile(np.abs(err), 0.9), 1))   # 열에 아홉을 덮으려면 여유가 얼마?
```

**실제 화면**

```text
[17] 등급 정책과 MAE 안전 여유
    음수 예측: 28 줄 -> 자른 뒤 가장 작은 값 0.0
    경계 확인 - 30, 30.1, 60, 60.1 -> ['즉시정비', '계획정비', '계획정비', '정상운영']
    평가용 등급: {'즉시정비': 271, '계획정비': 263, '정상운영': 1092}
    교재 예 - 예측 25, MAE 13 -> 12 ~ 38
    |오차| 가 MAE 12.87 안에 드는 줄: 59.6 %
    과대예측이 MAE 를 넘은 줄: 304 / 열에 아홉(90 %)을 덮는 여유: 28.4
```

**읽는 법**

- 음수 예측 28줄은 0 으로. 30 은 즉시정비, 60 은 계획정비(경계가 안 겹치게).
- 즉시 271 · 계획 263 · 정상 1092.
- MAE(12.87) 여유 안에 드는 줄은 **59.6 % 뿐**. 열에 넷은 밖이다. 과대예측이 MAE 를 넘은 줄도 304개.
- 열에 아홉을 덮으려면 여유가 **28.4**. 얼마나 둘지는 정책이다.
- 용어: **안전 여유** = 예측 앞뒤로 두는 여분(예측 25, MAE 13 → 12~38).

**비유**: 버스가 '평균 5분' 늦는다고 5분만 여유를 두면, 5분보다 더 늦는 날에는 지각한다. 평균은 보장이 아니다.

---

# ⑤ 통합

## [18] 스냅샷 30대에 등급 매기기

**하는 것 / 왜:** 엔진 30대의 '지금' 한 줄씩을 보고 남은 수명을 예측해 등급을 매긴다.

```python
snap = pd.read_csv(SNAPSHOT)
snap = snap.astype({"unit_id": int, "cycle": int, "RUL": int, "failure_soon": int})   # 1.0 -> 1

snap_pred = reg.predict(snap[SENSORS])              # [14] 의 모델로 예측
snap_pred = np.clip(snap_pred, 0, None)             # 음수는 0 으로
snap["예측 RUL"] = snap_pred.round(1)
snap["등급"] = pd.cut(snap_pred, bins=BINS, labels=GRADES)
print(snap["등급"].value_counts().reindex(GRADES).to_dict())

urgent = snap[snap["등급"] == "즉시정비"]                    # 급한 엔진만
urgent = urgent.sort_values("예측 RUL", kind="stable")       # 적게 남은 순
print(urgent.set_index("unit_id")["예측 RUL"].to_dict())
```

**실제 화면**

```text
[18] 스냅샷 30대에 등급 매기기
   unit_id  cycle      s2       s3       s4      s7    s11    s15    RUL  failure_soon
0      1.0  105.0  645.14  1590.75  1408.97  551.18  48.47  8.705  104.0           0.0
1      2.0  119.0  645.41  1594.91  1409.45  550.40  48.68  8.682   97.0           0.0
2      3.0   80.0  645.03  1600.04  1418.79  549.96  48.63  8.749   52.0           0.0
    크기: (30, 10) / float64 인 열: 10 개
    엔진마다 한 줄인가: True / 지금이 수명의 50.2 ~ 95.5 % 지점
    등급별 엔진 수: {'즉시정비': 7, '계획정비': 13, '정상운영': 10} / 함께 적을 MAE 12.87
    즉시정비 - 예측 RUL 작은 순 {엔진: 예측 RUL}: {10: 5.5, 20: 12.6, 30: 14.1, 19: 18.6, 17: 21.2, 9: 26.7, 29: 28.2}
```

**읽는 법**

- 즉시 7 · 계획 13 · 정상 10. 1순위는 엔진 10(예측 5.5).
- 엔진마다 한 줄(is_unique True). 지금은 수명의 50.2~95.5 % 지점.
- 정답 열(RUL·failure_soon)도 들어 있지만 예측에는 센서 6개만 쓴다.
- 교재의 D 실습 다섯: D-1 은 실습 A([2]~[5]), D-2 는 고장 분류([7]~[9])를 리포트 꼴로 다시 정리, D-3 이 여기, D-4·D-5 는 [20].
- 용어: **스냅샷(snapshot)** = 한 순간을 찍은 사진. 엔진마다 지금 한 줄.

**비유**: 전교생 30명의 오늘 체온을 한 번씩 재서 '병원 / 보건실 / 교실' 로 나누는 것과 같다.

---

## [19] 스냅샷은 새 엔진이 아니다 - 누수 점검

**하는 것 / 왜:** 스냅샷이 학습 때 이미 본 줄인지 확인하고, 그 엔진을 통째로 뺀 뒤 다시 맞혀 본다.

```python
cols = list(engines.columns)
same_rows = snap[cols].merge(engines, on=cols, how="inner")   # 10열이 전부 같은 줄만 남는다
print(len(same_rows), "/", len(snap))                         # 남은 수 = 이미 있던 줄 수

fair_rul = pd.Series(0.0, index=snap.index)      # 공정한 RUL 예측을 채울 칸
fair_proba = pd.Series(0.0, index=snap.index)    # 공정한 '곧 고장' 확률을 채울 칸
for k in range(5):
    test_units = list(range(6 * k + 1, 6 * k + 7))
    train_rows = ~engines["unit_id"].isin(test_units)    # 이 6대를 뺀 나머지 줄
    pick = snap["unit_id"].isin(test_units)              # 맞힐 6대
    line = LinearRegression().fit(X[train_rows], y_rul[train_rows])
    fair_rul[pick] = line.predict(snap.loc[pick, SENSORS])
    forest = RandomForestClassifier(n_estimators=100, random_state=42)
    forest.fit(X[train_rows], y[train_rows])
    fair_proba[pick] = forest.predict_proba(snap.loc[pick, SENSORS])[:, 1]

fair_rul = fair_rul.clip(lower=0)                        # 음수는 0 으로
fair_grade = pd.cut(fair_rul, bins=BINS, labels=GRADES)
print(fair_grade.value_counts().reindex(GRADES).tolist())
```

**실제 화면**

```text
[19] 스냅샷은 새 엔진이 아닙니다
    ① 학습 표에 10열이 똑같은 줄이 있는 스냅샷: 30 / 30
    ② [14] 선형회귀가 학습에서 본 줄: 20 / [8] 숲이 학습에서 본 줄: 27
    ③ 선형회귀 등급 - 본 줄 그대로 [7, 13, 10] / 엔진째로 빼고 [7, 12, 11]
       등급이 바뀐 엔진: [25] / 예측이 가장 많이 바뀐 폭: 2.0
       숲의 곧 고장 맞힘 - 본 줄 그대로 29 / 30 (본 줄 27 개 중 27 개)
                         엔진째로 빼고 26 / 30 - 틀린 엔진 [8, 17, 27, 28]
```

**읽는 법**

- 스냅샷 30줄이 **30줄 모두** 학습 표에 있다. 새 엔진이 아니다. 선형회귀는 그중 20줄, 숲은 27줄을 정답과 함께 이미 봤다.
- 선형회귀: 엔진째로 빼도 거의 같다(등급이 바뀐 건 엔진 25 하나).
- 숲: 29/30 → **26/30** 으로 떨어졌다. 본 27줄은 전부 맞혔다 - 외운 것이다.
- 그래서 [20] 리포트는 엔진째로 뺀 예측으로 쓴다. 외울 수 있는 모델일수록 이 점검이 중요하다.
- 용어: **누수(leakage)** = 시험에 나올 답이 학습에 섞인 것. 점수가 실력보다 좋게 나온다.

**비유**: 기출문제를 그대로 낸 시험. 공식을 이해한 학생(선형회귀)은 처음 보는 문제도 비슷하게 풀고, 답을 외운 학생(숲)은 본 문제에서만 점수가 높다. 다른 점: 모델은 "본 문제예요" 라고 말해 주지 않는다. 빼고 다시 재야 안다.

---

## [20] 엔진별 종합과 최종 판단 리포트 + 그림 ③

**하는 것 / 왜:** 같은 엔진 30대에 두 모델의 결과를 붙여 최종 리포트를 만들고, 정답으로 채점한다.

```python
report = pd.DataFrame({
    "unit_id": snap["unit_id"],
    "예측 RUL": fair_rul.round(1),
    "등급": fair_grade,
    "곧 고장 확률": fair_proba.round(2),
    "실제 RUL": snap["RUL"],              # 채점용 정답
})
# 최우선: 즉시정비이고 숲도 '곧 고장'
is_urgent = report["등급"] == "즉시정비"
top = report[is_urgent & (fair_proba > 0.5)].sort_values("예측 RUL", kind="stable")

# 추가 관찰: 계획정비지만 MAE 만큼 당기면 30 이하  또는  숲만 '곧 고장'
near = (report["등급"] == "계획정비") & (fair_rul - mae <= 30)
only_forest = (report["등급"] != "즉시정비") & (fair_proba > 0.5)
watch = report[near | only_forest]

# set(a) - set(b) = a 에만 있는 것
truly_soon = report[report["실제 RUL"] <= 30]["unit_id"]                 # 정답: 진짜 급했던 엔진
missed = set(truly_soon) - set(top["unit_id"]) - set(watch["unit_id"])   # 둘 다에서 빠진 엔진
print(top["unit_id"].tolist(), watch["unit_id"].tolist(), missed)

order = report.sort_values("예측 RUL", kind="stable")            # 급한 순
plt.barh(order["unit_id"].astype(str), order["예측 RUL"])       # 막대: 예측 RUL
plt.scatter(order["실제 RUL"], order["unit_id"].astype(str))    # 점: 실제 RUL
plt.show()
```

**실제 화면**

```text
[20] 엔진별 종합과 최종 판단 리포트
    ① 분석 개요 - 소리 220 줄(설비 6대) · 엔진 5419 줄(30대) · 스냅샷 30 대
    ② 모델 결과
              모델          데이터                         결과               시사점
 IsolationForest      소리 220줄        이상 40줄, 정답 일치 0.918 작게 튄 정상도 이상으로 잡는다
    RandomForest 엔진 평가용 1626줄 재현율 0.864, F1 0.884, 놓침 38     놓친 줄은 따로 관찰한다
LinearRegression 엔진 평가용 1626줄      MAE 12.87, RMSE 16.73     MAE 여유로는 모자란다
    ③ 최우선 점검 - 즉시정비이고 숲도 곧 고장
 unit_id  예측 RUL   등급  곧 고장 확률
      10     5.6 즉시정비     0.99
      20    12.3 즉시정비     0.97
      30    14.1 즉시정비     0.98
      19    18.6 즉시정비     0.90
      17    21.8 즉시정비     0.86
       9    27.7 즉시정비     0.70
      29    28.7 즉시정비     0.81
    ④ 추가 관찰 - 계획정비지만 MAE 만큼 당기면 30 이하, 또는 숲만 곧 고장
 unit_id  예측 RUL   등급  곧 고장 확률
       8    37.0 계획정비     0.28
      18    35.6 계획정비     0.33
      26    37.8 계획정비     0.19
      27    31.3 계획정비     0.54
    ⑤ 1순위 판단 문장
      엔진 10: 예측 RUL 5.6 사이클(MAE 12.9 만큼 앞뒤로 두면 0.0 ~ 18.5), 곧 고장 확률 0.99 -> 즉시정비. 다음 운전 전에 점검하고 교체 부품 준비
    ⑥ 정답 대조 - 실제 RUL 30 이하였던 엔진 [8, 9, 10, 19, 20, 28, 29, 30]
       최우선으로 잡음 [9, 10, 19, 20, 29, 30] / 관찰로 잡음 [8] / 놓침 [28]
 unit_id  예측 RUL   등급  곧 고장 확률  실제 RUL
      28    44.9 계획정비     0.08      29
       여유를 28.4 로 넓히면 관찰 대상이 4 대 -> 11 대 / 놓친 엔진이 들어가나: True
    그림 저장: outputs/21_정비판단_RUL/그림3_스냅샷_등급.png
```

**읽는 법**

- 최우선 7대(1순위 엔진 10), 추가 관찰 4대(8·18·26·27).
- 1순위 문장에 네 요소가 다 있다: 엔진 10 / 예측 RUL 5.6·확률 0.99 / 즉시정비 / 점검과 부품 준비.
- 채점: 실제 30 이하 8대 중 6대 최우선, 1대 관찰, **엔진 28 을 놓쳤다**(실제 29, 예측 44.9, 확률 0.08). 같은 센서를 보는 두 모델은 **같이 속는다** - 둘이 말해도 근거가 두 배는 아니다.
- 여유를 28.4 로 넓히면 28 도 잡히지만 관찰 대상이 4대 → 11대. 놓침과 헛걸음의 줄다리기.
- 그림 ③: 막대가 점(실제)보다 길면 과대예측.
- 리포트의 세 부분: 분석 개요 · 모델 결과 · **정비 판단**(무게중심).

**비유**: 같은 참고서로 공부한 두 친구에게 물으면 둘 다 같은 문제를 틀린다. 의견이 같다고 정답은 아니다.

---

# 맨 끝 정리

외울 것 다섯:

1. 모델 숫자는 판단 문장으로 - 대상·근거(숫자)·판단·조치 ([1]·[5]·[20])
2. 한 줄이 무엇인지부터 - 녹음 한 조각인가, 설비 한 대인가 ([2]·[5])
3. 분류는 정확도 말고 놓침부터. 임계값은 공장 사정이 정한다 ([9]·[10])
4. 회귀는 MAE·RMSE 로 재고 과대예측을 따로 센다. MAE 여유는 보장이 아니다 ([15]~[17])
5. 예측할 줄이 학습에 있었는지 확인. 외우는 모델일수록 엔진째로 빼고 다시 ([19])

## 핵심 문법 표

| 문법 | 뜻 | 이 단원 숫자 |
|---|---|---|
| `f"{대상}: {근거} -> {판단}. {조치}"` | 판단 문장 틀 | [1] |
| `np.where(raw == -1, 1, 0)` | 조건이면 1, 아니면 0 | 이상 40줄 |
| `pd.crosstab(정답, 판정)` | 네 칸 표 | 171·9·9·31 |
| `s.idxmax()` | 가장 큰 값의 줄 이름 | M03 |
| `(표 > 경계).all(axis=1)` / `.any(axis=1)` | 한 줄이 모두 / 하나라도 | 35줄 |
| `LinearRegression().fit(X, y)` | 선형회귀 학습 | 숫자 7개 |
| `reg.coef_` / `reg.intercept_` | 기울기 / 절편 | s7 7.539 |
| `mean_absolute_error(실제, 예측)` | MAE | 12.87 |
| `np.sqrt(mean_squared_error(실제, 예측))` | RMSE | 16.73 |
| `r2_score(실제, 예측)` | 평균 찍기보다 얼마나 나은가 | 0.909 |
| `np.clip(값, 0, None)` | 0 보다 작으면 0 | 28줄 |
| `pd.cut(값, bins=경계, labels=이름)` | 숫자를 등급으로 | 271·263·1092 |
| `np.quantile(np.abs(err), 0.9)` | 열에 아홉을 덮는 여유 | 28.4 |
| `a.merge(b, on=열들, how="inner")` | 똑같은 줄 찾기 | 30/30 |

## 함정 모음 (한 줄씩)
- 숫자만 던지고 끝내기 → 네 요소 문장으로.
- 녹음을 설비로 착각하기 → 설비별로 모으면 대상이 바뀐다.
- 중요도 1위를 확신하기 → 이 표는 1위도 흔들린다.
- MAE 만 보기 → 방향이 지워진다. 과대예측을 따로 센다.
- MAE = 안전 여유라고 믿기 → 59.6 % 만 덮는다.
- 기울기 크기로 중요도 비교 → 센서마다 움직이는 폭이 다르다.
- 음수 RUL 그대로 두기 → clip 으로 0.
- 이미 본 줄로 시험 보기 → 엔진째로 빼고 다시.
- 두 모델이 같은 말을 하면 확실하다고 믿기 → 같은 센서면 같이 속는다.

## 30초 복습 OX 퀴즈

1. 정비 판단 문장의 네 요소는 대상·근거·판단·조치다. ( O / X )
2. 소리 표 220줄은 설비 220대라는 뜻이다. ( O / X )
3. 이상탐지 하나만 경고해도 관찰 대상으로 둔다. ( O / X )
4. 분류는 몇 사이클 남았는지 알려 준다. ( O / X )
5. MAE 는 빗나간 거리의 평균이다. ( O / X )
6. RMSE 는 크게 빗나간 것을 더 무겁게 친다. ( O / X )
7. r2 가 0 이면 완벽한 예측이다. ( O / X )
8. 실제보다 길게 본 과대예측이 과소예측보다 위험하다. ( O / X )
9. MAE 만큼 여유를 두면 거의 다 안전하다. ( O / X )
10. 예측 RUL 30 은 이 단원 정책에서 즉시정비다. ( O / X )
11. 스냅샷 30줄은 모델이 처음 보는 새 엔진이다. ( O / X )
12. 임계값을 0.5 에서 0.3 으로 내리면 놓침이 준다. ( O / X )

### OX 정답

1. O
2. X - 설비 6대의 녹음 220조각
3. O
4. X - 0/1 만 안다. 숫자는 회귀가 맞힌다
5. O
6. O
7. X - 1 이 완벽, 0 은 평균 찍기와 같다
8. O
9. X - 59.6 % 만 그 안에 든다
10. O
11. X - 30줄 모두 학습 표에 있던 줄
12. O
