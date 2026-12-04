# 07단원 결측치 - 실습문제 정답
# 문제 파일: 실습/단원별_문제/07_결측치.py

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
# 문제 1. 열마다 빈 칸이 몇 개인지 세기
# =====================================================================
df = pd.read_csv(dp("15_사출성형_공정.csv"), encoding="utf-8-sig")
count = df.isna().sum()
print("[문제 1]")
print(count)
# 해설: isna() 는 빈 칸이면 True 인 표, sum() 은 열마다 True 개수(True=1)를 더한다.
print()

# =====================================================================
# 문제 2. 결측률(%) 구하기
# =====================================================================
print("[문제 2]")
print("감압시간 결측률(%):", round(count["감압시간"] / len(df) * 100, 1))
# 해설: 109 / 250 * 100 = 43.6. 분모는 전체 줄 수 len(df).
print()

# =====================================================================
# 문제 3. 숫자로 위장한 빈 칸 (na_values)
# =====================================================================
LOG = dp("15_사출성형_로그.csv")
log = pd.read_csv(LOG, encoding="utf-8-sig")
RULES = {"배럴온도": [999], "사출압력": [0], "스크루속도": [-999]}
clean = pd.read_csv(LOG, encoding="utf-8-sig", na_values=RULES)
print("[문제 3]")
print("규칙 전 빈 칸:", int(log.isna().sum().sum()), "-> 규칙 후:", int(clean.isna().sum().sum()))
print("배럴온도 평균:", round(log["배럴온도"].mean(), 2), "->", round(clean["배럴온도"].mean(), 2))
print("스크루속도 평균:", round(log["스크루속도"].mean(), 2), "->", round(clean["스크루속도"].mean(), 2))
print("불량여부 그대로인가:", clean["불량여부"].equals(log["불량여부"]))
wrong = pd.read_csv(LOG, encoding="utf-8-sig", na_values=[0])
print("na_values=[0] 일 때 불량여부 빈 칸:", int(wrong["불량여부"].isna().sum()))
# 해설: na_values 를 사전으로 주면 '어느 열에서 어떤 값을' 빈 칸으로 읽을지 정한다.
#       목록 [0] 으로 주면 모든 열의 0 이 빈 칸이 돼서 정상(0) 라벨 13개가 사라진다.
print()

# =====================================================================
# 문제 4. 빈 칸이 있는 줄·열 지우기 (dropna)
# =====================================================================
print("[문제 4]")
print("빈 칸 있는 줄:", int(df.isna().any(axis=1).sum()))
print("dropna()            :", df.dropna().shape)
print("dropna(axis=1)      :", df.dropna(axis=1).shape)
print("dropna(how='all')   :", df.dropna(how="all").shape)
print("dropna(thresh=20)   :", df.dropna(thresh=20).shape)
print("dropna(subset=[...]):", df.dropna(subset=["최대사출압", "전환압력"]).shape)
print("df 는 그대로        :", df.shape)
# 해설: any(axis=1) 은 '그 줄에 빈 칸이 하나라도 있나'. 그런 줄 174개를 지우면 76줄.
#       axis=1 은 열을 지운다. how='all' 은 전부 빈 줄만(이 표엔 없음).
#       thresh=20 은 '유효값 20개 이상인 줄만 남긴다'. 빈 칸 20개가 아니다(거꾸로!).
#       dropna 는 새 표를 돌려줄 뿐, df 자체는 안 바뀐다.
print()

# =====================================================================
# 문제 5. 채우기 - 중앙값 + 기록, 그리고 그룹 평균
# =====================================================================
press = df["최대사출압"]
mask = press.isna()  # 채우기 '전에' 위치부터 저장
med = press.median()
filled = press.fillna(med)
print("[문제 5]")
print("채운 칸:", int(mask.sum()))
print("채운 값(중앙값):", round(med, 2))
print("채운 뒤 빈 칸:", int(filled.isna().sum()))
print("표준편차:", round(press.std(), 2), "->", round(filled.std(), 2))
print("관측값 그대로인가:", filled[~mask].equals(press[~mask]))

gmean = df.groupby("사출기")["스크루속도"].transform("mean")
speed = df["스크루속도"].fillna(gmean)
hole = df["스크루속도"].isna()
print("스크루속도 빈 칸 자리의 사출기:", df.loc[hole, "사출기"].tolist())
print("그 자리에 들어간 값:", speed[hole].round(2).tolist())
print("전체 평균이었다면:", round(df["스크루속도"].mean(), 2))
# 해설: 중앙값으로 채우면 같은 값 60개가 생겨 표준편차가 실제보다 작아진다. 그래서 mask 로 기록을 남긴다.
#       transform("mean") 은 그룹 평균을 250줄 모양 그대로 돌려줘서 fillna 에 바로 넣을 수 있다.
