# =====================================================================
#  03단원 실습 정답 - NumPy 센서데이터와 이상 탐지
#  문제 파일: 실습/단원별_문제/03_NumPy_센서데이터와_이상탐지.py
#  먼저 문제 파일에서 직접 풀어 보고, 막히면 여기를 보세요.
# =====================================================================

import os

import numpy as np

np.set_printoptions(precision=2, suppress=True)  # 소수 2자리까지만 '보이기' (값은 그대로)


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


DIE = dp("11_diecasting_series.csv")  # 50행 5열 · 시점,사이클타임,실린더압력,주조압력,형체력
COOL = dp("11_hydraulic_cooler.csv")  # 50행 6열 · cycle,oil_temperature,vibration,cooling_efficiency,cooling_power,status


# ---------------------------------------------------------------------
# 문제 1. 합치기 세 형제 + 길이가 안 맞을 때
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 1]")
a = np.array([1, 2, 3, 4])
b = np.array([5, 6, 7, 8])
cs = np.column_stack([a, b])  # 세로로 세워 칸으로
vs = np.vstack([a, b])  # 위아래로 쌓아 줄로
hs = np.hstack([a, b])  # 한 줄로 이어 붙이기
print("column_stack:", cs.shape, "/ vstack:", vs.shape, "/ hstack:", hs.shape)
print(cs)
print("vstack.T 와 column_stack 이 같나:", np.array_equal(vs.T, cs))
c = np.array([9, 9, 9])  # 길이 3 (a 는 4)
try:
    np.column_stack([a, c])
except ValueError as e:
    print("column_stack 길이 불일치:", type(e).__name__)
print("hstack 길이 불일치:", np.hstack([a, c]).shape, "<- 오류 없이 붙어 버림")
# 해설: column_stack·vstack 은 길이가 다르면 멈추지만 hstack 은 조용히 이어 붙입니다.
#   합친 뒤에는 shape 를 꼭 확인하세요.


# ---------------------------------------------------------------------
# 문제 2. 빈 칸 있는 파일 읽기 + nan 함정
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 2]")
cool = np.genfromtxt(COOL, delimiter=",", skip_header=1, encoding="utf-8-sig")  # skiprows 아님!
cycle, oil, vib, eff, power, status = cool.T  # .T 로 뒤집으면 열 6개를 한 번에 나눠 담을 수 있음
print("shape:", cool.shape)
print("열별 nan 개수:", np.isnan(cool).sum(axis=0))
print("vib.mean()          :", vib.mean())
print("(vib == np.nan).sum():", (vib == np.nan).sum())
print("np.isnan(vib).sum() :", np.isnan(vib).sum())
print("np.nanmean(vib)     : %.4f" % np.nanmean(vib))
small, large = (vib < 0.55).sum(), (vib >= 0.55).sum()
print("0.55 미만 %d + 0.55 이상 %d = %d / 전체 %d" % (small, large, small + large, vib.size))
# 해설: nan 이 하나라도 섞이면 mean 이 nan. nan == nan 은 False 라 == 로는 0개.
#   조건으로 세면 nan 6개가 양쪽 다 빠져서 44 가 됩니다(50 이 아님).


# ---------------------------------------------------------------------
# 문제 3. 자 맞추기 - 정규화 · clip · 표준화 · 3시그마
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 3]")
scaled = (power - power.min()) / (power.max() - power.min())  # 정규화
print("power 정규화 앞 3개: %.4f %.4f %.4f" % tuple(scaled[:3]))
new = (65.0 - power.min()) / (power.max() - power.min())
print("새 값 65.0 정규화: %.4f / clip 하면 %.4f" % (new, np.clip(new, 0, 1)))
zeff = (eff - eff.mean()) / eff.std()  # 표준화 = Z-score
print("eff |Z|>3 시점:", cycle[np.abs(zeff) > 3].astype(int))
print("eff Z 최솟값 %.3f / 그 시점 %d" % (zeff.min(), cycle[zeff.argmin()]))
# 해설: 정규화는 0~1 로, 범위 밖 새 값은 1 을 넘으니 clip 으로 묶음(얼마나 넘었는지는 사라짐).
#   argmin 은 '값' 이 아니라 '자리' 를 줘서 cycle[자리] 로 시점을 꺼냅니다.


# ---------------------------------------------------------------------
# 문제 4. 주조압력 - Z-score · 사분위수가 못 잡는 것을 차분이 잡는다
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 4]")
tick = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=0, encoding="utf-8-sig")
inj = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")
print("평균 %.2f / 중앙값 %.1f / 표준편차 %.2f" % (inj.mean(), np.median(inj), inj.std()))
z = np.abs(inj - inj.mean()) / inj.std()
print("3시그마 밖:", (z > 3).sum(), "개 / 2시그마 밖:", (z > 2).sum(), "개", tick[z > 2].astype(int))
q1, q3 = np.percentile(inj, [25, 75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
out = (inj < low) | (inj > high)
print("Q1 %.2f / Q3 %.2f / IQR %.2f -> 경계 %.2f ~ %.2f / 바깥 %d개" % (q1, q3, iqr, low, high, out.sum()))
gap = np.diff(inj)
print("가장 크게 내린 곳: %.1f (시점 %d -> %d)" % (gap.min(), tick[gap.argmin()], tick[gap.argmin() + 1]))
print("가장 크게 오른 곳: %.1f (시점 %d -> %d)" % (gap.max(), tick[gap.argmax()], tick[gap.argmax() + 1]))
print("100 넘게 변한 곳:", (np.abs(gap) > 100).sum(), "개 / 시작 시점", tick[:-1][np.abs(gap) > 100].astype(int))
# 해설: 주조압력은 1040 근처 무리와 595 근처 무리, 두 무리로 갈라져 있습니다.
#   그래서 평균(820)이 어느 무리에도 없는 값이고, 표준편차(262)가 커서 3시그마는 0개.
#   IQR 도 가운데 절반이 두 무리를 걸쳐서 폭이 457 로 넓어져 0개.
#   '값이 얼마냐' 대신 '얼마나 변했냐' 를 보는 차분이 급변 시점을 잡습니다
#   (21->22 에서 1041->1155, 24->25 에서 1156->595, 43~49 사이 들쭉날쭉).
#   주의: 두 무리가 고장인지 '설정을 바꾼 것' 인지는 이 데이터로 모릅니다.


# ---------------------------------------------------------------------
# 문제 5. 유압쿨러 4센서 종합 판정 + status 채점 + 이동평균
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 5]")
vib_f = np.where(np.isnan(vib), np.nanmean(vib), vib)  # 결측을 평균으로 채움
four = np.column_stack([oil, vib_f, eff, power])
zfour = np.abs((four - four.mean(axis=0)) / four.std(axis=0))  # 열마다 자기 자로
hits = zfour > 2
print("센서별 걸린 개수:", hits.sum(axis=0))
votes = hits.sum(axis=1)
print("1개 이상:", cycle[votes >= 1].astype(int))
print("2개 이상:", cycle[votes >= 2].astype(int))
print("4개 다  :", (votes == 4).sum(), "개")
print("status==1:", cycle[status == 1].astype(int))
print("2개 이상 == status:", np.array_equal(cycle[votes >= 2], cycle[status == 1]))
ma = np.convolve(eff, np.ones(3) / 3, mode="valid")  # 3개씩 이동평균
print("eff 이동평균 개수 %d (원본 %d) / 뒤 5개 %s" % (ma.size, eff.size, ma[-5:]))
print("eff 원본       뒤 5개 %s" % eff[-5:])
# 해설: axis=0 은 센서별, axis=1 은 시점별. 센서 하나(cooling_power)만 걸린 15·30·36 은
#   거짓 경보이고, '2개 이상' 으로 거르면 status 와 정확히 같아집니다.
#   이동평균은 50-3+1=48 개로 줄고, 47번의 급락(47.77->19.2)이 37.97->28.69->19.13 으로 뭉개집니다.
