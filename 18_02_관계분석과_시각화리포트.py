# =====================================================================
#  18_02  Seaborn 기초 — 관계 분석과 시각화 리포트
# =====================================================================
"""
[핵심 정리]

1. 단변량 → 이변량:  "한 값이 변할 때 다른 값도 같이 변하나?"
      관계를 알면 ① 한 센서로 다른 센서 추측 ② 평소 관계가 깨지는 순간 = 이상 신호
      ③ 어떤 조건이 겹칠 때 고장이 나는지 파악

2. scatterplot(data=df, x=, y=)  x·y 모두 숫자형
      원인이 될 변수 → x, 결과 → y  /  겹치면 alpha=0.5
      범주형은 x·y 가 아니라 hue 자리에 (hue="판정" → 불량이 몰린 '위험 영역' 발견)
      방향(우상향=양, 우하향=음, 흩어짐=없음) + 강도(한 줄로 빽빽 = 강함)

3. 상관계수 −1 ~ +1   부호 = 방향, 크기 = 강도
      |r| ≥ 0.7 강함 / 0.4~0.7 중간 / 0.2~0.4 약함
      ★ 상관 ≠ 원인
      corr = df.corr(numeric_only=True)    # 글자 컬럼 자동 제외
      상관행렬: 대각선 = 1, 위아래 대칭 → 절반만 보면 됨

4. heatmap  — 상관행렬을 색칠한 그림
      ★ 원본 df 가 아니라 corr 결과를 넣음
      sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
         annot+fmt : 숫자 표시(소수 2자리) — 항상 한 세트
         coolwarm+center=0 : 빨강=양, 파랑=음, 흰색=관계 없음 (center 빠지면 약한 음도 진하게 보여 오해)
      변수가 많으면 figsize 크게

5. 그래프 선택 치트시트
      분포 모양      숫자 1개        histplot
      요약·이상치    숫자 1개        boxplot
      범주별 개수    범주            countplot
      범주별 평균    범주+숫자       barplot
      두 변수 관계   숫자 2개        scatterplot
      여러 변수 관계 숫자 여러 개    heatmap

6. 시각화 리포트 (EDA → 발견 → 전달)
      순서: 전체 파악(countplot) → 분포(histplot·boxplot) → 범주 비교(boxplot hue·barplot) → 관계(scatter·heatmap)
      subplots: fig, axes = plt.subplots(행, 열, figsize=..)  → 각 sns 함수에 ax=axes[i]
                칸 제목 axes[i].set_title(), 전체 제목 fig.suptitle(), 마지막에 plt.tight_layout()
      저장: plt.savefig("x.png", dpi=150, bbox_inches="tight")  ← show 보다 먼저
            png=리포트용, jpg=용량 작음, pdf=인쇄용
      문장 정리: 사실 → 의미 → 행동   ("이상치 6개" → "일부 설비 비정상" → "우선 점검")
      단정 금지: "온도가 원인이다"(X)  →  "함께 높아지는 경향"(O)
      보는 사람: 설비 담당자 = 이상치·위험 구간 / 경영진 = 라인별 큰 그림
"""
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")
os.makedirs(OUT, exist_ok=True)


def dp(name):
    return os.path.join(HERE, "data", name)


sns.set_theme(style="whitegrid")
plt.rcParams["font.family"] = "Malgun Gothic"  # ★ set_theme 다음에
plt.rcParams["axes.unicode_minus"] = False

# 18_01 과 같은 파일 (온도→소입로온도, 진동→제어출력, 전류→CP값, 압력→건조출력, 설비라인→라인)
df = pd.read_csv(dp("18_열처리.csv"), encoding="utf-8-sig")


# =====================================================================
# 실습 1 — 산점도로 두 변수 관계 보기
# =====================================================================
sns.scatterplot(data=df, x="소입로온도", y="제어출력", alpha=0.5)
plt.title("소입로온도와 제어출력의 관계")
plt.xlabel("소입로온도(℃)")
plt.ylabel("제어출력")
plt.show()
# 읽는 법: 점들이 오른쪽 아래로 내려가면 '온도가 높을 때 출력은 덜 쓴다'(음의 관계)


# =====================================================================
# 실습 2 — 판정별 산점도로 위험 영역 찾기
# =====================================================================
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정")
plt.title("판정별 소입로온도-제어출력 관계")
plt.show()
# 이상(주황) 점이 어느 구석에 모여 있는지 → 그 좌표대가 '위험 영역' 후보
# 읽는 법: 이상 점은 가운데(860℃)가 아니라 왼쪽 끝(855℃ 미만)·오른쪽 끝(866℃ 초과)에 몰림
#          → 온도가 정상 범위를 '양쪽으로' 벗어날 때 이상이 생김
#          왼쪽 위 = 출력을 100까지 올려도 온도가 못 따라옴 / 오른쪽 아래 = 출력 0인데도 온도가 넘침
# ※ y 를 CP값으로 하면 CP 이상치 2개 때문에 점이 가로 한 줄로 찌그러져서 제어출력으로 바꿈


# =====================================================================
# 실습 3 — 상관행렬과 heatmap
# =====================================================================
corr = df.corr(numeric_only=True)
print(corr.round(2))

plt.figure(figsize=(8, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("센서 상관관계")
plt.show()

# 대각선(자기 자신=1) 빼고 절댓값 큰 쌍 찾기 — 위 삼각형만 남겨서 중복 제거
pairs = corr.where(np.triu(np.ones(corr.shape, dtype=bool), k=1)).stack()  # k=1: 대각선 제외
print(pairs[pairs.abs().sort_values(ascending=False).index].round(2).head(5))

for a, b in [("소입로온도", "제어출력"), ("소입로온도", "CP값"), ("소입로온도", "세정기")]:
    print(f"{a}-{b}: {df[a].corr(df[b]):.2f}")  # 두 열만의 상관계수


# =====================================================================
# 실습 4 — 종합 리포트 ① 개수·분포·박스플롯 (1×3)
# =====================================================================
fig, axes = plt.subplots(1, 3, figsize=(15, 4))  # axes[0], axes[1], axes[2]
sns.countplot(data=df, x="라인", hue="라인", palette="Set2", legend=False, ax=axes[0])
for 막대묶음 in axes[0].containers:
    axes[0].bar_label(막대묶음)
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[1])
sns.boxplot(data=df, y="제어출력", ax=axes[2])
axes[0].set_title("라인별 개수")  # subplots 에서는 plt.title 대신 ax.set_title
axes[1].set_title("소입로온도 분포")
axes[2].set_title("제어출력 박스플롯")
plt.tight_layout()
plt.show()


# =====================================================================
# 실습 5 — 종합 리포트 ② 산점도·heatmap (1×2)
# =====================================================================
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", ax=axes[0])
sns.heatmap(df.corr(numeric_only=True), annot=True, fmt=".2f",
            cmap="coolwarm", center=0, ax=axes[1])
axes[0].set_title("판정별 온도-제어출력")
axes[1].set_title("센서 상관관계")
plt.tight_layout()
plt.show()


# =====================================================================
# 실습 6 — 시각화 리포트 통합·저장 (2×2)
# =====================================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 10))  # 2×2 는 axes[행][열]
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[0][0])
sns.boxplot(data=df, x="라인", y="제어출력", ax=axes[0][1])
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", ax=axes[1][0])
sns.heatmap(df.corr(numeric_only=True), annot=True, fmt=".2f",
            cmap="coolwarm", center=0, ax=axes[1][1])
axes[0][0].set_title("① 분포 — 정상 범위 확인")  # 제목에 목적까지
axes[0][1].set_title("② 라인별 비교 — 이상치 위치")
axes[1][0].set_title("③ 관계 — 이상이 몰린 영역")
axes[1][1].set_title("④ 상관 — 함께 움직이는 센서")
fig.suptitle("열처리 공정 시각화 리포트")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "18_02_시각화_리포트.png"), dpi=150, bbox_inches="tight")  # show 보다 먼저
plt.show()

# 리포트 문장 예시 (사실 → 의미 → 행동, 단정 금지) — 출력값을 보고 숫자를 직접 채워 보기
print("""
[리포트 문장 연습]
 사실: 소입로온도와 제어출력의 상관계수는 ___ (방향: 양/음)
 의미: 두 값은 함께 ___하는 경향이 있음 (원인이라고 단정하지 않음)
 행동: 이상 판정이 몰린 구간(온도 ___ 부근)을 우선 점검
""")
# 정답 예시 (실행 결과 기준)
#  사실: 소입로온도-제어출력 상관 -0.74 (강한 음의 관계), 나머지 쌍은 |r|<0.1 로 거의 무관
#  의미: 온도가 높을 때 제어출력은 낮아지는 경향 (원인 단정 X)
#  행동: 이상 판정은 온도 855℃ 미만·866℃ 초과 양 끝에 몰림 → 이 구간 진입 시 경고
