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


# =====================================================================
# 문제 1. 사분위수로 IQR 구하기
# =====================================================================
s = pd.Series([12, 13, 13, 14, 15, 15, 16, 17, 40])
q1 = s.quantile(0.25)
q3 = s.quantile(0.75)
print("[문제 1]")
print("Q1:", q1, " Q3:", q3, " IQR:", q3 - q1)
# 해설: quantile(0.25) 는 작은 순으로 25% 지점 값. IQR 은 가운데 50% 가 퍼진 폭.
print()

# =====================================================================
# 문제 2. 완전히 똑같은 줄 세기
# =====================================================================
cast = pd.read_csv(dp("16_diecasting.csv"), encoding="utf-8-sig")
print("[문제 2]")
print("중복 줄:", int(cast.duplicated().sum()))
# 해설: duplicated() 는 처음 나온 줄은 False, 두 번째부터 True. 그래서 '지울 줄 수' 가 된다.
print()

# =====================================================================
# 문제 3. 주조 표 사이클타임 - 경계 밖 줄과 상태 라벨 대조
# =====================================================================
cycle = cast["사이클타임"]
c1 = cycle.quantile(0.25)
c3 = cycle.quantile(0.75)
ci = c3 - c1
clo = c1 - 1.5 * ci
chi = c3 + 1.5 * ci
far = (cycle < clo) | (cycle > chi)
print("[문제 3]")
print("유효 개수:", int(cycle.count()), "/ 줄 수:", len(cast))
print("경계:", round(clo, 4), "~", round(chi, 4))
print("경계 밖:", int(far.sum()), "줄")
print("경계 밖 샷:", cast.loc[far, "샷"].tolist())
print("경계 밖이면서 상태 0(정상):", int((far & (cast["상태"] == 0)).sum()), "줄")
print("상태 1 전체", int((cast["상태"] == 1).sum()), "줄 중 경계 밖:", int((far & (cast["상태"] == 1)).sum()), "줄")
# 해설: quantile 은 빈 칸 14개를 빼고 188개로 계산한다(count 로 확인).
#       | 와 & 를 쓰고 조건마다 괄호. 반올림은 출력할 때만.
#       경계 밖인데 정상인 줄도 있다. 경계 밖 = 불량이 아니라 '확인할 후보' 다.
print()

# =====================================================================
# 문제 4. 처리 세 가지 - 지우기 / clip / 빈 칸으로
# =====================================================================
kept = cast.loc[~far].copy()
squeezed = cycle.clip(lower=clo, upper=chi)
blanked = cycle.mask(far)
print("[문제 4]")
print("지우기:", cast.shape, "->", kept.shape, " 상태1:", int((cast["상태"] == 1).sum()), "->", int((kept["상태"] == 1).sum()))
print("clip 후 최댓값:", round(squeezed.max(), 4), " 평균:", round(cycle.mean(), 2), "->", round(squeezed.mean(), 2))
print("clip 으로 바뀐 칸 (!= 만):", int((cycle != squeezed).sum()))
print("clip 으로 바뀐 칸 (빈 칸 제외):", int(((cycle != squeezed) & cycle.notna()).sum()))
print("mask 후 빈 칸:", int(cycle.isna().sum()), "->", int(blanked.isna().sum()))
# 해설: 지우면 그 줄의 상태 라벨도 같이 사라진다(20 -> 15).
#       NaN != NaN 은 True 라서 != 만 쓰면 빈 칸 14개까지 '바뀜' 으로 센다. notna 로 빼야 6.
#       mask(far) 는 far 자리를 NaN 으로. 14 + 6 = 20.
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
print("중복 줄:", int(weld.duplicated().sum()), "/ 짝까지 모두:", int(weld.duplicated(keep=False).sum()))
weld_clean = weld.drop_duplicates()
print("중복 제거:", weld.shape, "->", weld_clean.shape)
print("중복 제거 후 통전전류 경계 밖:", int(far_mark(weld_clean["통전전류"]).sum()))
# 해설: 같은 계산을 다섯 번 하니까 함수로 묶었다. 열마다 경계가 다르다.
#       any_far 는 False 로 시작해 | 로 누적하면 '한 열이라도 경계 밖'.
#       keep=False 는 원본과 사본을 모두 True 로(3쌍 -> 6).
#       중복 3줄을 지우면 통전전류가 24 -> 23 으로 준다. 지운 줄 하나가 경계 밖(6260)이었다. 실무는 중복 제거를 먼저.
