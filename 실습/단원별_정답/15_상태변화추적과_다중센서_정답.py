# 15단원 상태 변화 추적과 다중 센서 - 실습문제 정답
# 문제 파일: 실습/단원별_문제/15_상태변화추적과_다중센서.py

import os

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


# 준비 코드 (고치지 않아도 됩니다). NASA 엔진 시뮬레이션 자료, 엔진 5대
#   unit_nr = 엔진 번호(1~5), time_cycles = 사이클, s_1 ~ s_21 = 센서
df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")

# =====================================================================
# 문제 1. 엔진 한 대 고르기
# =====================================================================
print("[문제 1]")
one = df[df["unit_nr"] == 3]      # 엔진 번호가 3 인 줄만
print("엔진 3 줄 수:", len(one))
# 해설: 여러 엔진을 이어서 보면 엔진이 바뀌는 자리에 가짜 변화가 생긴다. 늘 한 대를 먼저 떼어 낸다.
# 비유: 한 공책의 다섯 사람 키를 한 사람씩 떼어 보는 것.
print()

# =====================================================================
# 문제 2. 이동평균
# =====================================================================
print("[문제 2]")
s = pd.Series([10, 20, 30, 40])
ma = s.rolling(2).mean()      # 2개짜리 창을 한 칸씩 옮기며 평균
print(ma.tolist())
# 해설: 창이 2 라서 앞 1칸은 덜 차 nan. 오류가 아니라 정상이다. 15 = (10 + 20) / 2.
# 비유: 둘씩 짝지어 평균 내기. 맨 앞은 짝이 없다.
print()

# =====================================================================
# 문제 3. 방향과 흔들림
# =====================================================================
print("[문제 3]")
e3 = df[df["unit_nr"] == 3].reset_index(drop=True)   # 엔진 3, 줄 번호 새로
ma = e3["s_11"].rolling(10).mean()                   # 방향
sd = e3["s_11"].rolling(10).std()                    # 흔들림
early = sd.iloc[10:50].mean()                        # 초반 흔들림
late = sd.iloc[-50:].mean()                          # 마지막 50개의 흔들림
print("이동평균 처음 -> 끝: %.2f -> %.2f" % (ma.iloc[9], ma.iloc[-1]))
print("흔들림 초반 %.3f / 후반 %.3f" % (early, late))
print("후반 / 초반: %.2f배" % (late / early))
# 해설: 값은 올라갔는데(방향) 흔들림은 오히려 줄었다. 이 엔진의 s_11 에서는 흔들림이 아니라 방향이
#       신호다. 흔한 말을 믿지 말고 직접 나눠 본다.
# 비유: 열은 오르는데 손은 안 떨리는 환자. 한 가지 검사만 하면 놓친다.
print()

# =====================================================================
# 문제 4. 센서 눈금 맞추기
# =====================================================================
print("[문제 4]")
e3 = df[df["unit_nr"] == 3].reset_index(drop=True)
cols = ["s_2", "s_7", "s_11", "s_15"]
x = e3[cols]
norm = (x - x.min()) / (x.max() - x.min())                  # 열마다 최소 0, 최대 1
print("최소:", norm.min().tolist(), "/ 최대:", norm.max().tolist())
change = norm.iloc[-30:].mean() - norm.iloc[:30].mean()     # 끝 30줄 - 처음 30줄
order = change.abs().sort_values(ascending=False).index     # 부호를 떼고 큰 순서의 이름들
for name in order:
    print(f"{name} {change[name]:+.2f}")
# 해설: 정규화하면 크기는 사라지고 변화의 모양만 남아 센서끼리 비교할 수 있다. s_7 은 내려가고 나머지는
#       올라간다. abs 는 순서를 정할 때만 쓰고, 찍을 때는 부호를 살렸다.
# 비유: 만점이 다른 과목을 0~1 로 맞추고, 가장 많이 변한 과목을 찾는다.
print()

# =====================================================================
# 문제 5. 변화점과 상관 - 손잡이 바꿔 보기
# =====================================================================
print("[문제 5]")
e3 = df[df["unit_nr"] == 3].reset_index(drop=True)


def find(series, k):
    r = series - series.rolling(10).mean()   # 잔차 = 값 - 기준선(이동평균)
    return r.abs() > k * r.std()             # 평소의 k 배 넘게 떨어졌으면 True


chg = find(e3["s_7"], 2)                     # 배수 2 의 변화점 (True/False)
print("변화점 사이클:", e3.loc[chg, "time_cycles"].tolist())
print("배수별 개수:", {k: int(find(e3["s_7"], k).sum()) for k in (2, 3)})
late = e3["time_cycles"] > e3["time_cycles"].median()   # 후반이면 True
print("후반 줄 중 변화점 %.2f / 변화점 중 후반 %.2f" % (chg[late].mean(), late[chg].mean()))
pair = e3[["s_2", "s_7"]]
c1 = pair.corr().loc["s_2", "s_7"]           # 원본끼리
c2 = pair.diff().corr().loc["s_2", "s_7"]    # 한 칸 차이(변화량)끼리
print("상관 %.2f / 변화량 상관 %.2f" % (c1, c2))
# 해설: 배수를 올리면 엄격해져 개수가 준다. 후반 줄 중 비율은 나누는 수가 89줄이라 작고, 변화점 중
#       비율은 나누는 수가 변화점 12개다. 이 엔진은 변화점이 후반에 몰려 있지 않다. 원본 상관이 큰
#       것은 둘 다 시간 따라 한쪽으로 기울기 때문이고, 변화량 상관은 0 근처라 바로바로 같이
#       움직이지는 않는다.
# 비유: 아이스크림 판매와 물놀이 사고. 둘 다 더운 날씨(열화)를 따라갈 뿐이다.
print()
