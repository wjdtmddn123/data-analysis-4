# =====================================================================
#  11 종합실습 - 실습문제 5개 (쉬움 -> 어려움)
#  가이드: 가이드/11_종합실습.md   정답: 실습/단원별_정답/11_종합실습_정답.py
#  데이터: data/19_열처리_공정.csv (1부, 302행 22열, 지저분)
#          data/19_ai4i_샘플.csv  (2부, 800행 8열, 깨끗)
#  두 파일 모두 encoding="utf-8-sig" 로 읽는다.
#  문제마다 "# 여기에 작성" 아래에 코드를 쓰고, 실행해서 기대 출력과 비교하세요.
#  문제마다 "준비" 코드가 들어 있어서 어느 문제부터 풀어도 됩니다 (앞 문제를 안 풀어도 동작).
#  막히면 파일 맨 아래 "힌트" 구역을 1단계부터 하나씩 보세요.
# =====================================================================

import os

import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False


def dp(name):
    """data 폴더 안 파일 경로. 어디서 실행해도 찾도록 후보를 차례로 본다."""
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


# 그림 저장 폴더 (저장소의 outputs)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "outputs")
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------------
# 문제 1. [쉬움] 처음 보는 표 열고 크기 보기
# ---------------------------------------------------------------------
# data 폴더의 19_열처리_공정.csv 를 heat_raw 라는 이름으로 읽고, 표의 크기(줄 수, 열 수)를 출력하세요.
#
# 기대 출력:
#   크기: (302, 22)
print("=" * 50)
print("[문제 1]")
# 여기에 작성

# ---- 문제 1 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: csv 파일을 판다스 표로 읽는 함수가 있고, 표에는 '크기' 를 알려 주는 속성이 있습니다.
#           한글이 든 이 파일은 인코딩을 지정해야 합니다(위 머리말 참고).
#   힌트 2: pd.read_csv(경로, encoding="utf-8-sig") 로 읽고, 경로는 dp("파일명") 으로 만듭니다.
#           크기는 표.shape  (괄호 없이 씀 - 함수가 아니라 속성)
#   마지막 힌트: heat_raw = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig")
#           print("크기:", heat_raw.____)


# ---------------------------------------------------------------------
# 문제 2. [쉬움] 빈 칸 총 개수 세기
# ---------------------------------------------------------------------
# heat_raw 전체에 빈 칸(NaN)이 모두 몇 개인지 숫자 하나로 출력하세요.
#
# 기대 출력:
#   빈 칸 총 개수: 746
print()
print("=" * 50)
print("[문제 2]")
heat_raw = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig")  # 준비
# 여기에 작성

# ---- 문제 2 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: 칸마다 '비었나?' 를 참/거짓으로 바꾼 뒤, 참의 개수를 셉니다. 한 번 세면 열별 개수, 한 번 더 세면 전체.
#   힌트 2: 표.isna() = 칸마다 참/거짓, .sum() = 열별 합계. 열별 합계에 .sum() 을 한 번 더.
#   마지막 힌트: print("빈 칸 총 개수:", int(heat_raw.isna().sum().____()))


# ---------------------------------------------------------------------
# 문제 3. [보통] 중복 지우고, 빈 칸 보고, 버릴 열 고르기
# ---------------------------------------------------------------------
# ① heat_raw 에서 모든 열이 똑같은 줄이 몇 개인지 출력
# ② 그 중복 줄을 지우고 줄 번호를 0부터 다시 매겨 heat 로 저장한 뒤, 크기와 남은 빈 칸 수 출력
# ③ 이름이 "sensor_" 로 시작하는 열만 리스트 sensors 로 골라내기 (20 개를 손으로 쓰지 말 것)
# ④ 빈 칸 비율이 20% 를 넘는 센서 목록 출력
# ⑤ heat 에서 '빈 칸이 하나라도 있는 줄을 모두 버린' 줄 수와,
#    '채워진 칸이 20개 이상인 줄만 남긴' 줄 수를 비교 출력
#
# 기대 출력:
#   완전히 같은 줄: 2
#   중복 제거 후 크기: (300, 22)
#   남은 빈 칸: 741
#   빈 칸 20% 초과 센서: ['sensor_05', 'sensor_06', 'sensor_11', 'sensor_12', 'sensor_17', 'sensor_18']
#   heat.dropna() 줄 수: 10
#   heat.dropna(thresh=20) 줄 수: 158
print()
print("=" * 50)
print("[문제 3]")
heat_raw = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig")  # 준비
# 여기에 작성

# ---- 문제 3 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: ① 앞 줄과 완전히 같은 줄 표시하고 세기 ② 그 줄 지우고 번호 다시 매기기
#           ③ 열 이름 목록을 돌며 앞부분이 맞는 것만 ④ 열별 빈 칸 '비율' ⑤ 빈 칸 있는 줄 버리기 - 옵션 유무 비교
#   힌트 2: ① .duplicated().sum()  ② .drop_duplicates().reset_index(drop=True)
#           ③ 리스트 컴프리헨션 + 글자.startswith("sensor_")
#           ④ 표[sensors].isna().mean()  - 참거짓의 평균 = 참의 비율
#           ⑤ .dropna() 와 .dropna(thresh=20)  - thresh 는 '채워진 칸 수' 기준
#   힌트 3: print("완전히 같은 줄:", int(heat_raw.duplicated().sum()))
#           heat = heat_raw.drop_duplicates().reset_index(drop=____)
#           sensors = [c for c in heat.columns if c.startswith("sensor_")]
#           na_ratio = heat[sensors].isna().mean()
#   마지막 힌트: 빈칸 = True
#           print("빈 칸 20% 초과 센서:", [c for c in sensors if na_ratio[c] > ____])   <- 빈칸 = 0.20
#           print("heat.dropna() 줄 수:", heat.dropna().shape[0])  (thresh=20 도 같은 모양)


# ---------------------------------------------------------------------
# 문제 4. [어려움] IQR 이상치 함수 만들고, 판정으로 채점하기
# ---------------------------------------------------------------------
# 준비 코드가 중복을 지운 표 heat 를 만들어 둡니다.
# ① heat 의 판정 값별 줄 수를 사전으로 출력 (개수가 적은 1 이 '이상')
# ② 함수 iqr_flags(values, k=1.5) 를 만드세요.
#    Q1 - k*IQR 보다 작거나 Q3 + k*IQR 보다 크면 True 인 참거짓 Series 를 돌려줍니다.
# ③ heat["sensor_09"] 에 적용한 결과를 picked, 정답을 is_bad = heat["판정"] == 1 로 두고
#    고른 줄 / 맞춤 / 놓침 / 헛맞춤 을 출력하세요. (빈 칸을 채우지 말고 그대로 잴 것)
# ④ picked 와 heat["판정"] 의 교차표로 같은 숫자를 한 번 더 확인하세요.
#
# 기대 출력:
#   판정 값별 줄 수: {-1: 280, 1: 20}
#   고른 줄: 33
#   맞춤: 20
#   놓침: 0
#   헛맞춤: 13
#   판정          -1   1
#   sensor_09
#   False      267   0
#   True        13  20
print()
print("=" * 50)
print("[문제 4]")
heat = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig").drop_duplicates().reset_index(drop=True)  # 준비
# 여기에 작성

# ---- 문제 4 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: ① 값별 개수 ② 25%·75% 자리 값으로 경계 두 개를 만들고, 경계 밖이면 참
#           ③ '고른 것' 과 '진짜 이상' 을 '그리고' 로 겹쳐 세기 ④ 두 참거짓 열의 교차표
#   힌트 2: ① value_counts().to_dict()  ② def 함수(values, k=1.5): / values.quantile(0.25)
#           '또는' |, '그리고' &, '뒤집기' ~  조건마다 괄호 필수  ④ pd.crosstab(행, 열)
#   힌트 3: def iqr_flags(values, k=1.5):
#               q1 = values.quantile(0.25)
#               q3 = values.quantile(0.75)
#               iqr = q3 - q1
#               return (values < ____) | (values > ____)
#   힌트 4: picked = iqr_flags(heat["sensor_09"])
#           is_bad = heat["판정"] == 1
#           맞춤 = (picked & is_bad).sum()   놓침 = (~picked & is_bad).sum()   헛맞춤 = (____).sum()
#   마지막 힌트: 빈칸 = q1 - k * iqr / q3 + k * iqr / picked & ~is_bad
#           고른 줄 = picked.sum(),  교차표 = print(pd.crosstab(picked, heat["판정"]))


# ---------------------------------------------------------------------
# 문제 5. [어려움] 정확도의 함정, 파생 열, 그리고 막대 리포트 (2부 데이터)
# ---------------------------------------------------------------------
# 준비 코드가 19_ai4i_샘플.csv 를 ai4i 로 읽고, truth = ai4i["고장여부"] == 1 로 둡니다.
# ① '전부 정상' 이라고 답하는 규칙의 정확도(%)를 소수 첫째 자리까지 출력
# ② (공구마모_min > 200) 그리고 (토크_Nm > 45) 규칙이 고른 줄 수와 맞춤 수 출력
# ③ 파생 열 "마모토크" = 공구마모_min x 토크_Nm 을 만들고,
#    공구마모_min · 토크_Nm · 마모토크 각각 '큰 쪽 상위 40줄' 에 고장이 몇 건인지 출력
#    (같은 값이 많아도 기대 출력과 같은 40줄이 뽑히도록 '안정 정렬' 을 쓸 것)
# ④ ③ 의 세 숫자로 막대그래프를 그리세요.
#    마모토크 막대만 빨강, 고장 전체 48 자리에 가로 점선, 세로축 0~50 고정, 막대 위에 숫자, 제목.
#    outputs 폴더에 "11_종합실습_리포트.png" 로 저장(화면에 띄우기 전에!)하고 파일이 생겼는지 출력
#
# 기대 출력:
#   '전부 정상' 규칙의 정확도: 94.0 %
#   마모>200 그리고 토크>45 - 고른 줄: 43 / 맞춤: 8
#   공구마모_min 상위 40줄 중 고장: 4 건
#   토크_Nm 상위 40줄 중 고장: 5 건
#   마모토크 상위 40줄 중 고장: 11 건
#   저장됐나: True
# 기대 그림:
#   막대 셋 4 · 5 · 11. 빨간 '마모토크' 가 파란 둘의 두 배 넘게 높지만
#   맨 위 48 점선에 비하면 4분의 1 정도다. outputs/11_종합실습_리포트.png 파일이 생긴다.
print()
print("=" * 50)
print("[문제 5]")
ai4i = pd.read_csv(dp("19_ai4i_샘플.csv"), encoding="utf-8-sig")  # 준비
truth = ai4i["고장여부"] == 1
# 여기에 작성



print("문제 파일 끝까지 실행됨")

# ---- 문제 5 힌트: 막힐 때만, 1단계부터 하나씩 보세요 ----
#   힌트 1: ① 고장 아님의 비율 = 다 '정상' 이라 답했을 때 맞힌 비율 ② 조건 두 개 '그리고', 그중 진짜 고장
#           ③ 열끼리 곱한 새 열 -> 큰 순으로 정렬 -> 위 40줄 -> 고장 합계 ④ 막대 + 기준선 + 글자 + 저장
#   힌트 2: ① (~truth).mean() * 100, round(값, 1)  ② (조건1) & (조건2), 맞춤 = (rule & truth).sum()
#           ③ 표.sort_values(열, ascending=False, kind="stable").head(40)["고장여부"].sum()
#           ④ plt.bar(이름들, 값들, color=색 목록) / plt.axhline(48, linestyle=":") / plt.ylim(0, 50)
#              plt.text(x, y, 글자, ha="center") / plt.savefig(경로) -> os.path.exists(경로) -> plt.show()
#   힌트 3: rule = (ai4i["공구마모_min"] > 200) & (ai4i["토크_Nm"] > 45)
#           ai4i["마모토크"] = ai4i["공구마모_min"] * ai4i["토크_Nm"]
#           hits = []
#           for c in ["공구마모_min", "토크_Nm", "마모토크"]:
#               top = ai4i.sort_values(c, ascending=False, kind="stable").head(____)
#               n = int(top["고장여부"].sum())
#               print(c, "상위 40줄 중 고장:", n, "건")
#               hits.append(n)
#   힌트 4: plt.bar(["공구마모", "토크", "마모토크"], hits, color=["tab:blue", "tab:blue", ____])
#           plt.axhline(48, color="tab:green", linestyle=":")
#           plt.ylim(0, 50)
#           for i, v in enumerate(hits):
#               plt.text(i, v + 1, str(v), ha="center")
#   마지막 힌트: 빈칸 = 40 / "tab:red"
#           path = os.path.join(OUT, "11_종합실습_리포트.png")
#           plt.title("...") -> plt.savefig(path) -> print("저장됐나:", os.path.exists(path)) -> plt.show()
#           정확도: print("'전부 정상' 규칙의 정확도:", round(float((~truth).mean()) * 100, 1), "%")

