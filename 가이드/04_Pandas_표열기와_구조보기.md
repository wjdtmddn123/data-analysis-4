# 04. Pandas - 표 열기와 구조 보기 (교재 12단원)

원본: `04_Pandas_표열기와_구조보기.py`. 섹션 번호와 제목은 원본 그대로입니다. 코드를 따라 치고 실행한 뒤, 내 화면을 "실제 화면"과 비교하고 "읽는 법"을 읽으세요.

---

## 머리말

### 이 단원에서 배우는 것

CSV 파일을 Pandas 로 읽고(`read_csv`), 읽은 표의 뼈대(`shape` · `columns` · `index` · `dtypes` · `info()`)를 확인한 다음, 숫자 열은 `describe()` 로 **재고**, 글자 열은 `value_counts()` 로 **세는** 법을 배웁니다. 마지막에 요약표를 만들어 CSV 로 저장합니다.

### 왜 배우나 - 02·03 단원(NumPy)에서 불편했던 것

1. 열을 **번호로** 불러야 합니다. 4번 열이 오일온도인지 사람이 세어야 합니다.
2. 글자가 섞인 파일을 제대로 못 읽습니다. `loadtxt` 는 오류, `genfromtxt` 는 nan.
3. 배열 하나에는 자료형이 하나뿐이라 시각·숫자·글자를 같이 담지 못합니다.

Pandas 는 이 셋을 모두 해결합니다.

### 기억할 문장

> **"읽었으면 shape 를 보고, shape 를 봤으면 info() 를 본다."**

이 두 줄로 이 단원의 함정 아홉 개 중 넷(①④⑤⑨)을 그 자리에서 잡을 수 있습니다.
함정 아홉 개 중 일곱 개는 **오류 메시지가 한 번도 나오지 않습니다.** ③·⑧ 도 한쪽만 오류가 납니다(③은 mean 만, ⑧은 뺄셈만). 오류가 안 났다고 맞은 것은 아닙니다.

### 쓰는 데이터 (data 폴더의 네 파일)

네 파일 모두 **지하철 공기압축기** 데이터입니다. 압축공기를 만들어 브레이크·출입문·서스펜션을 움직이는 장치로, 탱크 압력이 떨어지면 모터가 돌고 차면 멈춥니다(13번 섹션에서 이 사실이 필요합니다).

- 용어: **도메인 지식** = 데이터가 나온 현장에 대한 지식. "압축기는 켜졌다 꺼졌다 한다" 같은 것으로, 표 안에는 적혀 있지 않습니다.

| 파일 | 크기 | 설명 |
|---|---|---|
| `12_metro_compressor.csv` | 200행 7열, 빈 칸 1개 | 주 데이터. 측정시각 · 압축압력 · 배출압력 · 저장압력 · 오일온도 · 모터전류 · 가동상태. 빈 칸은 오일온도 4번째 줄 하나. 가동상태는 글자(가동 96 · 정지 104) |
| `12_metro_small.csv` | 30행 7열, 빈 칸 1개 | 위 파일의 앞 30줄. 화면에 다 들어와 눈으로 검산 가능(실습 ②) |
| `12_metro_digital.csv` | 120행 4열, 빈 칸 0개 | 측정시각 · 압축기 · 타워 · 저압스위치. 값이 0 아니면 1 인 디지털 신호(15번) |
| `12_metro_compressor_semicolon.csv` | 200행 7열 | 첫 파일과 내용이 같고 구분자만 세미콜론(`;`)(4번). 이 저장소 data 폴더에서는 `12_metro_compressor_semicolon_22_261109_2.csv` 이름 |

- 단위: 압력 bar · 오일온도 ℃ · 모터전류 A. 출처: MetroPT-3 데이터셋(UCI 791, CC BY 4.0) 일부.
- 빈 칸이 왜 생겼는지는 파일에 적혀 있지 않아 "모름"으로 둡니다. 빈 칸 처리는 07 단원.
- 변수 이름: `df` = 주 데이터(200행), `small` = 작은 표(30행), `digi` = 0/1 신호 표(120행).
- `encoding="utf-8-sig"` 는 모든 `read_csv` 에 붙입니다. 파일 맨 앞에 BOM(보이지 않는 표시 글자)이 있으면 떼고, 없으면 아무 일도 안 합니다. 엑셀로 다시 저장한 파일에 붙어 올 수 있어서 늘 붙여 둡니다.
- 이 파일에서 안 하는 것: 줄 고르기·loc·iloc·정렬·합치기(05) / groupby·상관(06) / 빈 칸 처리(07) / 이상치·중복(08).

### 시작 코드 (준비)

```python
import os
import numpy as np   # [0]·[2-1]·11-2번에만 씀
import pandas as pd  # 보통 pd 로 줄여 씀

np.set_printoptions(precision=2, suppress=True)  # NumPy 배열에만 적용. 표는 .round(2)

def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (os.path.join("data", name),
              os.path.join(here, "data", name),
              os.path.join(here, "..", "data", name)):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)

COMP  = dp("12_metro_compressor.csv")            # 200행 7열 · 주 데이터
SMALL = dp("12_metro_small.csv")                 # 30행 7열
DIGI  = dp("12_metro_digital.csv")               # 120행 4열 · 0/1 신호
SEMI  = dp("12_metro_compressor_semicolon.csv")  # 200행 7열 · 구분자 ;

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "04_Pandas")
OUT_SHOW = "outputs/04_Pandas"     # 화면에 찍기용 글자 경로
os.makedirs(OUT, exist_ok=True)    # exist_ok=True 없으면 두 번째 실행부터 FileExistsError
```

- 용어: **라이브러리** = 남이 만들어 둔 도구 모음. `import` 로 꺼내 씁니다. NumPy·Pandas 는 따로 설치해야 합니다(`pip install pandas`).
- 용어: **as pd** = "pandas 를 pd 라고 부르겠다". `as pd` 없이 `import pandas` 만 하면 `pd` 를 쓸 때 NameError.
- `dp()` 는 터미널 위치에 따라 생기는 FileNotFoundError 를 피하려고 후보 경로를 차례로 확인합니다.
- 실제 화면은 pandas 3.0 · 3.1 기준입니다. pandas 2 에서는 글자 열 자료형이 `str` 대신 `object` 로 찍히는 등 몇 줄이 다릅니다.
- 이 파일이 만드는 파일: `outputs/04_Pandas/` 에 작은표_그냥저장.csv · 작은표_index없이.csv · 구조요약_인덱스포함.csv ([17]), 작은표_구조요약.csv (실습 ②).

---

## [0] 03 파일의 NumPy 방법으로 이 CSV 를 열면 - 글자 열이 nan 이 됩니다

**하는 것 / 왜**: Pandas 를 쓰기 전에, 03 단원의 NumPy 방법(`genfromtxt`)으로 이 CSV 를 열어 무엇이 안 되는지 직접 봅니다. 불편함을 먼저 봐야 Pandas 가 왜 필요한지 와닿습니다.

- 용어: **헤더(header)** = 표의 첫 줄. 열 이름이 적힌 줄.
- 용어: **구분자(delimiter)** = 한 줄 안에서 칸을 나누는 글자. CSV 는 보통 쉼표지만 늘 그런 건 아닙니다(4번).

```python
first = open(COMP, encoding="utf-8-sig").readline().strip()
print("    파일 첫 줄:", first)
print("    쉼표로 끊은 칸 수:", len(first.split(",")))

grid = np.genfromtxt(COMP, delimiter=",", skip_header=1, encoding="utf-8-sig")
print("    genfromtxt shape:", grid.shape, "/ dtype", grid.dtype)
print(grid[:2])
print("    nan 개수:", int(np.isnan(grid).sum()), "/ 열별", np.isnan(grid).sum(axis=0))
print("    글자 열에서 온 nan:", int(np.isnan(grid[:, [0, 6]]).sum()),
      "/ 진짜 빈 칸:", int(np.isnan(grid[:, 1:6]).sum()))

# [0-1] 오일온도 평균을 NumPy 로 구하려면
print("    오일온도가 몇 번째 열인지 손으로 세야 합니다:", first.split(",").index("오일온도"))
print("    np.nanmean(grid[:, 4]) : %.4f" % np.nanmean(grid[:, 4]))
print("    그냥 mean 하면         :", grid[:, 4].mean())
```

- `open(...).readline().strip()` : Pandas 없이 파일 첫 줄을 **글자 그대로** 읽습니다. 파일에 실제로 무엇이 적혀 있는지 볼 때 쓰는 방법입니다(4번 사고를 잡을 때도 씀).
- `grid[:, [0, 6]]` : 0번과 6번 열을 한 번에 고름. `grid[:, 1:6]` : 1~5번 열(6은 빠짐).

**실제 화면**

```text
[0] 03단원 방법으로 오늘 파일을 열면
    파일 첫 줄: 측정시각,압축압력,배출압력,저장압력,오일온도,모터전류,가동상태
    쉼표로 끊은 칸 수: 7
    genfromtxt shape: (200, 7) / dtype float64
    앞 2줄
[[  nan  9.3  -0.02  9.3  51.3   6.04   nan]
 [  nan  8.55 -0.02  8.55 56.8   0.04   nan]]
    nan 개수: 401 / 열별 [200   0   0   0   1   0 200]
    글자 열에서 온 nan: 400 / 진짜 빈 칸: 1

[0-1] 오일온도 평균을 NumPy 로 구하려면
    오일온도가 몇 번째 열인지 손으로 세야 합니다: 4
    np.nanmean(grid[:, 4]) : 63.1819
    그냥 mean 하면         : nan
```

**읽는 법**

- shape `(200, 7)` - 줄 수와 칸 수는 맞습니다.
- nan 이 **401개**. 열별 `[200 0 0 0 1 0 200]` 을 보면 0번(측정시각)과 6번(가동상태)이 통째로 nan. 배열은 자료형이 하나뿐이라 글자를 소수로 못 바꿔 nan 을 넣었습니다.
- 진짜 빈 칸은 4번(오일온도)의 **1개뿐**인데, 가짜 nan 400개와 섞여 구별이 안 됩니다.
- dtype 이 float64 하나 - 7개 열이 모두 같은 자료형입니다.
- 0-1번: `grid[:, 4]` 의 4 는 사람이 센 번호입니다. 파일에 열이 하나 늘면 4 는 다른 열을 가리키고, **오류 없이 엉뚱한 열의 평균**이 나옵니다. 그냥 `mean()` 은 nan(03 단원 함정 ①과 같음).
- 정리하면 NumPy 의 불편 세 가지: 1) 열을 번호로 부름 2) 글자를 못 담음 3) 자료형이 하나뿐. 1번의 `read_csv` 한 줄이 셋을 다 해결합니다.

---

## [1] 같은 파일을 read_csv 한 줄로

**하는 것 / 왜**: 같은 파일을 `pd.read_csv` 로 읽고, 0번의 불편 세 가지가 풀리는지 봅니다.

- 용어: **read_csv** = CSV 파일을 읽어 표로 만들어 주는 함수. Pandas 에서 가장 많이 씀.
- 용어: **df** = DataFrame(Pandas 의 표)의 줄임말. 다른 사람 코드에서 df 가 보이면 "표구나" 하고 읽으면 됩니다.

```python
df = pd.read_csv(COMP, encoding="utf-8-sig")
#  pd.read_csv(...)      "이 CSV 파일을 읽어서 표로 만들어 줘"
#  COMP                  읽을 파일 경로
#  encoding="utf-8-sig"  "한글을 UTF-8 로 읽고, BOM 이 있으면 떼 줘"
#  df = ...              결과를 df 에 담는다
print("    shape:", df.shape)
print("    열 이름:", list(df.columns))
print(df.head(3))
print("    오일온도 평균: %.4f" % df["오일온도"].mean())
print("    가동상태는 글자 그대로 남았나:", df["가동상태"].head(2).tolist())
```

- `df["오일온도"]` : 열을 **이름으로** 부름. 0번의 `grid[:, 4]` 와 같은 열인데 번호를 셀 필요가 없습니다.
- `.tolist()` : Pandas 값을 파이썬 리스트로 바꿔 짧게 찍음. 값은 그대로.
- 주의: 파일이 없으면 FileNotFoundError 가 나지만, 구분자가 틀리면 **오류 없이 잘못된 표**를 줍니다(4번). 그래서 읽자마자 shape 를 봅니다.

**실제 화면**

```text
[1] 같은 파일을 pd.read_csv 로
    shape: (200, 7)
    열 이름: ['측정시각', '압축압력', '배출압력', '저장압력', '오일온도', '모터전류', '가동상태']
    앞 3줄
                  측정시각  압축압력  배출압력  저장압력  오일온도  모터전류 가동상태
0  2020-02-27 06:38:47  9.30 -0.02  9.30  51.3  6.04   가동
1  2020-02-27 07:28:21  8.55 -0.02  8.55  56.8  0.04   정지
2  2020-02-27 08:17:54  8.67 -0.02  8.67  55.7  0.03   정지
    오일온도 평균: 63.1819
    가동상태는 글자 그대로 남았나: ['가동', '정지']
```

**읽는 법 (0번과 비교)**

- **열 이름 7개가 살아 있습니다.** 그래서 `df["오일온도"]` 처럼 이름으로 부르고, 열이 늘어도 코드가 그대로 맞습니다.
- **측정시각과 가동상태가 글자 그대로** 남았습니다. 0번에서 nan 이 된 400칸이 여기 다 있습니다.
- 오일온도 평균 63.1819 는 0번의 `np.nanmean` 과 같은 숫자. Pandas 가 더 정확한 게 아니라, 같은 계산을 **틀리지 않게** 쓰도록 도와줍니다.
- 왼쪽의 `0 1 2` 는 데이터에 없던 숫자로 Pandas 가 붙인 **행 번호표**입니다. 도서관 대출 장부의 왼쪽 줄 번호처럼, 몇 줄만 떼어 와도 따라오는 "그 줄의 이름"입니다.
- 용어: **인덱스(index)** = 행에 붙은 이름표. 아무것도 안 주면 0, 1, 2... '위치'가 아니라 '이름'이라 줄을 골라내도 원래 번호를 달고 다닙니다(05).
- 주의: 인덱스는 파일에 없던 숫자라, 저장할 때 같이 저장되면 열이 하나 늘어납니다(17번).
- 오일온도는 51.3(소수 한 자리), 압축압력은 9.30(두 자리) - Pandas 가 열마다 자릿수를 따로 맞춰 찍기 때문입니다.

---

## [2] 표 전체는 DataFrame, 열 하나는 Series

**하는 것 / 왜**: Pandas 의 두 그릇, 표 전체(DataFrame)와 열 하나(Series)를 구별합니다. 대출 장부 한 장 전체가 DataFrame, '책 이름' 칸만 세로로 베껴 적은 쪽지(왼쪽 줄 번호 포함)가 Series 입니다.

- 용어: **DataFrame** = 가로·세로 칸이 있는 표(엑셀 시트 하나). 2차원 배열 + 열 이름 + 행 이름표.
- 용어: **Series** = 표에서 열 하나만 뽑은 것. 1차원 배열 + 이름표.
- 짝으로 기억: **1차원 배열 ↔ Series · 2차원 배열 ↔ DataFrame.** 가장 큰 차이는 이름이 붙었다는 것이고, DataFrame 은 열마다 자료형이 달라도 됩니다.

```python
print("    df      종류:", type(df).__name__, "/ shape", df.shape, "/ ndim", df.ndim)
oil = df["오일온도"]
print("    오일온도 종류:", type(oil).__name__, "/ shape", oil.shape, "/ ndim", oil.ndim)
print(oil.head(3))
print("    이름(name)   :", oil.name)
print("    인덱스 앞 5개:", oil.index[:5].tolist())

# [2-1] Series 에서 값만 떼면 02단원의 그 배열
print("    oil.to_numpy() 앞 3개:", oil.to_numpy()[:3], "/ 종류", type(oil.to_numpy()).__name__)
print("    dtype:", oil.to_numpy().dtype, "/ shape", oil.to_numpy().shape)
print("    평균이 같나: %.4f / %.4f" % (oil.mean(), np.nanmean(oil.to_numpy())))
```

- `type(x).__name__` : "이게 무슨 종류냐"에서 이름만 꺼냄. 그냥 `type(oil)` 을 찍으면 앞에 경로 글자가 더 붙는데 틀린 게 아닙니다.
- 용어: **to_numpy** = Series·DataFrame 에서 값만 떼어 NumPy 배열로. 이름표는 떨어져 나갑니다. 11-2번에서 다시 씀.

**실제 화면**

```text
[2] 표 전체는 DataFrame, 열 하나는 Series
    df      종류: DataFrame / shape (200, 7) / ndim 2
    오일온도 종류: Series / shape (200,) / ndim 1
    오일온도 앞 3개
0    51.3
1    56.8
2    55.7
Name: 오일온도, dtype: float64
    이름(name)   : 오일온도
    인덱스 앞 5개: [0, 1, 2, 3, 4]

[2-1] Series 에서 값만 떼면 02단원의 그 배열
    oil.to_numpy() 앞 3개: [51.3 56.8 55.7] / 종류 ndarray
    dtype: float64 / shape (200,)
    평균이 같나: 63.1819 / 63.1819
```

**읽는 법**

- df 는 shape `(200, 7)`·ndim 2(200줄 7칸), 오일온도는 shape `(200,)`·ndim 1(200개가 한 줄로).
- `(200,)` 은 쉼표 뒤가 비어 있습니다. 칸 수가 없는 1차원이라는 뜻으로 `(200, 1)` 과 다릅니다. 이 차이가 3번의 주제입니다.
- Series 를 찍으면 값 말고 세 가지가 같이 나옵니다: 왼쪽 `0 1 2` = **인덱스**, `Name: 오일온도` = 어느 열에서 왔는지, `dtype: float64` = 값의 자료형.
- 인덱스가 붙어 있어서 줄을 골라내도 "원래 몇 번째 줄이었나"를 잃지 않습니다. 이상한 줄을 찾을 때 필요합니다.
- 2-1번: `to_numpy()` 를 붙이면 종류가 ndarray 로 바뀌고 Name·인덱스가 사라집니다. 평균은 양쪽 다 63.1819. Pandas 는 NumPy 위에 이름표를 얹은 것이라 필요하면 벗겨서 NumPy 로 넘길 수 있습니다.

---

## [3] 대괄호 한 겹과 두 겹 - 종류가 달라집니다 (함정 ②)

**하는 것 / 왜**: 열을 꺼내는 두 방법 `df["열"]` 과 `df[["열"]]` 이 무엇이 다른지 shape 로 확인합니다. 화면에 찍힌 값은 같아 보여서 헷갈리기 쉽습니다.

```python
oil1 = df[["오일온도"]]
print("    df['오일온도']   ->", type(oil).__name__, " / shape", oil.shape, "/ ndim", oil.ndim)
print("    df[['오일온도']] ->", type(oil1).__name__, "/ shape", oil1.shape, "/ ndim", oil1.ndim)
print(oil.head(3))
print(oil1.head(3))
part = df[["측정시각", "오일온도", "가동상태"]]
print("    열 세 개 ->", type(part).__name__, "/ shape", part.shape)
print("    평균은 양쪽 다 되나: 한 겹 %.4f / 두 겹 %s"
      % (oil.mean(), oil1.mean().round(4).to_dict()))
```

- `oil1.mean()` 은 표의 평균이라 "열 이름: 값" 짝으로 나옵니다. `.to_dict()` 로 `{이름: 값}` 모양으로 찍었습니다.

**실제 화면**

```text
[3] 대괄호 한 겹과 두 겹
    df['오일온도']   -> Series  / shape (200,) / ndim 1
    df[['오일온도']] -> DataFrame / shape (200, 1) / ndim 2
    한 겹 앞 3줄
0    51.3
1    56.8
2    55.7
Name: 오일온도, dtype: float64
    두 겹 앞 3줄
   오일온도
0  51.3
1  56.8
2  55.7
    열 세 개 -> DataFrame / shape (200, 3)
    평균은 양쪽 다 되나: 한 겹 63.1819 / 두 겹 {'오일온도': 63.1819}
```

**읽는 법**

- 눈에 보이는 차이는 **열 이름 위치**뿐: 한 겹은 맨 아래 `Name:`, 두 겹은 머리줄로 올라가 있습니다. 값(51.3 · 56.8 · 55.7)은 똑같습니다.
- 구별법은 **shape**: 한 겹 `(200,)` 1차원 Series / 두 겹 `(200, 1)` 2차원 DataFrame.
- 안쪽 대괄호는 **목록**입니다. 목록에 이름이 하나뿐이어도 목록이라 표가 나옵니다. 기억법: **"이름 하나를 주면 Series, 목록을 주면 DataFrame."**
- 계산(평균·최대·세기)은 한 겹, 열 이름을 붙인 채 표로 저장하거나 넘길 때는 두 겹.

**함정 ②**: 꺼낼 때는 아무 오류도 안 납니다. 한 겹으로 꺼낸 것을 표인 줄 알고 `.columns` 를 부르면 그때 AttributeError 가 나는데, 원인은 몇 줄 위에 있습니다.

```python
x = df["오일온도"];   x.columns   # 틀린 예: AttributeError (Series 에는 columns 가 없음)
x = df[["오일온도"]]; x.columns   # 맞는 예: 표가 필요하면 두 겹
```

헷갈리면 꺼낸 직후 shape 를 한 번 찍으세요.

---

## [4] 구분자가 안 맞으면 오류 없이 (200, 1) 이 됩니다 (함정 ① · 이 파일에서 제일 중요)

**하는 것 / 왜**: 칸을 세미콜론(`;`)으로 나눈 파일을 그냥 읽어 보고, **오류 없이 틀리게** 읽히는 것을 확인한 뒤 `sep` 으로 고칩니다. 소수점을 쉼표로 쓰는 나라에서 엑셀로 CSV 를 저장하면 칸이 세미콜론으로 나뉘는 경우가 많습니다.

```python
semi = pd.read_csv(SEMI, encoding="utf-8-sig")
print("    그냥 읽기 shape:", semi.shape, "  <- 오류는 안 났습니다")
print("    열 개수:", len(semi.columns))
print("     ", repr(semi.columns[0]))          # 열 이름 하나를 repr 로
print("     ", repr(semi.to_numpy()[0, 0]))    # 첫 줄 첫 칸을 repr 로

try:
    semi["압축압력"]
except KeyError as e:
    print("    semi['압축압력'] ->", type(e).__name__, ":", e)

# [4-1] sep=';' 를 주면
semi7 = pd.read_csv(SEMI, encoding="utf-8-sig", sep=";")
print("    sep=';' shape:", semi7.shape)
print("    열 이름:", list(semi7.columns))
print("    쉼표 파일에 sep=';' 를 주면:", pd.read_csv(COMP, encoding="utf-8-sig", sep=";").shape)
print("    쉼표로 읽은 df 와 값까지 같나:", semi7.equals(df))
```

- 용어: **repr** = 보이는 대로가 아니라 있는 그대로(따옴표까지) 보여 주는 함수. "이게 글자 하나구나"를 알 수 있습니다.
- `try / except` : "이 줄에서 오류가 나면 멈추지 말고 except 아래를 실행하라". 여기서는 오류 문구를 보여 주려고 썼습니다. 실제 분석에서 오류를 try 로 덮으면 문제를 놓칩니다.
- 용어: **KeyError** = "그런 이름의 열이 없다". 원인은 대개 오타 · 공백 섞임 · 구분자가 안 맞게 읽힘.
- 용어: **sep** = separator(구분자). "칸을 이 글자로 나눠라". 기본값은 쉼표. `delimiter=";"` 도 같음.
- 용어: **equals** = 두 표가 값까지 같은지 True/False 하나로 답함.

**실제 화면**

```text
[4] 같은 표, 다른 결과 - 구분자가 안 맞으면
    그냥 읽기 shape: (200, 1)   <- 오류는 안 났습니다
    열 개수: 1
    열 이름 하나를 repr 로
      '측정시각;압축압력;배출압력;저장압력;오일온도;모터전류;가동상태'
    첫 줄 첫 칸을 repr 로
      '2020-02-27 06:38:47;9.3;-0.02;9.3;51.3;6.04;가동'
    semi['압축압력'] -> KeyError : '압축압력'

[4-1] sep=';' 를 주면
    sep=';' shape: (200, 7)
    열 이름: ['측정시각', '압축압력', '배출압력', '저장압력', '오일온도', '모터전류', '가동상태']
    쉼표 파일에 sep=';' 를 주면: (200, 1)
    쉼표로 읽은 df 와 값까지 같나: True
```

**읽는 법**

- 오류 메시지가 한 줄도 없이 끝까지 돌았는데 shape 가 **(200, 1)**. 줄 200개는 맞는데 칸이 하나입니다.
- repr 로 찍은 열 이름은 따옴표가 맨 앞과 맨 끝에만 있습니다. 일곱 개가 아니라 **긴 글자 하나**. 쉼표가 없으니 줄 전체를 한 칸으로 읽은 것이고, 문법상 틀린 데가 없어 오류가 안 납니다.
- 그래서 `semi['압축압력']` 은 KeyError. 실제로는 이 KeyError 를 먼저 보고 열 이름 오타만 찾게 됩니다. **원인(read_csv)과 오류가 떨어져 있는 것**이 이 함정입니다.
- `sep=";"` 를 주면 (200, 7), `equals` 가 True 이니 쉼표 파일로 읽은 df 와 값까지 같습니다. 데이터가 아니라 **읽는 방법**이 틀렸던 것.
- 거꾸로 쉼표 파일에 `sep=";"` 를 줘도 오류 없이 (200, 1). 위험한 건 sep 을 안 준 게 아니라 **읽은 뒤 shape 를 안 본 것**입니다.

**함정 ①**

```python
pd.read_csv(SEMI, encoding="utf-8-sig").shape            # 틀린 예: (200, 1), 오류 없음
pd.read_csv(SEMI, encoding="utf-8-sig", sep=";").shape   # 맞는 예: (200, 7)
```

이 사고를 빨리 잡는 순서:
1. `read_csv` 바로 다음 줄에 `df.shape` 를 찍는다
2. 칸 수가 1 이면 구분자를 의심한다(쉼표 · 세미콜론 · 탭 · 공백)
3. `list(df.columns)` 로 열 이름 하나가 길게 뭉쳐 있는지 본다
4. 파일을 텍스트로 열어 첫 줄을 눈으로 본다(0번 방법, 가장 확실)

---

## [5] header 손잡이 - 첫 줄을 이름으로 볼까 값으로 볼까

**하는 것 / 왜**: `read_csv` 는 기본으로 첫 줄을 열 이름으로 읽습니다. `header` 와 `names` 로 이걸 바꿔 봅니다. 장부 맨 윗줄의 칸 이름을 대출 기록 한 건으로 세면, 서른 줄이 서른한 줄이 되고 숫자 칸에 글자가 섞입니다.

- 용어: **header** = "몇 번째 줄이 열 이름이냐". `header=0` 이 기본(첫 줄이 이름), `header=None` 은 "이름 줄이 없으니 첫 줄도 값으로 읽어라".
- 용어: **names** = "열 이름을 내가 줄 테니 이걸로 써라".

```python
raw = pd.read_csv(SMALL, encoding="utf-8-sig", header=None)
print("    header=None shape:", raw.shape, " <- 30 이 아니라 31 입니다")
print("    열 이름:", list(raw.columns))
print(raw.head(2))
print(raw.dtypes.to_string())

# [5-1] names= 로 열 이름을 갈아 끼우면
named = pd.read_csv(SMALL, encoding="utf-8-sig", header=0,
                    names=["시각", "압축", "배출", "저장", "온도", "전류", "상태"])
print("    shape:", named.shape, "/ 열 이름:", list(named.columns))
print(named.head(2))
```

- `.to_string()` : 표를 글자로 바꿔 통째로 찍음. 안 붙이면 줄이 많을 때 가운데를 `...` 로 줄여서 중간을 못 보고 지나칠 수 있습니다.
- `header=0` + `names=` : "첫 줄은 원래 이름 줄이니 값으로 읽지 말고, 이름은 내가 준 걸로". `header=0` 을 빼면 원래 이름 줄이 값으로 들어와 31줄이 되고, 이때도 오류는 안 납니다.

**실제 화면**

```text
[5] header 손잡이 - 첫 줄을 이름으로 볼까 값으로 볼까
    header=None shape: (31, 7)  <- 30 이 아니라 31 입니다
    열 이름: [0, 1, 2, 3, 4, 5, 6]
    앞 2줄
                     0     1      2     3     4     5     6
0                 측정시각  압축압력   배출압력  저장압력  오일온도  모터전류  가동상태
1  2020-02-27 06:38:47   9.3  -0.02   9.3  51.3  6.04    가동
    dtypes
0    str
    ... (1 ~ 6 도 전부 str)

[5-1] names= 로 열 이름을 갈아 끼우면
    shape: (30, 7) / 열 이름: ['시각', '압축', '배출', '저장', '온도', '전류', '상태']
    앞 2줄
                    시각    압축    배출    저장    온도    전류  상태
0  2020-02-27 06:38:47  9.30 -0.02  9.30  51.3  6.04  가동
1  2020-02-27 07:28:21  8.55 -0.02  8.55  56.8  0.04  정지
```

**읽는 법**

- 줄 수가 **31**. 파일 첫 줄('측정시각,압축압력,...')도 값으로 읽혀 0번 줄이 됐습니다.
- 열 이름이 숫자 **0~6**. 이름을 안 받았으니 번호가 붙었고, `df[4]` 처럼 번호로 불러야 해서 0번의 불편이 돌아옵니다.
- dtypes 가 일곱 열 모두 **str**. 각 열 0번 값이 글자라서입니다. **한 열에 글자가 하나라도 섞이면 그 열 전체가 글자**가 되어 9.3 도 '9.3' 이라는 글자, 평균을 못 냅니다. (NumPy loadtxt 는 이때 오류를 내지만 Pandas 는 오류 없이 글자로 만듭니다.)
- 5-1번 `names=` 는 줄 수 30, 열 이름이 내가 준 7개로.
- 주의: names 는 열 수와 개수를 맞추세요. 모자라면 오류 없이 앞쪽 열이 인덱스로 빠집니다. 준 뒤 `list(df.columns)` 로 확인.
- 쓰는 자리: 열 이름이 없는 센서 로그 파일, 또는 `df["배럴 온도(1)"]` 처럼 이름이 부르기 불편할 때. (용어: **로그** = 기계가 시간 순서대로 남긴 기록.)

---

## [6] index_col · usecols · nrows - 필요한 것만, 필요한 만큼

**하는 것 / 왜**: read_csv 의 손잡이 셋을 하나씩 써 봅니다. 필요한 열만, 필요한 줄만 읽고, 줄마다 다른 값을 가진 열은 행 이름표로 씁니다.

- 용어: **index_col** = "이 열을 행 이름표(인덱스)로 써라".
- 용어: **usecols** = "이 열들만 읽어라"(use columns).
- 용어: **nrows** = "앞에서 몇 줄만 읽어라"(number of rows).

```python
bytime = pd.read_csv(COMP, encoding="utf-8-sig", index_col="측정시각")
print("    index_col 지정 shape:", bytime.shape, " <- 7 이 아니라 6 입니다")
print("    인덱스 이름:", bytime.index.name)
print("    인덱스 앞 2개:", bytime.index[:2].tolist())
print(bytime.head(2))

# [6-1] usecols 와 nrows
picked = pd.read_csv(COMP, encoding="utf-8-sig", usecols=["측정시각", "오일온도", "가동상태"])
print("    usecols 3개 shape:", picked.shape, "/", list(picked.columns))
top5 = pd.read_csv(COMP, encoding="utf-8-sig", nrows=5)
print("    nrows=5 shape:", top5.shape, "/ 열 수는 그대로", top5.shape[1])
print("    usecols + nrows 같이:",
      pd.read_csv(COMP, encoding="utf-8-sig", usecols=["오일온도"], nrows=3).shape)
```

**실제 화면**

```text
[6] 필요한 것만, 필요한 만큼 - index_col · usecols · nrows
    index_col 지정 shape: (200, 6)  <- 7 이 아니라 6 입니다
    인덱스 이름: 측정시각
    인덱스 앞 2개: ['2020-02-27 06:38:47', '2020-02-27 07:28:21']
    앞 2줄
                     압축압력  배출압력  저장압력  오일온도  모터전류 가동상태
측정시각
2020-02-27 06:38:47  9.30 -0.02  9.30  51.3  6.04   가동
2020-02-27 07:28:21  8.55 -0.02  8.55  56.8  0.04   정지

[6-1] usecols 와 nrows
    usecols 3개 shape: (200, 3) / ['측정시각', '오일온도', '가동상태']
    nrows=5 shape: (5, 7) / 열 수는 그대로 7
    usecols + nrows 같이: (3, 1)
```

**읽는 법**

- index_col 쪽 shape **(200, 6)**. 측정시각이 열에서 빠져 행 이름표로 옮겨 갔습니다. 사라진 게 아니라 자리를 옮긴 것.
- 앞 2줄을 보면 `0 1` 자리에 날짜가 있고, 그 위에 '측정시각' 이라는 인덱스 이름이 붙었습니다. 기본 인덱스(0,1,2)는 이름이 없습니다(이 이름은 17번 index_label 에서 다시 나옴).
- 주의: index_col 을 쓰면 **shape 의 열 수가 하나 줍니다.** 실습 ① 에서 3열을 골랐는데 (200, 2) 가 나오는 이유.
- index_col 은 그 열이 **줄마다 다른 값**일 때 씁니다. 측정시각 200개는 모두 다르니(14번에서 확인) "3번 줄" 대신 "2020-02-27 09:07:27 줄" 처럼 부를 수 있습니다.
- usecols 3개 → (200, 3), nrows=5 → (5, 7), 같이 주면 (3, 1). 손잡이는 같이 쓸 수 있습니다.
- usecols 는 번호(0, 4, 6)로 줘도 되지만 이름이 열이 늘어도 안 틀립니다. 수백만 줄 로그는 nrows 로 앞부분만 보고, usecols 로 필요한 열만 읽어 메모리·시간을 아낍니다.

---

## [7] na_values 와 dtype - 읽는 순간에 정하는 두 가지 (함정 ③)

**하는 것 / 왜**: 읽는 순간에 정하는 손잡이 둘을 써 봅니다. 어떤 값을 빈 칸으로 볼지(`na_values`), 열을 어떤 자료형으로 읽을지(`dtype`). 날씨 기록장에서 "고장 난 날은 -999" 라고 약속했다면 그 -999 는 온도가 아니라 "못 쟀다"입니다. 반 번호(1반+2반≠3반)처럼 숫자로 적지만 계산하지 않는 칸은 글자로 읽는 게 맞습니다.

- 용어: **na_values** = "이 값은 빈 칸으로 취급해라". NA = Not Available.
- 용어: **dtype** = 열에 담긴 값의 자료형. int64(정수), float64(소수), str(글자). `dtype={"열이름": "자료형"}` 으로 지정.
- 용어: **isna** = 칸마다 "비었나?"를 True/False 로 표시한 표를 만듦.

```python
stopped = pd.read_csv(SMALL, encoding="utf-8-sig", na_values={"가동상태": ["정지"]})
print(stopped.isna().sum().to_string())
print("    na_values 뒤 표 전체 빈 칸:", int(stopped.isna().sum().sum()), "개")
print("    원래 표의 빈 칸:", int(pd.read_csv(SMALL, encoding="utf-8-sig").isna().sum().sum()), "개")

# [7-1] dtype 으로 숫자 열을 글자로 읽으면
astext = pd.read_csv(SMALL, encoding="utf-8-sig", dtype={"압축압력": "str"})
print(astext.dtypes.to_string())
print(astext["압축압력"].head(2))
try:
    astext["압축압력"].mean()
except TypeError as e:
    print("    .mean() ->", type(e).__name__, ":", e)
print("    .sum() 은 되나:", repr(astext["압축압력"].head(2).sum()))
print("    제대로 읽은 쪽의 .sum(): %.2f"
      % pd.read_csv(SMALL, encoding="utf-8-sig")["압축압력"].head(2).sum())
```

`int(df.isna().sum().sum())` 을 한 겹씩 읽기:

| 단계 | 하는 일 |
|---|---|
| `.isna()` | 칸마다 비었나? → True/False 표 |
| `.sum()` | True 를 1로 세어 **열별 개수**(숫자 7개) |
| `.sum()` | 그 7개를 또 더해 **표 전체 개수**(숫자 1개) |
| `int(...)` | 파이썬 정수로 |

- 용어: **TypeError** = "이 자료형으로는 그 계산을 못 한다".

**실제 화면**

```text
[7] na_values 와 dtype - 읽는 순간에 정하는 두 가지
    na_values 로 '정지' 를 빈 칸 처리한 뒤 열별 빈 칸
측정시각     0
압축압력/배출압력/저장압력  0    (세 줄 다 0)
오일온도     1
모터전류     0
가동상태    21
    na_values 뒤 표 전체 빈 칸: 22 개
    원래 표의 빈 칸: 1 개

[7-1] dtype 으로 숫자 열을 글자로 읽으면
    dtypes
측정시각        str
압축압력        str
배출압력~모터전류  float64   (네 줄 다 float64)
가동상태        str
    앞 2개
0     9.3
1    8.55
Name: 압축압력, dtype: str
    .mean() -> TypeError : Cannot perform reduction 'mean' with string dtype
    .sum() 은 되나: '9.38.55'
    제대로 읽은 쪽의 .sum(): 17.85
```

**읽는 법**

- na_values: '정지'를 빈 칸으로 보라고 해서 정지 21줄이 전부 빈 칸 → 빈 칸이 1개에서 **22개**로.
- 주의: '정지'는 못 구한 값이 아니라 기록된 사실이라 **이 사용은 틀린 예**입니다. na_values 는 999 · -999 처럼 "못 쟀을 때 넣는 약속된 숫자"를 바꿀 때 씁니다. 안 바꾸면 999도가 평균에 섞입니다(07 단원).
- dtype: 압축압력만 str 로 바뀌었습니다. 값은 `9.3`, `8.55` 로 숫자처럼 보이고 맨 아래 `dtype: str` 만 다릅니다.
- `.mean()` 은 TypeError 로 멈춥니다. 그런데 `.sum()` 은 오류 없이 **'9.38.55'** - 9.3 과 8.55 를 글자로 **이어 붙인** 것. 제대로 읽으면 17.85.
- 글자끼리 + 는 이어 붙이기('가'+'나'='가나')라 sum 은 되고, mean 은 개수로 나눠야 해서 안 됩니다. **오류로 멈춘 mean 쪽이 오히려 안전**합니다.

**함정 ③**

```python
t = pd.read_csv(SMALL, encoding="utf-8-sig", dtype={"압축압력": "str"})
t["압축압력"].head(2).sum()      # 틀린 예: '9.38.55' (오류 없음)
pd.read_csv(SMALL, encoding="utf-8-sig")["압축압력"].head(2).sum()   # 맞는 예: 17.85
```

- dtype 손잡이는 원래 반대로 씁니다. 설비번호 '007' 을 그냥 읽으면 7 이 되어 앞의 0 이 사라지므로 `dtype={"설비번호": "str"}` 로 글자로 지킵니다.
- 판별 기준: **"이 열로 덧셈을 할 일이 있나?"** 없으면 글자. (15번에서 다시 씀. 이 파일 CSV 에는 그런 열이 없어 일부러 압축압력을 글자로 읽어 보인 것.)

---

## [8] 구조를 보는 네 가지 - shape · columns · index · dtypes

**하는 것 / 왜**: 읽은 표의 뼈대를 네 가지로 확인합니다. 넷은 표의 서로 다른 곳을 가리킵니다.

| 속성 | 가리키는 곳 |
|---|---|
| `shape` | 표의 크기(몇 줄 몇 칸) |
| `columns` | 위쪽 머리줄(열 이름들) |
| `index` | 왼쪽 이름표(행 이름들) |
| `dtypes` | 열마다의 자료형 |

주의: 넷 다 **괄호가 없습니다.** `df.shape()` 라고 쓰면 TypeError. 괄호 없는 것은 "이미 들고 있는 것"(속성), 괄호 있는 것은 "일을 시키는 것"(함수, 예: `info()` · `describe()`). **"들고 있는 건 괄호 없이, 시키는 건 괄호 붙여서."**

```python
print("    shape   :", df.shape, " 행", df.shape[0], "· 열", df.shape[1])
print("    len(df) :", len(df), " <- 행 수만 줍니다")
print("    columns :", list(df.columns))
print("    열 개수 :", len(df.columns))
print("    index   :", df.index)
print("    앞 3 / 뒤 3:", df.index[:3].tolist(), "/", df.index[-3:].tolist())
print(df.dtypes.to_string())
print("    dtype 별 열 수:", df.dtypes.astype("str").value_counts().to_dict())
print("    한 열의 dtype 만:", df.dtypes["오일온도"], "/", df.dtypes["가동상태"])
```

- `df.shape[0]` = 행 수, `df.shape[1]` = 열 수.
- 용어: **len** = 길이. 표에 쓰면 **행 수만**. `len(df.columns)` 는 열 수.
- `list(df.columns)` : 그냥 찍으면 `Index(...)` 그릇이 찍히는데 list 로 감싸면 짧게 찍힘.
- `df.dtypes.astype("str").value_counts().to_dict()` : 자료형 이름을 글자로 바꿔 → 같은 것끼리 세고 → 사전으로 한 줄.

**실제 화면**

```text
[8] 구조를 보는 네 가지 - shape · columns · index · dtypes
    shape   : (200, 7)  행 200 · 열 7
    len(df) : 200  <- 행 수만 줍니다
    columns : ['측정시각', '압축압력', '배출압력', '저장압력', '오일온도', '모터전류', '가동상태']
    열 개수 : 7
    index   : RangeIndex(start=0, stop=200, step=1)
    앞 3 / 뒤 3: [0, 1, 2] / [197, 198, 199]
    dtypes
측정시각        str
압축압력    float64
배출압력~모터전류  float64   (네 줄 다 float64)
가동상태        str
    dtype 별 열 수: {'float64': 5, 'str': 2}
    한 열의 dtype 만: float64 / str
```

**읽는 법**

- `shape (200, 7)` 은 두 칸짜리 묶음. `len(df)` 200 은 **행 수**지 열 수가 아닙니다.
- `columns` 에 없는 이름을 `df[...]` 에 넣으면 KeyError(4번).
- 용어: **RangeIndex** = "0부터 1씩 늘어나는 번호표" 규칙만 저장한 인덱스(start · stop · step 세 숫자). `stop=200` 인데 마지막은 199 - 슬라이싱처럼 "200 앞까지". 6번처럼 index_col 을 주면 날짜 200개를 실제로 들고 있어 RangeIndex 가 아닙니다.
- dtypes: 숫자 다섯 열(압력 셋·온도·전류)은 소수점이 있어 float64, 글자 둘은 str. 15번의 0/1 파일은 int64(정수)로 나옵니다. 64 는 한 칸에 64비트를 쓴다는 꼬리표.
- 왜 매번 보나: shape 로 (200, 1) 사고를 거르고, columns 로 부를 이름을 확인하고(KeyError 예방), dtypes 로 "이 열로 계산이 되나"를 봅니다. 안 보면 7번의 '9.38.55' 같은 일이 생깁니다.

---

## [9] info() 가 알려 주는 분모 - 200 이 아닌 199 (함정 ④)

**하는 것 / 왜**: `info()` 로 8번의 네 가지를 한 화면에 보고, 열마다 값이 든 칸 수(Non-Null Count)를 확인합니다. 지금까지 찍은 화면에는 없던 **빈 칸**이 여기서 드러납니다.

- 용어: **info** = 표의 구조를 한 화면에 요약해 찍는 함수.
- 주의: `info()` 는 **print 로 감싸지 않습니다.** 스스로 찍고 돌려주는 값이 없어서 `print(df.info())` 라고 쓰면 끝에 `None` 이 한 줄 더 붙습니다.
- 용어: **count** = 값이 든 칸의 개수. 빈 칸은 세지 않아서 `len(df)` 와 다를 수 있고, 그 차이가 빈 칸 수.

```python
df.info()

# [9-1] Non-Null Count 를 숫자로 다시
print("    오일온도 값 있는 칸:", int(df["오일온도"].count()), "/ 행 수", len(df))
print("    차이:", len(df) - int(df["오일온도"].count()), "칸이 빈 칸")
print("    표 전체 빈 칸:", int(df.isna().sum().sum()), "개")
print(df.isna().sum().to_string())
print("    작은 표(30행)의 빈 칸:",
      int(pd.read_csv(SMALL, encoding="utf-8-sig").isna().sum().sum()), "개")
```

**실제 화면**

```text
[9] info() - 네 가지를 한 화면에, 그리고 분모를 알려 준다
<class 'pandas.DataFrame'>
RangeIndex: 200 entries, 0 to 199
Data columns (total 7 columns):
 #   Column  Non-Null Count  Dtype
---  ------  --------------  -----
 0   측정시각    200 non-null    str
 1   압축압력    200 non-null    float64
 2   배출압력    200 non-null    float64
 3   저장압력    200 non-null    float64
 4   오일온도    199 non-null    float64
 5   모터전류    200 non-null    float64
 6   가동상태    200 non-null    str
dtypes: float64(5), str(2)
memory usage: 11.1 KB

[9-1] Non-Null Count 를 숫자로 다시
    오일온도 값 있는 칸: 199 / 행 수 200
    차이: 1 칸이 빈 칸
    표 전체 빈 칸: 1 개
    열별 빈 칸
측정시각    0
압축압력/배출압력/저장압력  0   (세 줄 다 0)
오일온도    1
모터전류    0
가동상태    0
    작은 표(30행)의 빈 칸: 1 개
```

**읽는 법**

- 세 부분으로 읽기: **위 두 줄** = 크기(200 entries = 200줄, total 7 columns = 7칸) / **가운데 표** = 열마다 번호·이름·값 있는 칸 수·자료형 / **아래 두 줄** = 자료형별 열 수와 메모리 사용량.
- 용어: **Non-Null Count** = 비어 있지 않은 칸 수. '200 non-null' = 값이 든 칸이 200개.
- Non-Null 칸을 위에서 아래로 짚으면 200·200·200·200·**199**·200·200. 오일온도만 199 → 200 − 199 = **빈 칸 1개**. 1번부터 써 온 df 인데 지금까지 shape·head·평균·dtypes 어디에도 안 보였습니다. **빈 칸은 스스로 알려 주지 않으니 info() 를 매번 찍습니다.**
- 9-1번이 같은 1개를 숫자로 확인. 작은 표에도 같은 자리(4번째 줄)에 1개 - 작은 표가 큰 표의 앞 30줄이라서.
- 용어: **memory usage** = 메모리 사용량. 11.1 KB 는 아주 작음. 커지면 6번의 usecols·nrows 로.
- 용어: **분모** = 나눗셈의 아래 수("무엇으로 나눴나"). 오일온도 평균 63.1819 는 **199개로 나눈** 평균입니다. Pandas 는 빈 칸을 말없이 빼고 계산합니다(03 단원 nanmean 과 같음).

**함정 ④**

```python
df["오일온도"].mean()   # 틀린 예(보고): "평균 63.18" - 200개인 줄 알지만 실제 199개로 나눈 값
df.info()              # 맞는 예: Non-Null Count 로 분모를 확인하고
                       # "오일온도 평균 63.2도(199/200 관측)" 처럼 분모를 같이 적는다
```

---

## [10] head() 와 tail() - 그리고 head() 로 빈 칸을 세면 안 되는 이유

**하는 것 / 왜**: 200줄을 다 찍으면 화면이 넘치니 앞뒤 몇 줄로 표의 생김새만 확인합니다. 책의 앞 몇 장을 넘겨 보면 글씨·말투는 알지만, 중간에 빠진 쪽이 있는지는 끝까지 봐야 압니다. 그건 info() 의 일입니다.

- 용어: **head** = 앞에서 몇 줄(기본 5). **tail** = 뒤에서 몇 줄(기본 5).

```python
small = pd.read_csv(SMALL, encoding="utf-8-sig")
print("    small.head() 기본 줄 수:", len(small.head()), "/ head(3):", len(small.head(3)))
print(small.head())
print(small.tail(3))

# [10-1] head() 로 빈 칸을 세면 안 되는 이유
print("    df.head(3) 안의 빈 칸:", int(df.head(3).isna().sum().sum()), "개")
print("    df.head(4) 안의 빈 칸:", int(df.head(4).isna().sum().sum()), "개")
print("    df.tail()  안의 빈 칸:", int(df.tail().isna().sum().sum()), "개")
print("    표 전체의 빈 칸      :", int(df.isna().sum().sum()), "개")
```

- `df.head(3)` 이 돌려준 것도 표라서 뒤에 `.isna().sum().sum()` 을 이어 붙일 수 있습니다.

**실제 화면**

```text
[10] head() 와 tail()
    small.head() 기본 줄 수: 5 / head(3): 3
    앞 5줄
                  측정시각  압축압력  배출압력  저장압력  오일온도  모터전류 가동상태
0  2020-02-27 06:38:47  9.30 -0.02  9.30  51.3  6.04   가동
1  2020-02-27 07:28:21  8.55 -0.02  8.55  56.8  0.04   정지
2  2020-02-27 08:17:54  8.67 -0.02  8.67  55.7  0.03   정지
3  2020-02-27 09:07:27  9.76 -0.02  9.76   NaN  3.81   가동
4  2020-02-27 09:57:01  8.49 -0.02  8.49  55.3  0.04   정지
    뒤 3줄
                   측정시각  압축압력  배출압력  저장압력  오일온도  모터전류 가동상태
27  2020-02-28 05:38:37  8.42 -0.02  8.42  51.8  0.04   정지
28  2020-02-28 06:28:10  8.62 -0.02  8.62  53.7  0.04   정지
29  2020-02-28 07:17:45  8.75 -0.02  8.75  54.6  0.04   정지

[10-1] head() 로 빈 칸을 세면 안 되는 이유
    df.head(3) 안의 빈 칸: 0 개
    df.head(4) 안의 빈 칸: 1 개
    df.tail()  안의 빈 칸: 0 개
    표 전체의 빈 칸      : 1 개
```

**읽는 법**

- 앞 5줄의 3번 줄 오일온도가 **NaN**. 9번에서 info() 가 199 로 알려 준 그 빈 칸입니다.
- 용어: **NaN** = Not a Number. Pandas 의 빈 칸 표시. 0 이 아니라 '값을 모른다'.
- 뒤 3줄 인덱스는 27·28·29 - tail() 은 원래 번호를 달고 옵니다. 마지막이 29 이니 30줄, shape 와 검산 가능.
- 10-1번이 핵심: head(3) **0개** · head(4) **1개** · tail() **0개** · 전체 **1개**. head(3) 이나 tail() 만 봤다면 "빈 칸 없음"이라고 잘못 말했을 겁니다. head() 에 걸린 건 빈 칸이 우연히 4번째 줄에 있어서였습니다.
- head/tail 로 확인할 것 넷: (1) 열 이름이 생각한 이름인가(구분자 사고도 여기서 보임) (2) 값의 크기(압력이 9 근처인가 9000 근처인가) (3) 값의 모양(날짜가 2020-02-27 인가 27/02/2020 인가) (4) 앞과 뒤가 같은 성격인가.
- 주의: 맨 아래 '합계' 줄이 붙은 채 엑셀에서 저장된 CSV 가 있습니다. 섞이면 오류 없이 평균이 거의 두 배. tail() 로 확인하고, 있으면 `read_csv(..., skipfooter=1, engine="python")` 으로 빼고 읽습니다.

> 기억할 문장: **"head 는 생김새, info 는 빈 칸."**

---

## 실습 ① 세미콜론 파일을 제대로 읽고 뼈대 보기

**문제** (0~10번에서 배운 것만, 통계는 아직 안 냄)

1. 세미콜론 파일을 손잡이 셋을 한 번에 줘서 읽기: 구분자 `;`, 열은 측정시각·오일온도·가동상태만, 측정시각은 인덱스로. shape 와 ndim 찍기.
2. 열 이름 목록과 인덱스 이름
3. dtypes
4. info()
5. 앞 2줄과 뒤 2줄
6. 표의 빈 칸 개수와 오일온도의 값 있는 칸 개수
7. 검산 - 쉼표 파일에서 같은 세 열을 같은 방법으로 읽어 두 표가 값까지 같은지

힌트: ① 손잡이는 쉼표로 이어 한 번에(4·6번), (200, 3) 이 아닌 이유는 6번 / ④ print 로 감싸지 않는 함수 / ⑦ 4번의 `equals`.

**풀이 코드**

```python
fixed = pd.read_csv(SEMI, encoding="utf-8-sig", sep=";",
                    usecols=["측정시각", "오일온도", "가동상태"],
                    index_col="측정시각")                                    # ①
print("    ① shape", fixed.shape, "/ ndim", fixed.ndim)
print("    ② 열 이름", list(fixed.columns), "/ 인덱스 이름", fixed.index.name)  # ②
print(fixed.dtypes.to_string())                                             # ③
fixed.info()                                                                # ④
print(fixed.head(2)); print(fixed.tail(2))                                  # ⑤
print("    ⑥ 빈 칸", int(fixed.isna().sum().sum()), "개 / 값 있는 칸",
      int(fixed["오일온도"].count()), "개")                                   # ⑥
print("    ⑦ 쉼표 파일의 같은 세 열과 값이 같나:",
      fixed.equals(pd.read_csv(COMP, encoding="utf-8-sig",
                               usecols=["측정시각", "오일온도", "가동상태"],
                               index_col="측정시각")))                        # ⑦
```

**실제 화면**

```text
[실습 ①] 세미콜론 파일을 제대로 읽고 뼈대 보기
    ① shape (200, 2) / ndim 2
    ② 열 이름 ['오일온도', '가동상태'] / 인덱스 이름 측정시각
    ③ dtypes
오일온도    float64
가동상태        str
    ④ info()
<class 'pandas.DataFrame'>
Index: 200 entries, 2020-02-27 06:38:47 to 2020-03-06 18:21:13
Data columns (total 2 columns):
 #   Column  Non-Null Count  Dtype
---  ------  --------------  -----
 0   오일온도    199 non-null    float64
 1   가동상태    200 non-null    str
dtypes: float64(1), str(1)
memory usage: 4.7+ KB
    ⑤ 앞 2줄
                     오일온도 가동상태
측정시각
2020-02-27 06:38:47  51.3   가동
2020-02-27 07:28:21  56.8   정지
       뒤 2줄
                     오일온도 가동상태
측정시각
2020-03-06 17:31:39  72.5   가동
2020-03-06 18:21:13  71.7   가동
    ⑥ 빈 칸 1 개 / 값 있는 칸 199 개
    ⑦ 쉼표 파일의 같은 세 열과 값이 같나: True
```

**포인트**

- ① **(200, 2)**: 세 열을 골랐지만 측정시각이 index_col 로 가서 행 이름표가 됐습니다. ②의 인덱스 이름에 측정시각이 있습니다.
- ④ info() 맨 위가 9번과 다릅니다: `RangeIndex: 200 entries, 0 to 199` → `Index: 200 entries, 2020-02-27 06:38:47 to 2020-03-06 18:21:13`. 이름표가 날짜 글자라 RangeIndex(규칙만 기억) 대신 값을 다 들고 있는 Index.
- memory usage 4.7+ KB 가 11.1 KB 보다 작은 건 열이 7개→2개라서. `+` 는 "글자 값까지 다 세면 조금 더"라는 표시.
- ⑥ 빈 칸 1개가 세미콜론 파일에도 똑같이 있음 - 같은 데이터.
- ⑦ **True 가 결론**: 4번의 (200, 1) 은 파일이 깨진 게 아니라 sep 이 틀렸던 것. 파일이 이상해 보이면 다시 받기 전에 sep 부터 바꿔 읽어 보세요. 눈으로 비교하지 말고 equals 로 검산.
- 더 해 볼 것: `usecols=["측정시각", "오일온도"]` + `index_col="측정시각"` 이면 shape 가 (200, 1) - 4번 사고와 숫자가 같습니다. 그러니 shape 만 보지 말고 columns 도 보세요. 이름 하나가 길게 뭉쳐 있으면 구분자 문제, 짧고 멀쩡하면 내가 그만큼 골라 읽은 것.

---

## [11] describe() 가 주는 여덟 줄을 한 줄씩 읽기

**하는 것 / 왜**: 02 단원에서 mean·std·min·max 를 하나씩 구했는데, `describe()` 는 그걸 한 번에 주고 사분위수 세 줄을 더 줍니다. info() 는 **뼈대**(줄 수·빈 칸·자료형), describe() 는 **숫자의 크기**(평균·흩어짐·최소·최대)를 봅니다. 둘 다 알려 주는 건 count 뿐.

- 용어: **describe** = 숫자 열마다 여덟 줄: count(값 있는 칸 수) / mean(평균) / std(표준편차) / min / 25% · 50% · 75%(사분위수) / max.
- 용어: **사분위수(quartile)** = 값을 작은 순으로 세워 네 토막으로 나눈 경계값. 25% = 아래서 4분의 1 자리, 50% = 딱 가운데(**중앙값, median**), 75% = 4분의 3 자리. 08 단원(이상치)에서 다시 씀.
- 용어: **quantile** = 작은 순으로 세웠을 때 그 비율 자리의 값. `quantile(0.25)` = describe 의 25% 줄.

```python
print(df.describe().round(2).to_string())   # .round(2): 소수 둘째 자리. df 자체는 안 바뀜

# [11-1] 오일온도 한 열만, 그리고 여덟 줄 손검산
print(df["오일온도"].describe().to_string())
print("      count :", int(df["오일온도"].count()))
print("      mean  : %.4f" % df["오일온도"].mean())
print("      std   : %.4f" % df["오일온도"].std())
print("      min   : %.1f" % df["오일온도"].min())
print("      25%%   : %.1f" % df["오일온도"].quantile(0.25))
print("      50%%   : %.1f" % df["오일온도"].median())
print("      75%%   : %.1f" % df["오일온도"].quantile(0.75))
print("      max   : %.1f" % df["오일온도"].max())
print("    평균 - 가운데 값: %.2f  <- 거의 같습니다"
      % (df["오일온도"].mean() - df["오일온도"].median()))
```

- `"25%%"` : % 서식 안에서 % 글자 자체를 찍으려면 두 번 적습니다.

**실제 화면**

```text
[11] describe() - 한 줄로 여덟 가지
         압축압력    배출압력    저장압력    오일온도    모터전류
count  200.00  200.00  200.00  199.00  200.00
mean     9.17   -0.02    9.17   63.18    2.06
std      0.58    0.05    0.58    6.25    2.20
min      8.13   -0.03    8.13   50.10    0.03
25%      8.70   -0.02    8.70   58.10    0.04
50%      9.18   -0.02    9.18   62.90    0.04
75%      9.66   -0.02    9.66   68.10    3.81
max     10.22    0.60   10.22   75.00    6.19

[11-1] 오일온도 한 열만, 그리고 여덟 줄 손검산
count    199.000000
mean      63.181910
std        6.249822
min       50.100000
25%       58.100000
50%       62.900000
75%       68.100000
max       75.000000
      count : 199
      mean  : 63.1819
      std   : 6.2498
      min   : 50.1
      25%   : 58.1
      50%   : 62.9
      75%   : 68.1
      max   : 75.0
    평균 - 가운데 값: 0.28  <- 거의 같습니다
```

**읽는 법 (오일온도 칸을 세로로)**

| 줄 | 값 | 뜻 |
|---|---|---|
| count | 199.00 | 값 있는 칸 수. 행 수(200)가 아님. 아래 일곱 줄은 전부 이 199개로 계산 |
| mean | 63.18 | 평균 |
| std | 6.25 | 표준편차. 값들이 평균에서 대략 얼마나 떨어져 있나 |
| min | 50.10 | 가장 낮은 오일온도 |
| 25% | 58.10 | 아래서 4분의 1 자리(199개 중 50번째쯤) |
| 50% | 62.90 | 딱 가운데 값 |
| 75% | 68.10 | 아래서 4분의 3 자리 |
| max | 75.00 | 가장 높은 오일온도 |

- 7열 표인데 숫자 5열만 나왔습니다. 이유는 12번.
- 평균(63.18)과 가운데 값(62.90)의 차이 **0.28** - 가깝습니다. 평균은 튀는 값에 끌려가고 가운데 값은 안 끌려가니, 둘이 가까우면 **한쪽으로 치우치지 않았다**는 뜻. 13번에서 이 비교를 다시 씁니다.
- 주의: 75.0도가 정상인지는 파일에 없습니다. 최댓값이라고 정상인 것도 아닙니다(설비 매뉴얼 같은 현장 정보가 필요).
- 11-1번: describe 의 여덟 줄을 따로 구해도 같은 값. 한 줄만 필요하면 그 함수(`.mean()` 등)만 쓰면 됩니다.

### 11-2번: 표준편차 분모 - NumPy 는 N, Pandas 는 N-1 (03 파일에서 미룬 것)

```python
print("    pandas std()        : %.4f  (분모 N-1)" % df["오일온도"].std())
print("    pandas std(ddof=0)  : %.4f  (분모 N)" % df["오일온도"].std(ddof=0))
print("    NumPy np.nanstd     : %.4f  (분모 N)" % np.nanstd(df["오일온도"].to_numpy()))
```

- 용어: **ddof** = delta degrees of freedom. 표준편차를 낼 때 "분모에서 몇을 뺄까"를 정하는 손잡이.

```text
[11-2] 03단원이 예고한 그 자리 - 표준편차의 분모
    pandas std()        : 6.2498  (분모 N-1)
    pandas std(ddof=0)  : 6.2341  (분모 N)
    NumPy np.nanstd     : 6.2341  (분모 N)
```

- pandas `std()` 6.2498 = 분모 N-1 = **198**, `std(ddof=0)` 6.2341 = 분모 N = **199**, NumPy `nanstd` 6.2341 = pandas ddof=0 과 같음.
- **기본값이 다릅니다: Pandas 는 N-1, NumPy 는 N.** 둘 다 틀린 게 아닙니다. 03 단원은 전부 N, 이 단원부터는 Pandas 기본 N-1.
- 주의: 표준편차를 보고할 때 어느 도구로 쟀는지 적으세요. 여기선 6.25 vs 6.23 으로 작지만 데이터가 적을수록(10개쯤) 차이가 커집니다.
- 더 알아보기: 199개는 전체가 아니라 일부(표본)라서, 전체의 흩어짐을 짐작할 땐 분모를 1 줄이는 게 더 맞다는 통계 이론이 있습니다.

---

## [12] describe() 가 조용히 뺀 열 (함정 ⑤)

**하는 것 / 왜**: 7열 표를 describe() 했는데 왜 5열만 나왔는지 찾고, 빠진 열까지 보는 법을 익힙니다. "요약해 와" 했더니 글자 칸 두 개를 말없이 빼고 온 셈이라, 뺀 걸 모르면 다 봤다고 착각합니다.

```python
print("    표의 열 수:", df.shape[1], "/ describe() 가 보여 준 열 수:", df.describe().shape[1])
print("    빠진 열:", [c for c in df.columns if c not in df.describe().columns])

# [12-1] include='all' 로 다시
print(df.describe(include="all").to_string())

# [12-2] 글자 열만 describe()
print(df[["측정시각", "가동상태"]].describe().to_string())
```

- "빠진 열" 줄은 **리스트 컴프리헨션**: 열 이름 7개를 하나씩 c 로 꺼내(`for c in df.columns`), describe 결과에 없는 것만 남겨(`if c not in ...`), 리스트로 모읍니다. 손으로 적지 않고 코드로 찾으면 열이 늘어도 맞습니다.
- 용어: **include="all"** = 글자 열까지 모든 열을 보여 달라.

**실제 화면**

```text
[12] describe() 가 조용히 뺀 열
    표의 열 수: 7 / describe() 가 보여 준 열 수: 5
    빠진 열: ['측정시각', '가동상태']

[12-1] include='all' 로 다시
                       측정시각        압축압력        배출압력        저장압력        오일온도        모터전류 가동상태
count                   200  200.000000  200.000000  200.000000  199.000000  200.000000  200
unique                  200         NaN         NaN         NaN         NaN         NaN    2
top     2020-02-27 06:38:47         NaN         NaN         NaN         NaN         NaN   정지
freq                      1         NaN         NaN         NaN         NaN         NaN  104
mean                    NaN    9.172200   -0.016950    9.171400   63.181910    2.060850  NaN
std                     NaN    0.583699    0.047173    0.582497    6.249822    2.196505  NaN
min                     NaN    8.130000   -0.030000    8.130000   50.100000    0.030000  NaN
25%                     NaN    8.700000   -0.020000    8.697500   58.100000    0.040000  NaN
50%                     NaN    9.175000   -0.020000    9.175000   62.900000    0.040000  NaN
75%                     NaN    9.665000   -0.020000    9.655000   68.100000    3.812500  NaN
max                     NaN   10.220000    0.600000   10.220000   75.000000    6.190000  NaN

[12-2] 글자 열만 describe()
                       측정시각 가동상태
count                   200  200
unique                  200    2
top     2020-02-27 06:38:47   정지
freq                      1  104
```

**읽는 법**

- 7 과 5. 빠진 열 `['측정시각', '가동상태']` 는 둘 다 글자 열(str). 평균을 낼 수 없어 describe() 가 숫자 열만 골랐습니다. 그중 가동상태가 13번의 열쇠입니다.
- include="all" 이면 줄이 8개 → 11개. 새 세 줄은 글자 열용: **unique**(몇 가지 값), **top**(가장 많이 나온 값), **freq**(그 값이 몇 번, frequency).
- 가동상태: count 200 · unique 2 · top 정지 · freq 104 → "값이 두 가지, 많은 쪽이 '정지'로 104번".
- 12-1번의 많은 NaN 은 빈 칸이 아니라 **"해당 없음"**(숫자 열엔 top 이 없고 글자 열엔 mean 이 없음). 같은 NaN 이 두 뜻으로 쓰이니, 빈 칸은 요약표가 아니라 원본에서 isna() 로 세세요.
- 12-2번: 측정시각 count 200 · unique 200 · freq 1 → 200줄의 시각이 **전부 다름**(14번에서 다시).

**함정 ⑤**

```python
df.describe()                 # 틀린 예: 7열 표인데 5열만 - 경고 없이 글자 열이 빠짐
df.describe(include="all")    # 맞는 예: 전부 보기 (글자 열은 14번의 value_counts 가 더 낫다)
```

> 기억할 문장: **"describe() 는 숫자만, include='all' 은 전부."**

- 더 알아보기: describe() 는 말없이 빼지만, 06 단원의 corr() 는 글자 열이 섞이면 ValueError 를 냅니다. 경고가 없었다고 글자 열이 없었던 건 아닙니다.

---

## [13] 평균이 한가운데 값의 51배가 되는 장면 (함정 ⑥ · 이 파일의 핵심)

**하는 것 / 왜**: 평균과 가운데 값이 51배 차이 나는 모터전류 열을 보고, 그 이유를 가동상태로 찾습니다. 11번의 오일온도는 둘이 거의 같았는데 모터전류는 정반대입니다. 절반은 문을 닫아 대출 0권, 연 날은 40권씩 나가는 도서관의 "하루 평균 20권"은 계산은 맞지만 20권 나간 날은 하루도 없습니다.

```python
amp = df["모터전류"]
print("    mean %.4f / median %.2f / 배수 %.1f"
      % (amp.mean(), amp.median(), amp.mean() / amp.median()))
print("    min %.2f / 25%% %.2f / 50%% %.2f / 75%% %.4f / max %.2f"
      % (amp.min(), amp.quantile(0.25), amp.quantile(0.5), amp.quantile(0.75), amp.max()))

# [13-1] 가동상태를 세어 보면 이유가 나온다
print("    가동상태:", df["가동상태"].value_counts().to_dict())
run  = amp[df["가동상태"] == "가동"]
stop = amp[df["가동상태"] == "정지"]
print("    가동 %d줄 평균 %.4f" % (len(run), run.mean()))
print("    정지 %d줄 평균 %.4f" % (len(stop), stop.mean()))
print("    두 덩어리를 합쳐 200 으로 나누면: %.4f" % ((run.sum() + stop.sum()) / len(df)))
print("    전류가 0.1 미만인 줄:", int((amp < 0.1).sum()), "줄 / 1 이상인 줄:", int((amp >= 1).sum()), "줄")
```

- `amp[df["가동상태"] == "가동"]` : `df["가동상태"] == "가동"` 이 줄마다 True/False 인 Series 를 만들고, `amp[...]` 는 True 인 줄만 남깁니다(02 단원 불리언 인덱싱이 Series 에도 통함. 자세히는 05 단원). 두 열에 같은 인덱스가 붙어 있어 줄이 어긋나지 않습니다.
- 검산 줄: 두 덩어리 합을 200 으로 나누면 처음 평균과 같아야 합니다. 가동 합을 96 으로 나누면 '가동 중 평균'. **무엇으로 나누느냐(분모)가 "무엇의 평균인가"를 정합니다.**
- `(amp < 0.1).sum()` : True 를 1로 세서 개수.

**실제 화면**

```text
[13] 모터전류 - 평균이 한가운데 값의 51배
    mean 2.0608 / median 0.04 / 배수 51.5
    min 0.03 / 25% 0.04 / 50% 0.04 / 75% 3.8125 / max 6.19

[13-1] 가동상태를 세어 보면 이유가 나온다
    가동상태: {'정지': 104, '가동': 96}
    가동 96줄 평균 4.2504
    정지 104줄 평균 0.0397
    두 덩어리를 합쳐 200 으로 나누면: 2.0608
    전류가 0.1 미만인 줄: 104 줄 / 1 이상인 줄: 96 줄
```

**읽는 법**

- 평균 2.0608, 가운데 값 0.04 → **51.5배**. 오일온도는 차이가 0.28 이었습니다. 둘 중 하나가 틀렸을까? 답은 **"둘 다 맞다"**.
- 사분위수: min 0.03 · 25% 0.04 · 50% 0.04 · **75% 3.8125** · max 6.19. 아래쪽 절반은 0.04 근처인데 75% 에서 갑자기 뜁니다. **0 근처 덩어리와 4~6 근처 덩어리가 섞인** 모양.
- 13-1번: 정지 104줄 평균 0.0397, 가동 96줄 평균 4.2504. 전류 0.1 미만 104줄 · 1 이상 96줄이 가동상태 개수와 정확히 같음 → **"전류 0 근처" = "정지"**.
- 평균 2.06 은 꺼진 때와 켜진 때를 섞은 평균. 설비가 실제로 2.06 근처로 돈 적은 한 번도 없습니다.
- 교훈은 "평균을 쓰지 말라"가 아니라 **도메인 지식이 분석의 출발점**이라는 것. 모르면 "중앙값 0.04? 센서 고장" → 멀쩡한 정지 104줄을 버림. 알면 "절반은 꺼져 있구나" → 가동 평균 4.25 를 보고.
- 숫자가 이상하면 데이터보다 **내 질문을 먼저 의심**하세요. "전류 평균은?"이 아니라 "가동 중일 때 전류 평균은?"을 물어야 했습니다.

**함정 ⑥ - 보고서에 쓰는 법**

```text
나쁜 보고   "모터전류 평균 2.06A"
좋은 보고   "모터전류 평균 2.06A (전체 200개). 단 정지 104개가 포함된 값으로
            가동 중(96개) 평균은 4.25A, 정지 중(104개) 평균은 0.04A."
```

숫자 자체는 맞기 때문에 이런 오해는 잘 드러나지 않습니다. 분모와 조건을 같이 적으세요. 덩어리별로 나눠 재는 groupby 는 06 단원.

---

## [14] 글자 열은 재는 게 아니라 세는 것 - value_counts · unique · nunique

**하는 것 / 왜**: 글자 열을 세는 세 함수를 씁니다. describe 의 top 은 1등만 알려 주지만(가장 많이 빌린 책 하나), value_counts 는 책마다 몇 번 빌렸는지 전부 세어 줍니다.

- 용어: **value_counts** = 값마다 몇 번 나왔는지(많은 순). **"종류 + 개수"**
- 용어: **unique** = 값의 종류 목록. **"종류만"**
- 용어: **nunique** = 종류가 몇 가지인지 숫자 하나(n = number). **"종류 수"**
- 용어: **normalize=True** = 개수 대신 비율(개수를 전체로 나눔). 0.52 = 52%.

```python
print(df["가동상태"].value_counts().to_string())
print(df["가동상태"].value_counts(normalize=True).to_string())

# [14-1] unique() 와 nunique()
print(df["가동상태"].unique())
print("    .tolist() 를 붙이면:", df["가동상태"].unique().tolist())
print("    nunique():", df["가동상태"].nunique())
print("    측정시각 nunique():", df["측정시각"].nunique(), "/ 행 수", len(df))
```

**실제 화면**

```text
[14] 글자 열은 재는 게 아니라 세는 것 - value_counts · unique · nunique
    가동상태 value_counts()
가동상태
정지    104
가동     96
    비율로 (normalize=True)
가동상태
정지    0.52
가동    0.48

[14-1] unique() 와 nunique()
    unique() 를 그냥 찍으면
<StringArray>
['가동', '정지']
Length: 2, dtype: str
    .tolist() 를 붙이면: ['가동', '정지']
    nunique(): 2
    측정시각 nunique(): 200 / 행 수 200
```

**읽는 법**

- value_counts 맨 위 `가동상태` 는 어느 열을 셌는지 알려 주는 머리줄. 많은 순이라 맨 윗줄이 1등.
- 검산: 104 + 96 = 200 = 행 수. 주의: value_counts 는 **빈 칸을 세지 않습니다.** 합이 행 수보다 작으면 빈 칸이 있다는 뜻(빈 칸까지 세는 법은 05 단원).
- normalize=True → 0.52 / 0.48(합 1). 13번 "절반은 꺼져 있다"의 근거. 비율은 크기가 다른 표끼리도 비교 가능.
- unique() 를 그냥 찍으면 세 줄: 용어 **StringArray** = 글자만 담는 Pandas 그릇. 가운데 `['가동', '정지']` 가 값이고 위아래는 꼬리표. `.tolist()` 면 값만. (모양은 버전마다 다를 수 있음.)
- 측정시각 nunique **200 = 행 수** → 중복 없음. 이런 열을 **식별 열**이라 합니다(실습 ① 에서 index_col 로 쓴 근거). 199 였다면 같은 시각이 두 번 기록된 것이니 중복 의심(08 단원).

nunique 로 열의 성격 짐작하기 (용어: **범주** = 정해진 몇 가지 종류):

| 종류 수 | 열의 성격 | 할 일 | 예 |
|---|---|---|---|
| 행 수와 같음 | 식별 열 | 이름표로 | 측정시각 200가지 |
| 2~10 쯤 | 범주 열 | 센다 | 가동상태 2가지 |
| 많고 숫자 | 측정값 열 | 잰다 | 오일온도 139가지 |
| 1 | 전부 같은 값 | 15번 참고 | 저압스위치 |

열이 50개인 표도 종류 수만 찍으면 볼 열·셀 열·뺄 열을 먼저 가를 수 있습니다.

---

## [15] 0 과 1 만 있는 열을 describe() 하면 (함정 ⑦)

**하는 것 / 왜**: 밸브·스위치가 열렸나 닫혔나를 0/1 로 적은 디지털 신호 파일을 describe() 해 보고, 쓸 수 있는 줄과 뜻 없는 줄을 가려 읽습니다. 숫자처럼 생겼지만 크기를 재는 값이 아닌데 describe() 는 그걸 모르고 계산합니다. 출석부 O/X 를 1/0 으로 적으면 평균(출석률)은 뜻이 있지만 '가운데 값'은 뜻이 없습니다.

```python
digi = pd.read_csv(DIGI, encoding="utf-8-sig")
print("    shape:", digi.shape, "/ 빈 칸", int(digi.isna().sum().sum()), "개")
print(digi.dtypes.to_string())
print(digi.head(3))

# [15-1] describe() 가 주는 숫자
print(digi.describe().round(3).to_string())

# [15-2] 같은 열을 세어 보면
for c in ["압축기", "타워", "저압스위치"]:
    print("    %-6s %s / 종류 %d개 / std %.3f"
          % (c, digi[c].value_counts().to_dict(), digi[c].nunique(), digi[c].std()))
print("    압축기가 1 인 비율: %.3f = %.1f%%  <- describe 의 mean 과 같은 숫자"
      % (digi["압축기"].mean(), digi["압축기"].mean() * 100))
```

- for 로 열 세 개를 돌며 같은 일을 했습니다. `"%-6s"` = 글자를 6칸 자리에 왼쪽 정렬(한글은 넓게 보여 세로줄이 딱 맞지는 않음).

**실제 화면**

```text
[15] 0 과 1 만 있는 열을 describe() 하면
    shape: (120, 4) / 빈 칸 0 개
    dtypes
측정시각       str
압축기      int64
타워       int64
저압스위치    int64
    앞 3줄
                  측정시각  압축기  타워  저압스위치
0  2020-02-27 06:38:47    0   0      0
1  2020-02-27 07:28:21    1   1      0
2  2020-02-27 08:17:54    1   1      0

[15-1] describe() 가 주는 숫자
           압축기       타워  저압스위치
count  120.000  120.000  120.0
mean     0.908    0.933    0.0
std      0.290    0.250    0.0
min      0.000    0.000    0.0
25%      1.000    1.000    0.0
50%      1.000    1.000    0.0
75%      1.000    1.000    0.0
max      1.000    1.000    0.0

[15-2] 같은 열을 세어 보면
    압축기    {1: 109, 0: 11} / 종류 2개 / std 0.290
    타워     {1: 112, 0: 8} / 종류 2개 / std 0.250
    저압스위치  {0: 120} / 종류 1개 / std 0.000
    압축기가 1 인 비율: 0.908 = 90.8%  <- describe 의 mean 과 같은 숫자
```

**읽는 법**

- 0/1 세 열은 **int64**(정수). 하지만 int64 라고 계산 결과에 뜻이 있다는 보장은 없습니다.
- 압축기 칸을 의심하며 읽기: count 120 맞음 / **mean 0.908 쓸 수 있음**(120번 중 90.8% 가 1) / std 0.290 뜻 없음 / min 0 이미 아는 사실 / **25% 1.000 가장 이상함**(min 은 0 인데 25% 가 1) / 50%·75%·max 1. 값이 두 가지뿐이면 네 토막으로 못 나눠 사분위수가 뜻을 잃습니다.
- 저압스위치는 count 빼고 일곱 줄이 전부 0. **std 0 = 모든 값이 같다.** mean 0.0 만 보고 넘어가면 못 봅니다. std 줄을 꼭 보세요.
- 15-2번: 세면 한 줄로 끝납니다. 압축기 1이 109번·0이 11번, 저압스위치 `{0: 120}` 종류 1개. **0/1 열의 mean 은 "1의 비율"**로 읽으면 됩니다(0.908 = 90.8%).
- 값이 하나뿐인 열은 비교에 못 씁니다. 할 일은 (1) 분석에서 빼기 (2) "이 기간에 저압 경보가 한 번도 없었다"로 보고하기. 단, "쓸모없다"고 단정하지 말고 **"이 120줄 안에서는 전부 0"**까지만 말하세요.
- 더 알아보기: 상관계수는 std 로 나누어 계산해서 std 0 인 열은 NaN 이 나옵니다(06 단원).

**함정 ⑦**

```python
digi["압축기"].describe()                 # 틀린 예: 25% 가 1.0, std 0.29 - 뜻 없는 숫자들
digi["압축기"].value_counts().to_dict()   # 맞는 예: {1: 109, 0: 11}
```

판별 기준: **그 열로 덧셈을 해서 뜻이 있나?** 오일온도 51.3 + 56.8 → 뜻 있음(재는 열, describe). 압축기 0 + 1 → "0.5번 켜짐"은 없음(세는 열, value_counts). 글자든 숫자든 상관없고, 0/1 은 **숫자로 생긴 세는 열**입니다.

---

## [16] 측정시각은 시간이 아니라 글자다 (함정 ⑧)

**하는 것 / 왜**: 8번에서 측정시각의 dtype 이 str 인 걸 봤습니다. 날짜처럼 보여도 Pandas 에게는 글자라서 생기는 일을 보고, `parse_dates` 로 날짜로 읽습니다. 제목 글자 순 서가에 '10월호'와 '2월호'를 꽂으면 10월호가 앞에 오는 것과 같은 일이 생깁니다.

```python
print("    dtype:", df.dtypes["측정시각"])
print("    min():", df["측정시각"].min())
print("    max():", df["측정시각"].max())
try:
    df["측정시각"].max() - df["측정시각"].min()
except TypeError as e:
    print("    max()-min() ->", type(e).__name__, ":", e)

# [16-1] parse_dates 로 읽으면
timed = pd.read_csv(COMP, encoding="utf-8-sig", parse_dates=["측정시각"])
print("    dtype:", timed.dtypes["측정시각"])
print("    min():", timed["측정시각"].min())
print("    max():", timed["측정시각"].max())
print("    max()-min():", timed["측정시각"].max() - timed["측정시각"].min())

# [16-2] 글자 min/max 가 맞게 나온 건 운이었다
print("    자리수가 고정된 날짜:", sorted(["2020-02-27", "2020-10-01", "2020-03-05"]))
print("    자리수가 안 맞으면 :", sorted(["2020-2-27", "2020-10-01", "2020-3-05"]))
```

- 용어: **parse_dates** = "이 열을 날짜·시간으로 해석해서 읽어라". 열 이름을 목록으로 줌(`["측정시각", "등록시각"]`).
- 주의: 날짜 모양은 Pandas 가 짐작합니다. `05/02/2020` 처럼 월·일이 헷갈리는 모양은 바꿔 읽을 수 있으니(5월 2일로), 읽은 뒤 min/max 로 기간이 말이 되는지 확인.
- 용어: **datetime64** = 날짜·시간 자료형. `[us]` 는 마이크로초 단위(버전에 따라 `[ns]`, 표기만 다름).
- `sorted` : 목록을 작은 순으로. 글자는 **사전 순**(첫 글자부터 하나씩 비교). 글자 열의 min()·max() 도 같은 방식.

**실제 화면**

```text
[16] 측정시각은 숫자도 시간도 아니라 글자다
    dtype: str
    min(): 2020-02-27 06:38:47
    max(): 2020-03-06 18:21:13
    max()-min() -> TypeError : unsupported operand type(s) for -: 'str' and 'str'

[16-1] parse_dates 로 읽으면
    dtype: datetime64[us]
    min(): 2020-02-27 06:38:47
    max(): 2020-03-06 18:21:13
    max()-min(): 8 days 11:42:26

[16-2] 글자 min/max 가 맞게 나온 건 운이었다
    자리수가 고정된 날짜: ['2020-02-27', '2020-03-05', '2020-10-01']
    자리수가 안 맞으면 : ['2020-10-01', '2020-2-27', '2020-3-05']
```

**읽는 법**

- 16번: dtype **str**, min/max 는 맞게 나오고, max()−min() 만 TypeError("글자에서 글자를 뺄 수 없다").
- min/max 가 맞은 건 **운**입니다. 이 파일 날짜는 월·일·시를 0을 채운 두 자리로 적어서 자리수가 고정 → 사전 순 = 시간 순.
- 16-2번: 자리수가 안 맞으면 `['2020-10-01', '2020-2-27', '2020-3-05']` - '2020-1' 과 '2020-2' 에서 '1'이 작아 **10월이 앞**에 옵니다. 손으로 적은 날짜에서 생기고, "가장 이른 시각"을 구하면 오류 없이 10월이 나옵니다.
- 16-1번: parse_dates 로 읽으면 dtype `datetime64[us]`, 뺄셈도 됩니다. **8 days 11:42:26** = 8일 11시간 42분 26초, 이 데이터가 담은 기간. 200줄이 8일 반에 걸침(하루 약 24줄).
- 날짜 열 다루는 순서: read_csv 는 날짜를 알아서 바꾸지 않음(기본은 글자) → 그냥 읽어서 dtypes 확인 → str 이면 parse_dates 붙여 다시 읽기. 이미 읽은 열을 바꾸는 `pd.to_datetime` 은 07·11 단원.

**함정 ⑧**

```python
df["측정시각"].max() - df["측정시각"].min()        # 틀린 예: TypeError (str - str)
timed = pd.read_csv(COMP, encoding="utf-8-sig", parse_dates=["측정시각"])
timed["측정시각"].max() - timed["측정시각"].min()  # 맞는 예: 8 days 11:42:26
```

함정 ①~⑧ 의 공통점: 오류가 난 건 ③의 mean 과 ⑧의 뺄셈뿐. 다음 ⑨도 오류가 없습니다. **"돌았다"는 "맞다"가 아닙니다.**

---

## [17] 요약표를 만들어 저장 - index=False 를 안 주면 (함정 ⑨)

**하는 것 / 왜**: 열마다 한 줄씩 적은 요약표를 만들어 CSV 로 저장합니다. 저장할 때 `index=False` 를 빼먹으면 무슨 일이 생기는지 봅니다. 장부를 복사하며 왼쪽 줄 번호까지 베끼면, 그 복사본에서 줄 번호가 기록 칸처럼 끼어드는 것과 같습니다.

- 용어: **pd.DataFrame({...})** = 표를 직접 만드는 함수. 중괄호(사전)의 "이름: 값" 짝이 그대로 "열 이름: 열 내용"이 됩니다.

```python
scan = pd.DataFrame({
    "dtype":  df.dtypes.astype("str"),
    "값있는칸": df.count(),
    "빈칸":    df.isna().sum(),
    "종류수":  df.nunique(),
})
scan["빈칸비율%"] = (scan["빈칸"] / len(df) * 100).round(1)   # 없는 열 이름에 = 로 넣으면 새 열
print(scan.to_string())
print("    shape:", scan.shape, "/ 인덱스 이름:", scan.index.name)

# [17-1] index=False 를 주느냐 마느냐
scan.to_csv(os.path.join(OUT, "구조요약_인덱스포함.csv"), encoding="utf-8-sig", index_label="열이름")
small.to_csv(os.path.join(OUT, "작은표_그냥저장.csv"), encoding="utf-8-sig")
small.to_csv(os.path.join(OUT, "작은표_index없이.csv"), encoding="utf-8-sig", index=False)
print("    저장 폴더:", OUT_SHOW)
print("    그냥 저장    첫 줄:", open(os.path.join(OUT, "작은표_그냥저장.csv"), encoding="utf-8-sig").readline().strip())
print("    index=False  첫 줄:", open(os.path.join(OUT, "작은표_index없이.csv"), encoding="utf-8-sig").readline().strip())
back1 = pd.read_csv(os.path.join(OUT, "작은표_그냥저장.csv"), encoding="utf-8-sig")
back2 = pd.read_csv(os.path.join(OUT, "작은표_index없이.csv"), encoding="utf-8-sig")
print("    다시 읽은 shape: 그냥", back1.shape, "/ index=False", back2.shape)
print("    늘어난 열:", [c for c in back1.columns if c not in small.columns])
print("    원본과 같나: 그냥", back1.equals(small), "/ index=False", back2.equals(small))
print("    늘어난 열의 평균:", back1["Unnamed: 0"].mean(), " <- 뜻이 없는 숫자입니다")
print("    요약표 첫 줄:", open(os.path.join(OUT, "구조요약_인덱스포함.csv"), encoding="utf-8-sig").readline().strip())
```

- 네 값이 모두 "열마다 하나씩"이라 행 7개짜리 표가 되고, 원래 열 이름이 행 이름표가 됩니다. 원래 표는 한 줄이 측정 한 번, 이 표는 **한 줄이 열 하나**.
- 용어: **to_csv** = 표를 CSV 로 저장(read_csv 의 반대).
- 용어: **index=False** = "행 이름표는 저장하지 마라".
- 용어: **index_label** = "행 이름표를 저장하되, 그 열 이름을 이걸로". 요약표는 이름표(원래 열 이름)가 데이터라 버리면 안 되므로 이걸 씀.

**실제 화면**

```text
[17] 열마다 한 줄인 요약표를 만들어 저장
        dtype  값있는칸  빈칸  종류수  빈칸비율%
측정시각      str   200   0  200    0.0
압축압력  float64   200   0  130    0.0
배출압력  float64   200   0    5    0.0
저장압력  float64   200   0  127    0.0
오일온도  float64   199   1  139    0.5
모터전류  float64   200   0   40    0.0
가동상태      str   200   0    2    0.0
    shape: (7, 5) / 인덱스 이름: None

[17-1] index=False 를 주느냐 마느냐
    저장 폴더: outputs/04_Pandas
    그냥 저장    첫 줄: ,측정시각,압축압력,배출압력,저장압력,오일온도,모터전류,가동상태
    index=False  첫 줄: 측정시각,압축압력,배출압력,저장압력,오일온도,모터전류,가동상태
    다시 읽은 shape: 그냥 (30, 8) / index=False (30, 7)
    늘어난 열: ['Unnamed: 0']
    원본과 같나: 그냥 False / index=False True
    늘어난 열의 평균: 14.5  <- 뜻이 없는 숫자입니다
    요약표 첫 줄: 열이름,dtype,값있는칸,빈칸,종류수,빈칸비율%
```

**읽는 법**

- 요약표 shape (7, 5). 세로로 읽으며 앞에서 본 숫자를 찾아보세요: dtype(8번: float64 다섯·str 둘) / 값있는칸·빈칸(9번: 오일온도만 199·1) / 종류수(14번: 측정시각 200 식별 열, 가동상태 2 범주 열) / 빈칸비율% (오일온도 0.5% = 1/200).
- **배출압력은 200줄에 5가지뿐** - describe 로는 몰랐던 사실입니다.
- 인덱스 이름이 None 이라 저장할 때 index_label 로 '열이름'을 붙였고, 맨 아랫줄(요약표 첫 줄)이 그 결과.
- 17-1번: 그냥 저장한 파일 첫 줄 맨 앞에 **쉼표 하나**가 더 있습니다. 행 이름표(0,1,2...)를 이름 없는 열로 저장한 자리.
- 다시 읽으면 (30, 8) - 늘어난 열 `Unnamed: 0`. 용어: **Unnamed: 0** = 이름 없던 0번째 열에 Pandas 가 붙인 이름. 보이면 대개 "index=False 없이 저장한 파일을 읽었다"는 뜻.
- 그래서 원본과 같나가 False. 또 저장·읽으면 `Unnamed: 0.1` 이 또 생깁니다. 이 채로 describe() 하면 "평균 14.5"(0~29 번호의 평균) 같은 **뜻 없는 숫자**가 나옵니다.
- 저장할 때 `encoding="utf-8-sig"` 는 "BOM 을 붙여라". 엑셀은 BOM 을 보고 UTF-8 인 줄 알아서, 안 붙이면 엑셀에서 한글이 깨질 수 있습니다.

**함정 ⑨**

```python
small.to_csv("작은표.csv", encoding="utf-8-sig")                # 틀린 예: 다시 읽으면 (30, 8), Unnamed: 0
small.to_csv("작은표.csv", encoding="utf-8-sig", index=False)   # 맞는 예: (30, 7)
scan.to_csv("요약.csv", encoding="utf-8-sig", index_label="열이름")  # 이름표가 데이터일 때
```

판별 한 줄: **"이 이름표가 파일에 있던 값인가?"** 아니면(0,1,2... 번호) `index=False`. 이름표가 데이터면(요약표의 열 이름들) `index_label` 로 이름 붙여 저장.

---

## 실습 ② 작은 표 30줄로 통계 미리보기를 처음부터 끝까지

**문제** (11~17번에서 배운 것만, 30줄짜리 small 로. 화면에 다 들어와 눈으로도 검산 가능)

1. small 의 shape 와 빈 칸 개수
2. describe() 를 소수 둘째 자리까지
3. 오일온도 여덟 줄을 하나씩 구해 ②와 맞는지
4. 가동상태 세기, 종류 수와 측정시각 종류 수, 정지 비율을 200행 표와 나란히
5. 모터전류 평균·가운데 값·배수, 200행 표 배수와 나란히
6. 열마다 한 줄인 요약표(sheet)를 만들어 저장하고 다시 읽어 shape 확인(머리 이름 '열이름', 열 4개까지만)

**풀이 코드**

```python
print("    ① shape", small.shape, "/ 빈 칸", int(small.isna().sum().sum()), "개")   # ①
print(small.describe().round(2).to_string())                                      # ②

s = small["오일온도"]                                                               # ③
print("       count %d / mean %.4f / std %.4f" % (s.count(), s.mean(), s.std()))
print("       min %.1f / 25%% %.1f / 50%% %.1f / 75%% %.1f / max %.1f"
      % (s.min(), s.quantile(0.25), s.median(), s.quantile(0.75), s.max()))

print(small["가동상태"].value_counts().to_string())                                # ④
print("       종류 수:", small["가동상태"].nunique(), "/ 측정시각 종류 수:", small["측정시각"].nunique())
print("       정지 비율: %.1f%% / 200행 표의 정지 비율: %.1f%%"
      % (small["가동상태"].value_counts(normalize=True)["정지"] * 100,
         df["가동상태"].value_counts(normalize=True)["정지"] * 100))

m = small["모터전류"]                                                               # ⑤
print("       mean %.4f / median %.2f / 배수 %.1f" % (m.mean(), m.median(), m.mean() / m.median()))
print("       200행 표의 배수와 비교: %.1f vs %.1f" % (m.mean() / m.median(), amp.mean() / amp.median()))

sheet = pd.DataFrame({"dtype": small.dtypes.astype("str"), "값있는칸": small.count(),   # ⑥
                      "빈칸": small.isna().sum(), "종류수": small.nunique()})
print(sheet.to_string())
sheet.to_csv(os.path.join(OUT, "작은표_구조요약.csv"), encoding="utf-8-sig", index_label="열이름")
print("       저장:", OUT_SHOW + "/작은표_구조요약.csv")
print("       다시 읽은 shape:",
      pd.read_csv(os.path.join(OUT, "작은표_구조요약.csv"), encoding="utf-8-sig").shape)
```

(원본 코드는 `s`, `m` 변수 없이 `small["오일온도"]` 등을 그대로 반복해서 씁니다. 결과는 같습니다.)

**실제 화면**

```text
[실습 ②] 작은 표 30줄로 통계 미리보기를 처음부터 끝까지
    ① shape (30, 7) / 빈 칸 1 개
    ② describe()
        압축압력   배출압력   저장압력   오일온도   모터전류
count  30.00  30.00  30.00  29.00  30.00
mean    8.90  -0.02   8.90  54.68   1.38
std     0.57   0.00   0.57   2.86   2.17
min     8.13  -0.02   8.13  50.10   0.03
25%     8.43  -0.02   8.43  51.80   0.04
50%     8.66  -0.02   8.66  55.40   0.04
75%     9.32  -0.02   9.32  57.10   3.74
max     9.96  -0.01   9.96  59.60   6.07
    ③ 오일온도 여덟 줄 손검산
       count 29 / mean 54.6759 / std 2.8649
       min 50.1 / 25% 51.8 / 50% 55.4 / 75% 57.1 / max 59.6
    ④ 글자 열은 세기
가동상태
정지    21
가동     9
       종류 수: 2 / 측정시각 종류 수: 30
       정지 비율: 70.0% / 200행 표의 정지 비율: 52.0%
    ⑤ 모터전류 - 200행 표와 같은 일이 벌어지나
       mean 1.3830 / median 0.04 / 배수 34.6
       200행 표의 배수와 비교: 34.6 vs 51.5
    ⑥ 요약표 만들어 저장
        dtype  값있는칸  빈칸  종류수
측정시각      str    30   0   30
압축압력  float64    30   0   30
배출압력  float64    30   0    2
저장압력  float64    30   0   29
오일온도  float64    29   1   25
모터전류  float64    30   0   10
가동상태      str    30   0    2
       저장: outputs/04_Pandas/작은표_구조요약.csv
       다시 읽은 shape: (7, 5)
```

**포인트**

- ③ **count 29** - 30줄 표인데 29. 9번의 199/200 과 같은 일. 검산: 눈으로 센 1개(10번 화면 3번 줄 NaN) = isna 가 센 1개 = 30 − 29.
- ②와 ③ 비교: 54.68 · 2.86 · 50.10 ... 과 54.6759 · 2.8649 · 50.1 ... 는 반올림 차이뿐 같은 값. describe 의 여덟 줄은 전부 따로 구할 수 있습니다(describe 는 요약일 뿐).
- ⑤ **배수가 다릅니다**: 30행 34.6 vs 200행 51.5. 섞인 비율이 달라서(200행 정지 52%, 30행 정지 70%). 정지가 더 섞여 평균이 2.06 → 1.38 로 내려갔고 가운데 값은 둘 다 0.04.
- 그래서 **배수는 보고할 숫자가 아닙니다**(자르는 방법에 따라 바뀜). 보고할 것은 사실: "가동과 정지가 섞여 있어서 전체 평균은 어느 상태도 대표하지 않는다." 두 표에서 다 참.
- ⑥ 30행에서 배출압력 종류수는 **2가지**(200행은 5가지). "몇 가지냐"는 본 범위가 정합니다. "이 30줄 안에서는 2가지"라고 말해야 정확(15번 저압스위치와 같음).
- 다시 읽은 shape (7, 5) - 만든 표는 (7, 4). 저장 때 행 이름표가 '열이름' 열로 들어가 하나 늘었습니다. 17번의 Unnamed: 0 과 달리 index_label 로 이름을 붙였으니 의도한 열. **늘어난 열 이름이 Unnamed 면 사고, 내가 붙인 이름이면 의도.**

---

## 마무리 정리

### 이 단원 도구 (이 순서로 쓰면 됩니다)

1. 읽기 `pd.read_csv(파일, encoding="utf-8-sig")` + 손잡이 sep · header · names · index_col · usecols · nrows · na_values · dtype · parse_dates
2. 뼈대 `df.shape` · `df.columns` · `df.index` · `df.dtypes` · `df.info()`
3. 생김새 `df.head()` · `df.tail()`
4. 재기 `df.describe()` (숫자 열만, `include="all"` 로 전부)
5. 세기 `value_counts()` · `unique()` · `nunique()`
6. 저장 `df.to_csv(파일, encoding="utf-8-sig", index=False)`

### 핵심 문법 표

| 문법 | 뜻 | 예시 |
|---|---|---|
| `pd.read_csv(경로, encoding="utf-8-sig")` | CSV 를 표로 읽기 | `df = pd.read_csv(COMP, encoding="utf-8-sig")` → (200, 7) |
| `sep=";"` | 칸 나누는 글자 지정 | 세미콜론 파일: 안 주면 (200, 1), 주면 (200, 7) |
| `header=None` / `names=[...]` | 첫 줄도 값으로 / 열 이름 직접 주기 | `header=None` → (31, 7) |
| `index_col="열"` | 그 열을 행 이름표로 | `index_col="측정시각"` → (200, 6) |
| `usecols=[...]` / `nrows=n` | 이 열만 / 앞 n줄만 | `usecols=["오일온도"], nrows=3` → (3, 1) |
| `na_values=` | 이 값을 빈 칸으로 | `na_values={"온도": [-999]}` |
| `dtype={"열": "str"}` | 열 자료형 지정 | 설비번호 '007' 지키기 |
| `parse_dates=["열"]` | 날짜로 읽기 | max−min → 8 days 11:42:26 |
| `df["열"]` / `df[["열"]]` | Series / DataFrame | (200,) / (200, 1) |
| `s.to_numpy()` | 값만 떼어 NumPy 배열로 | `oil.to_numpy()[:3]` → [51.3 56.8 55.7] |
| `df.shape` `df.columns` `df.index` `df.dtypes` | 크기·열 이름·행 이름표·자료형 (괄호 없음) | `df.shape` → (200, 7) |
| `len(df)` | 행 수 | 200 |
| `df.info()` | 뼈대 + Non-Null Count (print 로 안 감쌈) | 오일온도 199 non-null |
| `df.head(n)` / `df.tail(n)` | 앞 / 뒤 n줄 (기본 5) | `small.tail(3)` → 인덱스 27, 28, 29 |
| `df.isna().sum()` / `.sum().sum()` | 열별 빈 칸 / 표 전체 빈 칸 | 1 |
| `s.count()` | 값이 든 칸 수 (= 분모) | `df["오일온도"].count()` → 199 |
| `df.describe()` | 숫자 열 8가지 통계 | `df.describe().round(2)` |
| `df.describe(include="all")` | 글자 열까지 (unique·top·freq) | 가동상태 top 정지 freq 104 |
| `s.mean()` `median()` `quantile(0.25)` | 평균·중앙값·사분위 | 오일온도 63.18 / 62.9 / 58.1 |
| `s.std()` / `s.std(ddof=0)` | 표준편차 분모 N-1 / N | 6.2498 / 6.2341 |
| `s.value_counts(normalize=True)` | 값별 개수 / 비율 | 정지 104 · 가동 96 / 0.52 · 0.48 |
| `s.unique().tolist()` / `s.nunique()` | 종류 목록 / 종류 수 | ['가동', '정지'] / 2 |
| `s[조건]` | 조건이 참인 줄만 | `amp[df["가동상태"] == "가동"]` |
| `pd.DataFrame({...})` | 표 직접 만들기 | 열마다 한 줄인 요약표 |
| `df.to_csv(경로, index=False)` | 저장 (번호 열 빼고) | `encoding="utf-8-sig"` 같이 |
| `index_label="열이름"` | 이름표를 이름 붙여 저장 | 요약표 저장 |
| `a.equals(b)` | 두 표가 값까지 같은가 | True |

괄호 규칙: **들고 있는 건 괄호 없이**(`shape`, `columns`), **시키는 건 괄호 붙여서**(`info()`, `describe()`).

### 함정 모음 (한 줄씩)

- ① 구분자가 안 맞으면 오류 없이 (200, 1) → 읽자마자 shape, 칸 1개면 `sep` 의심
- ② `df["열"]` 은 Series, `df[["열"]]` 은 DataFrame → 꺼낸 직후 shape
- ③ 숫자 열을 글자로 읽으면 mean 은 TypeError, **sum 은 '9.38.55'** (오류 없음) → dtypes 확인
- ④ 빈 칸은 shape·head 에 안 보임 → `info()` 의 Non-Null Count, 평균엔 분모(199/200) 같이
- ⑤ `describe()` 는 글자 열을 말없이 뺌 → `include="all"`, 글자 열은 value_counts
- ⑥ 평균이 중앙값의 51배 = 두 덩어리(가동/정지) 섞임 → 나눠서 재고, 조건·분모 같이 보고
- ⑦ 0/1 열의 describe 는 사분위·std 가 뜻 없음 → value_counts, mean 은 "1의 비율"
- ⑧ 날짜가 글자면 뺄셈 TypeError, min/max 는 자리수가 맞아서 운 → `parse_dates`
- ⑨ `index=False` 없이 저장하면 다시 읽을 때 `Unnamed: 0` 열이 생김 → `index=False` (이름표가 데이터면 `index_label`)
- 기타: `df.shape()` 는 TypeError / `print(df.info())` 는 끝에 None / `import pandas` 만 하면 `pd` NameError / `header=None` 이면 30행이 31행·전부 str

### 판별 기준 셋

1. 대괄호 - 이름 하나면 Series, 목록이면 DataFrame
2. 재나 세나 - 그 열로 덧셈을 해서 뜻이 있나? 있으면 describe, 없으면 value_counts (0/1 은 숫자로 생긴 세는 열)
3. index=False - 그 행 이름표가 파일에 있던 값인가? 아니면 저장하지 않는다

### 30초 복습 OX 퀴즈

1. 세미콜론 파일을 `sep` 없이 읽으면 오류 없이 (200, 1) 이 된다 ( O / X )
2. `df.info()` 는 `print()` 로 감싸야 결과가 보인다 ( O / X )
3. `df[["오일온도"]]` 는 Series 다 ( O / X )
4. `index_col="측정시각"` 으로 읽으면 (200, 7) 이 (200, 6) 이 된다 ( O / X )
5. 빈 칸이 1개인 오일온도의 평균 분모는 count 인 199 다 ( O / X )
6. Pandas `std()` 의 기본 분모는 N 이다 ( O / X )
7. `describe()` 는 기본으로 글자 열까지 요약한다 ( O / X )
8. 평균이 중앙값의 51배면 가동/정지 덩어리가 섞였는지 의심한다 ( O / X )
9. 0/1 열의 mean 은 "1 의 비율" 로 읽는다 ( O / X )
10. `parse_dates` 없이 읽은 날짜 열끼리 빼면 시간 차이가 나온다 ( O / X )
11. `index=False` 없이 저장하면 다시 읽을 때 `Unnamed: 0` 열이 생긴다 ( O / X )

#### OX 정답

1. O
2. X - 혼자 출력한다. print 로 감싸면 끝에 None 이 붙는다
3. X - 대괄호 두 겹은 DataFrame (200, 1)
4. O
5. O
6. X - Pandas 는 N-1, NumPy 가 N
7. X - 숫자 열만. 글자 열은 `value_counts()` 나 `include="all"`
8. O
9. O
10. X - 글자라서 TypeError. `parse_dates` 로 읽는다
11. O

### 다음 단원(05)에서 할 것

이 단원은 표를 통째로만 봤습니다. 05 에서는 원하는 줄만 골라냅니다 - "오일온도가 70도를 넘는 줄만" · "가동 중인 줄만" · loc 와 iloc · 정렬 · 두 표 합치기. 13번에서 써 본 `amp[df["가동상태"] == "가동"]` 도 05 에서 제대로 배웁니다.

### 숙제

압축압력과 저장압력의 describe() 여덟 줄이 거의 같습니다(9.17 · 0.58 · 8.13 ...). 두 열은 똑같은 열일까요? 어떻게 확인할까요?
힌트: 4번 섹션에서 쓴 그 함수(`equals`)입니다. 답은 "거의 같지만 같지 않다"이고, 몇 줄이 다른지 세는 방법은 05 단원에서 배웁니다.
