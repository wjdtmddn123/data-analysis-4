# data-analysis-4

설비 고장을 예측하는 AI 데이터 분석 — 수업 실습 코드

## 파일 목록

| 파일 | 내용 |
|---|---|
| `01_데이터분석이란.py` ~ `03_NumPy_센서데이터와_이상탐지.py` | 데이터 분석 개요, NumPy |
| `17_01_선_그래프와_그래프_완성.py` | Matplotlib 선 그래프 · 제목·축·범례 · 저장 |
| `17_02_분포_범주_관계_시각화.py` | 막대 · 히스토그램 · 산점도 · subplot 리포트 |
| `18_01_분포와_범주_시각화.py` | Seaborn histplot · boxplot · countplot · barplot |
| `18_02_관계분석과_시각화리포트.py` | scatterplot · 상관계수 · heatmap · 시각화 리포트 |
| `19_01_제조_데이터_분석_종합_실습.py` | 7단계 워크플로우 종합 실습 (SECOM → AI4I) |

각 17~19 파일 맨 위 `[핵심 정리]`에 수업 개념 요약이 있습니다.
데이터는 모두 `data/` 폴더에 있고, 그래프·정제 파일은 실행 시 `outputs/`에 저장됩니다.

## 실행 준비

```bash
python -m pip install matplotlib seaborn pandas numpy
```

`ModuleNotFoundError: No module named 'matplotlib'` 이 나오면
VS Code가 패키지를 설치하지 않은 다른 파이썬을 쓰고 있는 것입니다.
`Ctrl+Shift+P` → **Python: Select Interpreter** 에서 패키지를 설치한 파이썬을 고르세요.

## 실행할 때 참고

- 그래프 창이 하나씩 뜹니다. 창을 닫아야 다음 그래프로 넘어갑니다.
- `19_01`은 실습 4에서 `outputs/secom_정제완료.csv`를 저장하고 실습 5에서 다시 읽으므로, 파일 전체를 위에서부터 실행하세요.
- 한글 폰트는 윈도우 기준 `Malgun Gothic`입니다. 맥은 `AppleGothic`으로 바꾸세요.
