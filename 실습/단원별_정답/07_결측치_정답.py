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
# 문제 1. 빈 칸 세기와 평균의 분모
# =====================================================================
s = pd.Series([10, None, 20, None, 30])
print("[문제 1]")
print("빈 칸 개수:", int(s.isna().sum()))
print("count:", s.count(), "/ len:", len(s))
print("mean():", s.mean())
print("sum()/len():", s.sum() / len(s))
print("== 로 찾은 빈 칸:", int((s == float("nan")).sum()))
# 해설: mean() 은 빈 칸을 분모에서 뺀다 -> (10+20+30)/3 = 20.0
#       sum()/len() 은 5로 나눠서 12.0. count 와 len 이 다르면 빈 칸이 있다는 뜻.
#       NaN 은 자기 자신과도 같지 않아서 == 로는 0개가 나온다. 빈 칸은 isna() 로만 찾는다.
print()

# =====================================================================
# 문제 2. 공정 표의 빈 칸 개수와 비율
# =====================================================================
df = pd.read_csv(dp("15_사출성형_공정.csv"), encoding="utf-8-sig")
count = df.isna().sum()
ratio = count / len(df) * 100
print("[문제 2]")
print("표 크기:", df.shape)
print("전체 빈 칸:", int(count.sum()))
print("빈 칸 있는 열 수:", int((count > 0).sum()))
print("빈 칸 많은 상위 3열")
print(count.sort_values(ascending=False, kind="stable").head(3).to_string())
print("감압시간 결측률(%):", round(ratio["감압시간"], 1))
print("빈 칸이 하나라도 있는 줄:", int(df.isna().any(axis=1).sum()))
# 해설: isna().sum() 은 열마다, sum().sum() 은 표 전체.
#       결측률은 '개수 / 전체 줄 수 * 100'. 분모(len(df)=250)를 같이 기억할 것.
#       any(axis=1) 은 '그 줄에 빈 칸이 하나라도 있나'.
#       kind="stable" 은 동률(109, 109)일 때 원래 열 순서를 지켜 준다.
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
# 해설: na_values 는 사전으로 '어느 열에서 어떤 값을' 빈 칸으로 읽을지 적는다.
#       목록 [0] 으로 주면 모든 열의 0 이 빈 칸이 돼서 정상(0) 라벨 13개가 사라진다.
print()

# =====================================================================
# 문제 4. dropna 손잡이 네 개
# =====================================================================
print("[문제 4]")
print("dropna()            :", df.dropna().shape)
print("dropna(axis=1)      :", df.dropna(axis=1).shape)
print("dropna(how='all')   :", df.dropna(how="all").shape)
print("dropna(thresh=20)   :", df.dropna(thresh=20).shape)
print("dropna(subset=[...]):", df.dropna(subset=["최대사출압", "전환압력"]).shape)
print("df 는 그대로        :", df.shape)
# 해설: axis=1 은 열을 지운다. how='all' 은 전부 빈 줄만 지운다(이 표엔 없음).
#       thresh=20 은 '유효값이 20개 이상인 줄만 남긴다'. 빈 칸 20개가 아니다(거꾸로!).
#       subset 은 그 열들만 보고 판단한다. 둘 중 하나라도 비면 지워져서 250-115=135줄.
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
# 해설: 중앙값으로 채우면 같은 값 60개가 생겨서 흩어짐(표준편차)이 실제보다 작아진다.
#       그래서 mask 로 '어디를 채웠는지' 남겨 둔다.
#       transform("mean") 은 그룹 평균을 250줄 모양 그대로 돌려줘서 fillna 에 바로 넣을 수 있다.
#       agg("mean") 은 3줄짜리라 그대로는 못 넣는다.
