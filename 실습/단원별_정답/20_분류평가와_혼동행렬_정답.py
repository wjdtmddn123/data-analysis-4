# 20단원 분류 평가와 혼동행렬 - 실습문제 정답
# 문제 파일: 실습/단원별_문제/20_분류평가와_혼동행렬.py

import os

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.metrics import f1_score, precision_score, recall_score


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


# ---- 준비 코드 (모두 배운 것. 지우지 말고 그대로 두세요) ----
df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
last = df.groupby("unit_nr")["time_cycles"].transform("max")   # 줄마다 그 엔진의 마지막 사이클
df["RUL"] = last - df["time_cycles"]                           # 남은 수명 = 마지막 - 지금
sensors = ["s_2", "s_3", "s_4", "s_7", "s_11", "s_15"]         # 센서 6개
df["failure_soon"] = (df["RUL"] <= 30).astype(int)             # 1 = 곧 고장

# =====================================================================
# 문제 1. 정확도 구하기
# =====================================================================
print("[문제 1]")
answer = [1, 0, 0, 1, 0]
guess = [1, 0, 0, 0, 0]
print("정확도:", accuracy_score(answer, guess))   # (정답, 예측) 순서
# 해설: 5칸 중 4칸이 같아서 0.8. 하지만 고장 2대 중 1대를 놓쳤다는 사실은 이 숫자에 안 보인다.
# 비유: 시험 총점만으로는 어느 과목을 틀렸는지 모른다.
print()

# =====================================================================
# 문제 2. 혼동행렬 네 칸 꺼내기
# =====================================================================
print("[문제 2]")
answer = [1, 1, 1, 0, 0, 0, 0, 0]
guess = [1, 0, 1, 1, 0, 0, 0, 0]
tn, fp, fn, tp = confusion_matrix(answer, guess).ravel()   # 네 칸을 변수 네 개에
print("통과", tn, "/ 헛맞춤", fp, "/ 놓침", fn, "/ 맞춤", tp)
# 해설: 뒷글자 = 모델이 한 말(P 고장 / N 정상), 앞글자 = 그 말이 맞았나(T/F). FN 은 '정상이라 했는데 틀림' = 놓침.
# 비유: 화재경보기: 불났는데 안 울림 = FN, 김치찌개에 울림 = FP.
print()

# =====================================================================
# 문제 3. 네 칸으로 정밀도·재현율·F1 직접 계산
# =====================================================================
print("[문제 3]")
tn, fp, fn, tp = 180, 10, 4, 6
accuracy = (tp + tn) / (tn + fp + fn + tp)       # 맞은 칸 둘 / 전체
precision = tp / (tp + fp)                       # 고장이라 한 것 중 진짜
recall = tp / (tp + fn)                          # 진짜 고장 중 잡은 것
f1 = 2 * precision * recall / (precision + recall)   # 둘의 조화평균
print("정확도:", round(accuracy, 3))
print("정밀도:", round(precision, 3), "/ 재현율:", round(recall, 3), "/ F1:", round(f1, 3))
# 해설: 정확도 0.93 인데 고장 10대 중 4대를 놓쳤고, 경보 16번 중 10번이 헛경보다. 정확도만 보면 안 되는 이유.
# 비유: 정밀도는 '그물 속이 깨끗한가', 재현율은 '연못에 남긴 게 없나'.
print()

# =====================================================================
# 문제 4. 임계값을 옮겨 보기
# =====================================================================
print("[문제 4]")
proba = np.array([0.9, 0.8, 0.6, 0.4, 0.35, 0.7, 0.5, 0.2, 0.1, 0.05])
answer = np.array([1, 1, 1, 1, 1, 0, 0, 0, 0, 0])
for t in [0.3, 0.5, 0.7]:
    pred = (proba >= t).astype(int)                  # 확률이 t 이상이면 1(경보)
    r = recall_score(answer, pred)                   # 진짜 고장 중 잡은 것
    p = precision_score(answer, pred)                # 경보 중 진짜
    print(t, "-> 경보", int(pred.sum()), "/ 재현율 %.2f / 정밀도 %.2f" % (r, p))
# 해설: 선을 내리면 경보가 늘고 재현율이 오른다. 정밀도는 대체로 반대지만 늘 그런 것은 아니다(여기서는 0.5 가 가장 낮다). 확률 0.5 인 설비가 있어 '이상' 과 '초과' 의 결과가 다르다.
# 비유: 우산을 일찍 챙길수록 비는 덜 맞지만 헛짐이 는다.
print()

# =====================================================================
# 문제 5. 처음 보는 엔진에서 가장 싼 임계값 고르기
# =====================================================================
print("[문제 5]")
is_test = df["unit_nr"].isin([4, 5])                 # 시험 볼 엔진의 줄
train = df[~is_test]                                 # 엔진 1·2·3 (공부용)
test = df[is_test]                                   # 엔진 4·5 (시험용)
model = RandomForestClassifier(random_state=42)
model.fit(train[sensors], train["failure_soon"])
proba = model.predict_proba(test[sensors])[:, 1]     # 고장일 확률만
losses = {}                                          # 임계값 -> 손실을 모을 사전
for t in [0.2, 0.3, 0.5, 0.7]:
    pred = (proba >= t).astype(int)
    tn, fp, fn, tp = confusion_matrix(test["failure_soon"], pred).ravel()
    losses[t] = int(300 * fn + 20 * fp)                # 놓침 비용 + 헛맞춤 비용 (만원)
    print("임계값", t, "/ 놓침", fn, "/ 헛맞춤", fp, "/ 손실", losses[t], "만원")
best = min(losses, key=losses.get)                   # 손실이 가장 작은 임계값
print("가장 싼 임계값:", best)
# 해설: 놓침이 헛맞춤보다 15배 비싸다고 정했으니 낮은 임계값이 유리하다. 비용 가정을 바꾸면 답도 바뀐다. 실제로는 하루에 점검할 수 있는 양도 같이 본다.
# 비유: 가방에 노트북이 있으면(놓침이 비싸면) 비 올 확률이 낮아도 우산을 챙긴다.
print()
