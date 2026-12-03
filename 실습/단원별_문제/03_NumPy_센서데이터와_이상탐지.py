# =====================================================================
#  03단원 실습문제 - NumPy 센서데이터와 이상 탐지
#  가이드: 가이드/03_NumPy_센서데이터와_이상탐지.md
#  정답  : 실습/단원별_정답/03_NumPy_센서데이터와_이상탐지_정답.py  (먼저 직접 풀고 보세요)
#
#  푸는 법: 각 문제의 "# 여기에 작성" 아래에 코드를 쓰고 실행해서
#          "기대 출력" 과 내 화면을 비교하세요. 쉬운 것 -> 어려운 것 순서입니다.
#  문제 2 에서 만든 변수(cycle, oil, vib, eff, power, status)를 문제 3·5 에서 씁니다.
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
# 문제 1. (쉬움) 합치기 세 형제 + 길이가 안 맞을 때
# ---------------------------------------------------------------------
# a = [1, 2, 3, 4], b = [5, 6, 7, 8] 배열로
#   1) column_stack · vstack · hstack 결과의 shape 를 한 줄에 출력하고 column_stack 결과를 출력
#   2) vstack 결과를 .T 로 뒤집은 것이 column_stack 결과와 같은지 출력
#   3) c = [9, 9, 9] (길이 3) 와 a 를 column_stack 하면 나는 오류의 이름만 출력
#   4) a 와 c 를 hstack 한 shape 출력
#
# 힌트: np.column_stack([a, b])  <- 대괄호로 묶은 목록 하나를 넘김
#       np.array_equal(x, y) / except ValueError as e: print(type(e).__name__)
#
# 기대 출력:
#   column_stack: (4, 2) / vstack: (2, 4) / hstack: (8,)
#   [[1 5]
#    [2 6]
#    [3 7]
#    [4 8]]
#   vstack.T 와 column_stack 이 같나: True
#   column_stack 길이 불일치: ValueError
#   hstack 길이 불일치: (7,) <- 오류 없이 붙어 버림
print("=" * 50)
print("[문제 1]")
# 여기에 작성



# ---------------------------------------------------------------------
# 문제 2. (쉬움) 빈 칸 있는 파일 읽기 + nan 함정
# ---------------------------------------------------------------------
# COOL 파일을 genfromtxt 로 읽어 cool 에 담고, 여섯 열을 cycle, oil, vib, eff, power, status 로 나누세요.
#   1) shape, 열별 nan 개수
#   2) vib.mean(), (vib == np.nan).sum(), np.isnan(vib).sum(), np.nanmean(vib)(소수 4자리)
#   3) vib < 0.55 인 개수 + vib >= 0.55 인 개수 = 합계 / 전체 개수
#
# 힌트: np.genfromtxt(COOL, delimiter=",", skip_header=1, encoding="utf-8-sig")
#       (loadtxt 의 skiprows 가 아니라 skip_header!)
#       열 나누기: cycle = cool[:, 0] ... 또는 cycle, oil, vib, eff, power, status = cool.T
#       열별 개수: np.isnan(cool).sum(axis=0) / 소수 4자리: "%.4f" % 값
#
# 기대 출력:
#   shape: (50, 6)
#   열별 nan 개수: [0 0 6 0 0 0]
#   vib.mean()          : nan
#   (vib == np.nan).sum(): 0
#   np.isnan(vib).sum() : 6
#   np.nanmean(vib)     : 0.5660
#   0.55 미만 38 + 0.55 이상 6 = 44 / 전체 50
#
# 생각해 볼 것: 왜 38 + 6 이 50 이 아니라 44 일까요?
print("=" * 50)
print("[문제 2]")
# 여기에 작성



# ---------------------------------------------------------------------
# 문제 3. (보통) 자 맞추기 - 정규화 · clip · 표준화 · 3시그마
# ---------------------------------------------------------------------
# 문제 2의 변수로
#   1) power(cooling_power)를 0~1 로 정규화해서 앞 3개를 소수 4자리로 출력
#   2) 새 값 65.0 을 같은 자(power 의 최소·최대)로 정규화한 값과, 그것을 np.clip 으로 0~1 에 묶은 값
#   3) eff(cooling_efficiency)를 표준화(Z-score)해서 |Z| > 3 인 시점(cycle, 정수로)
#   4) eff 의 Z 최솟값(소수 3자리)과 그 시점
#
# 힌트: 정규화 (x - x.min()) / (x.max() - x.min()) / 표준화 (x - x.mean()) / x.std()
#       np.clip(값, 0, 1) / 시점 꺼내기 cycle[조건].astype(int) / 자리 찾기 argmin()
#       여러 값 한 번에: "%.4f %.4f %.4f" % tuple(배열[:3])
#
# 기대 출력:
#   power 정규화 앞 3개: 0.3765 0.3001 0.3793
#   새 값 65.0 정규화: 1.4461 / clip 하면 1.0000
#   eff |Z|>3 시점: [47 48 49 50]
#   eff Z 최솟값 -3.401 / 그 시점 50
print("=" * 50)
print("[문제 3]")
# 여기에 작성



# ---------------------------------------------------------------------
# 문제 4. (어려움) 주조압력 - Z-score 와 사분위수가 못 잡는 것을 차분이 잡는다
# ---------------------------------------------------------------------
# DIE 파일에서 시점(0번 열)을 tick, 주조압력(3번 열)을 inj 로 읽어서
#   1) 평균(2자리) · 중앙값(1자리) · 표준편차(2자리)
#   2) |Z| > 3 개수, |Z| > 2 개수와 그 시점
#   3) 사분위수: Q1 · Q3 · IQR · 경계(Q1-1.5*IQR ~ Q3+1.5*IQR) · 경계 밖 개수 (전부 2자리)
#   4) 차분: 가장 크게 내린 곳과 오른 곳(값 1자리, 시점 a -> b)
#   5) 차분의 절댓값이 100 넘는 곳의 개수와 '시작 시점' (tick[:-1] 에서 고르기)
#
# 힌트: np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")
#       q1, q3 = np.percentile(inj, [25, 75]) / 바깥 = (inj < low) | (inj > high)
#       gap = np.diff(inj)  <- 개수가 49개로 하나 줄어듦
#       시점: tick[gap.argmin()] 와 tick[gap.argmin() + 1]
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



# ---------------------------------------------------------------------
# 문제 5. (어려움) 유압쿨러 4센서 종합 판정 + status 채점 + 이동평균
# ---------------------------------------------------------------------
# 문제 2의 변수로
#   1) vib 의 nan 을 np.nanmean(vib) 로 채운 vib_f 를 만들고,
#      oil · vib_f · eff · power 를 (50, 4) 배열로 묶으세요.
#   2) 열마다 자기 평균·표준편차로 |Z| 를 한 줄로 구하고, |Z| > 2 인 칸을 센서별로 세세요.
#   3) 시점별로 몇 개 센서가 걸렸는지(votes) 구해서
#      1개 이상 / 2개 이상 걸린 시점, 4개 다 걸린 시점 개수를 출력
#   4) status 가 1 인 시점과, '2개 이상' 시점이 같은지 출력
#   5) eff 를 3개씩 이동평균(mode="valid") 내서 개수와 뒤 5개, 원본 뒤 5개를 출력
#
# 힌트: np.where(np.isnan(vib), np.nanmean(vib), vib)
#       np.abs((four - four.mean(axis=0)) / four.std(axis=0))
#       hits.sum(axis=0) 은 센서별, hits.sum(axis=1) 은 시점별
#       np.convolve(eff, np.ones(3) / 3, mode="valid")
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
