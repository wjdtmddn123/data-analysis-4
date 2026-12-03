# =====================================================================
#  02단원 실습 정답 - NumPy 배열과 묶음 계산
#  문제 파일: 실습/단원별_문제/02_NumPy_배열과_묶음계산.py
#  먼저 문제 파일에서 직접 풀어 보고, 막히면 여기를 보세요.
# =====================================================================

import csv
import os

import numpy as np

np.set_printoptions(suppress=True)  # e+04 같은 지수 표기 끄기 (보기만 바뀜)


def dp(name):
    """실행 위치가 어디든 data 폴더 안 파일 경로를 찾아 주는 도우미"""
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


MCT = dp("10_mct_tool.csv")  # 40행 6열 · 공구번호,사이클타임,온도,전류,회전수,토크


# ---------------------------------------------------------------------
# 문제 1. 배열 만들기 · 묶음 계산 · dtype 함정
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 1]")
a = np.array([12, 15, 11])
print("a * 3   :", a * 3)  # 리스트였다면 3번 이어 붙었을 것
print("a + 100 :", a + 100)
print("dtype   :", a.dtype)
a[1] = 9.8  # 정수 배열에 소수를 넣으면 소수점 아래가 잘림 (오류 없음)
print("a[1] = 9.8 한 뒤:", a)
print("arange(0, 20, 5)  :", np.arange(0, 20, 5), "개수", len(np.arange(0, 20, 5)))
print("linspace(0, 20, 5):", np.linspace(0, 20, 5), "개수", len(np.linspace(0, 20, 5)))
# 해설: 정수 배열은 끝까지 정수라 9.8 -> 9. arange 는 '간격' 이고 끝값(20) 제외,
#   linspace 는 '개수' 이고 끝값 포함 + 늘 소수.


# ---------------------------------------------------------------------
# 문제 2. astype / round / floor 비교 + reshape
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 2]")
raw = np.array([4.6, -4.6, 0.5, 7.2])
print("astype(int):", raw.astype(int))  # 버림 (0 쪽으로)
print("np.round   :", np.round(raw))  # 반올림 (딱 가운데 0.5 는 짝수 쪽 -> 0)
print("np.floor   :", np.floor(raw))  # 내림 (작은 쪽으로)
seq = np.arange(18)
print("reshape(3, 6):")
print(seq.reshape(3, 6))
print("reshape(-1, 9).shape:", seq.reshape(-1, 9).shape)  # -1 = 알아서 계산
try:
    seq.reshape(4, 5)
except ValueError as e:
    print("reshape(4, 5):", type(e).__name__, "-", e)
# 해설: -4.6 은 버림 -4, 반올림 -5, 내림 -5. 18개는 4x5=20 칸에 못 접어서 ValueError.


# ---------------------------------------------------------------------
# 문제 3. CSV 를 배열로 읽고 구조·통계 보기
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 3]")
mct = np.loadtxt(MCT, delimiter=",", skiprows=1, usecols=(1, 2, 3, 4, 5), encoding="utf-8-sig")
with open(MCT, encoding="utf-8-sig") as f:
    cols = next(csv.reader(f))[1:]  # 열 이름도 공구번호를 빼고 5개
print("shape:", mct.shape, "/ ndim:", mct.ndim, "/ size:", mct.size, "/ dtype:", mct.dtype)
rpm = mct[:, 3]  # 회전수 열 전체
print("회전수 평균   :", round(rpm.mean(), 2))
print("회전수 중앙값 :", np.median(rpm))  # median 만 np. 로 부름
print("회전수 표준편차(ddof=0):", round(rpm.std(), 2))
print("회전수 표준편차(ddof=1):", round(rpm.std(ddof=1), 2))
print("회전수 최소/최대:", rpm.min(), "/", rpm.max())
# 해설: shape 는 괄호 없는 속성. 평균(4212.62)이 중앙값(4603)보다 작은 건
#   최소 58 같은 낮은 값이 평균을 끌어내렸기 때문. ddof=1 은 Pandas 기본값.


# ---------------------------------------------------------------------
# 문제 4. 조건으로 고르기 (불리언 인덱싱) + 검산
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 4]")
cyc = mct[:, 0]  # 사이클타임
cur = mct[:, 2]  # 전류
quick = cyc < 10000
print("사이클타임 10000 미만:", quick.sum(), "건")
print("몇 번째 줄:", np.where(quick)[0])
print("그 줄 통째로:")
print(mct[quick])
print("10000 미만 묶음 전류 평균:", round(cur[quick].mean(), 2))
print("나머지 묶음 전류 평균    :", round(cur[~quick].mean(), 2))
print("10000 미만 그리고 전류 20 초과:", (quick & (cur > 20)).sum(), "건")
print("검산:", quick.sum(), "+", (~quick).sum(), "=", quick.sum() + (~quick).sum(), "/ 전체", len(mct))
# 해설: 조건은 True/False 배열, 고르는 건 대괄호. ~ 는 뒤집기.
#   두 조건은 and 가 아니라 & 로, 각각 괄호로 묶어서.


# ---------------------------------------------------------------------
# 문제 5. axis 와 브로드캐스팅으로 표 전체 표준화
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 5]")
means = mct.mean(axis=0)  # 열별 평균 5개
stds = mct.std(axis=0)  # 열별 표준편차 5개
print("열별 평균 개수:", len(means), "/ 행별 평균 개수:", len(mct.mean(axis=1)))
z = (mct - means) / stds  # (40, 5) - (5,) -> 열마다 자기 평균·표준편차로 (브로드캐스팅)
print("z.shape:", z.shape)
big = np.abs(z) > 2
col_hits = big.sum(axis=0)  # 열마다 몇 개 걸렸나
for i in range(len(cols)):
    print(f"    {cols[i]:<6} 평균 {means[i]:>9.2f}  |Z|>2 {col_hits[i]}개")
row_hits = big.sum(axis=1)  # 줄마다 몇 개 걸렸나
print("두 열 이상 걸린 줄:", np.where(row_hits >= 2)[0])
# 해설: axis=0 은 위->아래로 훑어 '열마다 하나' (개수 = 열 수 5),
#   axis=1 은 왼->오로 훑어 '줄마다 하나' (개수 = 줄 수 40).
#   두 열 이상 걸린 줄 9 는 전류 64.48 · 토크 147 이 같이 튄 줄입니다.
#   토크 146 줄(35번)은 전류 46.43 의 |Z| 가 1.77 이라 한 열만 걸립니다.
