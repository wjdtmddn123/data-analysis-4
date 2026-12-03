# =====================================================================
#  17_01  Matplotlib 기초 — 선 그래프와 그래프 완성
# =====================================================================
"""
[핵심 정리]  — 실행 전에 한 번 읽고 시작

1. 왜 그래프?  사람 눈은 숫자 비교엔 약하고 '모양'엔 강함.
   7일 온도 62·63·64·66·69·73·78 → 표로는 개별 값, 선으로는 '계속 오른다'가 바로 보임.

2. matplotlib(공구 창고) 안의 pyplot(공구함)을 plt 라는 별명으로 부름
      import matplotlib.pyplot as plt        # np, pd 처럼 전 세계 공통 별명

3. 그래프 기본 흐름 (요리 순서와 같음)
      준비(import·데이터) → 그리기(plot) → 꾸미기(title·xlabel·legend) → 보여주기(show)

4. 올바른 코드 순서 — 세 자리만 지키면 됨
      plt.figure(figsize=..)   ← 맨 앞  (plot 뒤에 쓰면 크기 적용 안 됨)
      plt.plot(...)
      title / xlabel / ylabel / legend / grid   ← 이 안에서는 순서 무관
      plt.savefig(...)         ← show 바로 앞 (show 뒤면 빈 그림이 저장됨)
      plt.show()               ← 맨 뒤 (중간에 쓰면 그 뒤 꾸민 내용이 반영 안 됨)

5. 실수 점검표
      그래프가 안 보임   → show 누락
      길이 오류          → x, y 개수가 다름
      한글이 네모(□)     → 맨 위 글꼴 설정 누락

6. plot 옵션 (쉼표로 계속 이어 붙임)
      color='red'  /  '#FF5733'(16진수, color picker에서 복사)
      linestyle='-'(실선) '--'(점선)
      marker='o'(동그라미) 's'(네모) '^'(세모)
      label='이름'  → 반드시 plt.legend() 와 짝 (legend 없으면 범례 안 나옴)

7. 읽을 수 있는 그래프 체크리스트:  제목 · 축 이름(+단위) · 범례 · 크기
"""
import os

import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")  # savefig 결과가 모이는 폴더
os.makedirs(OUT, exist_ok=True)


def dp(name):
    """이 파일 옆 data 폴더의 경로"""
    return os.path.join(HERE, "data", name)


# 한글 깨짐 방지 — 파일 맨 위에서 한 번만
plt.rcParams["font.family"] = "Malgun Gothic"  # 맥: 'AppleGothic'
plt.rcParams["axes.unicode_minus"] = False  # 음수 '-' 가 네모로 깨지는 것 방지

# ★ 슬라이드의 '설비센서_샘플.csv' 대신 수업 저장소 data 의 열처리 파일을 씀
#    슬라이드 열 이름  →  이 파일 열 이름
#    설비명(A/B/C호기) →  배치(로트A/B/C)
#    일자              →  측정시각 (09:00, 09:10 ... 10분 간격)
#    온도·진동·소음    →  온도·OP값·CP값
df = pd.read_csv(dp("17_열처리.csv"), encoding="utf-8-sig")
print(df.head())
print(df.shape)  # (44, 6)


# =====================================================================
# 실습 1 — 환경 준비와 첫 그래프 (리스트로)
# =====================================================================
# plt.plot(x, y) : x 와 y 를 같은 순서끼리 짝지어 점을 만들고 순서대로 선으로 이음
요일 = [1, 2, 3, 4, 5]
온도 = [58, 60, 63, 61, 66]
plt.plot(요일, 온도)  # 두 리스트 길이가 다르면 오류!
plt.show()

# x 를 생략하면 x 는 0,1,2,3,4 로 자동 (파이썬은 0부터 셈)
plt.plot([62, 63, 65, 68, 72])
plt.show()


# =====================================================================
# 실습 2 — 선 그래프 직접 그리기 (색·선 스타일·마커)
# =====================================================================
a = df[df["배치"] == "로트A"]  # 조건 필터링으로 로트A 행만

plt.plot(a["측정시각"], a["온도"])  # 기본
plt.title("로트A 온도 — 기본")
plt.xticks(rotation=45)  # 시각 글자 15개가 겹치므로 기울임
plt.show()

plt.plot(a["측정시각"], a["온도"], color="green")  # 색
plt.title("로트A 온도 — 색")
plt.xticks(rotation=45)
plt.show()

plt.plot(a["측정시각"], a["온도"], color="red", linestyle="--", marker="o")  # 점선+마커
plt.title("로트A 온도 — 점선·마커 (10:10, 11:00 급락 = 승온)")
plt.xticks(rotation=45)
plt.show()
# ※ 슬라이드 정답은 세 plot 을 show 한 번에 그려 한 그림에 겹침 → 여기선 따로 보이게 show 를 나눔


# =====================================================================
# 실습 3 — 센서값 추세 선 그래프 (두 로트 비교 + 범례)
# =====================================================================
c = df[df["배치"] == "로트C"]

plt.plot(c["측정시각"], c["온도"], marker="o")  # 로트C 추세
plt.title("로트C 온도 추세")
plt.xticks(rotation=45)
plt.show()

plt.plot(a["측정시각"], a["온도"], label="로트A")  # label = 이름 적어두기
plt.plot(c["측정시각"], c["온도"], label="로트C")
plt.legend()  # legend = 이름 보여주기 (빠뜨리면 범례 안 나옴)
plt.title("로트A vs 로트C 온도")
plt.xticks(rotation=45)
plt.show()
# ※ 로트C 는 09:00 측정값이 없어 선이 09:10 부터 시작함 (데이터 14행)


# =====================================================================
# 그래프 완성 도구 맛보기 — title / xlabel / ylabel / xticks / grid / savefig
# =====================================================================
plt.plot([1, 2, 3, 4, 5], [62, 63, 65, 68, 72])
plt.title("로트A 요일별 온도 변화")  # 좋은 제목 = 대상 + 값 + 기준
plt.xlabel("요일")
plt.ylabel("온도(℃)")  # 축 이름엔 단위까지
plt.xticks([1, 2, 3, 4, 5], ["월", "화", "수", "목", "금"])  # 위치·글자 리스트 길이 같게
plt.grid(True, alpha=0.3)  # 흐린 격자 = 값 읽기를 돕는 보조선
plt.savefig(os.path.join(OUT, "17_01_요일별_온도.png"), dpi=150)  # show 보다 먼저!
plt.show()


# =====================================================================
# 실습 4 — 제목·축·범례 갖춘 완성형 그래프
# =====================================================================
plt.figure(figsize=(10, 4))  # ① 도화지 먼저 (가로, 세로 인치)
plt.plot(a["측정시각"], a["온도"], label="로트A", color="blue", marker="o")  # ② 그리기
plt.plot(c["측정시각"], c["온도"], label="로트C", color="red", marker="s")
plt.title("로트A vs 로트C 온도 변화")  # ③ 꾸미기
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.legend(loc="lower left")  # loc: upper/lower + left/right, 생략하면 'best'(자동)
plt.grid(True, alpha=0.3)  # 선이 오르내릴 때 값 읽기 쉽게
plt.show()  # ⑤ 보여주기


# =====================================================================
# 실습 5 — 반복문으로 세 로트 비교 + 이미지 저장
# =====================================================================
plt.figure(figsize=(10, 4))
for name, color in [("로트A", "blue"), ("로트B", "green"), ("로트C", "red")]:
    sub = df[df["배치"] == name]  # 반복마다 한 로트씩 골라서
    plt.plot(sub["측정시각"], sub["온도"], label=name, color=color, marker="o")
plt.title("로트별 온도 비교")
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig(os.path.join(OUT, "17_01_로트별_온도.png"))  # ④ 저장은 show 바로 앞
plt.show()
print("저장 확인:", os.path.exists(os.path.join(OUT, "17_01_로트별_온도.png")))


# =====================================================================
# 실습 6 — 한 로트의 여러 센서를 한 그래프에 (자유 변형)
# =====================================================================
# 값의 크기가 너무 다르면(온도 ~860, OP ~80, CP ~0.45) 작은 선이 바닥에 깔려 안 보임
# 슬라이드 방법: 배수를 곱해 높이만 맞춤 (진동 × 20)
#   → 이 데이터에선 실패: 높이는 맞아도 '흔들리는 폭'이 달라서 온도·CP 선이 평평하게 깔림
#      (온도는 ±2℃, OP는 ±30 움직임)
# 더 나은 방법: 표준화(z) = (값 - 평균) / 표준편차   ← NumPy 단원에서 배운 것
#   → 모든 센서가 '평소보다 몇 표준편차 높은가/낮은가'라는 같은 자로 바뀜
#      0 = 평소, +2 = 평소보다 꽤 높음, -2 = 꽤 낮음
plt.figure(figsize=(10, 4))
for col, m in [("온도", "o"), ("OP값", "s"), ("CP값", "^")]:
    z = (c[col] - c[col].mean()) / c[col].std()
    plt.plot(c["측정시각"], z, label=col, marker=m)
plt.axhline(0, color="gray", linewidth=0.8)  # 0 = 각 센서의 평균
plt.title("로트C 센서 종합 (표준화)")
plt.xlabel("측정시각")
plt.ylabel("표준화 값 (평균=0)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.show()
# 읽는 법: 09:20 온도가 내려가면 OP값은 올라가고, 09:30 온도가 치솟으면 OP값은 바닥으로
#          → 온도와 OP는 반대로 움직임 (온도가 낮으면 출력을 올리는 제어 관계)
#          CP값은 09:10 한 번 튄 뒤로는 0 근처에서 거의 안 움직임
