# 04. Pandas - 표 열기와 구조 보기

> **한 줄 요약**: `read_csv` 로 읽고, **shape → info() → head()** 순서로 뼈대를 본 다음, 숫자 열은 `describe()` 로 **재고** 글자 열은 `value_counts()` 로 **센다**.

- 원본: `04_Pandas_표열기와_구조보기.py` (교재 12단원)
- 데이터: `data/12_metro_compressor.csv` (200행 7열, 빈 칸 1개 / 지하철 공기압축기)
  - 열: 측정시각 · 압축압력 · 배출압력 · 저장압력 · 오일온도 · 모터전류 · 가동상태
  - `12_metro_small.csv` (앞 30줄) · `12_metro_digital.csv` (0/1 신호) · `12_metro_compressor_semicolon_22_261109_2.csv` (구분자 `;`)
- 기억할 문장: **"읽었으면 shape 를 보고, shape 를 봤으면 info() 를 본다."**

---

## 1. 핵심 문법 표

| 문법 | 뜻 | 한 줄 예시 |
|---|---|---|
| `pd.read_csv(경로, encoding="utf-8-sig")` | CSV 를 표로 읽기 | `df = pd.read_csv(dp("12_metro_compressor.csv"), encoding="utf-8-sig")` |
| `sep=";"` | 칸 나누는 글자 지정 | `pd.read_csv(f, sep=";")` |
| `header=None` / `names=[...]` | 첫 줄을 값으로 / 열 이름 직접 주기 | `pd.read_csv(f, header=0, names=["시각", ...])` |
| `index_col="열"` | 그 열을 행 이름표로 | `pd.read_csv(f, index_col="측정시각")` |
| `usecols=[...]` / `nrows=n` | 이 열만 / 앞 n줄만 | `pd.read_csv(f, usecols=["오일온도"], nrows=3)` |
| `na_values=` / `dtype=` | 빈 칸으로 볼 값 / 열 자료형 | `pd.read_csv(f, dtype={"설비번호": "str"})` |
| `parse_dates=["열"]` | 날짜로 읽기 | `pd.read_csv(f, parse_dates=["측정시각"])` |
| `df["열"]` / `df[["열"]]` | Series / DataFrame | `df["오일온도"]` → (200,) |
| `df.shape` `df.columns` `df.index` `df.dtypes` | 크기·열 이름·행 이름표·자료형 (괄호 없음) | `df.shape` → (200, 7) |
| `df.info()` | 뼈대 + 빈 칸 수 한 화면 (print 안 씀) | `df.info()` |
| `df.head(n)` / `df.tail(n)` | 앞 / 뒤 n줄 (기본 5) | `df.tail(3)` |
| `df.isna().sum()` | 열별 빈 칸 수 | `.sum().sum()` 이면 표 전체 |
| `s.count()` | 값이 든 칸 수 (= 분모) | `df["오일온도"].count()` → 199 |
| `df.describe()` | 숫자 열 8가지 통계 | `df.describe().round(2)` |
| `s.mean() median() std() quantile(0.25)` | 평균·중앙값·표준편차·사분위 | `s.std(ddof=0)` → 분모 N |
| `s.value_counts()` | 값별 개수 (많은 순) | `normalize=True` 면 비율 |
| `s.unique()` / `s.nunique()` | 종류 목록 / 종류 수 | `df["가동상태"].nunique()` → 2 |
| `df.to_csv(경로, index=False)` | CSV 저장 (번호 열 빼고) | `encoding="utf-8-sig"` 같이 |

> 괄호 규칙: **들고 있는 건 괄호 없이**(`shape`, `columns`), **시키는 건 괄호 붙여서**(`info()`, `describe()`).

---

## 2. 개념별 메모

### 2-1. read_csv 한 줄 → 바로 shape
```python
df = pd.read_csv(dp("12_metro_compressor.csv"), encoding="utf-8-sig")
print(df.shape)                 # (200, 7)
print(list(df.columns))         # ['측정시각', '압축압력', ..., '가동상태']
print(df["오일온도"].mean())     # 63.1819...
```
- NumPy 와 달리 열을 **이름으로** 부른다. 글자 열도 그대로 남는다.
- `encoding="utf-8-sig"`: 파일 앞의 BOM(안 보이는 표시)을 떼 준다. 늘 붙여 둔다.
- 왼쪽 `0 1 2 ...` 는 Pandas 가 붙인 **인덱스(행 이름표)**. 파일에 없던 값이다.

### 2-2. DataFrame 과 Series
```python
type(df).__name__              # 'DataFrame'  shape (200, 7)
type(df["오일온도"]).__name__   # 'Series'     shape (200,)
df["오일온도"].to_numpy()[:3]   # [51.3 56.8 55.7]  -> NumPy 배열로 벗기기
```
- 1차원 배열 ↔ Series, 2차원 배열 ↔ DataFrame. 차이는 **이름표(인덱스·열 이름)**.

### 2-3. 대괄호 한 겹 vs 두 겹
```python
df["오일온도"].shape      # (200,)    Series
df[["오일온도"]].shape    # (200, 1)  DataFrame
df[["측정시각", "오일온도", "가동상태"]].shape   # (200, 3)
```
- **이름 하나 = Series, 목록 = DataFrame.** 헷갈리면 꺼낸 직후 shape 를 찍는다.

### 2-4. read_csv 손잡이들
```python
pd.read_csv(SMALL, header=None).shape                     # (31, 7)  첫 줄이 값으로 들어감
pd.read_csv(COMP, index_col="측정시각").shape              # (200, 6) 한 열이 이름표로 이사
pd.read_csv(COMP, usecols=["측정시각", "오일온도", "가동상태"]).shape  # (200, 3)
pd.read_csv(COMP, nrows=5).shape                          # (5, 7)
```
- 손잡이는 쉼표로 이어 **한 번에** 준다.
- `index_col` 로 보낸 열은 열 수에서 빠진다 (3개 골라도 2열).

### 2-5. 구조 보기 네 가지 + info()
```python
df.shape        # (200, 7)
len(df)         # 200  <- 행 수만
df.index        # RangeIndex(start=0, stop=200, step=1)
df.dtypes       # float64 5개 · str 2개
df.info()       # 오일온도만 199 non-null  <- 빈 칸 1개가 여기서 드러남
```
- `info()` 의 **Non-Null Count** 가 열마다 값이 든 칸 수. 200 사이에 199 가 있으면 빈 칸.
- 평균을 보고할 땐 분모를 같이: "오일온도 평균 63.2 (199/200 관측)".

### 2-6. head / tail
```python
small.head()      # 앞 5줄 (3번 줄 오일온도가 NaN)
small.tail(3)     # 인덱스 27, 28, 29 - 원래 번호를 달고 온다
```
- **head 는 생김새, info 는 빈 칸.** 빈 칸은 head 로 세지 않는다.

### 2-7. describe() 여덟 줄
```python
df["오일온도"].describe()
# count 199 / mean 63.18 / std 6.25 / min 50.1 / 25% 58.1 / 50% 62.9 / 75% 68.1 / max 75.0
df["오일온도"].std()          # 6.2498  (Pandas 기본: 분모 N-1)
df["오일온도"].std(ddof=0)    # 6.2341  (NumPy 기본: 분모 N)
```
- `count` 는 행 수가 아니라 **값이 있는 칸 수**.
- 평균과 50%(중앙값)가 가까우면 한쪽으로 치우치지 않은 것.

### 2-8. 글자 열은 센다
```python
df["가동상태"].value_counts()                  # 정지 104 / 가동 96
df["가동상태"].value_counts(normalize=True)    # 정지 0.52 / 가동 0.48
df["가동상태"].unique().tolist()               # ['가동', '정지']
df["측정시각"].nunique()                       # 200  = 행 수 -> 중복 없는 식별 열
```
- 종류 수로 열 성격 짐작: 행 수와 같음 → 식별 열 / 2~10쯤 → 범주 열(센다) / 많고 숫자 → 측정값(잰다).

### 2-9. 날짜 열
```python
df["측정시각"].dtype                       # str  (날짜처럼 보여도 글자)
t = pd.read_csv(COMP, parse_dates=["측정시각"])
t["측정시각"].max() - t["측정시각"].min()  # 8 days 11:42:26
```

### 2-10. 요약표 만들고 저장
```python
scan = pd.DataFrame({"dtype": df.dtypes.astype("str"), "값있는칸": df.count(),
                     "빈칸": df.isna().sum(), "종류수": df.nunique()})
scan.to_csv("구조요약.csv", encoding="utf-8-sig", index_label="열이름")  # 이름표가 데이터일 때
small.to_csv("작은표.csv", encoding="utf-8-sig", index=False)           # 이름표가 0,1,2 번호일 때
```

---

## 3. 자주 틀리는 것 (원본의 함정 ①~⑨)

함정 아홉 개 중 일곱 개는 **오류 없이** 틀린다. "돌았다" ≠ "맞다".

**① 구분자가 안 맞으면 오류 없이 (200, 1)**
```python
pd.read_csv(SEMI).shape            # 틀림: (200, 1) - 한 줄 전체가 한 칸
pd.read_csv(SEMI, sep=";").shape   # 맞음: (200, 7)
```
열 수가 1 이면 구분자 의심 → `list(df.columns)` 로 이름 하나가 길게 뭉쳤는지 확인. 이후 `df["압축압력"]` 은 KeyError.

**② 대괄호 겹수**
```python
x = df["오일온도"];  x.columns     # 틀림: AttributeError (Series 엔 columns 없음)
x = df[["오일온도"]]; x.columns    # 맞음: 표가 필요하면 두 겹
```

**③ 숫자 열을 글자로 읽으면 sum 은 이어 붙인다**
```python
t = pd.read_csv(SMALL, dtype={"압축압력": "str"})
t["압축압력"].head(2).sum()    # 틀림: '9.38.55'  (오류 없음!)
t["압축압력"].mean()           # TypeError - 차라리 이쪽이 안전
```
`dtype=` 은 원래 설비번호 `'007'` 처럼 **계산 안 하는 숫자**를 글자로 지킬 때 쓴다.

**④ 빈 칸은 info() 로만 보인다**
```python
df["오일온도"].mean()   # 틀리기 쉬움: 63.18 은 200개가 아니라 199개로 나눈 값 (shape·head 엔 안 보임)
df.info()              # 맞음: Non-Null Count 199 로 분모 확인
```

**⑤ describe() 는 글자 열을 조용히 뺀다**
```python
df.describe().shape[1]              # 5  (7열인데)
df.describe(include="all")          # 맞음: 글자 열도 unique·top·freq 로 보여 줌
```

**⑥ 평균이 중앙값의 51배 - 두 덩어리가 섞임 (이 단원의 핵심)**
```python
df["모터전류"].mean(), df["모터전류"].median()   # 2.0608, 0.04
amp = df["모터전류"]
amp[df["가동상태"] == "가동"].mean()             # 4.2504 (96줄)
amp[df["가동상태"] == "정지"].mean()             # 0.0397 (104줄)
```
틀린 보고: "모터전류 평균 2.06A". 맞는 보고: "전체 2.06A(200개), 단 가동 중(96개) 4.25A / 정지 중(104개) 0.04A". 숫자가 이상하면 **내 질문**부터 의심.

**⑦ 0/1 열을 describe() 하면**
```python
digi["압축기"].describe()   # 25% 가 1.0, std 0.29 -> 뜻 없음
digi["압축기"].value_counts().to_dict()   # 맞음: {1: 109, 0: 11}
digi["압축기"].mean()       # 0.908 = '1 의 비율' 로만 읽는다
```
판별: **그 열로 덧셈해서 뜻이 있나?** 없으면 세는 열 → `value_counts`. 저압스위치처럼 종류 1개(std 0)면 전부 같은 값.

**⑧ 날짜가 글자면 뺄셈이 안 된다**
```python
df["측정시각"].max() - df["측정시각"].min()   # TypeError (str - str)
sorted(["2020-2-27", "2020-10-01"])          # ['2020-10-01', '2020-2-27'] - 사전 순이라 10월이 앞
```
→ `parse_dates=["측정시각"]` 로 읽는다. 글자 min/max 가 맞았던 건 자리수가 고정이어서(운).

**⑨ index=False 를 빼고 저장하면 열이 늘어난다**
```python
small.to_csv("a.csv")                 # 틀림: 다시 읽으면 (30, 8), 'Unnamed: 0' 열 생김
small.to_csv("a.csv", index=False)    # 맞음: (30, 7)
```
판별: **"이 이름표가 파일에 있던 값인가?"** 아니면 `index=False`. 요약표처럼 이름표가 데이터면 `index_label="열이름"`.

**기타**
- `df.shape()` → TypeError. 속성엔 괄호 없음.
- `print(df.info())` → 끝에 `None` 한 줄이 더 찍힘. `df.info()` 만 쓴다.
- `import pandas` 만 하고 `pd.` 쓰면 NameError → `import pandas as pd`.

---

## 4. 30초 복습 체크리스트

- [ ] 읽은 직후 `shape` 를 찍었나? 열 수가 1 이면 `sep` 를 의심했나?
- [ ] `info()` 로 Non-Null Count(빈 칸)를 확인했나?
- [ ] `df["열"]` 은 Series, `df[["열"]]` 은 DataFrame - 구별되나?
- [ ] `count` 가 분모라는 것, 평균 옆에 분모를 적는 것을 기억하나?
- [ ] `describe()` 는 숫자 열만, 글자 열은 `value_counts()` 로 세나?
- [ ] 평균과 중앙값이 크게 다르면 덩어리가 섞였는지(가동/정지) 쪼개 봤나?
- [ ] 0/1 열의 mean 은 "1 의 비율" 로만 읽나?
- [ ] 날짜 열은 `parse_dates` 로 읽었나?
- [ ] 저장할 때 `index=False` 와 `encoding="utf-8-sig"` 를 붙였나?
