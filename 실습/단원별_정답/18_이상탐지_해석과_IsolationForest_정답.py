# 18단원 이상탐지 해석과 IsolationForest - 실습문제 정답
# 문제 파일: 실습/단원별_문제/18_이상탐지_해석과_IsolationForest.py

import os

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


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
# 문제 1 (쉬움). -1 은 이상, 1 은 정상
# =====================================================================
pred = np.array([1, 1, -1, 1, -1, 1, 1, 1, -1, 1])
print("[문제 1]")
is_bad = pred == -1  # 사이킷런의 약속: -1 이 이상
print("이상:", is_bad.sum(), "개")  # True 를 세면 이상 개수
# 해설: 무리 안은 1, 무리 바깥(이상)은 -1. 거꾸로 세면 7 이 나오는데 에러는 안 난다.
# 비유: 고개 끄덕임이 "아니오" 인 나라. 통역을 빼먹으면 뜻이 뒤집힌다.
print()

# =====================================================================
# 문제 2 (쉬움). 점수로 1순위 고르기
# =====================================================================
score = pd.Series([-0.41, -0.66, -0.38, -0.52, -0.45], index=["A", "B", "C", "D", "E"])
print("[문제 2]")
top2 = score.nsmallest(2)  # 가장 작은 두 개. 작을수록 이상하다
print("점검 순서:", top2.index.tolist())  # index = 설비 이름
# 해설: nsmallest(2) 는 작은 순 두 개. nlargest 를 쓰면 가장 정상인 C, A 가 나온다.
# 비유: 달리기는 기록이 작을수록 1등. 여기서 1등은 가장 먼저 점검할 설비.
print()

# =====================================================================
# 문제 3 (보통). 세 특징 중 하나라도 넘으면 이상
# =====================================================================
rng = np.random.default_rng(7)       # 씨앗 7 로 고정 - 누가 돌려도 같은 숫자
good = pd.DataFrame({
    "press": rng.normal(50, 1, 90).round(1),      # 압력: 평균 50, 흔들림 1
    "power": rng.normal(300, 6, 90).round(0),     # RF 파워: 평균 300, 흔들림 6
    "temp": rng.normal(60, 1.5, 90).round(1),     # 온도: 평균 60, 흔들림 1.5
    "label": 0,
})
bad = pd.DataFrame({
    "press": [58, 57, 50.5, 49.8, 50.2, 51, 56.5, 50, 49.5, 50.8],
    "power": [301, 298, 340, 262, 303, 299, 333, 301, 322, 297],
    "temp": [60.5, 59.8, 60.2, 61, 70.1, 68.4, 66.9, 60.3, 60.9, 64.2],
    "label": 1,
})
wafer = pd.concat([good, bad], ignore_index=True)    # 정상 90줄 + 이상 10줄
FEATURES = ["press", "power", "temp"]
truth = wafer["label"] == 1                          # 실제 이상이면 True
print("[문제 3]")
is_any = pd.Series(False, index=wafer.index)  # 100칸이 전부 False 인 빈 판
for f in FEATURES:  # 특징을 하나씩
    z = (wafer[f] - good[f].mean()) / good[f].std()  # 기준은 정상 90줄, 판정은 100줄 전부
    over = z.abs() > 3  # 이 특징에서 세 걸음을 넘은 줄
    is_any = is_any | over  # 또는: 한 번이라도 넘었으면 True
    print(f, over.sum(), "줄")
hit = (is_any & truth).sum()  # 맞춤
miss = (~is_any & truth).sum()  # 놓침
false_alarm = (is_any & ~truth).sum()  # 헛맞춤
print("종합", is_any.sum(), "줄 / 맞춤", hit, "놓침", miss, "헛맞춤", false_alarm)
# 해설: 3 + 4 + 4 = 11 인데 종합은 9. 세 특징에서 모두 넘은 한 줄을 한 번만 세기 때문이다(11 - 2 = 9).
#       놓친 2줄은 세 특징이 모두 세 걸음 안에 있는 이상이다. 헛맞춤 1줄은 정상인데 우연히 멀리 간 줄.
# 비유: 감시 카메라를 늘리면 놓침은 줄지만 헛걸음이 조금 생긴다.
print()

# =====================================================================
# 문제 4 (보통). contamination 다이얼 돌리기
# =====================================================================
print("[문제 4]")
X = wafer[FEATURES]  # 특징만. label 은 넣지 않는다 (비지도)
scores = []  # 다이얼마다 점수를 모아 둘 바구니
for c in (0.05, 0.10, 0.20):
    model = IsolationForest(contamination=c, random_state=42)  # ① 만들기
    model.fit(X)  # ② 학습: 정답 없이
    picked = model.predict(X) == -1  # ③ 예측: -1 이 이상
    scores.append(model.score_samples(X))  # 점수를 바구니에
    print(c, "잡음", picked.sum(), "맞춤", (picked & truth).sum(), "헛맞춤", (picked & ~truth).sum())
same = bool(np.array_equal(scores[0], scores[2]))  # 첫 번째와 세 번째 점수가 똑같은가
print("점수가 같은가:", same)
# 해설: contamination 은 자르는 선만 옮긴다. 점수는 그대로(True)다. 단 random_state 를 고정했을 때.
#       많이 잡을수록 맞춤이 5 -> 8 -> 9 로 늘지만 헛맞춤도 0 -> 2 -> 11 로 는다.
#       scikit-learn 판이 다르면 숫자가 한두 개 다를 수 있다(정답은 1.9.1 에서 확인).
# 비유: 상을 상위 5% 에게만 줄지 20% 에게 줄지. 시험 점수는 안 바뀐다.
print()

# =====================================================================
# 문제 5 (어려움). 엔진 운영 시뮬레이션 - 한 번 학습, 계속 예측
# =====================================================================
df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
e = df[df["unit_nr"] == 2]                        # 2호기만
SENSORS = ["s_2", "s_3", "s_4", "s_11", "s_12"]   # 볼 센서 다섯 개
old = e[e["time_cycles"] <= 100].copy()           # 정상이라고 믿는 초기 구간
new = e[e["time_cycles"] > 100].copy()            # 새로 들어온 측정
print("[문제 5]")
iso = IsolationForest(contamination=0.05, random_state=42)
iso.fit(old[SENSORS])  # 학습은 초기 구간으로 딱 한 번
print("학습", len(old), "줄 / 새 측정", len(new), "줄")
pred = iso.predict(new[SENSORS])  # 새 측정에는 predict 만. 다시 fit 하지 않는다
new["bad"] = (pred == -1).astype(int)  # -1 을 1(이상)로, 1 을 0(정상)으로
new["score"] = iso.score_samples(new[SENSORS])  # 점수: 작을수록 이상
for low, high in ((101, 140), (141, 180), (181, 999)):  # 구간을 하나씩
    part = new[new["time_cycles"].between(low, high)]  # 그 구간의 줄만
    print(low, "사이클부터 이상 비율:", round(part["bad"].mean() * 100), "%")  # 0/1 의 평균 = 비율
worst = new.nsmallest(3, "score")  # 점수가 가장 작은 세 줄
for i, row in worst.iterrows():  # 한 줄씩
    z = (row[SENSORS] - old[SENSORS].mean()) / old[SENSORS].std()  # 센서마다 몇 걸음인지 다섯 개
    key = z.abs().idxmax()  # 가장 많이 벗어난 센서 이름
    way = "위" if z[key] > 0 else "아래"  # 양수면 위, 음수면 아래
    print(f"{int(row['time_cycles'])}사이클: {key} 가 표준편차 {abs(z[key]):.1f}배 {way}로 벗어남, 점검 권장")
# 해설: 새 측정에 다시 fit 하면 낡아 가는 엔진이 "정상" 기준이 되어 버린다. 그래서 predict 만 한다.
#       뒤로 갈수록 이상 비율이 올라간다. 엔진이 초기 상태에서 멀어진다는 신호이지, 고장 확정은 아니다.
#       그래서 문장은 "고장" 이 아니라 "점검 권장" 으로 끝낸다. 대상·특징·정도·방향 네 가지를 담았다.
# 비유: 건강할 때 찍어 둔 검진표(old)와 해마다 비교하기. 비교표는 바꾸지 않는다.
