# =====================================================================
#  10단원 시각화 리포트 - 실습문제 정답
#  문제 파일: 실습/단원별_문제/10_시각화_리포트.py
#  데이터: data/18_열처리.csv (297행 7열, 맨 앞에 BOM 이 있어 utf-8-sig 로 읽음)
# =====================================================================
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["font.family"] = "Malgun Gothic"  # 윈도우 한글 글꼴
plt.rcParams["axes.unicode_minus"] = False  # 빼기 기호 깨짐 방지


def dp(name):
    """data 폴더 안 파일 경로. 어느 폴더에서 실행해도 찾도록 후보를 차례로 확인"""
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


# 그림 저장 폴더 = 저장소의 outputs (이 파일에서 두 단계 위)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "outputs")
os.makedirs(OUT, exist_ok=True)

lines = ["주간", "야간", "특근"]  # 범주 순서 고정


# ---------------------------------------------------------------------
# 문제 1. 표 읽고 범주 세기 + 히스토그램
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 1]")
df = pd.read_csv(dp("18_열처리.csv"), encoding="utf-8-sig")
print("크기:", df.shape)
print("라인별:", df["라인"].value_counts().reindex(lines).to_dict())
print("판정별:", df["판정"].value_counts().to_dict())
counts, edges = np.histogram(df["소입로온도"], bins=10)
print("구간별 개수:", counts.tolist())

plt.figure(figsize=(8, 4))
plt.hist(df["소입로온도"], bins=10, edgecolor="white")
plt.title("소입로온도 분포 (bins=10)")
plt.xlabel("소입로온도(℃)")
plt.ylabel("줄 수(개)")
plt.tight_layout()
plt.show()
plt.close()
# 해설: value_counts() 는 많은 순서로 나오므로 reindex(lines) 로 순서를 고정한다.
#       np.histogram 은 그림 없이 개수만, plt.hist 는 같은 개수로 그림까지.


# ---------------------------------------------------------------------
# 문제 2. bins 함정 - 8칸 vs 24칸 나란히, 양 끝 줄 세기
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 2]")
temp = df["소입로온도"]
fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharex=True)
for ax, b in zip(axes, (8, 24)):
    ax.hist(temp, bins=b, edgecolor="white")
    ax.set_title("bins=" + str(b))
    ax.set_xlabel("소입로온도(℃)")
    ax.set_ylabel("줄 수(개)")
axes[1].axvline(x=855.3, color="red", linestyle="--")
axes[1].axvline(x=866.0, color="red", linestyle="--")
fig.suptitle("같은 데이터, bins 만 다름")
fig.tight_layout()
plt.show()
plt.close(fig)

outside = df[(temp < 855.3) | (temp > 866)]
print("양 끝(855.3 미만 또는 866 초과) 줄 수:", len(outside))
print("그 줄들의 판정:", outside["판정"].value_counts().to_dict())
# 해설: 칸 안에서는 ax.set_title / ax.set_xlabel (set_ 이 붙는다).
#       | (또는) 로 조건 두 개를 묶을 때 조건마다 괄호 필수.
#       bins=8 에서는 양 끝 12줄이 큰 막대 옆에 깔려 안 보인다 -> 함정 1.


# ---------------------------------------------------------------------
# 문제 3. 박스플롯의 다섯 숫자를 손으로
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 3]")
ctrl = df["제어출력"]
q1 = ctrl.quantile(0.25)
q2 = ctrl.quantile(0.50)
q3 = ctrl.quantile(0.75)
iqr = q3 - q1
lo = q1 - 1.5 * iqr
hi = q3 + 1.5 * iqr
inside = ctrl[(ctrl >= lo) & (ctrl <= hi)]
print("Q1:", round(q1, 2), "/ 중앙값:", round(q2, 2), "/ Q3:", round(q3, 2))
print("아래 한계:", round(lo, 2), "/ 위 한계:", round(hi, 2))
print("아래 수염 끝:", inside.min(), "/ 위 수염 끝:", inside.max())
print("점으로 찍힐 개수:", len(ctrl) - len(inside))

plt.figure(figsize=(5, 6))
plt.boxplot([ctrl.values], patch_artist=True)
plt.xticks([1], ["제어출력"])
plt.title("제어출력 박스플롯")
plt.ylabel("제어출력(%)")
plt.tight_layout()
plt.show()
plt.close()
# 해설: 수염 끝은 한계(46.65, 116.65)가 아니라 '한계 안의 실제 값 중 가장 먼 값'(49.5, 100.0).
#       boxplot 에 labels= 를 쓰면 matplotlib 3.11 에서 에러 -> 칸 이름은 plt.xticks 로.


# ---------------------------------------------------------------------
# 문제 4. 평균 막대의 거짓말 - 오차범위 막대 vs 박스플롯
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 4]")
wash_mean = df.groupby("라인")["세정기"].mean().reindex(lines)
wash_std = df.groupby("라인")["세정기"].std().reindex(lines)
print("평균:", wash_mean.round(3).to_dict())
print("표준편차:", wash_std.round(3).to_dict())
print("표준편차 최대/최소:", round(wash_std.max() / wash_std.min(), 2), "배")

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
axes[0].bar(lines, wash_mean.values, yerr=wash_std.values, capsize=8)
axes[0].set_title("라인별 세정기 평균 (수염 = 표준편차)")
axes[0].set_ylim(0, 75)
axes[0].set_ylabel("세정기 평균")
axes[1].boxplot([df[df["라인"] == n]["세정기"].values for n in lines], patch_artist=True)
axes[1].set_xticks([1, 2, 3], lines)
axes[1].set_title("라인별 세정기 박스플롯")
axes[1].set_ylabel("세정기")
fig.tight_layout()
plt.show()
plt.close(fig)
# 해설: 평균은 1.35 차이로 비슷하지만 흩어짐(표준편차)은 3배 차이.
#       평균 막대만 보면 놓치고, 박스플롯에서는 야간 네모가 가장 납작하게 보인다.


# ---------------------------------------------------------------------
# 문제 5. 리포트 한 장 - subplots(2, 2) + 히트맵 + 저장
# ---------------------------------------------------------------------
print("=" * 50)
print("[문제 5]")
cm = df.corr(numeric_only=True)
print("빠진 열:", [c for c in df.columns if c not in cm.columns])
r = cm.loc["소입로온도", "제어출력"]
print("소입로온도-제어출력 상관:", round(r, 3))
cross = df.groupby(["라인", "판정"]).size().unstack(fill_value=0).reindex(lines)
ratio = cross["이상"] / cross.sum(axis=1) * 100
print("라인별 이상 비율(%):", ratio.round(1).to_dict())

fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
# 왼쪽 위: 분포 + 기준선
axes[0][0].hist(temp, bins=17, edgecolor="white")
axes[0][0].axvline(x=855.3, color="red", linestyle="--")
axes[0][0].axvline(x=866.0, color="red", linestyle="--")
axes[0][0].set_title("소입로온도 분포 (bins=17)")
axes[0][0].set_xlabel("소입로온도(℃)")
# 오른쪽 위: 이상 비율 막대 + 머리 글자
axes[0][1].bar(lines, ratio.values, color="tab:orange")
for i, name in enumerate(lines):
    axes[0][1].text(i, ratio[name] + 0.2, format(ratio[name], ".1f") + "%", ha="center")
axes[0][1].set_ylim(0, 9)
axes[0][1].set_title("라인별 이상 비율")
axes[0][1].set_ylabel("이상 비율(%)")
# 왼쪽 아래: 판정별 산점도
for name, color, size in (("정상", "tab:blue", 16), ("이상", "crimson", 55)):
    part = df[df["판정"] == name]
    axes[1][0].scatter(part["소입로온도"], part["제어출력"], s=size, alpha=0.5, color=color, label=name)
axes[1][0].set_title("판정별 소입로온도-제어출력")
axes[1][0].set_xlabel("소입로온도(℃)")
axes[1][0].set_ylabel("제어출력(%)")
axes[1][0].legend()
# 오른쪽 아래: 상관계수 히트맵
cols = list(cm.columns)
im = axes[1][1].imshow(cm.values, cmap="coolwarm", vmin=-1, vmax=1)
axes[1][1].set_xticks(range(len(cols)), cols, rotation=30, ha="right")
axes[1][1].set_yticks(range(len(cols)), cols)
for i in range(len(cols)):
    for j in range(len(cols)):
        axes[1][1].text(j, i, format(cm.iloc[i, j], ".2f"), ha="center", va="center", fontsize=8)
fig.colorbar(im, ax=axes[1][1])
axes[1][1].set_title("센서 상관계수")

fig.suptitle("열처리 설비 상태 리포트")
fig.tight_layout()  # 그리기가 끝난 뒤, savefig/show 앞에서
fname = os.path.join(OUT, "10_시각화_리포트_실습.png")
fig.savefig(fname, dpi=120)  # show 보다 먼저 저장
print("저장됐나:", os.path.exists(fname))
plt.show()
plt.close(fig)
# 해설: df.corr() 만 쓰면 글자 열 때문에 ValueError. numeric_only=True 는 라인·판정을 조용히 뺀다.
#       히트맵은 vmin=-1, vmax=1 을 줘야 약한 상관이 진하게 과장되지 않는다.
#       ax.text(j, i, ...) - x 자리에 칸 번호 j, y 자리에 줄 번호 i.
