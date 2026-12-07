# =====================================================================
#  11 종합실습 - 정답
#  문제 파일: 실습/단원별_문제/11_종합실습.py
#  데이터: data/19_열처리_공정.csv (1부, 지저분) · data/19_ai4i_샘플.csv (2부, 깨끗)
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


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "outputs")
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------------
# 문제 1. 처음 보는 표 열고 크기 보기
# ---------------------------------------------------------------------
print("[문제 1]")
heat_raw = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig")
print("크기:", heat_raw.shape)  # (줄 수, 열 수). shape 는 괄호 없이 쓰는 속성


# ---------------------------------------------------------------------
# 문제 2. 빈 칸 총 개수 세기
# ---------------------------------------------------------------------
print()
print("[문제 2]")
heat_raw = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig")
print("빈 칸 총 개수:", int(heat_raw.isna().sum().sum()))
# 해설: isna().sum() 은 열별 개수(22개), 한 번 더 .sum() 해야 전체 합계 하나가 된다.


# ---------------------------------------------------------------------
# 문제 3. 중복 제거 -> 빈 칸 분석 -> 버릴 열 고르기
# ---------------------------------------------------------------------
print()
print("[문제 3]")
heat_raw = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig")
print("완전히 같은 줄:", int(heat_raw.duplicated().sum()))
heat = heat_raw.drop_duplicates().reset_index(drop=True)
sensors = [c for c in heat.columns if c.startswith("sensor_")]
na_ratio = heat[sensors].isna().mean()
drop_cols = [c for c in sensors if na_ratio[c] > 0.20]
print("중복 제거 후 크기:", heat.shape)
print("남은 빈 칸:", int(heat.isna().sum().sum()))
print("빈 칸 20% 초과 센서:", drop_cols)
print("heat.dropna() 줄 수:", heat.dropna().shape[0])
print("heat.dropna(thresh=20) 줄 수:", heat.dropna(thresh=20).shape[0])
# 해설: 중복 제거(줄 수를 바꾸는 일)를 빈 칸 처리보다 먼저 한다.
#       isna().mean() 은 참거짓의 평균 = 빈 칸 비율.
#       dropna() 는 한 칸만 비어도 줄을 버려서 300줄 중 10줄만 남는다(함정).
#       thresh=20 은 '채워진 칸이 20개 이상' 인 줄만 남긴다(빈 칸 개수가 아님).


# ---------------------------------------------------------------------
# 문제 4. IQR 이상치 함수 만들고 sensor_09 채점
# ---------------------------------------------------------------------
print()
print("[문제 4]")
heat = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig").drop_duplicates().reset_index(drop=True)
print("판정 값별 줄 수:", heat["판정"].value_counts().to_dict())


def iqr_flags(values, k=1.5):
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    return (values < q1 - k * iqr) | (values > q3 + k * iqr)


picked = iqr_flags(heat["sensor_09"])  # 채우기 '전' 원본으로 잰다
is_bad = heat["판정"] == 1
print("고른 줄:", int(picked.sum()))
print("맞춤:", int((picked & is_bad).sum()))
print("놓침:", int((~picked & is_bad).sum()))
print("헛맞춤:", int((picked & ~is_bad).sum()))
print(pd.crosstab(picked, heat["판정"]))
# 해설: 판정은 0/1 이 아니라 -1(정상)/1(이상). 개수가 적은 1 을 '이상' 으로 읽는다.
#       | 는 '또는', & 는 '그리고', ~ 는 '뒤집기'. 조건마다 괄호 필수.
#       NaN 은 비교하면 항상 False 라 빈 칸 줄은 이상치로 안 뽑힌다.
#       crosstab 오른쪽 아래(True, 1)=맞춤 20, 왼쪽 아래(True, -1)=헛맞춤 13. 267+0+13+20=300 검산.


# ---------------------------------------------------------------------
# 문제 5. 정확도의 함정, 파생 열, 막대 리포트
# ---------------------------------------------------------------------
print()
print("[문제 5]")
ai4i = pd.read_csv(dp("19_ai4i_샘플.csv"), encoding="utf-8-sig")
truth = ai4i["고장여부"] == 1
print("'전부 정상' 규칙의 정확도:", round(float((~truth).mean()) * 100, 1), "%")

rule = (ai4i["공구마모_min"] > 200) & (ai4i["토크_Nm"] > 45)
print("마모>200 그리고 토크>45 - 고른 줄:", int(rule.sum()), "/ 맞춤:", int((rule & truth).sum()))

ai4i["마모토크"] = ai4i["공구마모_min"] * ai4i["토크_Nm"]
hits = []
for c in ["공구마모_min", "토크_Nm", "마모토크"]:
    top = ai4i.sort_values(c, ascending=False, kind="stable").head(40)
    n = int(top["고장여부"].sum())
    print(c, "상위 40줄 중 고장:", n, "건")
    hits.append(n)

plt.bar(["공구마모", "토크", "마모토크"], hits, color=["tab:blue", "tab:blue", "tab:red"])
plt.axhline(48, color="tab:green", linestyle=":", label="고장 전체 48건")
plt.ylim(0, 50)
for i, v in enumerate(hits):
    plt.text(i, v + 1, str(v), ha="center")
plt.title("상위 40줄로 맞춘 고장 - 곱한 열이 두 배 넘게 잘 맞춘다")
plt.ylabel("맞춘 건수")
plt.legend()
path = os.path.join(OUT, "11_종합실습_리포트.png")
plt.savefig(path, dpi=120)  # show 보다 먼저!
print("저장됐나:", os.path.exists(path))
plt.show()
plt.close()
# 해설: 고장이 6% 뿐이라 아무것도 안 해도 정확도 94.0%. 그래서 맞춤·놓침·헛맞춤으로 채점한다.
#       파생 열 = 열끼리 계산한 새 열. 따로 보면 4건·5건인데 곱하면 11건.
#       kind="stable" 은 같은 값일 때 원래 순서를 지켜, 어디서 돌려도 같은 40줄이 뽑히게 한다.
#       ylim(0, 50) 은 축을 0~50 으로 고정한다. 기준선 48 과 같이 봐야 11건이 얼마나 적은지 보인다.
#       savefig 를 show 뒤에 쓰면 빈 그림이 저장된다.
