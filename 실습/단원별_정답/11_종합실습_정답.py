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
# 문제 1. 처음 보는 표 열기
# ---------------------------------------------------------------------
heat_raw = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig")
print("[문제 1]")
print("크기:", heat_raw.shape)
print("빈 칸 총 개수:", int(heat_raw.isna().sum().sum()))
print("판정 값별 줄 수:", heat_raw["판정"].value_counts().to_dict())
print("완전히 같은 줄:", int(heat_raw.duplicated().sum()))
# 해설: isna().sum() 은 열별 개수(22개), 한 번 더 .sum() 해야 전체 합계 하나가 된다.
#       판정은 0/1 이 아니라 -1(정상)/1(이상). 개수가 적은 1 을 '이상' 으로 읽는다.


# ---------------------------------------------------------------------
# 문제 2. 중복 제거 -> 빈 칸 분석 -> 버릴 열 고르기
# ---------------------------------------------------------------------
heat = heat_raw.drop_duplicates().reset_index(drop=True)
sensors = [c for c in heat.columns if c.startswith("sensor_")]
na_ratio = heat[sensors].isna().mean()
drop_cols = [c for c in sensors if na_ratio[c] > 0.20]
print()
print("[문제 2]")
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
# 문제 3. IQR 이상치 함수 만들고 sensor_09 채점
# ---------------------------------------------------------------------
def iqr_flags(values, k=1.5):
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    return (values < q1 - k * iqr) | (values > q3 + k * iqr)


picked = iqr_flags(heat["sensor_09"])  # 채우기 '전' 원본으로 잰다
is_bad = heat["판정"] == 1
print()
print("[문제 3]")
print("고른 줄:", int(picked.sum()))
print("맞춤:", int((picked & is_bad).sum()))
print("놓침:", int((~picked & is_bad).sum()))
print("헛맞춤:", int((picked & ~is_bad).sum()))
print(pd.crosstab(picked, heat["판정"]))
# 해설: | 는 '또는', & 는 '그리고', ~ 는 '뒤집기'. 조건마다 괄호 필수.
#       NaN 은 비교하면 항상 False 라 빈 칸 15줄은 이상치로 안 뽑힌다.
#       crosstab 오른쪽 아래(True, 1)=맞춤 20, 왼쪽 아래(True, -1)=헛맞춤 13.
#       267+0+13+20=300 검산. 중앙값으로 채운 뒤에 재면 IQR 이 좁아져 41줄로 늘어난다.


# ---------------------------------------------------------------------
# 문제 4. 정확도의 함정과 파생 열
# ---------------------------------------------------------------------
ai4i = pd.read_csv(dp("19_ai4i_샘플.csv"), encoding="utf-8-sig")
truth = ai4i["고장여부"] == 1
print()
print("[문제 4]")
print("'전부 정상' 규칙의 정확도:", round(float((~truth).mean()) * 100, 1), "%")

rule = (ai4i["공구마모_min"] > 200) & (ai4i["토크_Nm"] > 45)
print("마모>200 그리고 토크>45 - 고른 줄:", int(rule.sum()), "/ 맞춤:", int((rule & truth).sum()))

ai4i["마모토크"] = ai4i["공구마모_min"] * ai4i["토크_Nm"]
for c in ["공구마모_min", "토크_Nm", "마모토크"]:
    top = ai4i.sort_values(c, ascending=False, kind="stable").head(40)
    print(c, "상위 40줄 중 고장:", int(top["고장여부"].sum()), "건")
# 해설: 고장이 6% 뿐이라 아무것도 안 해도 정확도 94.0%. 그래서 맞춤·놓침·헛맞춤으로 채점한다.
#       파생 열 = 열끼리 계산한 새 열. 따로 보면 4건·5건인데 곱하면 11건.
#       kind="stable" 은 같은 값일 때 원래 순서를 지켜, 어디서 돌려도 같은 40줄이 뽑히게 한다.
#       (무작위 40줄이면 평균 2.4건 = 40 x 6%)


# ---------------------------------------------------------------------
# 문제 5. 리포트 한 장 (그림 두 칸)
# ---------------------------------------------------------------------
s09 = heat["sensor_09"]
q1, q3 = s09.quantile(0.25), s09.quantile(0.75)
low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
hits = [
    int(ai4i.sort_values(c, ascending=False, kind="stable").head(40)["고장여부"].sum())
    for c in ["공구마모_min", "토크_Nm", "마모토크"]
]
print()
print("[문제 5]")
print("IQR 경계:", round(float(low), 2), "~", round(float(high), 2))
print("그릴 줄 수 - 정상:", int(s09[~is_bad].notna().sum()), "/ 이상:", int(s09[is_bad].notna().sum()))
print("막대 값:", hits)

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
axes[0].hist(s09[~is_bad].dropna(), bins=30, color="tab:blue", alpha=0.7, label="정상 (-1)")
axes[0].hist(s09[is_bad].dropna(), bins=30, color="tab:red", alpha=0.9, label="이상 (1)")
axes[0].axvline(low, color="tab:green", linestyle="--", label="IQR 경계")
axes[0].axvline(high, color="tab:green", linestyle="--")
axes[0].set_title("1부: sensor_09 가 판정을 가른다")
axes[0].set_xlabel("sensor_09 (단위 모름)")
axes[0].set_ylabel("줄 수")
axes[0].legend()

axes[1].bar(["공구마모", "토크", "마모토크"], hits, color=["tab:blue", "tab:blue", "tab:red"])
axes[1].axhline(48, color="tab:green", linestyle=":", label="고장 전체 48건")
axes[1].set_ylim(0, 50)
for i, v in enumerate(hits):
    axes[1].text(i, v + 1, str(v), ha="center")
axes[1].set_title("2부: 상위 40줄로 맞춘 고장")
axes[1].set_ylabel("맞춘 건수")
axes[1].legend()

fig.suptitle("설비 데이터 분석 - 말할 수 있는 것까지")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "11_종합실습_리포트.png"), dpi=120)  # show 보다 먼저!
plt.show()
plt.close()
print("저장:", os.path.exists(os.path.join(OUT, "11_종합실습_리포트.png")))
# 해설: savefig 를 show 뒤에 쓰면 빈 그림이 저장된다.
#       hist 에 빈 칸이 섞이면 np.histogram 에서 에러가 날 수 있어 dropna() 를 붙인다.
#       ylim(0, 50) 이 없으면 축이 11 근처에서 끝나 11건이 '꽉 찬' 것처럼 과장돼 보인다.
#       제목에 '무엇을 그렸나' 가 아니라 '무엇을 말하나' 를 쓴다.
