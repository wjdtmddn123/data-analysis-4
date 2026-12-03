# =====================================================================
#  01단원 실습 정답 - 데이터 분석이란 (파이썬 기초만으로)
#  문제 파일: 실습/단원별_문제/01_데이터분석이란.py
#  먼저 문제 파일에서 직접 풀어 보고, 막히면 여기를 보세요.
# =====================================================================

import csv
import os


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


LOT = dp("17_열처리.csv")  # 44행 6열
PROC = dp("17_열처리_공정.csv")  # 120행 8열, 빈 칸 섞임


# ---------------------------------------------------------------------
# 문제 1. 리스트 슬라이싱 · 컴프리헨션 · f-string
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 1]")
temps = [861.9, 858.4, 858.7, 860.7, 859.1, 860.2, 860.1, 852.1, 859.7, 857.8]
print("앞 3개:", temps[:3])
print("뒤 2개:", temps[-2:])
print("거꾸로 앞 3개:", temps[::-1][:3])  # 뒤집은 다음 앞 3개
print("860 넘는 값:", [t for t in temps if t > 860])  # if 를 붙이면 거르기
avg = sum(temps) / len(temps)
print(f"평균: {avg:.2f}")  # .2f = 소수 둘째 자리까지 '보이기만' 바꿈
# 해설: [::-1] 은 거꾸로, [-2:] 는 뒤에서 2개. f-string 의 :.2f 는 값 자체는 안 바꿉니다.


# ---------------------------------------------------------------------
# 문제 2. CSV 읽기 + 딕셔너리로 세기 + set
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 2]")
with open(PROC, encoding="utf-8-sig") as f:  # utf-8-sig = 맨 앞 BOM 떼고 읽기
    r = csv.reader(f)
    header = next(r)
    rows = list(r)
print("행 수:", len(rows), "/ 열 수:", len(header))

line_count = {}
for row in rows:
    line_count[row[6]] = line_count.get(row[6], 0) + 1  # 라인 칸(6번)
print("라인별 줄 수:", line_count)

result_count = {}
for row in rows:
    result_count[row[7]] = result_count.get(row[7], 0) + 1  # result 칸(7번)
print("result별 줄 수:", result_count)
print("라인 종류:", sorted(set(row[6] for row in rows)))
# 해설: .get(키, 0) 은 처음 보는 키면 0 에서 시작. kinds[키] 로 바로 꺼내면 KeyError.


# ---------------------------------------------------------------------
# 문제 3. 함수로 묶어서 배치별로 재기 + 검산
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 3]")
with open(LOT, encoding="utf-8-sig") as f:
    r = csv.reader(f)
    next(r)
    lot_rows = list(r)


def stat(values):
    """개수 · 평균 · 최대 · 최소 · 흔들림(평균에서 떨어진 거리의 평균)"""
    m = sum(values) / len(values)
    return {
        "개수": len(values),
        "평균": round(m, 2),
        "최대": max(values),
        "최소": min(values),
        "흔들림": round(sum(abs(v - m) for v in values) / len(values), 2),
    }


total = 0
for lot in ("로트A", "로트B", "로트C"):
    s = stat([float(row[3]) for row in lot_rows if row[1] == lot])  # 3번 = OP값
    print(lot, s)
    total += s["개수"]
print("검산:", total, "/ 전체", len(lot_rows))
# 해설: 같은 계산을 세 번 하니 함수로. 나눠 센 개수의 합이 전체(44)와 같아야 빠진 줄이 없습니다.


# ---------------------------------------------------------------------
# 문제 4. 빈 칸 처리 - try/except, 건너뛰기, 0 채우기
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 4]")
try:
    w = [float(row[5]) for row in rows]  # 5번 = 세정기
    print("평균:", sum(w) / len(w))
except ValueError as e:
    print("그냥 하면:", type(e).__name__, "-", e)

w_skip = []
for row in rows:
    if row[5] != "":
        w_skip.append(float(row[5]))
blank = len(rows) - len(w_skip)
print("건너뛰기:", len(w_skip), "개로 평균", round(sum(w_skip) / len(w_skip), 2))

w_zero = []
for row in rows:
    if row[5] == "":
        w_zero.append(0.0)
    else:
        w_zero.append(float(row[5]))
print("0으로 채우기:", len(w_zero), "개로 평균", round(sum(w_zero) / len(w_zero), 2))
print("검산:", len(w_skip), "+", blank, "=", len(w_skip) + blank, "/ 전체", len(rows))
# 해설: 빈 칸은 '0' 이 아니라 '모름'. 0 으로 채우면 합은 그대로인데 나누는 수만 커져 평균이 내려갑니다.


# ---------------------------------------------------------------------
# 문제 5. 라벨 없이 수상한 줄 찾기 → 라벨과 맞춰 보기
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 5]")
t1 = [float(row[1]) for row in rows]  # 1번 = 소입로온도1존 (빈 칸 없음)
avg1 = sum(t1) / len(t1)
spread1 = sum(abs(t - avg1) for t in t1) / len(t1)
print("평균", round(avg1, 2), "/ 흔들림", round(spread1, 2))
for k in (2, 3):
    far = [row for row in rows if abs(float(row[1]) - avg1) > k * spread1]
    hit = len([row for row in far if row[7] == "이상"])
    print(f"흔들림 {k}배 초과: {len(far)}건 / 그중 result=이상 {hit}건")
far3 = [row for row in rows if abs(float(row[1]) - avg1) > 3 * spread1]
for row in far3:
    print(f"    측정시각 {row[0]:>3}  온도 {row[1]}  result={row[7]}")
print("파일 전체의 result=이상:", len([row for row in rows if row[7] == "이상"]), "건")
# 해설: 조건에는 온도(row[1])만 썼고 result 는 출력에서만 봤습니다 = 라벨 없이 찾기.
#   3배로 6건 중 5건이 실제 '이상'. 측정시각 93 은 숫자는 튀었는데 라벨은 '정상'
#   (오탐인지, 라벨이 틀렸는지는 이 데이터만으로 모릅니다).
#   2배로 낮추면 19건으로 늘고 '이상' 11건을 전부 잡지만, '정상' 8건도 같이 잡힙니다.
