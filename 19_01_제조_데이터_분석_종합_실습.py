# =====================================================================
#  19_01  1단원 종합 실습 — 제조 데이터 분석 (SECOM → AI4I)
# =====================================================================
"""
[핵심 정리]  새 문법 없음. 배운 도구를 '순서대로' 엮는 날.
   "열고, 살피고, 닦고, 재고, 그리고, 적는다"

1. 분석 워크플로우 7단계 (앞 단계를 건너뛰면 뒤 단계가 망가짐)
      1 불러오기      pd.read_csv()
      2 구조 파악     shape · info()
      3 결측치 처리   fillna · drop          ← 안 하면 평균 왜곡, 계산 막힘
      4 이상치·중복   IQR · duplicated       ← 안 하면 그래프가 찌그러져 패턴이 가려짐
      5 통계·상관     describe · groupby · corr
      6 시각화        histplot · boxplot · heatmap
      7 리포트        개요 · 전처리 · 발견 · 결론
   ※ 데이터 분석의 80%는 청소. 통계 중 이상하면 전처리로 되돌아가도 됨.

2. 데이터 첫 점검 5가지 (어떤 데이터든 첫 5분)
      크기 df.shape / 자료형 df.info() / 결측 df.isna().sum()
      이상치 df.describe() (최솟값·최댓값이 말이 되나) / 중복 df.duplicated().sum()

3. 결측 처리 판단 — 기준은 결측 '비율'
      30% 초과 → 컬럼 제거 df.drop(columns=...)
      30% 이하 → 중앙값으로 채움 df.fillna(df.median(numeric_only=True))  (평균보다 이상치에 덜 흔들림)
      ※ 30%는 법칙이 아니라 처음 배울 때 기준점

4. 이상치 = 오류인가 신호인가?  → 바로 지우지 말고 판단
      측정 오류(센서 접촉 불량 스파이크) → 제거·보정
      진짜 신호(고장 전 진동 급증)       → 보존·주목   ★ 예지보전에선 이상치 = 고장 신호인 경우 많음
      IQR: 정상 범위 = Q1 - 1.5×IQR ~ Q3 + 1.5×IQR

5. 통계로 성격 읽기
      평균 ≈ 중앙값 → 고른 분포 / 크게 다르면 치우친 분포
      불균형 데이터(불량이 아주 적음)는 그룹 평균이 우연에 크게 흔들림 → 해석 주의
      ★ 상관은 인과가 아니다

6. 목적별 차트: 분포 histplot / 이상치 boxplot / 두 값 관계 scatterplot / 여러 상관 heatmap

7. 리포트 4단: 개요(크기·목적) → 전처리(무엇을 왜) → 발견(구체적 센서명·숫자) → 결론
      좋은 결론 = 데이터 사실 + 다음 행동   ("sensor_09 상관 높음" + "우선 점검 대상으로")

8. 데이터가 바뀌어도 뼈대(7단계)는 같고, 단계별 비중만 달라짐
      SECOM : 컬럼 많음·결측 많음·판정(-1 통과 / 1 불량)  → 전처리 비중 큼
      AI4I  : 컬럼 적음·결측 거의 없음·제품타입(L/M/H)    → 그룹 비교 비중 큼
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
plt.rcParams["font.family"] = "Malgun Gothic"  # set_theme 다음에
plt.rcParams["axes.unicode_minus"] = False

# 슬라이드 'secom_샘플.csv' → 19_열처리_공정.csv (302행 22열, 같은 구조)


# =====================================================================
# 실습 1 — SECOM 불러오기와 구조 진단                       [STEP 1·2]
# =====================================================================
df = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig")
print(df.shape)  # (302, 22)
print(df.head())
df.info()  # 측정시각만 글자(str), 나머지는 숫자인지 확인
print(df["판정"].value_counts())  # -1 = 통과, 1 = 불량 → 불균형 데이터


# =====================================================================
# 실습 2 — 요약 통계로 품질 진단
# =====================================================================
print(df.describe())
print(df.describe().loc["count"])  # 302 보다 작은 컬럼 = 결측 있음
ratio = (df.isna().sum() / len(df) * 100).round(1)  # 컬럼별 결측 비율(%)
print(ratio.sort_values(ascending=False).head())


# =====================================================================
# 실습 3 — 결측 처리: 30% 초과 제거, 나머지 중앙값            [STEP 3]
# =====================================================================
drop_cols = ratio[ratio > 30].index.tolist()
print("제거할 컬럼:", drop_cols)
df_clean = df.drop(columns=drop_cols)
df_clean = df_clean.fillna(df_clean.median(numeric_only=True))
print("남은 결측:", df_clean.isna().sum().sum())  # 0
print(df.shape[1], "->", df_clean.shape[1])  # 컬럼 수 변화


# =====================================================================
# 실습 4 — IQR 이상치 탐색 + 중복 제거 + 저장               [STEP 4]
# =====================================================================
v = df_clean["sensor_03"]
Q1, Q3 = v.quantile(0.25), v.quantile(0.75)
IQR = Q3 - Q1
low, high = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
print(round(low, 1), round(high, 1), "이상치", int(((v < low) | (v > high)).sum()), "개")
# 이 데이터는 sensor_03 이상치 0개 (슬라이드 6개와 다름) → 다른 센서로 v 를 바꿔 연습해 보기
# 이상치는 여기서 지우지 않음 — 오류인지 신호인지 판단 전이므로 '개수만' 확인

df_final = df_clean.drop_duplicates()  # 완전히 똑같은 줄 제거
print(len(df_clean), "->", len(df_final))
df_final.to_csv(os.path.join(OUT, "secom_정제완료.csv"), index=False, encoding="utf-8-sig")
# ↑ 결과물 1: 정제 데이터셋


# =====================================================================
# 실습 5 — 기초·그룹 통계                                    [STEP 5]
# =====================================================================
df = pd.read_csv(os.path.join(OUT, "secom_정제완료.csv"))
s = df["sensor_05"]
print("평균", round(s.mean(), 2), "중앙값", round(s.median(), 2), "표준편차", round(s.std(), 2))
# 평균과 중앙값 차이가 크면 → 한쪽으로 치우친 분포
print(df.groupby("판정")["sensor_01"].agg(["mean", "std"]).round(2))
# 불량(1) 그룹은 표본이 적어 평균이 우연에 흔들릴 수 있음


# =====================================================================
# 실습 6 — 상관 분석: 판정과 관련 큰 센서
# =====================================================================
num_cols = df.select_dtypes(include=np.number).columns  # 숫자 컬럼만 (측정시각 제외)
corr = df[num_cols].corr()
print(corr["판정"].abs().sort_values(ascending=False).head())
# 1위는 판정 자기 자신(1.0) → 2위부터가 의미 있는 센서. 상관 ≠ 원인!


# =====================================================================
# 실습 7 — 분포·이상치·상관 시각화                           [STEP 6]
# =====================================================================
sns.histplot(df["sensor_03"])
plt.title("sensor_03 분포")
plt.show()

sns.boxplot(x=df["sensor_03"])  # x 에 넣으면 가로 박스플롯
plt.title("sensor_03 이상치")
plt.show()

plt.figure(figsize=(10, 8))
sns.heatmap(df[num_cols].corr(), cmap="coolwarm", center=0)  # 컬럼이 많아 annot 생략
plt.title("센서 상관 heatmap")
plt.savefig(os.path.join(OUT, "19_01_secom_heatmap.png"), dpi=150, bbox_inches="tight")
plt.show()


# =====================================================================
# 리포트 작성 (결과물 2)                                      [STEP 7]
# =====================================================================
top = corr["판정"].abs().drop("판정").sort_values(ascending=False)
print(f"""
===== SECOM 공정 데이터 분석 리포트 =====
1. 개요   : 반도체(열처리) 공정 센서 데이터 {df.shape[0]}행 · {df.shape[1]}열, 불량 원인 후보 탐색
2. 전처리 : 결측 30% 초과 컬럼 {drop_cols} 제거 → 나머지 중앙값 대체 → 중복 제거
3. 발견   : 판정과 상관 절댓값 상위 {top.index[0]}({top.iloc[0]:.2f}), {top.index[1]}({top.iloc[1]:.2f})
4. 결론   : {top.index[0]} 을(를) 우선 점검 대상으로 지정 (상관이지 원인 확정은 아님 → 현장 확인 필요)
""")


# =====================================================================
# 실습 8 — AI4I 데이터에 같은 흐름 반복
# =====================================================================
ai = pd.read_csv(dp("19_ai4i_샘플.csv"), encoding="utf-8-sig")
print(ai.shape, ai.isna().sum().sum())  # (800, 8) 0 → 결측 없음, 전처리 가벼움
print("중복:", ai.duplicated().sum())
print(ai["제품타입"].value_counts().to_dict())
print(ai.groupby("제품타입")["고장여부"].mean().round(3))  # 0/1 의 평균 = 고장 비율

nc = ai.select_dtypes(include=np.number).columns.drop("UID")  # UID 는 번호일 뿐이라 상관에서 제외
print(ai[nc].corr()["고장여부"].abs().sort_values(ascending=False).round(3).head(3))

# 토크 IQR — SECOM 과 같은 코드를 그대로 재사용
t = ai["토크_Nm"]
q1, q3 = t.quantile(0.25), t.quantile(0.75)
iqr = q3 - q1
out = ai[(t < q1 - 1.5 * iqr) | (t > q3 + 1.5 * iqr)]
print("토크 이상치", len(out), "개, 그중 고장", int(out["고장여부"].sum()), "개")  # 지우기 전에 고장과 관련 있는지 확인

plt.figure(figsize=(8, 6))
sns.heatmap(ai[nc].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0)  # 컬럼 적어 annot 가능
plt.title("AI4I 측정값 상관관계")
plt.tight_layout()  # 긴 컬럼 이름(공구마모_min 등)이 왼쪽에서 잘리지 않게
plt.show()
# 읽는 법: 공기온도-공정온도 0.89(진한 빨강) = 거의 같이 움직임,
#          고장여부 줄에서는 공구마모 0.22 가 가장 진함 → 고장과 가장 관련 큰 측정값

ax = sns.barplot(data=ai, x="제품타입", y="고장여부", hue="제품타입",
                 order=["L", "M", "H"], palette="Set2", legend=False)  # 등급 순서대로
for 막대묶음 in ax.containers:
    ax.bar_label(막대묶음, fmt="{:.1%}", label_type="center")  # 0.075 → 7.5%
plt.title("제품타입별 고장 비율")
plt.ylabel("고장 비율")
plt.show()
# 읽는 법: H 7.5% > M 6.1% > L 5.4% 이지만 오차선(세로선)이 서로 많이 겹침
#          → 고장이 800건 중 48건뿐이라 이 차이는 우연일 수 있음 (불균형 데이터 주의)

# 상관 1위인 공구마모를 고장 여부로 나눠 비교 — 숫자 0.22 가 그림으로 어떤 뜻인지 확인
sns.boxplot(data=ai, x="고장여부", y="공구마모_min")
plt.xticks([0, 1], ["정상(0)", "고장(1)"])
plt.title("고장 여부별 공구마모")
plt.ylabel("공구마모(분)")
plt.show()
# 읽는 법: 고장 그룹의 상자가 더 위에 있음 → 공구를 오래 쓸수록 고장이 많은 경향
#          → 결론(행동): 공구마모가 일정 시간을 넘으면 교체하도록 점검 주기 정하기
