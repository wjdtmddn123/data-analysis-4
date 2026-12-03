# 02 NumPy - 배열과 묶음 계산 - 문법 메모장

> **한 줄 요약**: "묶음에 한 번 쓰면 전부에 적용된다." 리스트로 for 돌던 계산을 NumPy 배열로 한 줄에 한다.
> 만들기 -> 모양 확인 -> 꺼내기 -> 조건으로 고르기 -> 통계 -> axis. 함정 5개는 전부 **오류 없이** 지나간다.

- 원본: `02_NumPy_배열과_묶음계산.py` (교재 10단원)
- 데이터: `data/10_mct_tool.csv` (40행 6열, 빈 칸 없음, 전부 숫자) · 열: 공구번호·사이클타임·온도·전류·회전수·토크
- 실습: `실습/단원별_문제/02_NumPy_배열과_묶음계산.py`
- 시작 줄: `import numpy as np`

---

## 1. 핵심 문법 표

| 문법 | 뜻 | 한 줄 예시 |
|---|---|---|
| `np.array([..])` | 리스트 -> 배열 | `np.array([30, 30, 31, 29])` |
| `arr * 2`, `arr + 5` | 전부에 계산 (벡터화) | `arr * 1.8 + 32` |
| `np.arange(시작, 끝, 간격)` | 간격으로, **끝 제외**, 정수 | `np.arange(0, 12, 3)` -> `[0 3 6 9]` |
| `np.linspace(시작, 끝, 개수)` | 개수로, **끝 포함**, 소수 | `np.linspace(0, 12, 5)` |
| `np.zeros(n)` `np.ones(n)` `np.full(n, v)` | 0 / 1 / v 로 채우기 | `np.full(3, 7)` -> `[7 7 7]` |
| `.shape` `.ndim` `.size` `.dtype` | 모양(행,열)/차원/개수/자료형 **괄호 없음** | `table.shape` -> `(2, 3)` |
| `.astype(int)` | 자료형 바꾼 **새 배열** (버림!) | `raw.astype(int)` |
| `np.round` / `np.floor` | 반올림 / 내림 | `np.round(raw)` |
| `.reshape(행, 열)` / `-1` | 모양 바꾸기 / 알아서 계산 | `seq.reshape(-1, 2)` |
| `.flatten()` | 한 줄로 펴기 | `t.flatten()` |
| `np.loadtxt(파일, delimiter=",", skiprows=1, usecols=.., encoding="utf-8-sig")` | CSV -> 배열 | 빈 칸 있으면 ValueError |
| `np.genfromtxt(...)` | 빈 칸을 `nan` 으로 넣고 읽기 | 03단원에서 본격 사용 |
| `np.set_printoptions(suppress=True)` | e+07 지수 표기 끄기 | 보기만 바뀜 |
| `arr[행, 열]` `arr[행]` `arr[:, 열]` | 값 하나 / 줄 / 열 | `mct[:, 2]` = 전류 열 |
| `arr[조건]` | 참인 자리만 꺼내기 | `cur[cur > 50]` |
| `&` `\|` `~` | 그리고 / 또는 / 뒤집기 (배열용) | `(cur > 50) & (tq > 100)` |
| `np.where(조건)[0]` | 참인 자리 번호 | `[2 7 9]` |
| `np.where(조건, A, B)` | 참이면 A, 아니면 B | `np.where(cur > 50, 1, 0)` |
| `.sum() .mean() .std() .var() .min() .max()` | 통계 메서드 | `cur.mean()` |
| `np.median(arr)` | 중앙값 (**이것만 np.**) | `np.median(cur)` |
| `.std(ddof=1)` | 분모 N-1 (Pandas 기본) | `13.0589` |
| `.mean(axis=0)` / `axis=1` | 열별(값 = 열 수) / 행별(값 = 줄 수) | `mct.mean(axis=0)` |
| `np.unique(arr)` | 종류만 | 공구번호 1가지 |
| `np.array_equal(a, b)` | 두 배열이 같나 | `True` |
| `np.sort(arr)` | 정렬된 새 배열 | `np.sort(tq)[-5:]` |

---

## 2. 개념별 메모

### 2-1. 리스트 vs 배열 - 곱셈이 다르다
```python
temps = [30, 30, 31, 29]
arr = np.array(temps)
print(temps * 2)
print(arr * 2, arr + 5)
```
```
[30, 30, 31, 29, 30, 30, 31, 29]
[60 60 62 58] [35 35 36 34]
```
- 리스트 `* 2` = 이어 붙이기, `+ 5` = TypeError. 배열은 값마다 계산.

### 2-2. 배열은 자료형이 하나
```python
print(np.array([1, 2, 3.5]), np.array([1, 2, 3.5]).dtype)
```
```
[1.  2.  3.5] float64
```
- 소수가 하나라도 섞이면 전부 소수로 맞춘다. `int64` = 정수, `float64` = 소수.

### 2-3. 규칙적인 배열
```python
print(np.arange(0, 12, 3), np.linspace(0, 12, 5))
print(np.zeros(3), np.full(3, 7))
```
```
[0 3 6 9] [ 0.  3.  6.  9. 12.]
[0. 0. 0.] [7 7 7]
```
- **arange 는 간격(끝 제외), linspace 는 개수(끝 포함)**. 간격이 소수면 linspace 가 안전.

### 2-4. 구조 물어보기 (괄호 없음)
```python
table = np.array([[30, 15.44, 4603], [30, 18.69, 4603]])
print(table.shape, table.ndim, table.size, table.dtype)
```
```
(2, 3) 2 6 float64
```
- shape 는 **(행, 열)**. 파일을 읽으면 다음 줄은 거의 항상 `print(x.shape)`.

### 2-5. 모양 바꾸기
```python
seq = np.arange(12)
print(seq.reshape(3, 4))
print(seq.reshape(-1, 2).shape)
```
```
[[ 0  1  2  3]
 [ 4  5  6  7]
 [ 8  9 10 11]]
(6, 2)
```
- 가로부터 채운다. 개수가 안 맞으면(`reshape(5, 3)`) ValueError. 모양에 '뜻' 이 생기는 건 아니다.

### 2-6. CSV 를 배열로
```python
MCT = "data/10_mct_tool.csv"
mct = np.loadtxt(MCT, delimiter=",", skiprows=1, usecols=(1, 2, 3, 4, 5), encoding="utf-8-sig")
np.set_printoptions(suppress=True)
print(mct.shape)
print(mct[:2])
```
```
(40, 5)
[[21156.      30.      15.44  4603.       2.  ]
 [15611.      30.      18.69  4603.       2.  ]]
```
- `skiprows=1` 로 헤더를 건너뛴다(글자는 숫자 배열에 못 담음). 열 이름은 `csv` 로 따로 읽는다.
- 공구번호(`43000007`)처럼 **숫자처럼 생긴 이름표**는 평균 내도 뜻 없음 -> `usecols` 로 뺐다.
- `4.3000007e+07` = 4.3000007 x 10의 7제곱 = 43000007. 보기 방식일 뿐.

### 2-7. 꺼내기 (인덱싱 · 슬라이싱)
```python
cur = mct[:, 2]          # 전류 열 전체 (40개)
print(mct[0, 2], mct[0], cur[1:4])
```
```
15.44 [21156.      30.      15.44  4603.       2.  ] [18.69 62.48 18.37]
```
- 쉼표 앞 = 행, 뒤 = 열. `:` = "이 방향 전부".
- 번호로 넘기면 IndexError, 구간으로 넘기면 조용히 있는 것만 준다(`mct[38:50].shape` -> `(2, 5)`).

### 2-8. 브로드캐스팅 - 값 하나가 전부에 닿는다
```python
scaled = (cur - cur.min()) / (cur.max() - cur.min())   # 정규화 0~1
z = (cur - cur.mean()) / cur.std()                     # 표준화 (Z-score)
print(np.round(z[z > 2], 2))
```
```
[3.02 2.98 3.17]
```
- 개수가 같거나, 한쪽이 값 하나일 때만 된다. 3개 + 2개는 ValueError.
- **괄호 필수**: `cur - cur.min() / cur.max()` 는 나눗셈이 먼저 -> 오류 없이 엉뚱한 답.

### 2-9. 조건으로 고르기 (불리언 인덱싱)
```python
print((cur > 50)[:5])
print(cur[cur > 50], (cur > 50).sum(), (cur > 50).mean())
print(np.where(cur > 50)[0])
```
```
[False False  True False False]
[62.48 62.06 64.48] 3 0.075
[2 7 9]
```
- 1단계 조건 -> True/False 배열, 2단계 대괄호가 고른다.
- `.sum()` = 참인 개수, `.mean()` = 참인 비율.

### 2-10. 조건으로 '줄' 통째로 + 묶음 비교
```python
tq, rpm = mct[:, 4], mct[:, 3]
print(mct[tq > 100])
usual = rpm == 4603
print(round(tq[usual].mean(), 2), round(tq[~usual].mean(), 2), usual.sum() + (~usual).sum())
```
```
[[15634.      30.      64.48  3632.     147.  ]
 [15634.      30.      46.43  3143.     146.  ]]
2.37 35.7 40
```
- 토크로 만든 조건을 다른 열(전류·회전수)에 써도 된다(길이만 같으면). "A 가 튈 때 B 는?"
- 회전수 떨어지고 전류 오른 순간 토크가 튐 -> **같이 움직였다**까지가 사실. 원인은 현장 확인.

### 2-11. 통계 - 평균과 중앙값을 같이
```python
print(round(tq.mean(), 2), np.median(tq))
print(round(cur.std(), 4), round(cur.std(ddof=1), 4))
```
```
10.7 2.0
12.8947 13.0589
```
- 토크는 보통 2인데 146·147 두 줄이 평균을 10.7 로 끌어올림. 평균과 중앙값이 벌어지면 튀는 값 신호.
- 표준편차: NumPy 기본 분모 N(ddof=0), Pandas 기본 N-1(ddof=1).

### 2-12. axis - 이 단원의 핵심
```python
down = mct.mean(axis=0)     # 위->아래로 훑음 = 열별 평균 5개
across = mct.mean(axis=1)   # 왼->오로 훑음 = 행별 평균 40개
print(len(down), len(across), round(down[0], 2), round(across[0], 2))
```
```
5 40 15012.02 5161.29
```
- 5161.29 는 사이클타임+온도+전류+회전수+토크를 섞은 평균 -> **뜻 없음, 오류도 없음.**
- 외우기: **axis=0 -> 값 개수 = 열 수 / axis=1 -> 값 개수 = 줄 수 / 안 주면 전부 1개.**

---

## 3. 자주 틀리는 것

**① 정수 배열에 소수를 넣는다 (함정 ①)**
```python
ints = np.array([1, 2, 3]); ints[0] = 2.7    # [2 2 3]  0.7 이 조용히 사라짐
flo = np.array([1.0, 2.0, 3.0]); flo[0] = 2.7  # [2.7 2. 3.] 맞음
```
- `np.arange(40)` 그릇은 정수, `np.zeros(40)` 그릇은 소수.

**② astype(int) 를 반올림으로 착각 (함정 ②)**
```python
raw = np.array([1.7, -1.7, 2.3, 3.9])
raw.astype(int)              # [ 1 -1  2  3]  버림
np.round(raw).astype(int)    # [ 2 -2  2  4]  반올림해서 정수로
np.floor(raw)                # [ 1. -2.  2.  3.] 내림
```
- `np.round(2.5)` 는 `2.0` (딱 가운데는 짝수 쪽). `np.round(0.5)` 도 `0.0`.

**③ 결과를 변수에 안 담는다**
```python
raw.astype(int)          # 틀림: 아무 일도 안 일어남 (원본 그대로)
ints = raw.astype(int)   # 맞음  (reshape 도 똑같다)
```

**④ 대괄호 빠뜨림 / 속성에 괄호**
```python
np.array(1, 2, 3)     # TypeError -> np.array([1, 2, 3])
table.shape()         # TypeError: 'tuple' object is not callable -> table.shape
cur.mean              # 오류 없이 <built-in method ...> 가 찍힘 -> cur.mean()
cur.median()          # AttributeError -> np.median(cur)
```

**⑤ 배열에 and / or / not**
```python
(cur > 50) and (tq > 100)    # ValueError: The truth value of an array ... is ambiguous
(cur > 50) & (tq > 100)      # 맞음. 조건마다 괄호 필수
~usual                       # not usual 대신
```

**⑥ np.where 뒤에 [0] 빠뜨림**
```python
np.where(cur > 50)       # (array([2, 7, 9]),)  튜플로 감싸져 나옴
np.where(cur > 50)[0]    # [2 7 9]
```

**⑦ 평균만 보고한다 (함정 ③)**
- "토크 평균 10.7" X -> "토크는 보통 2(중앙값), 40줄 중 2줄에서 146·147" O.

**⑧ 표준편차 도구끼리 비교 (함정 ④)**
- NumPy `12.89` vs Pandas `13.06`. 비교할 땐 `ddof` 를 맞춘다.

**⑨ axis 를 바꿔 쓴다 (함정 ⑤, 가장 위험)**
```python
mct.mean(axis=1)   # 틀림: "열별 평균" 을 원했는데 40개(행별) -> 5161.29 같은 뜻 없는 숫자
mct.mean(axis=0)   # 맞음: 5개
mct.mean()         # 2차원에 axis 없이 -> 200개 섞은 3857.79, 뜻 없음
```
- 5행 5열처럼 행=열 수면 개수로도 못 잡는다 -> 한 줄을 손으로 검산.

**⑩ 행·열 순서를 뒤집는다**
```python
mct[0, 2]   # 15.44 (0번 줄, 2번 열)
mct[2, 0]   # 15633. 둘 다 있는 자리라 오류 없이 틀림
```

**⑪ 슬라이스 범위를 넘겨도 모른다**
```python
mct[38:50].shape   # (2, 5)  10줄인 줄 알았는데 2줄. 꺼낸 다음 shape 확인
```

**⑫ 소수를 == 로 비교**
```python
23.5825 == 23.582500000000003   # False. 소수는 >, < 범위나 round 로
```

---

## 4. 30초 복습 체크리스트

- [ ] 리스트 `* 2` 는 이어 붙이기, 배열 `* 2` 는 값마다 두 배
- [ ] arange = 간격·끝 제외·정수 / linspace = 개수·끝 포함·소수
- [ ] shape·ndim·size·dtype 은 괄호 없음, mean()·std() 는 괄호 있음
- [ ] 정수 배열에 넣은 소수는 잘린다. astype(int) 는 버림
- [ ] astype·reshape 결과는 변수에 담는다
- [ ] loadtxt: `delimiter=",", skiprows=1, usecols=..., encoding="utf-8-sig"`
- [ ] `arr[:, 열]` 로 열 꺼내기, `arr[조건]` 으로 고르기
- [ ] 배열 조건은 `&` `|` `~` (and/or/not 금지), 조건마다 괄호
- [ ] `.sum()` = 개수, `.mean()` = 비율 (True/False 배열에서)
- [ ] 평균과 중앙값을 같이 본다. median 만 `np.median()`
- [ ] std 는 NumPy ddof=0, Pandas ddof=1
- [ ] axis=0 -> 열별(값 = 열 수), axis=1 -> 행별(값 = 줄 수)
- [ ] 나눈 묶음의 개수 합 = 전체인지 검산
