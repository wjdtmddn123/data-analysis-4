# 08단원 이상치와 중복 데이터 - 실습문제 정답
# 문제 파일: 실습/단원별_문제/08_이상치와_중복데이터.py

import os
import pandas as pd


def dp(name):
    """data 폴더 안 파일 경로를 찾아 준다 (어느 폴더에서 실행해도 되게)"""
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
# 문제 1. 작은 열로 IQR 경계 구하기
# =====================================================================
s = pd.Series([12, 13, 13, 14, 15, 15, 16, 17, 40])
q1 = s.quantile(0.25)
q3 = s.quantile(0.75)
iqr = q3 - q1
low = q1 - 1.5 * iqr
high = q3 + 1.5 * iqr
mark = (s < low) | (s > high)
print("[문제 1]")
print("Q1:", q1, " Q3:", q3, " IQR:", iqr)
print("경계:", low, "~", high)
print("경계 밖 값:", s[mark].tolist())
print("평균:", round(s.mean(), 2), " 중앙값:", s.median())
# 해설: 경계 = Q1 - 1.5*IQR ~ Q3 + 1.5*IQR. 경계 밖은 (s < low) | (s > high).
#       and/or 가 아니라 | 를 쓰고, 양쪽을 괄호로 감싼다.
#       40 하나가 평균을 17.22 로 끌어올렸지만 중앙값 15 는 그대로다.
print()

# =====================================================================
# 문제 2. 주조 표 사이클타임 - 경계 밖 줄과 상태 라벨 대조
# =====================================================================
cast = pd.read_csv(dp("16_diecasting.csv"), encoding="utf-8-sig")
cycle = cast["사이클타임"]
c1 = cycle.quantile(0.25)
c3 = cycle.quantile(0.75)
ci = c3 - c1
clo = c1 - 1.5 * ci
chi = c3 + 1.5 * ci
far = (cycle < clo) | (cycle > chi)
print("[문제 2]")
print("유효 개수:", int(cycle.count()), "/ 줄 수:", len(cast))
print("경계:", round(clo, 4), "~", round(chi, 4))
print("경계 밖:", int(far.sum()), "줄")
print("경계 밖 샷:", cast.loc[far, "샷"].tolist())
print("경계 밖이면서 상태 0(정상):", int((far & (cast["상태"] == 0)).sum()), "줄")
print("상태 1 전체", int((cast["상태"] == 1).sum()), "줄 중 경계 밖:", int((far & (cast["상태"] == 1)).sum()), "줄")
# 해설: quantile 은 빈 칸 14개를 빼고 188개로 계산한다(count 로 확인).
#       반올림은 출력할 때만. 경계 밖인데 정상인 줄(샷 147)도, 경계 안인데 이상인 줄도 있다.
#       경계 밖 = 불량이 아니라 '확인할 후보' 다.
print()

# =====================================================================
# 문제 3. 처리 세 가지 - 지우기 / clip / 빈 칸으로
# =====================================================================
kept = cast.loc[~far].copy()
squeezed = cycle.clip(lower=clo, upper=chi)
blanked = cycle.mask(far)
print("[문제 3]")
print("지우기:", cast.shape, "->", kept.shape, " 상태1:", int((cast["상태"] == 1).sum()), "->", int((kept["상태"] == 1).sum()))
print("clip 후 최댓값:", round(squeezed.max(), 4), " 평균:", round(cycle.mean(), 2), "->", round(squeezed.mean(), 2))
print("clip 으로 바뀐 칸 (!= 만):", int((cycle != squeezed).sum()))
print("clip 으로 바뀐 칸 (빈 칸 제외):", int(((cycle != squeezed) & cycle.notna()).sum()))
print("mask 후 빈 칸:", int(cycle.isna().sum()), "->", int(blanked.isna().sum()))
# 해설: 지우면 그 줄의 상태 라벨도 같이 사라진다(상태1 20 -> 15).
#       clip 은 경계 밖 값을 경계값으로 눌러 담는다. 6170 도 58.6125 가 된다.
#       NaN != NaN 은 True 라서 != 만 쓰면 빈 칸 14개까지 '바뀜' 으로 센다(20). notna 로 빼야 6.
#       mask(far) 는 far 가 True 인 자리를 NaN 으로 만든다. 14 + 6 = 20.
print()

# =====================================================================
# 문제 4. 주조 표 중복
# =====================================================================
MEAS = ["실린더압력", "주조압력", "사이클타임", "비스킷두께", "형체력"]
print("[문제 4]")
print("샷 종류:", cast["샷"].nunique(), "/ 줄 수:", len(cast))
print("duplicated():", int(cast.duplicated().sum()))
print("duplicated(keep=False):", int(cast.duplicated(keep=False).sum()))
print("drop_duplicates():", cast.drop_duplicates().shape)
print("subset=측정5열 중복:", int(cast.duplicated(subset=MEAS).sum()))
print("그중 측정5열이 전부 빈 줄:", int((cast.duplicated(subset=MEAS) & cast[MEAS].isna().all(axis=1)).sum()))
# 해설: duplicated() 는 '두 번째부터' True. keep=False 는 짝까지 모두 True.
#       subset 을 측정 5열로 좁히면 빈 칸만 있는 줄끼리 '같다' 고 봐서 13줄이 중복으로 잡힌다.
#       duplicated 는 NaN 끼리 같다고 본다(== 와 반대). 그래서 기준 열 선택이 중요하다.
print()

# =====================================================================
# 문제 5. 용접 표 - 5열 전부 IQR 검사 + 중복 제거 전후
# =====================================================================
weld = pd.read_csv(dp("16_welding.csv"), encoding="utf-8-sig")
WELD_MEAS = ["용접전압", "용접전류", "통전전압", "통전전류", "가압력"]


def far_mark(x):
    """열 하나를 받아 IQR 1.5배 경계 밖이면 True 인 참거짓 열을 돌려준다"""
    a, b = x.quantile(0.25), x.quantile(0.75)
    return (x < a - 1.5 * (b - a)) | (x > b + 1.5 * (b - a))


any_far = pd.Series(False, index=weld.index)
print("[문제 5]")
for c in WELD_MEAS:
    m = far_mark(weld[c])
    print(f"  {c} 경계 밖: {int(m.sum())}")
    any_far = any_far | m
print("한 열이라도 경계 밖인 줄:", int(any_far.sum()))
print("그중 판정 0(불량):", int((any_far & (weld["판정"] == 0)).sum()), "/ 불량 전체:", int((weld["판정"] == 0).sum()))
weld_clean = weld.drop_duplicates()
print("중복 제거:", weld.shape, "->", weld_clean.shape)
print("중복 제거 후 통전전류 경계 밖:", int(far_mark(weld_clean["통전전류"]).sum()))
# 해설: 같은 계산을 다섯 번 하니까 함수로 묶었다. 열마다 경계가 다르다.
#       any_far 는 False 로 시작해서 | 로 누적하면 '한 열이라도 경계 밖'.
#       용접 표에서는 불량 20줄이 전부 잡힌다(주조 표와 다름).
#       중복 3줄을 지우면 Q3 가 바뀌어 경계도 움직인다(24 -> 23). 실무는 중복 제거를 먼저.
