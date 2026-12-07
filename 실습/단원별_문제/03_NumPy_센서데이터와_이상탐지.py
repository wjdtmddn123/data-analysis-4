# =====================================================================
#  03단원 실습문제 - NumPy 센서데이터와 이상 탐지
#  가이드: 가이드/03_NumPy_센서데이터와_이상탐지.md
#  정답  : 실습/단원별_정답/03_NumPy_센서데이터와_이상탐지_정답.py  (먼저 직접 풀고 보세요)
#
#  푸는 법: 각 문제의 "# 여기에 작성" 아래에 코드를 쓰고 실행해서
#          "기대 출력" 과 내 화면을 비교하세요. 쉬운 것 -> 어려운 것 순서입니다.
#  막히면 파일 맨 아래 "힌트" 를 1단계부터 하나씩만 보세요.
#  문제 3 에서 만든 변수(cycle, oil, vib, eff, power, status)를 문제 5 에서 씁니다.
# =====================================================================

import os

import numpy as np

np.set_printoptions(precision=2, suppress=True)  # 소수 2자리까지만 '보이기' (값은 그대로)


def dp(name):
    """실행 위치가 어디든 data 폴더 안 파일 경로를 찾아 주는 도우미 (그대로 두세요)"""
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


DIE = dp("11_diecasting_series.csv")  # 50행 5열 · 빈 칸 없음
#   열: 시점,사이클타임,실린더압력,주조압력,형체력 (번호 0~4)
COOL = dp("11_hydraulic_cooler.csv")  # 50행 6열 · vibration 에 빈 칸 6개 · 맨 앞 BOM
#   열: cycle,oil_temperature,vibration,cooling_efficiency,cooling_power,status (번호 0~5)


# ---------------------------------------------------------------------
# 문제 1. (쉬움) 두 배열을 칸으로 합치기
# ---------------------------------------------------------------------
# 아래 a, b 를 각각 한 칸(열)으로 세워 4줄 2칸 배열로 합치고, shape 와 결과를 출력하세요.
#
# 기대 출력:
#   shape: (4, 2)
#   [[1 5]
#    [2 6]
#    [3 7]
#    [4 8]]
print("=" * 50)
print("[문제 1]")
a = np.array([1, 2, 3, 4])
b = np.array([5, 6, 7, 8])
# 여기에 작성

# ---- 문제 1 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 1차원 배열 두 개를 '세로 기둥' 으로 세워 옆으로 나란히 붙이는 NumPy 함수가 있습니다.
#   힌트 2: np.column_stack(목록) - 배열들을 대괄호로 묶은 목록 하나를 넘깁니다. 모양은 .shape
#   힌트 3: cs = np.column_stack(____)
#           print("shape:", ____)
#           print(cs)
#   마지막 힌트: cs = np.column_stack([a, b]) 다음 print("shape:", cs.____)


# ---------------------------------------------------------------------
# 문제 2. (쉬움) 0~1 정규화
# ---------------------------------------------------------------------
# 아래 x 를 최솟값은 0, 최댓값은 1 이 되도록 정규화해서 출력하세요.
#
# 기대 출력:
#   정규화: [0.   0.25 0.5  1.  ]
print("=" * 50)
print("[문제 2]")
x = np.array([20, 35, 50, 80])
# 여기에 작성

# ---- 문제 2 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 각 값이 '최솟값에서 얼마나 위인가' 를 '전체 폭(최대-최소)' 으로 나누면 0~1 이 됩니다.
#   힌트 2: 배열의 .min() 과 .max(). 배열끼리 빼고 나누면 for 문 없이 모든 칸에 적용됩니다.
#   힌트 3: scaled = (x - ____) / (____ - ____)
#           print("정규화:", scaled)
#   마지막 힌트: scaled = (x - x.min()) / (x.max() - ____)


# ---------------------------------------------------------------------
# 문제 3. (보통) 빈 칸 있는 파일 읽기 + nan 함정
# ---------------------------------------------------------------------
#   ① COOL 파일을 빈 칸이 있어도 읽히는 방법으로 읽어 cool 에 담고 shape 출력
#   ② 여섯 열을 cycle, oil, vib, eff, power, status 로 나누기 (문제 5에서 씀)
#   ③ vib 로 네 가지 출력: 그냥 평균 / == np.nan 으로 센 개수 / nan 인지 검사해서 센 개수 /
#      nan 을 빼고 낸 평균(소수 4자리)
#   ④ vib < 0.55 인 개수 + vib >= 0.55 인 개수 = 합계 / 전체 개수
#
# 기대 출력:
#   shape: (50, 6)
#   vib.mean()          : nan
#   (vib == np.nan).sum(): 0
#   np.isnan(vib).sum() : 6
#   np.nanmean(vib)     : 0.5660
#   0.55 미만 38 + 0.55 이상 6 = 44 / 전체 50
#
# 생각해 볼 것: 왜 38 + 6 이 50 이 아니라 44 일까요?
print("=" * 50)
print("[문제 3]")
# 여기에 작성

# ---- 문제 3 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: ① loadtxt 는 빈 칸에서 멈춥니다. 빈 칸을 nan 으로 채워 읽는 다른 함수를 씁니다.
#           ③ nan 은 '자기 자신과도 같지 않다' 는 성질이 있어서 == 로는 못 셉니다.
#   힌트 2: ① np.genfromtxt(경로, delimiter=",", skip_header=건너뛸 줄 수, encoding="utf-8-sig")
#              (loadtxt 의 skiprows 가 아니라 skip_header)
#           ② 열 하나 꺼내기는 배열[:, 열번호]. 번호는 0부터 5까지 (02단원에서 배운 것)
#           ③ np.isnan(배열) 은 nan 인 칸만 True, np.nanmean(배열) 은 nan 을 빼고 평균
#           ④ True 개수는 .sum(), 전체 개수는 .size
#   힌트 3: cool = np.genfromtxt(COOL, delimiter=",", skip_header=__, encoding="utf-8-sig")
#           cycle = cool[:, 0]
#           oil = cool[:, __]       (vib, eff, power, status 도 같은 모양)
#           print("np.isnan(vib).sum() :", np.isnan(vib).____())
#           print("np.nanmean(vib)     : %.4f" % ____)
#   마지막 힌트: skip_header=1 / oil 은 1, vib 2, eff 3, power 4, status 5 / print("vib.mean()          :", vib.mean())
#                print("(vib == np.nan).sum():", (vib == np.nan).sum())
#                ④ small, large = (vib < 0.55).sum(), (vib >= 0.55).sum()
#                   print("0.55 미만 %d + 0.55 이상 %d = %d / 전체 %d" % (small, large, small + large, vib.size))


# ---------------------------------------------------------------------
# 문제 4. (어려움) 주조압력 - Z-score 와 사분위수가 못 잡는 것을 차분이 잡는다
# ---------------------------------------------------------------------
# DIE 파일에서 시점(0번 열)을 tick, 주조압력(3번 열)을 inj 로 읽어서
#   ① 평균(2자리) · 중앙값(1자리) · 표준편차(2자리)
#   ② |Z| > 3 개수, |Z| > 2 개수와 그 시점
#   ③ 사분위수: Q1 · Q3 · IQR · 경계(Q1-1.5*IQR ~ Q3+1.5*IQR) · 경계 밖 개수 (전부 2자리)
#   ④ 차분(바로 앞 값과의 차이): 가장 크게 내린 곳과 오른 곳(값 1자리, 시점 a -> b)
#   ⑤ 차분의 절댓값이 100 넘는 곳의 개수와 '시작 시점'
#
# 기대 출력:
#   평균 820.54 / 중앙값 1037.0 / 표준편차 261.86
#   3시그마 밖: 0 개 / 2시그마 밖: 2 개 [47 48]
#   Q1 595.25 / Q3 1052.00 / IQR 456.75 -> 경계 -89.88 ~ 1737.12 / 바깥 0개
#   가장 크게 내린 곳: -896.0 (시점 46 -> 47)
#   가장 크게 오른 곳: 627.0 (시점 45 -> 46)
#   100 넘게 변한 곳: 7 개 / 시작 시점 [21 24 43 44 45 46 48]
#
# 생각해 볼 것: print(inj) 로 값을 눈으로 보세요. 평균 820 근처의 값이 하나라도 있나요?
#   왜 3시그마도 IQR 도 0개일까요?
print("=" * 50)
print("[문제 4]")
# 여기에 작성

# ---- 문제 4 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: ① ② 는 평균·표준편차로 '평균에서 표준편차 몇 배 떨어졌나'(Z) 를 구해 세기.
#           ③ 은 하위 25%·상위 25% 지점으로 경계를 만들어 세기.
#           ④ ⑤ 는 값 자체가 아니라 '바로 앞 값과의 차이' 를 보는 것. 차이 배열은 하나 짧아집니다.
#   힌트 2: 읽기 np.loadtxt(..., skiprows=1, usecols=열번호, encoding="utf-8-sig")
#           중앙값 np.median, 사분위수 np.percentile(배열, [25, 75]), 둘 중 하나 조건은 | (or 아님)
#           차이 np.diff(배열), 가장 작은/큰 값의 '자리' 는 .argmin() / .argmax()
#   힌트 3: tick = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=__, encoding="utf-8-sig")
#           inj  = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=__, encoding="utf-8-sig")
#           z = np.abs(inj - inj.mean()) / inj.std()
#           print("3시그마 밖:", (z > 3).sum(), "개 / 2시그마 밖:", (z > 2).sum(), "개", tick[____].astype(int))
#           q1, q3 = np.percentile(inj, [25, 75])
#           iqr = q3 - q1
#           low, high = q1 - 1.5 * iqr, ____
#           out = (inj < low) | (____)
#   힌트 4: gap = np.diff(inj)
#           gap 의 i 번째는 tick[i] -> tick[i + 1] 사이의 변화입니다.
#           print("가장 크게 내린 곳: %.1f (시점 %d -> %d)" % (gap.min(), tick[gap.argmin()], tick[____]))
#   마지막 힌트: ⑤ 시작 시점은 tick 에서 마지막 하나를 뺀 tick[:-1] (gap 과 길이가 같음) 에서 고르기
#                big = np.abs(gap) > 100
#                print("100 넘게 변한 곳:", big.sum(), "개 / 시작 시점", tick[:-1][big].astype(int))
#                ① 은 "평균 %.2f / 중앙값 %.1f / 표준편차 %.2f" % (inj.mean(), np.median(inj), inj.std())


# ---------------------------------------------------------------------
# 문제 5. (어려움) 유압쿨러 4센서 종합 판정 + status 채점 + 이동평균
# ---------------------------------------------------------------------
# 문제 3의 변수로
#   ① vib 의 nan 을 vib 의 (nan 뺀) 평균으로 채운 vib_f 를 만들고,
#      oil · vib_f · eff · power 를 (50, 4) 배열 four 로 묶기
#   ② 열마다 자기 평균·표준편차로 |Z| 를 한 줄로 구하고, |Z| > 2 인 칸을 센서별로 세기
#   ③ 시점별로 몇 개 센서가 걸렸는지(votes) 구해서
#      1개 이상 / 2개 이상 걸린 시점, 4개 다 걸린 시점 개수를 출력
#   ④ status 가 1 인 시점과, '2개 이상' 시점이 같은지 출력
#   ⑤ eff 를 3개씩 이동평균(mode="valid") 내서 개수와 뒤 5개, 원본 뒤 5개를 출력
#
# 기대 출력:
#   센서별 걸린 개수: [4 4 4 3]
#   1개 이상: [15 30 36 47 48 49 50]
#   2개 이상: [47 48 49 50]
#   4개 다  : 0 개
#   status==1: [47 48 49 50]
#   2개 이상 == status: True
#   eff 이동평균 개수 48 (원본 50) / 뒤 5개 [47.34 37.97 28.69 19.13 19.07]
#   eff 원본       뒤 5개 [47.77 19.2  19.1  19.1  19.  ]
#
# 생각해 볼 것: 15·30·36 은 왜 '1개 이상' 에만 들어갈까요? 이동평균에서 47번의 급락은 어떻게 보이나요?
print("=" * 50)
print("[문제 5]")
# 여기에 작성

# ---- 문제 5 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: ① nan 칸만 평균으로 바꾸기 -> 네 열을 옆으로 붙이기.
#           ② 02단원 문제 5의 표 전체 표준화와 같은 모양. ③ 은 센서별(열)이 아니라 시점별(줄)로 세기.
#           ⑤ '3개씩 묶어 평균' 을 한 칸씩 밀며 계산하는 것.
#   힌트 2: ① np.where(조건, 참일 때 값, 거짓일 때 값), np.column_stack
#           ② .mean(axis=0) / .std(axis=0), np.abs  ③ .sum(axis=1), np.array_equal(x, y)
#           ⑤ np.convolve(배열, np.ones(3) / 3, mode="valid")
#   힌트 3: vib_f = np.where(np.isnan(vib), ____, vib)
#           four = np.column_stack([oil, vib_f, eff, power])
#           zfour = np.abs((four - four.mean(axis=0)) / ____)
#           hits = zfour > 2
#           print("센서별 걸린 개수:", hits.sum(axis=__))
#           votes = hits.sum(axis=__)
#   힌트 4: 시점 꺼내기 cycle[votes >= 1].astype(int) / 4개 다는 (votes == 4).sum()
#           ④ print("2개 이상 == status:", np.array_equal(cycle[votes >= 2], cycle[____]))
#   마지막 힌트: vib_f 빈칸은 np.nanmean(vib) / zfour 빈칸은 four.std(axis=0)
#                ⑤ ma = np.convolve(eff, np.ones(3) / 3, mode="valid")
#                   print("eff 이동평균 개수 %d (원본 %d) / 뒤 5개 %s" % (ma.size, eff.size, ma[-5:]))
#                   print("eff 원본       뒤 5개 %s" % eff[-5:])

