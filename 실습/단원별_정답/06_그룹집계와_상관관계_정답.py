# 06단원 정답 - 그룹 집계와 상관관계
# 문제 파일: 실습/단원별_문제/06_그룹집계와_상관관계.py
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


hyd = pd.read_csv(dp("14_hydraulic.csv"), encoding="utf-8-sig")
qc = pd.read_csv(dp("14_hydraulic_qc_26_261112_2.csv"), encoding="utf-8-sig")
std_tbl = pd.read_csv(dp("14_hydraulic_std_26_261112_3.csv"), encoding="utf-8-sig")

# ---------------------------------------------------------------------
# 문제 1. value_counts - 개수와 비율
# ---------------------------------------------------------------------
print("[문제 1]")
print("운전부하:", hyd["운전부하"].value_counts().to_dict())
print("밸브상태 %:", (hyd["밸브상태"].value_counts(normalize=True) * 100).round(1).to_dict())
print("밸브상태 종류 수:", hyd["밸브상태"].nunique())
# 해설: 비율을 적을 땐 개수(분모)도 같이. 빈 칸이 있으면 dropna=False 로 먼저 확인.

# ---------------------------------------------------------------------
# 문제 2. pd.cut 으로 구간 만들고 crosstab
# ---------------------------------------------------------------------
print("\n[문제 2]")
band = pd.cut(hyd["진동"], bins=[0.5, 0.6, 0.7, 0.8], labels=["낮음", "보통", "높음"])
print(band.value_counts().sort_index().to_dict())
print(pd.crosstab(band, hyd["냉각기상태"], margins=True, margins_name="합계"))
# 해설: (0.5, 0.6] 처럼 오른쪽 끝 포함. 구간 합(120)이 줄 수와 같은지 꼭 확인.

# ---------------------------------------------------------------------
# 문제 3. groupby + agg(이름=(열, 통계)) + idxmax
# ---------------------------------------------------------------------
print("\n[문제 3]")
rep = (
    hyd.groupby("냉각기상태")
    .agg(줄수=("압력", "count"), 압력평균=("압력", "mean"), 압력퍼짐=("압력", "std"))
    .round(3)
)
print(rep)
print("압력평균이 가장 큰 상태:", rep["압력평균"].idxmax(), "/ 값:", float(rep["압력평균"].max()))
print("퍼짐 비 (고장/정상): %.2f" % (rep.loc["고장", "압력퍼짐"] / rep.loc["정상", "압력퍼짐"]))
# 해설: idxmax 는 값이 아니라 '이름'. 평균만 보지 말고 count·std 를 같이 본다.

# ---------------------------------------------------------------------
# 문제 4. pivot_table(평균+줄수) 과 transform
# ---------------------------------------------------------------------
print("\n[문제 4]")
pv = hyd.pivot_table(index="냉각기상태", columns="운전부하", values="냉각효율", aggfunc=["count", "mean"]).round(2)
print(pv)
tmp = hyd[["냉각기상태", "냉각효율"]].copy()
tmp["상태평균"] = hyd.groupby("냉각기상태")["냉각효율"].transform("mean")
tmp["차이"] = tmp["냉각효율"] - tmp["상태평균"]
print("transform 결과 길이:", len(tmp["상태평균"]))
print("상태평균과 가장 먼 3줄 번호:", tmp["차이"].abs().nlargest(3).index.tolist())
# 해설: 정상x저부하 칸은 줄이 0개라 NaN, 저하x고부하 칸은 3줄뿐 -> 그 평균은 믿기 어렵다.
#       transform 은 그룹 평균을 원래 120줄 길이로 돌려줘서 줄마다 비교할 수 있다.

# ---------------------------------------------------------------------
# 문제 5. 상관계수 - 전체 vs 그룹별 (+ 기준표 merge)
# ---------------------------------------------------------------------
print("\n[문제 5]")
print("qc 열 수:", qc.shape[1], "-> 상관 행렬:", qc.corr(numeric_only=True).shape)
whole = float(hyd["진동"].corr(hyd["냉각효율"]).round(4))
print("진동-냉각효율 전체:", whole)
flipped = []
for name, part in hyd.groupby("냉각기상태"):
    r = float(part["진동"].corr(part["냉각효율"]).round(4))
    print(" ", name, len(part), "줄:", r)
    if r * whole < 0:
        flipped.append(name)
print("전체와 부호가 다른 그룹:", flipped)
ref = hyd.merge(std_tbl, on="냉각기상태", how="left")
print("기준표 붙인 뒤 shape:", ref.shape, "/ 위험도별 줄 수:", ref["위험도"].value_counts().sort_index().to_dict())
# 해설: 전체 상관이 강해도 그룹으로 쪼개면 부호가 바뀔 수 있다(심슨의 역설).
#       corr 는 글자 열이 있으면 numeric_only=True 가 필요하고, 그때 글자 열은 조용히 빠진다.
