# 16단원 시계열 종합실습 - 실습문제 정답
# 문제 파일: 실습/단원별_문제/16_시계열_종합실습.py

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
# 문제 1. 남은 수명 RUL
# =====================================================================
print("[문제 1]")
e4 = df[df["unit_nr"] == 4]              # 엔진 4 인 줄만
last = e4["time_cycles"].max()           # 마지막 사이클
print("마지막 사이클:", last, "/ RUL:", last - 100)
# 해설: 기록이 끝난 사이클에서 지금 사이클을 빼면 남은 수명이다.
# 비유: 방학 마지막 날에서 오늘을 빼는 것.
print()

# =====================================================================
# 문제 2. 살아있는 센서
# =====================================================================
print("[문제 2]")
e4 = df[df["unit_nr"] == 4]
stds = e4[["s_1", "s_2", "s_5", "s_7"]].std()     # 센서마다 흔들리는 정도
print("살아있는 센서:", stds[stds > 0.01].index.tolist())
# 해설: 표준편차가 0 에 가까운 s_1, s_5 는 값이 안 변해서 망가지는 신호를 줄 수 없다.
# 비유: 바늘이 안 움직이는 체중계는 버린다.
print()

# =====================================================================
# 문제 3. 표준화하고 이상한 칸 세기
# =====================================================================
print("[문제 3]")
e4 = df[df["unit_nr"] == 4].reset_index(drop=True)
x = e4[["s_4", "s_7", "s_11", "s_21"]]
z = (x - x.mean()) / x.std()                 # 평균에서 표준편차 몇 배 떨어졌나
print("s_11 z 범위: %.2f ~ %.2f" % (z["s_11"].min(), z["s_11"].max()))
flag = (z.abs() > 2).sum(axis=1)             # 가로로 더해 '그 사이클에 몇 센서가 넘었나'
print("최대 동시 센서 수:", int(flag.max()))
print("2개 이상 겹친 사이클:", e4.loc[flag >= 2, "time_cycles"].tolist())
# 해설: axis=1 은 가로(한 줄) 합. axis 를 빼면 세로(센서마다) 합이 되어 전혀 다른 숫자가
#       나온다. 여러 센서가 겹치면 우연일 가능성이 줄어든다.
# 비유: 먹구름 하나로는 우산을 안 챙기지만 여러 신호가 겹치면 챙긴다.
print()

# =====================================================================
# 문제 4. 빠진 시각 채우고 채점하기
# =====================================================================
print("[문제 4]")
truth = pd.Series(df.loc[df["unit_nr"] == 1, "s_11"].head(12).to_numpy(),
                  index=pd.date_range("2026-12-07 00:00", "2026-12-07 11:00", freq="h"))
hour = truth.index.hour                    # 시각에서 '시' 만 꺼낸다 (0 ~ 11)
miss = truth[(hour != 2) & (hour != 7)]    # 2시(3번째)와 7시(8번째) 줄을 뺀다
grid = miss.asfreq("1h")                                    # 1시간 눈금에 올린다
hole = grid.isna()                                          # 빠졌던 자리면 True
print("빈 칸:", int(hole.sum()))
err_line = (grid.interpolate() - truth).abs()[hole].mean()  # 보간의 평균 오차
err_copy = (grid.ffill() - truth).abs()[hole].mean()        # 앞 값 복사의 평균 오차
print("보간 오차 %.3f / 앞 값 오차 %.3f" % (err_line, err_copy))
# 해설: 이번에는 보간이 조금 더 가까웠다(0.055 대 0.070). 하지만 두 칸뿐이라 '보간이 늘 낫다'
#       고 말하기엔 너무 적다. 채운 값은 그럴듯한 값이지 정답이 아니다.
# 비유: 답안지가 있는 빈칸 채우기 시험을 채점하는 것.
print()

# =====================================================================
# 문제 5. 엔진 5대에 같은 분석 돌리기
# =====================================================================
print("[문제 5]")
core = ["s_2", "s_4", "s_7", "s_11", "s_15", "s_21"]


def scan(unit):
    e = df[df["unit_nr"] == unit].reset_index(drop=True)   # 그 엔진만
    z = (e[core] - e[core].mean()) / e[core].std()         # 표준화
    hits = z.abs() > 2                                     # 크게 벗어난 칸이면 True
    h = len(e) // 2                                        # 절반 위치
    cyc = e["time_cycles"]
    front = int(hits.iloc[:h].sum().sum())                 # 앞 절반 칸 수
    back = int(hits.iloc[h:].sum().sum())                  # 뒤 절반 칸 수
    old = cyc[hits.any(axis=1) & (e.index < h)].max()      # 앞 절반에서 마지막으로 걸린 사이클
    two = hits.sum(axis=1) >= 2                            # 센서 2개 이상 겹쳤나
    first = cyc[two & (e.index >= h)].min()                # 뒤 절반에서 처음 겹친 사이클
    print(f"엔진 {unit}: 앞 {front}건(마지막 {old}사이클) 뒤 {back}건 / 겹침 {first}사이클, RUL {cyc.max() - first}")


for u in range(1, 6):      # 엔진 1 ~ 5
    scan(u)
# 해설: 다섯 대 모두 앞 절반 신호가 수명의 36% 전에 끝난다. 새 엔진 때 값이 '수명 전체 평균' 에서
#       멀어서 걸린 것이 많아, 고장 신호로 읽으면 안 된다. 끝부분의 겹침이 점검 후보다. 엔진 5 는
#       RUL 41 로 이르게 겹쳤으니 우연인지 더 봐야 한다.
# 비유: 1~6학년 키 평균을 내고 1학년이 작다고 놀라는 것과 같다. 기준이 문제다.
print()
