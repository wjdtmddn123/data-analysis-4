# 04단원 정답 - Pandas 표 열기와 구조 보기
# 문제 파일: 실습/단원별_문제/04_Pandas_표열기와_구조보기.py
import os

import pandas as pd


def dp(name):
    """어디서 실행해도 data 폴더의 파일을 찾아 주는 도우미"""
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


# ---------------------------------------------------------------------
# 문제 1. 표 열고 크기 보기
# ---------------------------------------------------------------------
print("[문제 1]")
small = pd.read_csv(dp("12_metro_small.csv"), encoding="utf-8-sig")
print("shape:", small.shape)
# 해설: 읽었으면 shape 부터. (줄 수, 열 수). 괄호 없이 쓰는 '속성'이다.

# ---------------------------------------------------------------------
# 문제 2. 세미콜론 파일 - 구분자 sep
# ---------------------------------------------------------------------
print("\n[문제 2]")
SEMI = dp("12_metro_compressor_semicolon_22_261109_2.csv")
wrong = pd.read_csv(SEMI, encoding="utf-8-sig")
right = pd.read_csv(SEMI, encoding="utf-8-sig", sep=";")
print("sep 없이:", wrong.shape)
print("sep=';' :", right.shape)
# 해설: 구분자가 틀려도 오류가 안 난다. 열이 1개면 sep 를 의심.

# ---------------------------------------------------------------------
# 문제 3. 0/1 신호 표 - 생김새 보고 세기
# ---------------------------------------------------------------------
print("\n[문제 3]")
digi = pd.read_csv(dp("12_metro_digital.csv"), encoding="utf-8-sig")
print("열 이름:", list(digi.columns))
print(digi.head(3))
print("열별 종류 수:", digi.nunique().to_dict())
print("타워 개수:", digi["타워"].value_counts().to_dict())
print("타워가 1 인 비율: %.3f" % digi["타워"].mean())
# 해설: list() 로 감싸야 Index([...]) 대신 짧게 찍힌다.
#       0/1 열의 mean 은 '1 의 비율'. 종류 수 1 인 열(저압스위치)은 전부 같은 값.

# ---------------------------------------------------------------------
# 문제 4. 주 데이터 - 분모와 describe 가 뺀 열
# ---------------------------------------------------------------------
print("\n[문제 4]")
df = pd.read_csv(dp("12_metro_compressor.csv"), encoding="utf-8-sig")
oil = df["오일온도"]
print("행 수:", len(df), "/ 오일온도 count:", int(oil.count()))
print("오일온도 평균 %.2f / 중앙값 %.2f" % (oil.mean(), oil.median()))
print("std 기본(N-1) %.4f / ddof=0(N) %.4f" % (oil.std(), oil.std(ddof=0)))
print("describe 가 뺀 열:", [c for c in df.columns if c not in df.describe().columns])
# 해설: count 199 가 분모. 평균은 빈 칸 1개를 빼고 199개로 나눈 값.
#       describe() 는 글자 열을 말없이 뺀다.

# ---------------------------------------------------------------------
# 문제 5. 날짜로 읽기 + 조건 평균 + 저장 모양
# ---------------------------------------------------------------------
print("\n[문제 5]")
timed = pd.read_csv(dp("12_metro_compressor.csv"), encoding="utf-8-sig", parse_dates=["측정시각"])
print("측정시각 dtype:", timed["측정시각"].dtype)
print("기간:", timed["측정시각"].max() - timed["측정시각"].min())
amp = timed["모터전류"]
print("모터전류 전체 평균 %.4f / 중앙값 %.2f" % (amp.mean(), amp.median()))
print("가동 중 평균 %.4f" % amp[timed["가동상태"] == "가동"].mean())
os.makedirs("outputs", exist_ok=True)
small.to_csv("outputs/04_plain.csv", encoding="utf-8-sig")
small.to_csv("outputs/04_noindex.csv", encoding="utf-8-sig", index=False)
back1 = pd.read_csv("outputs/04_plain.csv", encoding="utf-8-sig")
back2 = pd.read_csv("outputs/04_noindex.csv", encoding="utf-8-sig")
print("그냥 저장 후 다시 읽기  :", back1.shape, "/ 첫 열:", back1.columns[0])
print("index=False 저장 후 읽기:", back2.shape, "/ 첫 열:", back2.columns[0])
# 해설: 날짜는 parse_dates 로 읽어야 뺄셈이 된다.
#       평균(2.06)과 중앙값(0.04)이 크게 다르면 두 덩어리(가동/정지)가 섞인 것.
#       그냥 저장하면 인덱스도 같이 저장돼, 다시 읽을 때 Unnamed: 0 이라는 열이 하나 늘어난다.
