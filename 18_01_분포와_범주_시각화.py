# =====================================================================
#  18_01  Seaborn 기초 — 분포와 범주 시각화
# =====================================================================
"""
[핵심 정리]

1. Seaborn = Matplotlib 위에서 동작하는 '통계 그래프' 도구
      - 적은 코드 / DataFrame 그대로 입력 / histplot·boxplot·heatmap 기본 제공
      - 공통 패턴:  sns 로 본체 → plt 로 제목·축 → plt.show()   (둘은 한 팀)

2. 환경 준비 (맨 위에서 한 번)
      import seaborn as sns
      sns.set_theme(style="whitegrid")         # context="talk" 면 발표용 큰 글자
      ★ set_theme 는 글꼴 설정을 덮어씀 → 한글 폰트는 set_theme '다음에' 지정!
        (또는 sns.set_theme(style=..., font="Malgun Gothic") 처럼 한 번에)

3. 컬럼 종류가 그래프를 정함
      숫자형 → 분포 (histplot, boxplot)
      범주형 → 개수(countplot) 또는 그룹별 평균(barplot)

4. histplot(data=df, x="숫자열")
      bins : 300개 데이터면 15~30 무난 (5=뭉뚱그림, 50=띄엄띄엄)
      kde=True : 부드러운 분포 곡선 (추정이라 정확한 개수는 막대로 확인)
                 봉우리가 둘이면 서로 다른 두 집단이 섞였을 수 있음
      hue="범주열" : 그룹별 색 겹쳐 보기 (온도 같은 연속 숫자는 hue 금지)
      해석 3체크: 중심 · 퍼짐 · 치우침(꼬리가 길면 극단값/이상 신호)

5. boxplot  — 분포 요약 + 이상치 표시를 동시에
      상자 = Q1(25%)~Q3(75%) = IQR,  상자 안 선 = 중앙값(이상치에 안 흔들림)
      수염 = 정상 범위 끝 (Q1-1.5×IQR ~ Q3+1.5×IQR),  수염 밖 점 = 이상치
      단일 분포: y=숫자열 / 그룹 비교: x=범주, y=숫자 / hue 로 2중 비교
      결측은 자동으로 빼고 그림
      ★ 한 그룹에만 보이는 패턴은 우연일 수도, 모든 그룹에 반복되면 진짜 신호

6. countplot vs barplot  — "y 가 필요한가?"
      countplot(x=범주)          → "몇 개인가"   (y 없음)
      barplot(x=범주, y=숫자)    → "평균이 얼마인가" (막대 위 세로선 = 오차 범위, 짧을수록 믿을 만함)

7. palette 새 규칙 (0.14부터 palette 단독 사용 제거 예정)
      색만 바꾸기       : hue=x와 같은 컬럼, palette="Set2", legend=False
      기준으로 색 나누기 : hue=다른 컬럼(판정), 범례 유지
"""
import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

HERE = os.path.dirname(os.path.abspath(__file__))


def dp(name):
    return os.path.join(HERE, "data", name)


sns.set_theme(style="whitegrid")
plt.rcParams["font.family"] = "Malgun Gothic"  # ★ set_theme 다음에!
plt.rcParams["axes.unicode_minus"] = False

# 슬라이드 'equipment_sensor.csv'(300행 7열) → 18_열처리.csv(297행 7열)
#   설비라인(A/B/C) → 라인(주간/야간/특근),  판정(양품/불량) → 판정(정상/이상)
#   온도 → 소입로온도,  진동 → 제어출력,  전류 → CP값,  압력·습도 → 건조출력·세정기
df = pd.read_csv(dp("18_열처리.csv"), encoding="utf-8-sig")
print(df.shape)
print(df.head())
print(df.columns.tolist())  # 컬럼 이름 오타 방지 — 그리기 전에 확인하는 습관


# =====================================================================
# 실습 1 — 첫 분포 그래프 (histplot)
# =====================================================================
sns.histplot(data=df, x="CP값")  # x 에는 숫자형 컬럼만
plt.title("CP값 분포")
plt.xlabel("CP값")
plt.ylabel("개수")
plt.show()


# =====================================================================
# 실습 2 — bins · kde 조절
# =====================================================================
for b in [10, 20, 40]:
    sns.histplot(data=df, x="CP값", bins=b, kde=True)
    plt.title(f"CP값 분포 bins={b}")
    plt.show()


# =====================================================================
# 실습 3 — 정상·이상 분포 비교 (hue)
# =====================================================================
sns.histplot(data=df, x="소입로온도", hue="판정", kde=True)
plt.title("판정별 소입로온도 분포")
plt.xlabel("소입로온도(℃)")
plt.show()
# 이상(12건)은 정상(285건)보다 훨씬 적어서 막대가 낮음 → 개수 차이 때문에 모양 비교가 어려우면
# stat="density", common_norm=False 를 주면 그룹별 비율로 비교 가능 (참고용)


# =====================================================================
# 실습 4 — 여러 센서 분포 한눈에 (반복문)
# =====================================================================
for col, unit in [("소입로온도", "(℃)"), ("제어출력", ""), ("CP값", "")]:
    sns.histplot(data=df, x=col, bins=20, kde=True)
    plt.title(f"{col} 분포")
    plt.xlabel(f"{col}{unit}")  # 단위가 파일에 없는 열은 이름만
    plt.show()
    print(f"{col}: 평균 {df[col].mean():.2f}, 표준편차 {df[col].std():.2f}")


# =====================================================================
# 실습 5 — 단일 센서 박스플롯 + IQR 직접 계산해서 맞춰 보기
# =====================================================================
sns.boxplot(data=df, y="CP값")  # 단일 분포는 y 에 숫자
plt.title("CP값 박스플롯")
plt.ylabel("CP값")
plt.show()

# 박스플롯이 자동으로 해 준 계산을 손으로 — 점 개수와 같으면 이해 완료
v = df["CP값"]
Q1, Q3 = v.quantile(0.25), v.quantile(0.75)
IQR = Q3 - Q1
low, high = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
print(f"Q1={Q1:.3f} Q3={Q3:.3f} 정상범위 {low:.3f}~{high:.3f}, 이상치 {((v < low) | (v > high)).sum()}개")


# =====================================================================
# 실습 6 — 범주별 박스플롯 (라인별, 라인×판정)
# =====================================================================
sns.boxplot(data=df, x="라인", y="소입로온도")  # x=범주, y=숫자
plt.title("라인별 소입로온도 분포")
plt.show()

sns.boxplot(data=df, x="라인", y="소입로온도", hue="판정")  # 교차 비교
plt.title("라인별·판정별 소입로온도 비교")
plt.show()


# =====================================================================
# 실습 7 — countplot(개수) · barplot(평균)
# =====================================================================
sns.countplot(data=df, x="라인", hue="라인", palette="Set2", legend=False)
plt.title("라인별 데이터 개수")
plt.show()

sns.barplot(data=df, x="라인", y="제어출력", hue="라인", palette="pastel", legend=False)
plt.title("라인별 평균 제어출력")
plt.show()


# =====================================================================
# 실습 8 — 라인별 정상·이상 개수 (그래프 + 표)
# =====================================================================
sns.countplot(data=df, x="라인", hue="판정")  # hue=다른 컬럼 → 범례 유지
plt.title("라인별 정상·이상 개수")
plt.show()

표 = df.groupby(["라인", "판정"], observed=True).size().unstack(fill_value=0)
print(표)  # 행=라인, 열=판정 / unstack = 세로로 긴 결과를 가로 표로 펼침
print((표["이상"] / 표.sum(axis=1) * 100).round(1).rename("이상 비율(%)"))
