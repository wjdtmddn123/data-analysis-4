# 09 시각화 - 실습문제 정답
# 창 없이 확인하려면:  MPLBACKEND=Agg python 09_시각화_정답.py

import os

import matplotlib.pyplot as plt
import pandas as pd


def dp(name):
    """data 폴더 안의 파일 경로를 찾아 주는 도우미 (어느 폴더에서 실행해도 동작)"""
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


plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

# 저장 폴더: 저장소의 outputs (이 파일에서 두 칸 위)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "outputs")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(dp("17_열처리.csv"), encoding="utf-8-sig")
proc = pd.read_csv(dp("17_열처리_공정.csv"), encoding="utf-8-sig")

days = [1, 2, 3, 4, 5, 6, 7]
week_temp = [852, 854, 857, 859, 861, 864, 868]


# =====================================================================
# 문제 1. 온도 선 하나 그리기
# =====================================================================
print("=" * 50)
print("[문제 1]")
plt.plot(days, week_temp)  # (가로, 세로) 순서. 같은 자리끼리 짝지어 점을 잇는다
plt.show()  # 창을 띄워야 보인다


# =====================================================================
# 문제 2. 그래프에 제목과 축 이름 달기
# =====================================================================
print("=" * 50)
print("[문제 2]")
plt.plot(days, week_temp)
plt.title("회차별 온도 변화")
plt.xlabel("측정 회차")
plt.ylabel("온도(℃)")
plt.show()  # 꾸미기는 전부 show 앞에서. show 뒤에 쓰면 다음 그림에 붙는다


# =====================================================================
# 문제 3. 두 로트 겹쳐 그리기 + 범례 + 최저 온도 확인
# =====================================================================
print("=" * 50)
print("[문제 3]")
lot_a = df[df["배치"] == "로트A"]
lot_b = df[df["배치"] == "로트B"]

# idxmin = 가장 작은 값이 있는 줄 번호 -> loc 로 그 줄을 꺼냄
for name, lot in (("로트A", lot_a), ("로트B", lot_b)):
    row = lot.loc[lot["온도"].idxmin()]
    print(name, "최저 온도:", row["온도"], "/ 시각:", row["측정시각"])

plt.figure(figsize=(10, 4))  # figure 는 plot 보다 먼저
# 글자 축은 먼저 나온 순서로 칸이 생긴다 (로트A 가 09:00 부터라 09:00 이 맨 앞)
plt.plot(lot_a["측정시각"], lot_a["온도"], label="로트A", color="blue", marker="o")
plt.plot(lot_b["측정시각"], lot_b["온도"], label="로트B", color="orange", marker="s")
plt.title("로트A vs 로트B 측정시각별 온도")
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.legend()  # label 과 legend 는 짝
plt.grid(True, alpha=0.3)
plt.show()


# =====================================================================
# 문제 4. 배치별 평균 OP값 막대 + 강조색 + 값 적기
# =====================================================================
print("=" * 50)
print("[문제 4]")
op_mean = df.groupby("배치")["OP값"].mean()
print(op_mean.round(2).to_dict())
print("가장 높은 배치:", op_mean.idxmax())

# 막대 순서(로트A, 로트B, 로트C)와 색 목록 순서가 같아야 함
colors = []
for name in op_mean.index:
    if name == op_mean.idxmax():
        colors.append("red")
    else:
        colors.append("gray")
plt.bar(op_mean.index, op_mean.values, color=colors)
for name, value in op_mean.items():
    plt.text(name, value, round(value, 1), ha="center", va="bottom")
plt.title("배치별 평균 OP값")
plt.ylabel("OP값(%)")  # OP값은 0 이 뜻이 있는 값이라 축을 자르지 않음
plt.show()


# =====================================================================
# 문제 5. 빈 칸 채우기 + 1행 2열 리포트 + 저장
# =====================================================================
print("=" * 50)
print("[문제 5]")
print("OP값 빈 칸:", int(proc["OP값"].isna().sum()))
proc_filled = proc.fillna(proc.mean(numeric_only=True))
print("채운 뒤 빈 칸 전체:", int(proc_filled.isna().sum().sum()))
print("상관(소입로온도1존-OP값):", round(proc_filled["소입로온도1존"].corr(proc_filled["OP값"]), 3))
result_count = proc_filled["result"].value_counts()
print("판정별:", result_count.to_dict())

color_map = proc_filled["result"].map({"정상": "blue", "이상": "red"})

plt.figure(figsize=(12, 5))
plt.subplot(1, 2, 1)  # 칸 번호는 1 부터
plt.scatter(proc_filled["소입로온도1존"], proc_filled["OP값"], color=color_map, alpha=0.5)
plt.axhline(y=90, color="gray", linestyle="--")
plt.title("소입로온도1존과 OP값 (빨강=이상)")  # title 은 subplot 바로 다음
plt.xlabel("온도(℃)")
plt.ylabel("OP값(%)")

plt.subplot(1, 2, 2)
plt.bar(result_count.index, result_count.values, color=["blue", "red"])
plt.title("판정 결과")
plt.ylabel("줄 수")

plt.suptitle("열처리 공정 미니 리포트")
plt.tight_layout()
path = os.path.join(OUT, "09_실습_리포트.png")
plt.savefig(path)  # 저장은 show 보다 먼저
plt.show()
print("파일이 생겼나:", os.path.exists(path))
