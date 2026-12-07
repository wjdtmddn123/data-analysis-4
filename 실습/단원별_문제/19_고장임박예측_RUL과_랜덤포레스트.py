# =====================================================================
# 19단원 실습문제 - 고장 임박 예측: RUL 과 랜덤 포레스트   (5문제, 쉬움 -> 어려움)
# =====================================================================
# 푸는 법
#   1) 문제 설명을 읽고 "# 여기에 작성" 아래에 코드를 씁니다.
#   2) 실행해서 내 화면을 [기대 출력] 과 비교합니다. (# | 뒤가 화면에 나올 글자)
#   3) 막히면 바로 아래 힌트를 1단계부터 하나씩 봅니다.
#      그래도 막히면 가이드/19_고장임박예측_RUL과_랜덤포레스트.md 를 봅니다.
#      정답은 실습/단원별_정답/19_고장임박예측_RUL과_랜덤포레스트_정답.py 에 있습니다.
#   - 문제마다 구분선과 [문제 N] 이 먼저 찍힙니다. 정답 화면과 나란히 비교하세요.
#   - 문제 1 부터 차례로 푸세요. 앞 문제에서 만든 것을 뒤 문제가 쓰기도 합니다.
# 쓰는 데이터: 20_cmapss_fd001_sample.csv (엔진 5대, 1116행). 가이드의 표와 다른 표입니다.
#   unit_nr = 엔진 번호, time_cycles = 운전 회차, s_1 ~ s_21 = 센서
#   엔진마다 고장 날 때까지 기록된 표라서, 마지막 회차가 곧 고장 시점입니다.
# =====================================================================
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




# ---------------------------------------------------------------------
# 문제 1 (쉬움). 남은 수명을 0/1 로 바꾸기
# ---------------------------------------------------------------------
# 배운 것: 가이드 19 [5] - (열 <= 숫자).astype(int)
# 아래 rul 은 설비 4대의 남은 수명입니다. (연습용으로 만든 데이터)
# 30 이하면 1(곧 고장), 아니면 0 으로 바꿔 리스트로 찍으세요.
#     rul = pd.Series([40, 31, 30, 5])
# [기대 출력]
# | 라벨: [0, 0, 1, 1]

print("=" * 50)
print("[문제 1]")
# 여기에 작성

# ---- 문제 1 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 합격선 긋기입니다. 선(30) 이하인지 하나씩 물어보고, 예/아니오를 1/0 으로 바꿉니다.
#   힌트 2: 표의 열에 비교 기호를 쓰면 줄마다 True/False 가 나옵니다. "이하"는 같은 것도 들어갑니다.
#           True/False 를 1/0 으로 바꾸는 것은 .astype(...) 입니다.
#   마지막 힌트: (밑줄 ____ 을 채우세요)
#           rul = pd.Series([40, 31, 30, 5])
#           is_soon = rul ____ 30
#           label = is_soon.astype(____)
#           print("라벨:", label.tolist())


# ---------------------------------------------------------------------
# 문제 2 (쉬움). 엔진마다 수명 구하기
# ---------------------------------------------------------------------
# 배운 것: 가이드 19 [4] - groupby(열)[열].max()
# 20_cmapss_fd001_sample.csv 를 df 로 읽고, 엔진(unit_nr)마다 가장 큰 time_cycles(=수명)를
# 구해 사전 모양으로 찍으세요. (df 는 문제 3, 4, 5 에서 계속 씁니다.)
# [기대 출력]
# | 수명: {1: 192, 2: 287, 3: 179, 4: 189, 5: 269}

print("=" * 50)
print("[문제 2]")
# 여기에 작성

# ---- 문제 2 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 일기장 5권이 한 묶음입니다. 사람(엔진)별로 나눈 뒤, 각자 마지막 쪽 번호를 보면 됩니다.
#   힌트 2: 묶기는 groupby("묶을 열"). 뒤에 ["볼 열"] 을 붙이고, 가장 큰 값을 구하는 함수를 부릅니다.
#           사전 모양은 .to_dict().
#   마지막 힌트: (밑줄 ____ 을 채우세요)
#           df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
#           life = df.groupby("____")["time_cycles"].____()
#           print("수명:", life.to_dict())


# ---------------------------------------------------------------------
# 문제 3 (보통). RUL 과 정답 열 만들고 공짜 점수 재기
# ---------------------------------------------------------------------
# 배운 것: 가이드 19 [3]·[5]·[6] - transform("max"), 0/1 라벨, 공짜 점수
# 문제 2 의 df 에
#   ① RUL 열 = 그 엔진의 마지막 time_cycles - 지금 time_cycles
#   ② failure_soon 열 = RUL 이 30 이하면 1, 아니면 0
# 을 만들고, 1 의 개수와 '전부 0' 이라고만 답할 때 맞는 %(소수 첫째)를 찍으세요.
# [기대 출력]
# | 전체 1116 줄 중 1 은 155 줄
# | 공짜 점수: 86.1 %

print("=" * 50)
print("[문제 3]")
# 여기에 작성

# ---- 문제 3 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 책의 마지막 쪽에서 지금 쪽을 빼면 남은 쪽수입니다. 다만 5권의 마지막 쪽이 다 다르니,
#           줄마다 "이 책의 마지막 쪽"을 옆에 적어 둬야 합니다.
#   힌트 2: groupby 결과를 줄마다 다시 붙여 주는 함수가 transform("max") 입니다.
#           0/1 열을 다 더하면(sum) 1 의 개수. 공짜 점수 = 0 의 개수 / 전체 x 100.
#   힌트 3: 틀
#           last = df.groupby(...)["time_cycles"].transform(...)
#           df["RUL"] = last - ...
#           df["failure_soon"] = (... <= 30).astype(int)
#   마지막 힌트: (밑줄 ____ 을 채우세요)
#           last = df.groupby("unit_nr")["time_cycles"].____("max")
#           df["RUL"] = last - df["____"]
#           df["failure_soon"] = (df["RUL"] <= ____).astype(int)
#           ones = int(df["failure_soon"].sum())
#           free = (len(df) - ones) / len(df) * 100
#           print("전체", len(df), "줄 중 1 은", ones, "줄")
#           print("공짜 점수:", round(free, 1), "%")


# ---------------------------------------------------------------------
# 문제 4 (보통). 나누고, 숲을 키우고, 점수 재기
# ---------------------------------------------------------------------
# 배운 것: 가이드 19 [8]·[9]·[11]·[14] - train_test_split, RandomForestClassifier
# 센서 6개를 X, failure_soon 을 y 로 놓고 (문제 3 의 df)
#     features = ["s_2", "s_3", "s_4", "s_7", "s_11", "s_15"]
#   ① 평가용 20 %, random_state=42, stratify=y 로 나누기
#   ② 랜덤 포레스트(나무 100그루, random_state=42) 학습 -> 평가용 예측
#   ③ 학습용·평가용 줄 수, 숲의 정확도(%), 평가용의 공짜 점수(%)를 찍으세요. (소수 첫째)
# [기대 출력]
# | 학습용 892 / 평가용 224
# | 숲: 94.2 % / 공짜 점수: 86.2 %

print("=" * 50)
print("[문제 4]")
# 여기에 작성

# ---- 문제 4 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 문제집 80 % 로 공부하고 20 % 로 시험 봅니다. 시험 문제는 공부할 때 보면 안 됩니다.
#   힌트 2: 받는 순서: X_train, X_test, y_train, y_test.
#           모델은 만들기 -> fit(학습용 문제, 학습용 정답) -> predict(평가용 문제).
#           채점은 accuracy_score(정답, 예측).
#   힌트 3: 공짜 점수는 평가용 정답이 0 인 줄의 비율: (y_test == 0).mean()
#   마지막 힌트: (밑줄 ____ 을 채우세요)
#           features = ["s_2", "s_3", "s_4", "s_7", "s_11", "s_15"]
#           X = df[features]
#           y = df["failure_soon"]
#           X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=____, random_state=42, stratify=____)
#           model = RandomForestClassifier(n_estimators=100, random_state=42)
#           model.fit(____, ____)
#           pred = model.predict(____)
#           acc = accuracy_score(y_test, pred) * 100
#           free = (y_test == 0).mean() * 100
#           print("학습용", len(X_train), "/ 평가용", len(X_test))
#           print("숲:", round(acc, 1), "% / 공짜 점수:", round(free, 1), "%")


# ---------------------------------------------------------------------
# 문제 5 (어려움). 엔진 5 를 통째로 시험에 내기
# ---------------------------------------------------------------------
# 배운 것: 가이드 19 [12]·[14]·[15] - 엔진째 나누기, predict_proba, 중요도
# 문제 4 는 줄을 섞어 나눴습니다. 이번에는 엔진 1~4 로만 배우고, 처음 보는 엔진 5 를 맞힙니다.
# (문제 4 의 X, y, features 를 씁니다)
#   ① 랜덤 포레스트(나무 100, random_state=42)를 엔진 1~4 로 학습
#   ② 엔진 5 의 맞춤 / 놓침 / 헛맞춤 개수
#   ③ 엔진 5 의 '1일 확률' 중 가장 큰 값, 그리고 확률이 0.5 를 처음 넘는 time_cycles
#   ④ 중요도 1위 센서 이름
# [기대 출력]
# | 맞춤 28 / 놓침 3 / 헛맞춤 14
# | 가장 큰 확률: 0.97 / 처음 0.5 를 넘은 회차: 204
# | 중요도 1위: s_7
# 생각해 볼 것: 한 번 0.5 를 넘었다고 바로 멈춰야 할까요? (한 줄만 튄 것일 수도 있습니다)

print("=" * 50)
print("[문제 5]")
# 여기에 작성

# ---- 문제 5 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 네 명과만 연습하고, 처음 보는 다섯째 선수와 시합합니다. 먼저 "이 줄이 엔진 5 인가?" 표를 만드세요.
#   힌트 2: 엔진 5 인 줄: df["unit_nr"] == 5. 그 반대는 앞에 ~ 를 붙입니다. X[조건] 처럼 줄을 고릅니다.
#           놓침 = 예측 0 인데 실제 1, 헛맞춤 = 예측 1 인데 실제 0.
#   힌트 3: 1일 확률은 predict_proba(문제지)[:, 1]. 엔진 5 의 회차는 df.loc[조건, "time_cycles"].to_numpy().
#           회차[확률 > 0.5] 로 고른 것 중 첫 번째는 [0].
#           중요도는 pd.Series(model.feature_importances_, index=features), 가장 큰 이름은 idxmax().
#   마지막 힌트: (밑줄 ____ 을 채우세요)
#           is_test = df["unit_nr"] == 5
#           model5 = RandomForestClassifier(n_estimators=100, random_state=42)
#           model5.fit(X[____], y[____])
#           pred5 = model5.predict(X[is_test])
#           true5 = y[is_test].to_numpy()
#           hit = int(((pred5 == 1) & (true5 == 1)).sum())
#           miss = int(((pred5 == ____) & (true5 == ____)).sum())
#           false = int(((pred5 == ____) & (true5 == ____)).sum())
#           print("맞춤", hit, "/ 놓침", miss, "/ 헛맞춤", false)
#           proba5 = model5.____(X[is_test])[:, 1]
#           cycles = df.loc[is_test, "time_cycles"].to_numpy()
#           print("가장 큰 확률:", proba5.max(), "/ 처음 0.5 를 넘은 회차:", cycles[proba5 > 0.5][0])
#           importance = pd.Series(model5.____, index=features)
#           print("중요도 1위:", importance.idxmax())
