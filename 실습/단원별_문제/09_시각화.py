# 09 시각화 - 실습문제 5개 (쉬움 -> 어려움)
# 각 문제의 "# 여기에 작성" 아래에 코드를 쓰고 실행하세요.
# 숫자는 "기대 출력" 과 같으면 맞습니다. 그래프는 설명과 같은 모양이면 맞습니다.
# 막히면 파일 맨 아래 "힌트" 구역을 1단계부터 하나씩 보세요.
# 정답: 실습/단원별_정답/09_시각화_정답.py  (먼저 혼자 풀어 보고 열어 보세요)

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


plt.rcParams["font.family"] = "Malgun Gothic"  # 한글 글꼴 (윈도우)
plt.rcParams["axes.unicode_minus"] = False  # 음수 기호 깨짐 방지

# 그림 저장 폴더: 저장소의 outputs (이 파일에서 두 칸 위)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "outputs")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(dp("17_열처리.csv"), encoding="utf-8-sig")  # 44행 6열
proc = pd.read_csv(dp("17_열처리_공정.csv"), encoding="utf-8-sig")  # 120행 8열, 빈 칸 있음

days = [1, 2, 3, 4, 5, 6, 7]  # 문제 1·2 에서 씀
week_temp = [852, 854, 857, 859, 861, 864, 868]


# =====================================================================
# 문제 1. (쉬움) 온도 선 하나 그리기
# =====================================================================
# 위에 준비된 days(가로) 와 week_temp(세로) 로 선 그래프 하나를 그려 화면에 띄우세요.
# 꾸미기(제목·색 등)는 하지 않습니다. 선 하나만.
#
# 기대 그래프:
#   파란 선 하나가 왼쪽 아래(1, 852)에서 오른쪽 위(7, 868)로 계속 올라감.
#   가로축 눈금은 1 ~ 7, 세로축은 852 ~ 868 근처.
print("=" * 50)
print("[문제 1]")
# 여기에 작성

# ---- 문제 1 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 가로값 목록과 세로값 목록을 짝지어 점을 잇는 그림이 '선 그래프'. 그리고 나면 창에 띄워야 보입니다.
#   힌트 2: plt.plot(가로, 세로) 가 선을 그리고, plt.show() 가 창을 띄웁니다.
#   힌트 3: plt.plot(____, ____)
#           plt.show()
#   마지막 힌트: plt.plot(days, ____)   다음 줄에 plt.show()


# =====================================================================
# 문제 2. (쉬움) 그래프에 제목과 축 이름 달기
# =====================================================================
# 문제 1 과 같은 선을 한 번 더 그리고, 글자 세 개를 붙이세요.
#   제목 "회차별 온도 변화" / 가로축 "측정 회차" / 세로축 "온도(℃)"
#
# 기대 그래프:
#   문제 1 과 같은 선. 위에 제목, 아래에 '측정 회차', 왼쪽에 '온도(℃)' 가 보임.
print("=" * 50)
print("[문제 2]")
# 여기에 작성

# ---- 문제 2 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 선을 그린 다음, 화면에 띄우기 '전에' 글자 세 개를 붙입니다. 띄운 뒤에 붙이면 안 보입니다.
#   힌트 2: plt.title(글자) = 제목, plt.xlabel(글자) = 가로축 이름, plt.ylabel(글자) = 세로축 이름.
#   힌트 3: plt.plot(days, week_temp)
#           plt.title("____")
#           plt.____("측정 회차")
#           plt.____("온도(℃)")
#           plt.show()
#   마지막 힌트: 힌트 3 의 빈칸 = "회차별 온도 변화" / xlabel / ylabel


# =====================================================================
# 문제 3. (보통) 두 로트 겹쳐 그리기 + 범례   [17_열처리.csv]
# =====================================================================
# df 에서 로트A, 로트B 만 골라 측정시각별 온도를 한 그래프에 겹쳐 그리세요.
#   ① 로트A 줄만, 로트B 줄만 골라 변수 두 개에 담으세요
#   ② 각 로트의 최저 온도와 그 시각을 출력하세요
#   ③ 가로 10, 세로 4 크기의 틀을 먼저 만들고, 두 선을 색·마커를 달리해 그리세요 (로트A 먼저)
#   ④ 범례·제목·축 이름·옅은 격자를 붙이세요
#
# 기대 출력:
#   로트A 최저 온도: 852.1 / 시각: 10:10
#   로트B 최저 온도: 857.6 / 시각: 09:00
# 기대 그래프:
#   가로로 긴 그림에 두 선. 가로축은 09:00 ~ 11:20 (09:00 이 맨 왼쪽).
#   로트A 선만 10:10 과 11:00 에서 아래로 푹 꺼짐. 범례 상자에 로트A·로트B 가 보임.
print("=" * 50)
print("[문제 3]")
# 여기에 작성

# ---- 문제 3 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: ① 조건에 맞는 줄만 고르기(불리언 인덱싱) ② 가장 작은 값이 '몇 번 줄'인지 찾아 그 줄을 꺼내기
#           ③ 틀(도화지)은 선보다 먼저 ④ 선마다 이름표를 달아야 범례가 그 이름을 보여 줍니다.
#   힌트 2: ① df[df["배치"] == "로트A"]   ② 열.idxmin() = 최솟값의 줄 번호, 표.loc[줄 번호] = 그 줄
#           ③ plt.figure(figsize=(가로, 세로)), plot 의 color= / marker= / label= 옵션
#           ④ plt.legend() / plt.grid(True, alpha=0.3)
#   힌트 3: lot_a = df[df["배치"] == "로트A"]
#           row = lot_a.loc[lot_a["온도"].____()]
#           print("로트A 최저 온도:", row["온도"], "/ 시각:", row["____"])
#           plt.figure(figsize=(10, 4))
#           plt.plot(lot_a["측정시각"], lot_a["온도"], label="로트A", color="blue", marker="o")
#   힌트 4: 로트B 도 같은 모양으로 한 번 더 (color="orange", marker="s").
#           그다음 plt.title / plt.xlabel / plt.ylabel / plt.legend() / plt.grid(True, alpha=0.3) / plt.show()
#   마지막 힌트: 힌트 3 의 빈칸 = idxmin / 측정시각.
#           로트A 를 먼저 그립니다 (글자 축은 먼저 나온 순서로 칸이 생김. 로트A 는 09:00 부터).


# =====================================================================
# 문제 4. (보통) 배치별 평균 OP값 막대 + 강조색 + 값 적기   [17_열처리.csv]
# =====================================================================
#   ① 배치별 평균 OP값을 구해 소수 둘째 자리까지 딕셔너리로 출력하세요
#   ② 평균이 가장 높은 배치 이름을 출력하세요
#   ③ 막대 그래프로 그리되 가장 높은 배치만 빨강, 나머지는 회색으로 칠하세요
#   ④ 막대 위에 값(소수 첫째 자리)을 적고, 제목·세로축 이름을 붙이세요
#
# 기대 출력:
#   {'로트A': 81.91, '로트B': 75.84, '로트C': 69.62}
#   가장 높은 배치: 로트A
# 기대 그래프:
#   막대 3개. 로트A 만 빨강, 로트B·로트C 는 회색. 막대 위에 81.9 · 75.8 · 69.6 이 적힘.
#   세로축은 0 부터 시작 (축을 자르지 말 것).
print("=" * 50)
print("[문제 4]")
# 여기에 작성

# ---- 문제 4 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: ① 배치별로 묶어 평균 ② 평균 중 가장 큰 값의 '이름' ③ 막대마다 색을 정한 목록
#           ④ 막대마다 그 위치에 글자 쓰기 (반복문)
#   힌트 2: ① df.groupby("배치")["OP값"].mean(), .round(2).to_dict()  ② .idxmax()
#           ③ plt.bar(이름들, 값들, color=색 목록)  - 색 목록 순서 = 막대 순서
#           ④ for 이름, 값 in 시리즈.items():  plt.text(x, y, 글자, ha="center", va="bottom")
#   힌트 3: op_mean = df.groupby("배치")["OP값"].mean()
#           print(op_mean.round(2).to_dict())
#           print("가장 높은 배치:", op_mean.____())
#           colors = []
#           for name in op_mean.index:
#               if name == ____:
#                   colors.append("red")
#               else:
#                   colors.append("gray")
#   힌트 4: plt.bar(op_mean.index, op_mean.values, color=colors)
#           for name, value in op_mean.items():
#               plt.text(name, value, ____, ha="center", va="bottom")
#   마지막 힌트: 빈칸 = idxmax / op_mean.idxmax() / round(value, 1).
#           그다음 plt.title("배치별 평균 OP값"), plt.ylabel("OP값(%)"), plt.show()


# =====================================================================
# 문제 5. (어려움) 빈 칸 채우기 + 1행 2열 리포트 + 저장   [17_열처리_공정.csv]
# =====================================================================
#   ① OP값 빈 칸 수를 출력하고, 숫자 열을 각 열 평균으로 채운 표를 만든 뒤 전체 빈 칸이 0 인지 출력하세요
#   ② 채운 표에서 소입로온도1존과 OP값의 상관(소수 셋째 자리), 판정(result)별 개수를 출력하세요
#   ③ 가로 12, 세로 5 크기 틀에 1행 2열로 칸 두 개를 만드세요
#        왼쪽 칸: 소입로온도1존(가로) vs OP값(세로) 산점도. 정상=파랑, 이상=빨강, 반투명(0.5),
#                OP값 90 에 회색 점선 가로 기준선
#        오른쪽 칸: 판정별 개수 막대 (정상 파랑, 이상 빨강)
#      칸마다 제목·축 이름, 그림 전체 제목, 칸끼리 겹치지 않게 간격 정리
#   ④ outputs 폴더에 "09_실습_리포트.png" 로 저장하고(화면에 띄우기 전에!) 파일이 생겼는지 출력하세요
#
# 기대 출력:
#   OP값 빈 칸: 6
#   채운 뒤 빈 칸 전체: 0
#   상관(소입로온도1존-OP값): -0.764
#   판정별: {'정상': 109, '이상': 11}
#   파일이 생겼나: True
# 기대 그래프:
#   왼쪽 칸: 점들이 오른쪽 아래로 기울어진 띠(음의 관계). 빨간 점(이상)은 띠의 양 끝
#           (온도 아주 낮고 OP값 높은 쪽, 온도 아주 높고 OP값 낮은 쪽)에 몰려 있음.
#   오른쪽 칸: 파란 막대(정상 109)가 빨간 막대(이상 11)보다 훨씬 김.
#   위에 전체 제목 한 줄. 저장된 png 를 열면 같은 그림이 들어 있어야 함 (백지면 순서가 틀린 것).
print("=" * 50)
print("[문제 5]")
# 여기에 작성

# ---- 문제 5 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: ① 빈 칸 세기 -> 숫자 열 평균으로 채우기 -> 다시 세기 ② 두 열의 상관, 범주별 개수
#           ③ 한 그림을 칸으로 나눠 칸마다 그리기 ④ 저장은 창을 띄우기 전에 (창을 닫으면 그림이 치워짐)
#   힌트 2: ① .isna().sum(), 표.fillna(표.mean(numeric_only=True)), 전체 합은 .sum().sum()
#           ② 열1.corr(열2), 열.value_counts().to_dict()
#           ③ plt.subplot(1, 2, 칸 번호) - 번호는 1 부터. 색 목록은 열.map({"정상": "blue", "이상": "red"})
#              plt.scatter(x, y, color=, alpha=), plt.axhline(y=90, ...), plt.suptitle, plt.tight_layout
#           ④ plt.savefig(경로) -> os.path.exists(경로)
#   힌트 3: proc_filled = proc.fillna(proc.mean(numeric_only=True))
#           print("채운 뒤 빈 칸 전체:", int(proc_filled.isna().sum().____()))
#           result_count = proc_filled["result"].value_counts()
#           color_map = proc_filled["result"].map({"정상": "blue", "이상": "red"})
#   힌트 4: plt.figure(figsize=(12, 5))
#           plt.subplot(1, 2, 1)
#           plt.scatter(proc_filled["소입로온도1존"], proc_filled["OP값"], color=____, alpha=0.5)
#           plt.axhline(y=90, color="gray", linestyle="--")
#           plt.subplot(1, 2, 2)
#           plt.bar(result_count.index, result_count.values, color=["blue", "red"])
#   마지막 힌트: 빈칸 = sum / color_map. 칸마다 subplot 바로 다음에 title·xlabel·ylabel.
#           끝은 이 순서:  plt.suptitle("...") -> plt.tight_layout()
#           -> path = os.path.join(OUT, "09_실습_리포트.png") -> plt.savefig(path) -> plt.show()
#           -> print("파일이 생겼나:", os.path.exists(path))

