# 05단원 정답 - Pandas 고르기·정렬·합치기
# 문제 파일: 실습/단원별_문제/05_Pandas_고르기_정렬_합치기.py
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


shot = pd.read_csv(dp("13_diecasting_shot.csv"), encoding="utf-8-sig")
master = pd.read_csv(dp("13_diecasting_master.csv"), encoding="utf-8-sig")
small = pd.read_csv(dp("13_diecasting_small.csv"), encoding="utf-8-sig")

# ---------------------------------------------------------------------
# 문제 1. loc 과 iloc - 같은 5:9 인데 줄 수가 다르다
# ---------------------------------------------------------------------
print("[문제 1]")
a = small.loc[5:9, ["샷", "설비ID", "품질등급"]]
b = small.iloc[5:9]
print("loc[5:9] 줄 수:", len(a), "/ iloc[5:9] 줄 수:", len(b))
print(a)
same = small.iloc[5:10, [0, 1, 7]]
print("iloc[5:10, [0, 1, 7]] 와 같나:", a.equals(same))
# 해설: loc 은 끝(9)을 포함, iloc 은 끝을 뺀다. 같은 줄을 iloc 으로 고르려면 5:10.

# ---------------------------------------------------------------------
# 문제 2. 조건 두 개 엮기 - (조건) & (조건)
# ---------------------------------------------------------------------
print("\n[문제 2]")
print("주의 등급 줄 수:", int((shot["품질등급"] == "주의").sum()))
both = (shot["주조압력"] > 1000) & (shot["사이클타임"] < 25)
print("주조압력>1000 이고 사이클타임<25:", int(both.sum()), "줄")
print("반대(~) 줄 수:", int((~both).sum()))
print(shot.loc[both, ["샷", "설비ID", "주조압력", "사이클타임"]].head(3))
# 해설: and 대신 &, 조건마다 괄호. ~ 로 뒤집으면 빈 칸 줄도 반대쪽에 들어간다.

# ---------------------------------------------------------------------
# 문제 3. isin · between · query
# ---------------------------------------------------------------------
print("\n[문제 3]")
cond = shot["설비ID"].isin(["DIE-B-01", "DIE-B-02"]) & shot["형체력"].between(250, 260)
print("B라인 + 형체력 250~260:", int(cond.sum()), "줄")
q = shot.query("설비ID in ['DIE-B-01', 'DIE-B-02'] and 250 <= 형체력 <= 260")
print("query 로:", q.shape, "/ 같나:", q.equals(shot.loc[cond]))
print("대장에 없는 설비 줄 수:", int((~shot["설비ID"].isin(master["설비ID"])).sum()))
# 해설: between 은 양 끝 포함. query 따옴표 안에서는 and 를 쓴다.

# ---------------------------------------------------------------------
# 문제 4. 정렬 - 빈 칸은 뒤로, 상위 N개는 nlargest
# ---------------------------------------------------------------------
print("\n[문제 4]")
up = shot.sort_values("비스킷두께")
print("작은 순 정렬 뒤 3개:", up["비스킷두께"].tail(3).tolist())
print("진짜 최댓값:", shot["비스킷두께"].max())
top = shot.nlargest(3, "비스킷두께")
print("nlargest(3) 의 샷:", top["샷"].tolist(), "/ 두께:", top["비스킷두께"].tolist())
bad = shot.loc[shot["품질등급"] == "불량"].sort_values("형체력", ascending=False, kind="stable")
print("불량 형체력 큰 순 앞 3줄 이름표:", bad.index[:3].tolist())
print("reset_index 뒤:", bad.reset_index(drop=True).index[:3].tolist())
# 해설: 빈 칸(nan)은 정렬하면 맨 뒤 = '제일 큰 값' 자리. 최댓값은 max/nlargest 로 묻는다.

# ---------------------------------------------------------------------
# 문제 5. merge - how 와 줄 수, 2024.0
# ---------------------------------------------------------------------
print("\n[문제 5]")
full = pd.merge(shot, master, on="설비ID", how="left", indicator=True)
print("left 결과 shape:", full.shape)
print("_merge:", full["_merge"].value_counts().to_dict())
print("도입연도 dtype:", full["도입연도"].dtype)
over = full["형체력"] > full["정격형체력"]
print("정격 초과 줄 수:", int(over.sum()))
print("담당반 (빈 칸 포함):", full["담당반"].value_counts(dropna=False).to_dict())
# 해설: left 는 로그 200줄을 다 지킨다. 짝 없는 DIE-C-01 15줄은 대장 칸이 빈 칸 ->
#       정수 열(도입연도)이 float64 로 바뀐다. value_counts 는 dropna=False 라야 빈 칸까지 센다.
