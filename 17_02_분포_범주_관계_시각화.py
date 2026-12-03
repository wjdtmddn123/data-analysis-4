# =====================================================================
#  17_02  Matplotlib 기초 — 분포·범주·관계 시각화
# =====================================================================
"""
[핵심 정리]

1. 그래프 선택 기준 = "내가 무엇을 알고 싶은가"
      시간 변화   → 선 그래프   plt.plot      "온도가 어떻게 변했나"
      항목 비교   → 막대 그래프 plt.bar       "어느 설비가 큰가"
      값의 분포   → 히스토그램  plt.hist      "어디에 몰렸나"
      두 값 관계  → 산점도      plt.scatter   "함께 변하나"

2. 막대 그래프  plt.bar(항목, 값)
      - color=['blue','blue','red'] : 막대마다 색 (색 개수 = 막대 개수)
      - width=0.5 (기본 0.8)
      - plt.barh : 가로 막대 (이름이 길거나 많을 때, 단위는 xlabel 에)
      - plt.xticks(rotation=45) : 긴 이름 기울이기
      - ★ 세로축은 0부터 — 중간에서 시작하면 작은 차이가 과장됨(데이터 왜곡)
      - 값이 비슷해 차이가 안 보이면: 막대 위 값 표시 plt.bar_label(막대, fmt="%.1f")
        + '평균과의 차이'를 막대로 그리기 (0이 진짜 기준이라 왜곡 없음)
      - 값 크기 순으로 정렬하면 맨 앞이 가장 문제인 항목

3. 막대 vs 히스토그램
      막대 : 입력 = 항목·값 두 개 / 가로축 = 항목 이름
      hist : 입력 = 숫자 목록 하나 / 가로축 = 자동으로 나눈 숫자 구간, 세로축 = 개수
      bins : 구간 수. 정답 없음. 출발점 = √(데이터 개수), 여러 값으로 그려
             어느 설정에서도 보이는 특징만 믿기

4. 히스토그램 해석 3단계
      중심(봉우리, ≈평균) → 퍼짐(≈표준편차, 좁으면 관리 양호) → 이상(동떨어진 작은 막대 = 점검 대상)

5. 산점도  plt.scatter(x, y)  점만 찍고 잇지 않음
      color / s(크기) / alpha(투명도, 겹치면 0.3~0.6)
      오른쪽 위로 줄 = 양의 관계, 오른쪽 아래 = 음의 관계, 둥글게 = 관계 없음
      ★ 상관 ≠ 인과 (아이스크림 판매와 익사, 둘 다 '여름' 때문)
      plt.axhline(y=값) 가로 기준선 / plt.axvline(x=값) 세로 기준선

6. 여러 그래프 한 화면  plt.subplot(행, 열, 칸번호)  칸 번호는 1부터, 책 읽는 순서
      plt.title = 각 칸 제목 / plt.suptitle = 전체 제목 / plt.tight_layout() = 겹침 정리(show 직전)

7. 리포트 흐름: 전체 현황(막대) → 분포(히스토그램) → 관계(산점도) → 결론 한두 문장
   전처리 파이프라인: read_csv → info → 결측·이상치 처리 → 그래프로 검증 → 리포트
"""
import os

import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")
os.makedirs(OUT, exist_ok=True)


def dp(name):
    return os.path.join(HERE, "data", name)


plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

# 슬라이드 '설비센서_샘플.csv' → 17_열처리.csv
#   설비명→배치, 구역→배치, 온도→온도, 진동→OP값, 소음→CP값, 상태(정상/점검)→상태(정상/승온)
df = pd.read_csv(dp("17_열처리.csv"), encoding="utf-8-sig")


# =====================================================================
# 실습 1 — 막대 그래프 직접 그리기 (배치별 평균 온도)
# =====================================================================
평균 = df.groupby("배치")["온도"].mean()  # Series: index=배치 이름, values=평균
print(평균.round(2))

막대 = plt.bar(평균.index, 평균.values)
plt.bar_label(막대, fmt="%.1f")  # 막대 위에 정확한 값 (슬라이드의 plt.text 를 한 줄로)
plt.title("배치별 평균 온도")
plt.ylabel("온도(℃)")
plt.show()
# ↑ 막대가 거의 똑같아 보임 = 세로축이 0부터라서 정직한 그림.
#   실제 차이가 최대 2℃(860℃ 중 0.2%)뿐이라 높이로는 안 보이는 것 → 그래서 값 표시가 필요

# 차이를 '눈으로' 보고 싶다면?
#   ❌ 세로축을 850부터 자르기 → 2℃ 차이가 몇 배로 과장 (슬라이드: 데이터 왜곡)
#   ✅ '전체 평균과의 차이'를 막대로 → 0 이 진짜 기준점이라 정직하면서도 차이가 확 보임
전체평균 = df["온도"].mean()
차이 = 평균 - 전체평균
막대 = plt.bar(차이.index, 차이.values,
              color=["blue" if v < 0 else "red" for v in 차이.values])  # 평균보다 낮으면 파랑, 높으면 빨강
plt.bar_label(막대, fmt="%+.2f")  # + 기호까지 표시
plt.axhline(0, color="black", linewidth=0.8)  # 0 = 전체 평균선
plt.title(f"배치별 평균 온도 — 전체 평균({전체평균:.1f}℃) 대비")
plt.ylabel("전체 평균과의 차이(℃)")
plt.show()
# 읽는 법: 로트A 는 전체 평균보다 1.11℃ 낮고, 로트C 는 0.89℃ 높음 → 로트C 가 가장 뜨겁게 운전됨

# 가장 뜨거운 배치만 빨강으로 강조 (슬라이드는 리스트를 손으로 썼지만 계산해서 만들면 안 틀림)
색 = ["red" if v == 평균.max() else "blue" for v in 평균.values]
막대 = plt.bar(평균.index, 평균.values, color=색, width=0.5)
plt.bar_label(막대, fmt="%.1f")
plt.title("배치별 평균 온도 (최고 강조)")
plt.ylabel("온도(℃)")
plt.show()

막대 = plt.barh(평균.index, 평균.values)  # 가로 막대
plt.bar_label(막대, fmt="%.1f", label_type="center", color="white")  # 끝에 두면 잘려서 가운데
plt.title("배치별 평균 온도 (가로)")
plt.xlabel("온도(℃)")  # 가로 막대는 값이 가로 → 단위는 xlabel
plt.show()


# =====================================================================
# 실습 2 — 범주별 집계 막대 (value_counts = 개수, groupby = 평균)
# =====================================================================
상태 = df["상태"].value_counts()
print(상태)  # 정상 42, 승온 2
막대 = plt.bar(상태.index, 상태.values)
plt.bar_label(막대)  # 개수는 정수라 fmt 생략
plt.title("상태별 개수")
plt.ylabel("개수")
plt.show()

op = df.groupby("배치")["OP값"].mean()
print(op.round(2))
막대 = plt.bar(op.index, op.values)
plt.bar_label(막대, fmt="%.1f")
plt.title("배치별 평균 OP값")
plt.ylabel("OP값")
plt.show()


# =====================================================================
# 실습 3 — 히스토그램 직접 그리기 (bins 바꿔 보기)
# =====================================================================
for b in [10, 5, 20]:  # 10 = 기본값(bins 생략과 같음), 5 = 굵게, 20 = 잘게
    # edgecolor: 막대 테두리 — 없으면 높이가 같은 이웃 막대가 붙어서 '넓은 막대 하나'로 보임
    개수, 구간, 막대 = plt.hist(df["온도"], bins=b, edgecolor="white")  # hist 는 (개수, 구간경계, 막대) 를 돌려줌
    plt.bar_label(막대, labels=[int(v) if v else "" for v in 개수])  # 0개 구간은 숫자 생략
    plt.title(f"온도 분포 (bins={b}, 구간폭 {구간[1] - 구간[0]:.2f}℃)")
    plt.xlabel("온도(℃)")
    plt.ylabel("개수")
    plt.show()


# =====================================================================
# 실습 4 — 분포를 숫자로 해석 (평균·표준편차·이상 후보)
# =====================================================================
# 숫자(평균·표준편차·기준)를 그래프 위에 선으로 올리면 해석 3단계가 눈에 보임
m, s = df["온도"].mean(), df["온도"].std()
개수, 구간, 막대 = plt.hist(df["온도"], bins=8, edgecolor="white")
plt.bar_label(막대, labels=[int(v) if v else "" for v in 개수])
plt.axvline(m, color="black", label=f"평균 {m:.1f}℃")  # 중심
plt.axvline(m - s, color="gray", linestyle=":", label=f"±1 표준편차 ({s:.1f}℃)")  # 퍼짐
plt.axvline(m + s, color="gray", linestyle=":")
plt.axvline(855, color="red", linestyle="--", label="855℃ 기준")  # 이상
plt.title("온도 분포 — 중심·퍼짐·이상")
plt.xlabel("온도(℃)")
plt.ylabel("개수")
plt.legend()
plt.show()

print("평균:", round(m, 1), "표준편차:", round(s, 1))
# 이 데이터는 '너무 낮은 온도'(승온 중)가 문제 → 왼쪽 꼬리를 필터링
낮은온도 = df[df["온도"] < 855]
print("855℃ 미만:", len(낮은온도), "건")
print(낮은온도)


# =====================================================================
# 실습 5 — 산점도로 관계 보기 + 상태별 색 + 기준선
# =====================================================================
plt.scatter(df["OP값"], df["온도"])
plt.title("OP값과 온도의 관계 — 기본")
plt.xlabel("OP값")
plt.ylabel("온도(℃)")
plt.show()
# 읽는 법: 점들이 오른쪽 아래로 → 음의 관계 (OP 출력이 높을수록 온도는 낮음)

색 = df["상태"].map({"정상": "blue", "승온": "red"})  # 글자 → 색 이름으로 바꾸기
plt.scatter(df["OP값"], df["온도"], color=색, alpha=0.6)
plt.axhline(y=855, color="red", linestyle="--")  # 온도 기준선 (ax=축, h=가로)
plt.title("OP값과 온도의 관계")
plt.xlabel("OP값")
plt.ylabel("온도(℃)")
plt.show()


# =====================================================================
# 실습 6 — 두 변수 관계 자유 분석
# =====================================================================
plt.scatter(df["온도"], df["CP값"], alpha=0.6)
plt.title("온도와 CP값의 관계")
plt.xlabel("온도(℃)")
plt.ylabel("CP값")
plt.show()
# ↑ 0.607 짜리 점 하나 때문에 세로축이 늘어나 나머지 점이 바닥에 한 줄로 깔림

# 이상치 하나가 그래프를 찌그러뜨릴 때: 따로 확인하고, 빼고 다시 그려 '나머지의 모양'을 봄
print(df[df["CP값"] > 0.5])  # 빠지는 점이 무엇인지 꼭 먼저 확인 (지우는 게 아니라 그림에서만 제외)
보통 = df[df["CP값"] <= 0.5]
plt.scatter(보통["온도"], 보통["CP값"], alpha=0.6)
plt.title("온도와 CP값의 관계 (CP 0.5 초과 1건 제외)")
plt.xlabel("온도(℃)")
plt.ylabel("CP값")
plt.show()
# 읽는 법: 이제 점이 퍼져 보이지만 뚜렷한 방향이 없음 → 온도와 CP값은 거의 관계없음


# =====================================================================
# 실습 7 — 공정 데이터 불러오기와 결측 처리 (슬라이드의 SECOM 120행 역할)
# =====================================================================
secom = pd.read_csv(dp("17_열처리_공정.csv"), encoding="utf-8-sig")
print(secom.shape, int(secom.isna().sum().sum()))  # (행, 열) 전체 결측 개수
secom2 = secom.fillna(secom.mean(numeric_only=True))  # 숫자 열만 평균으로 채움
print(int(secom2.isna().sum().sum()))  # 0 이면 처리 완료


# =====================================================================
# 실습 8 — 2×2 시각화 리포트 완성과 저장
# =====================================================================
plt.figure(figsize=(12, 8))

plt.subplot(2, 2, 1)  # 1번 칸: 분포
plt.hist(secom2["소입로온도1존"], bins=15, edgecolor="white")
plt.title("소입로온도1존 분포")

plt.subplot(2, 2, 2)  # 2번 칸: 범주 개수
vc = secom2["라인"].value_counts()
plt.bar_label(plt.bar(vc.index, vc.values))  # 그리면서 바로 값 표시
plt.title("라인별 개수")

plt.subplot(2, 2, 3)  # 3번 칸: 관계
plt.scatter(secom2["소입로온도1존"], secom2["소입로온도2존"], alpha=0.5)
plt.title("1존-2존 온도 관계")
plt.xlabel("1존(℃)")
plt.ylabel("2존(℃)")

plt.subplot(2, 2, 4)  # 4번 칸: 판정
rc = secom2["result"].value_counts()
plt.bar_label(plt.bar(rc.index, rc.values, color=["blue", "red"]))
plt.title("판정 결과")

plt.suptitle("열처리 공정 시각화 리포트")  # 전체 제목
plt.tight_layout()  # 칸끼리 겹침 정리
plt.savefig(os.path.join(OUT, "17_02_시각화리포트.png"))
plt.show()
