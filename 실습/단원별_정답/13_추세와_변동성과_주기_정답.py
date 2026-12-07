# 13단원 추세와 변동성과 주기 - 실습문제 정답
# 문제 파일: 실습/단원별_문제/13_추세와_변동성과_주기.py

import os

import numpy as np
import pandas as pd


def dp(name):
    """어디서 실행해도 data 폴더의 파일을 찾아 주는 도우미"""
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
# 문제 1. 이동평균 - 창을 굴려 평균 내기
# =====================================================================
print("[문제 1]")
temp = pd.Series([60, 63, 69, 66, 72])   # 온도 다섯 개
ma3 = temp.rolling(3).mean()             # 3개씩 창을 굴리며 평균
print("이동평균:", ma3.tolist())
# 해설: (60+63+69)/3 = 64 처럼 세 개씩 평균. 줄 수는 5개 그대로이고 앞 2개(창 - 1)는 nan 이다.
# 비유: 구멍 세 칸 뚫린 종이를 한 칸씩 미는 것.
print()

# =====================================================================
# 문제 2. 이동표준편차 - 흔들림 재기
# =====================================================================
print("[문제 2]")
sd3 = temp.rolling(3).std()   # mean 자리에 std 만 바꿔 넣는다
print("이동표준편차:", sd3.round(2).tolist())
# 해설: 창을 굴리는 방법은 같고 마지막 함수만 다르다. 이 값이 클수록 그 창 안의 값이 넓게 퍼져 있다.
# 비유: 평균 수위가 같아도 파도 높이는 다르다. std 는 파도 높이를 잰다.
print()

# =====================================================================
# 문제 3. 추세 판정 - 첫 값과 끝 값
# =====================================================================
print("[문제 3]")
df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
e3 = df[df["unit_nr"] == 3]           # 엔진 3 줄만 고른다
e3 = e3.sort_values("time_cycles")    # 회차 순으로 세운다
ma = e3["s_4"].rolling(20).mean()     # 창 20 이동평균
print("줄 수:", len(e3), "/ NaN:", int(ma.isna().sum()))
ok = ma.dropna()                      # 앞쪽 NaN 을 버린다
first = ok.iloc[0]                    # 첫 값
last = ok.iloc[-1]                    # 끝 값
print("첫 값 %.2f / 끝 값 %.2f" % (first, last))
if last > first:
    print("판정: 상승")
else:
    print("판정: 하강")
# 해설: 창 20 이면 NaN 은 19개. dropna 를 빼면 first 가 nan 이고, nan 과의 비교는 늘 False 라 오류 없이 '하강' 이 나온다.
# 비유: 하루 몸무게 대신 첫 20일 평균과 마지막 20일 평균을 비교한 것.
print()

# =====================================================================
# 문제 4. 변화점 찾기 - 평소의 2배를 처음 넘은 자리
# =====================================================================
print("[문제 4]")
rng = np.random.default_rng(7)
noise = np.concatenate([rng.normal(0, 1, 40), rng.normal(0, 6, 20)])
press = pd.Series(100 + noise, index=range(1, 61))
r = press.rolling(10).std().dropna()   # 흔들림. NaN 은 바로 버린다
base = r.iloc[:20].mean()              # 앞 20개 평균 = 평소
limit = base * 2                       # 기준선 = 평소의 2배
over = r[r > limit]                    # 기준선을 넘은 것만 고른다
print("평소: %.3f" % base)
print("변화점:", over.index[0], "회차")
print("넘은 회차 수:", len(over))
# 해설: 흔들림은 41회차부터 커졌지만 창이 10 이라 조금 늦게 잡힌다. '넘었다' 까지만 말하고 '고장' 이라고 하지 않는다.
# 비유: 평소 요금을 알아야 '두 배 넘게 나온 첫 달' 을 찾을 수 있다.
print()

# =====================================================================
# 문제 5. 추세를 걷어내도 남는 관계인가
# =====================================================================
print("[문제 5]")
df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
e2 = df[df["unit_nr"] == 2].sort_values("time_cycles")   # 엔진 2 를 회차 순으로
a = e2["s_4"]
b = e2["s_11"]
c1 = a.corr(b)                 # 원본 상관
c2 = a.diff().corr(b.diff())   # 변화량 상관 (추세를 걷어낸 상관)
if abs(c2) >= 0.5:             # 부호는 방향, 절댓값이 세기
    pair = "진짜 짝"
else:
    pair = "추세만 공유"
print("원본 상관 %.2f / 변화량 상관 %.2f -> %s" % (c1, c2, pair))

r1 = b.rolling(20).std().dropna()          # 값의 이동표준편차
r2 = b.diff().rolling(20).std().dropna()   # 변화량의 이동표준편차
q1 = np.array_split(r1.values, 4)          # 네 토막으로 나누기
q2 = np.array_split(r2.values, 4)
x1 = q1[3].mean() / q1[0].mean()           # 4토막이 1토막의 몇 배
x2 = q2[3].mean() / q2[0].mean()
print("값 배수 %.2f / 변화량 배수 %.2f" % (x1, x2))
if x1 > 1.2 and x2 > 1.2:      # 둘 다 커졌으면 진짜 흔들림
    print("판정: 흔들림이 커졌다")
elif x1 > 1.2:                 # 값만 커졌으면 기울기 탓
    print("판정: 추세가 급해졌다")
else:
    print("판정: 변동성 변화 없음")
# 해설: 원본 상관이 높아도 변화량 상관이 낮으면 둘 다 같은 때에 오르고 있을 뿐이다. 이동표준편차도 추세가 섞이므로
# 변화량의 이동표준편차를 같이 봐야 흔들림인지 기울기인지 가린다.
# 비유: 남남인 두 아이의 키도 상관은 1 에 가깝다. 그해 자란 양으로 다시 잰다.
print()
