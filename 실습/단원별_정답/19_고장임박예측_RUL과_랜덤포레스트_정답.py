# 19단원 고장 임박 예측: RUL 과 랜덤 포레스트 - 실습문제 정답
# 문제 파일: 실습/단원별_문제/19_고장임박예측_RUL과_랜덤포레스트.py

import os

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


def dp(name):
    """어디서 실행해도 data 폴더의 파일을 찾아 주는 도우미
    예) pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
    """
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
        os.path.join(here, "..", "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)



# =====================================================================
# 문제 1. 남은 수명을 0/1 로 바꾸기
# =====================================================================
print("[문제 1]")
rul = pd.Series([40, 31, 30, 5])
is_soon = rul <= 30                  # 30 이하인가? 줄마다 True / False
label = is_soon.astype(int)          # True 는 1, False 는 0
print("라벨:", label.tolist())
# 해설: '이하' 라서 정확히 30 인 설비도 1 이다. < 를 쓰면 30 이 0 이 되어 틀린다.
# 비유: 키 120cm 이상만 타는 놀이기구처럼, 선은 사람이 정하고 줄마다 예/아니오만 묻는다.
print()

# =====================================================================
# 문제 2. 엔진마다 수명 구하기
# =====================================================================
print("[문제 2]")
df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
life = df.groupby("unit_nr")["time_cycles"].max()   # 엔진별로 묶어 가장 큰 회차
print("수명:", life.to_dict())
# 해설: 마지막 회차가 고장 시점이므로 최댓값이 곧 수명이다. 179 ~ 287 로 제각각이라 회차만으로는 위험을 말할 수 없다.
# 비유: 같은 나이여도 건강이 다른 것처럼, 같은 회차여도 남은 수명이 다르다.
print()

# =====================================================================
# 문제 3. RUL 과 정답 열 만들고 공짜 점수 재기
# =====================================================================
print("[문제 3]")
last = df.groupby("unit_nr")["time_cycles"].transform("max")   # 줄마다 그 엔진의 마지막 회차
df["RUL"] = last - df["time_cycles"]                           # 남은 수명
df["failure_soon"] = (df["RUL"] <= 30).astype(int)             # 곧 고장이면 1
ones = int(df["failure_soon"].sum())                           # 0/1 을 다 더하면 1 의 개수
free = (len(df) - ones) / len(df) * 100                        # '전부 0' 으로 맞는 %
print("전체", len(df), "줄 중 1 은", ones, "줄")
print("공짜 점수:", round(free, 1), "%")
# 해설: 엔진마다 RUL 0~30 의 31줄이 1 이므로 5대 x 31 = 155줄. 공짜 점수가 높으니 모델 점수는 꼭 이것과 나란히 본다.
# 비유: 비 오는 날이 드문 동네에서는 매일 '맑음' 만 외쳐도 점수가 높다.
print()

# =====================================================================
# 문제 4. 나누고, 숲을 키우고, 점수 재기
# =====================================================================
print("[문제 4]")
features = ["s_2", "s_3", "s_4", "s_7", "s_11", "s_15"]
X = df[features]                  # 문제지 (RUL 은 넣지 않는다: 정답 누수)
y = df["failure_soon"]            # 정답지
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
model = RandomForestClassifier(n_estimators=100, random_state=42)   # 나무 100그루
model.fit(X_train, y_train)       # 학습용으로만 공부
pred = model.predict(X_test)      # 처음 보는 문제 풀기
acc = accuracy_score(y_test, pred) * 100        # 맞힌 %
free = (y_test == 0).mean() * 100               # '전부 0' 의 점수
print("학습용", len(X_train), "/ 평가용", len(X_test))
print("숲:", round(acc, 1), "% / 공짜 점수:", round(free, 1), "%")
# 해설: 숲의 점수에서 공짜 점수를 뺀 만큼이 진짜 실력이다. fit 에 평가용을 넣으면 시험 문제로 공부한 것이 된다.
# 비유: 기본 점수를 깔고 주는 시험에서는 '기본보다 얼마나 더' 가 실력이다.
print()

# =====================================================================
# 문제 5. 엔진 5 를 통째로 시험에 내기
# =====================================================================
print("[문제 5]")
is_test = df["unit_nr"] == 5                        # 엔진 5 의 줄이면 True
model5 = RandomForestClassifier(n_estimators=100, random_state=42)
model5.fit(X[~is_test], y[~is_test])                 # ~ 는 뒤집기: 엔진 1~4 로만 공부
pred5 = model5.predict(X[is_test])                  # 엔진 5 를 맞혀 본다
true5 = y[is_test].to_numpy()                       # 엔진 5 의 정답 (이름표 떼기)
hit = int(((pred5 == 1) & (true5 == 1)).sum())      # 맞춤
miss = int(((pred5 == 0) & (true5 == 1)).sum())     # 놓침: 고장인데 괜찮다고 함
false = int(((pred5 == 1) & (true5 == 0)).sum())    # 헛맞춤: 괜찮은데 고장이라 함
print("맞춤", hit, "/ 놓침", miss, "/ 헛맞춤", false)
proba5 = model5.predict_proba(X[is_test])[:, 1]     # 1일 확률 = 1 에 투표한 나무 비율
cycles = df.loc[is_test, "time_cycles"].to_numpy()  # 엔진 5 의 운전 회차
print("가장 큰 확률:", proba5.max(), "/ 처음 0.5 를 넘은 회차:", cycles[proba5 > 0.5][0])
importance = pd.Series(model5.feature_importances_, index=features)   # 중요도에 센서 이름 붙이기
print("중요도 1위:", importance.idxmax())
# 해설: 평가용 엔진은 학습 때 한 줄도 안 보여 줘야 '새 엔진' 실력이다. 중요도 1위는 원인이 아니라 먼저 살펴볼 단서다.
# 비유: 같은 반 친구와만 연습하다 다른 학교와 시합해야 진짜 실력을 안다.
print()
