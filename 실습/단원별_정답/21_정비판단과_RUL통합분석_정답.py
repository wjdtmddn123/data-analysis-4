# 21단원 정비 판단과 RUL 통합 분석 - 실습문제 정답
# 문제 파일: 실습/단원별_문제/21_정비판단과_RUL통합분석.py

import os

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error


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


# ---- 준비 코드 (모두 배운 것. 지우지 말고 그대로 두세요) ----
df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
last = df.groupby("unit_nr")["time_cycles"].transform("max")   # 줄마다 그 엔진의 마지막 사이클
df["RUL"] = last - df["time_cycles"]                           # 남은 수명 = 마지막 - 지금
sensors = ["s_2", "s_3", "s_4", "s_7", "s_11", "s_15"]         # 센서 6개
BINS = [-np.inf, 30, 60, np.inf]                               # 등급 경계
GRADES = ["즉시정비", "계획정비", "정상운영"]                    # 30 이하 / 60 이하 / 60 초과

# =====================================================================
# 문제 1. 정비 판단 문장 만들기
# =====================================================================
print("[문제 1]")
target = "펌프 3"
evidence = "진동이 평소의 2.1배"
status = "이상 상태"
action = "오늘 안에 베어링 점검"
print(f"{target}: {evidence} -> {status}. {action}")   # 대상: 근거 -> 판단. 조치
# 해설: 네 요소가 다 있어야 읽은 사람이 바로 움직인다. 근거에는 꼭 숫자(2.1배)를 넣는다.
# 비유: '열이 38.5도니 감기예요. 쉬세요' 처럼 숫자와 할 일이 다 있어야 처방이다.
print()

# =====================================================================
# 문제 2. MAE 구하기
# =====================================================================
print("[문제 2]")
real = [50, 20, 90]
guess = [44, 25, 80]
mae = mean_absolute_error(real, guess)   # 빗나간 거리의 평균
print("MAE:", round(mae, 1))
# 해설: 빗나간 거리 6, 5, 10 의 평균 = 7.0. '평균 7 사이클쯤 빗나간다' 고 읽는다.
# 비유: 화살이 가운데서 평균 몇 칸 떨어졌나.
print()

# =====================================================================
# 문제 3. 예측을 등급으로, 그리고 위험한 오차 세기
# =====================================================================
print("[문제 3]")
pred = np.array([-4, 30, 30.5, 60, 75, 41])
real = np.array([3, 25, 40, 52, 90, 28])
clean = np.clip(pred, 0, None)                      # 0 보다 작으면 0 으로
grade = pd.cut(clean, bins=BINS, labels=GRADES)     # 숫자를 등급 이름으로
print("등급:", list(grade))
over = int((clean > real).sum())                    # 예측이 실제보다 긴 것 (위험한 쪽)
print("과대예측:", over)
danger = int(((real <= 30) & (clean > 30)).sum())   # 급한데 안 급하다고 한 것
print("급한데 즉시정비에서 빠진 엔진:", danger)
# 해설: 30 은 즉시정비, 60 은 계획정비(구간의 오른쪽 끝 포함). 마지막 엔진은 실제 28 인데 41 로 길게 봐서 즉시정비에서 빠졌다. 가장 위험한 실수.
# 비유: 버스가 5분 뒤인데 10분 뒤라고 믿으면(과대) 놓치고, 반대면 조금 기다릴 뿐이다.
print()

# =====================================================================
# 문제 4. 선형회귀로 엔진 5 의 남은 수명 맞히기
# =====================================================================
print("[문제 4]")
train = df[df["unit_nr"] != 5]                        # 엔진 1~4
test = df[df["unit_nr"] == 5]                         # 엔진 5
reg = LinearRegression()
reg.fit(train[sensors], train["RUL"])                 # 정답이 0/1 이 아니라 숫자 RUL
pred = reg.predict(test[sensors])
mae = mean_absolute_error(test["RUL"], pred)          # 평균 몇 사이클 빗나가나
rmse = np.sqrt(mean_squared_error(test["RUL"], pred))   # 크게 빗나간 것을 더 혼내는 점수
print("MAE:", round(mae, 1), "/ RMSE:", round(rmse, 1))
lazy = np.full(len(test), train["RUL"].mean())        # 평균 하나로 다 채운 답안지
print("평균만 찍으면 MAE:", round(mean_absolute_error(test["RUL"], lazy), 1))
# 해설: 모델 MAE 가 평균 찍기보다 작아야 배운 것이다. 그래도 수십 사이클씩 빗나가니 엔진 5대짜리 작은 표의 한계가 보인다.
# 비유: 급식 줄을 보고 시간을 맞히는 내가, 늘 '10분' 만 외치는 친구보다 나아야 한다.
print()

# =====================================================================
# 문제 5. 엔진 5대의 '지금' 을 보고 점검 순서 정하기
# =====================================================================
print("[문제 5]")
snap = df[df["time_cycles"] == 160].copy()                # 엔진마다 '지금' 한 줄
guesses = []                                              # 예측을 모을 빈 목록
for unit in snap["unit_nr"]:                              # 엔진 번호를 하나씩
    others = df[df["unit_nr"] != unit]                    # 이 엔진을 뺀 나머지 4대
    reg = LinearRegression()
    reg.fit(others[sensors], others["RUL"])
    me = snap[snap["unit_nr"] == unit]                    # 이 엔진의 지금 한 줄
    value = reg.predict(me[sensors])[0]                   # 배열에서 숫자 하나 꺼내기
    guesses.append(round(float(max(value, 0)), 1))        # 음수는 0 으로
snap["예측"] = guesses
snap["등급"] = pd.cut(snap["예측"], bins=BINS, labels=GRADES)
snap = snap.sort_values("예측")                           # 적게 남은 순 = 급한 순
for i in range(len(snap)):
    row = snap.iloc[i]
    print("엔진", int(row["unit_nr"]), "/ 예측", row["예측"], "/", row["등급"], "/ 실제", int(row["RUL"]))
first = snap.iloc[0]                                      # 가장 급한 엔진
print(f"엔진 {int(first['unit_nr'])}: 예측 RUL {first['예측']} 사이클 -> {first['등급']}. 점검 순서 1번")
# 해설: 그 엔진을 통째로 빼고 배워야 '새 엔진을 만났을 때' 와 같은 조건이다. 실제 RUL 과 나란히 보면 순서는 대체로 맞지만 크기는 빗나간다. 엔진 3·4 는 실제 30 이하인데 길게 봐서(과대예측) 즉시정비에서 빠졌다. 가장 위험한 실수다.
# 비유: 기출문제를 빼고 새 문제로 시험 봐야 진짜 실력이다.
print()
