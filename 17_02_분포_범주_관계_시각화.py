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

plt.bar(평균.index, 평균.values)
plt.title("배치별 평균 온도")
plt.ylabel("온도(℃)")
plt.show()
# ↑ 막대가 거의 똑같아 보임 = 세로축이 0부터라서 정직한 그림. 차이가 작다는 뜻!

# 가장 뜨거운 배치만 빨강으로 강조 (슬라이드는 리스트를 손으로 썼지만 계산해서 만들면 안 틀림)
색 = ["red" if v == 평균.max() else "blue" for v in 평균.values]
plt.bar(평균.index, 평균.values, color=색, width=0.5)
plt.title("배치별 평균 온도 (최고 강조)")
plt.ylabel("온도(℃)")
plt.show()

plt.barh(평균.index, 평균.values)  # 가로 막대
plt.title("배치별 평균 온도 (가로)")
plt.xlabel("온도(℃)")  # 가로 막대는 값이 가로 → 단위는 xlabel
plt.show()


# =====================================================================
# 실습 2 — 범주별 집계 막대 (value_counts = 개수, groupby = 평균)
# =====================================================================
상태 = df["상태"].value_counts()
print(상태)  # 정상 42, 승온 2
plt.bar(상태.index, 상태.values)
plt.title("상태별 개수")
plt.ylabel("개수")
plt.show()

op = df.groupby("배치")["OP값"].mean()
print(op.round(2))
plt.bar(op.index, op.values)
plt.title("배치별 평균 OP값")
plt.ylabel("OP값")
plt.show()


# =====================================================================
# 실습 3 — 히스토그램 직접 그리기 (bins 바꿔 보기)
# =====================================================================
for b in [None, 5, 20]:  # None = 자동(기본 10), 5 = 굵게, 20 = 잘게
    plt.hist(df["온도"]) if b is None else plt.hist(df["온도"], bins=b)
    plt.title(f"온도 분포 (bins={b or '자동'})")
    plt.xlabel("온도(℃)")
    plt.ylabel("개수")
    plt.show()


# =====================================================================
# 실습 4 — 분포를 숫자로 해석 (평균·표준편차·이상 후보)
# =====================================================================
plt.hist(df["온도"], bins=8)
plt.title("온도 분포")
plt.xlabel("온도(℃)")
plt.ylabel("개수")
plt.show()

print("평균:", round(df["온도"].mean(), 1), "표준편차:", round(df["온도"].std(), 1))
# 이 데이터는 '너무 낮은 온도'(승온 중)가 문제 → 왼쪽 꼬리를 필터링
낮은온도 = df[df["온도"] < 855]
print("855℃ 미만:", len(낮은온도), "건")
print(낮은온도)


# =====================================================================
# 실습 5 — 산점도로 관계 보기 + 상태별 색 + 기준선
# =====================================================================
plt.scatter(df["OP값"], df["온도"])
plt.show()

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
plt.hist(secom2["소입로온도1존"], bins=15)
plt.title("소입로온도1존 분포")

plt.subplot(2, 2, 2)  # 2번 칸: 범주 개수
vc = secom2["라인"].value_counts()
plt.bar(vc.index, vc.values)
plt.title("라인별 개수")

plt.subplot(2, 2, 3)  # 3번 칸: 관계
plt.scatter(secom2["소입로온도1존"], secom2["소입로온도2존"], alpha=0.5)
plt.title("1존-2존 온도 관계")

plt.subplot(2, 2, 4)  # 4번 칸: 판정
rc = secom2["result"].value_counts()
plt.bar(rc.index, rc.values)
plt.title("판정 결과")

plt.suptitle("열처리 공정 시각화 리포트")  # 전체 제목
plt.tight_layout()  # 칸끼리 겹침 정리
plt.savefig(os.path.join(OUT, "17_02_시각화리포트.png"))
plt.show()
