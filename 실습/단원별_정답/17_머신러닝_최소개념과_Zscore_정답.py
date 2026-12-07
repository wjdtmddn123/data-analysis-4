# 17단원 머신러닝 최소 개념과 Z-score - 실습문제 정답
# 문제 파일: 실습/단원별_문제/17_머신러닝_최소개념과_Zscore.py

import os

import pandas as pd
from sklearn.model_selection import train_test_split


def dp(name):
    """어디서 실행해도 data 폴더의 파일을 찾아 주는 도우미
    예) pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
    """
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


# =====================================================================
# 문제 1 (쉬움). Z-score 한 번 계산하기
# =====================================================================
center = 50    # 평소 평균
spread = 4     # 표준편차 (한 걸음의 길이)
today = 64     # 오늘 잰 값
print("[문제 1]")
z = (today - center) / spread  # 빼서 거리를 구하고, 한 걸음 길이로 나눈다
print("Z:", z)
# 해설: (64 - 50) / 4 = 3.5. 평균에서 세 걸음 반 떨어졌다. 임계값 3 을 쓰면 이상 후보다.
# 비유: 거리 14 를 보폭 4 로 나눠 걸음 수를 센 것.
print()

# =====================================================================
# 문제 2 (쉬움). 전부 정상이라고 찍은 정확도
# =====================================================================
y = pd.Series([0] * 46 + [1] * 4)    # 정상 46장, 불량 4장
print("[문제 2]")
is_normal = y == 0  # 정상인 자리만 True
print("정확도:", is_normal.mean() * 100, "%")  # 참거짓의 평균 = 참의 비율
# 해설: 정상 46장 / 50장 = 92%. 불량을 한 장도 못 잡았는데 92점이다.
# 비유: 늘 "맑음" 만 외치는 사막의 예보관. 그래서 정확도 하나로 모델을 평가하지 않는다.
print()

# =====================================================================
# 문제 3 (보통). 문제지와 정답지 가르고, 시험 문제 떼어 두기
# =====================================================================
df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
e = df[df["unit_nr"] == 1].copy()                        # 1호기만
e["RUL"] = e["time_cycles"].max() - e["time_cycles"]     # 마지막 사이클까지 남은 수
e["soon"] = (e["RUL"] <= 30).astype(int)                 # 고장 임박이면 1
print("[문제 3]")
useless = []  # 쓸모없는 열 이름을 담을 바구니
for col in e.columns:
    if e[col].nunique() == 1:  # 값이 한 종류뿐이면
        useless.append(col)  # 바구니에 담는다
print("한 종류뿐인 열:", useless)
X = e[["s_2", "s_3", "s_4"]]  # 문제지: 대괄호 두 겹이라 표
y = e["soon"]  # 정답지: 한 겹이라 줄. RUL 은 정답의 재료라 X 에 안 넣는다
print("X:", X.shape, " y:", y.shape)
X_train, X_test, y_train, y_test = train_test_split(  # 네 조각을 이 순서로 받는다
    X, y, test_size=0.25, random_state=0, stratify=y)  # stratify = 정답 비율 맞추기
print("학습용 X:", X_train.shape)
print("테스트 정답:", y_test.value_counts().to_dict())
# 해설: 한 종류뿐인 열은 어떤 줄도 구별하지 못한다. unit_nr 은 번호(이름)라 피처가 아니다.
#       RUL 은 soon 을 만든 재료라 X 에 넣으면 정답 베끼기(누수)가 된다.
#       soon 이 1 인 31줄 중 테스트에 8줄이 들어갔다. stratify 덕분에 비율이 양쪽에 맞는다.
# 비유: 문제집의 일부를 숨겨 뒀다가 처음 보는 시험으로 쓰는 것.
print()

# =====================================================================
# 문제 4 (보통). 깨끗한 기준 vs 오염된 기준
# =====================================================================
sensor = pd.DataFrame({
    "temp": [50, 51, 49, 50, 52, 48, 50, 51, 49, 50, 50, 51, 49, 52, 48, 50, 51, 60, 75, 120],
    "label": [0] * 17 + [1] * 3,
})
truth = sensor["label"] == 1     # 실제 이상이면 True
print("[문제 4]")
ok = sensor.loc[sensor["label"] == 0, "temp"]  # 정상 17개의 온도만
for name, base in (("전체 기준", sensor["temp"]), ("정상 기준", ok)):  # 기준 두 가지를 차례로
    z = (sensor["temp"] - base.mean()) / base.std()  # 기준은 base, 판정은 20개 전부
    picked = z.abs() > 3  # 위든 아래든 세 걸음 밖이면 이상
    hit = (picked & truth).sum()  # 맞춤: 이상이라 했고 실제로 이상
    miss = (~picked & truth).sum()  # 놓침: 이상이라 안 했는데 실제로 이상
    print(name, "표준편차", round(base.std(), 2), "잡음", picked.sum(), "맞춤", hit, "놓침", miss)
# 해설: 120 하나가 표준편차를 16.36 으로 부풀려 60·75 를 숨겼다. 정상만으로 세우면 표준편차 1.2 라 셋 다 잡힌다.
#       식도 임계값도 같은데 "누구로 기준을 세웠나" 하나로 결과가 1 과 3 으로 갈린다.
# 비유: 사람이 올라선 채 체중계 영점을 맞추면 그 사람이 0kg 이 되는 것.
print()

# =====================================================================
# 문제 5 (어려움). 엔진 경보 채점표 - 임계값 고르기
# =====================================================================
df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
e = df[df["unit_nr"] == 1].copy()                        # 1호기만
e["RUL"] = e["time_cycles"].max() - e["time_cycles"]     # 남은 수명
answer = e["RUL"] <= 30                                  # 정답: 고장 임박이면 True
print("[문제 5]")
early = e[e["time_cycles"] <= 50]  # 정상이라고 가정한 앞쪽 줄
center = early["s_2"].mean()  # 중심
spread = early["s_2"].std()  # 흔들리는 폭
print("평균", round(center, 2), "표준편차", round(spread, 2))
z = ((e["s_2"] - center) / spread).abs()  # 192줄 전부가 몇 걸음 밖인지
for cut in (2, 3, 4):  # 임계값을 하나씩 걸어 본다
    picked = z > cut  # 이 선을 넘으면 경보
    hit = (picked & answer).sum()  # 맞춤
    miss = (~picked & answer).sum()  # 놓침
    false_alarm = (picked & ~answer).sum()  # 헛맞춤: 울렸는데 아직 임박 아님
    print("임계값", cut, "잡음", picked.sum(), "맞춤", hit, "놓침", miss, "헛맞춤", false_alarm)
alarm_rows = e[z > 4]  # 경보가 울린 줄만
first = alarm_rows["time_cycles"].min()  # 그중 가장 이른 사이클
rul = e.loc[e["time_cycles"] == first, "RUL"].iloc[0]  # 그 사이클의 RUL 값 하나
print("첫 경보:", first, "사이클 / 남은 수명:", rul)
# 해설: 임계값을 올리면 헛맞춤은 68 -> 30 -> 11 로 줄고 놓침은 0 -> 4 -> 19 로 는다. 시소다.
#       임계값 4 의 첫 경보는 고장 76 사이클 전. 헛맞춤 중 일부는 "틀림" 이 아니라 라벨(RUL 30)보다 일찍 울린 것일 수 있다.
#       어느 임계값이 정답인지는 없다. 놓치는 비용과 헛점검 비용을 비교해 사람이 정한다.
# 비유: 화재경보기 민감도. 민감하면 고등어 굽는 연기에도 울리고, 둔하면 진짜 불을 늦게 안다.
