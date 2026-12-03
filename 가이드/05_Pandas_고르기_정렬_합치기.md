# 05. Pandas - 고르기 · 정렬 · 합치기

> **한 줄 요약**: 줄은 `loc`(이름표)·`iloc`(번호)로, 조건은 `(조건) & (조건)` 으로 고르고, `sort_values` 로 세우고, `merge` 로 대장을 붙인다. **고르거나 합친 뒤에는 줄 수를 센다.**

- 원본: `05_Pandas_고르기_정렬_합치기.py` (교재 13단원)
- 데이터 (다이캐스팅 설비)
  - `13_diecasting_shot.csv` → `shot` 200행 8열, 빈 칸 70개 (숫자 열 5개에 14개씩)
    - 샷 · 설비ID · 실린더압력 · 주조압력 · 사이클타임 · 비스킷두께 · 형체력 · 품질등급(양품 162 · 불량 20 · 주의 18)
  - `13_diecasting_master.csv` → `master` 5행 5열 (설비ID · 라인 · 도입연도 · 정격형체력 · 담당반)
  - `13_diecasting_small.csv` → `small` 30행, 빈 칸 0
  - 로그에만 DIE-C-01(15줄), 대장에만 DIE-D-01 → merge 함정의 원인
- 기억할 문장 셋
  1. **이름으로 고를 때는 loc, 번호로 고를 때는 iloc.**
  2. **조건 두 개는 & 로 엮고, 각 조건은 괄호로 감싼다.**
  3. **합친 다음에는 줄 수를 센다.**

---

## 1. 핵심 문법 표

| 문법 | 뜻 | 한 줄 예시 |
|---|---|---|
| `df.loc[줄, 열]` | 이름표로 고르기 (끝 포함) | `small.loc[0:2, ["설비ID", "형체력"]]` |
| `df.iloc[줄, 열]` | 번호로 고르기 (끝 제외, 음수 OK) | `small.iloc[-3:]` |
| `df.at[i, "열"]` / `df.iat[i, j]` | 칸 하나 | `small.at[0, "형체력"]` → 258.0 |
| `reset_index(drop=True)` | 이름표를 0,1,2… 로 다시 | `bad.reset_index(drop=True)` |
| `set_index("열")` | 열을 이름표로 올리기 | `small.set_index("설비ID").loc["DIE-A-01"]` |
| `df["열"] > 값` | 참·거짓 목록(마스크) | `mask = shot["형체력"] > 300` |
| `df.loc[마스크, 열]` | 조건으로 줄 고르기 (기본형) | `shot.loc[mask, "형체력"].mean()` |
| `&` `\|` `~` | 그리고 / 또는 / 반대 | `(a > 1) & (b < 2)` |
| `s.between(a, b)` | a 이상 b 이하 | `shot["사이클타임"].between(20, 21)` |
| `s.isin([...])` | 목록 안에 있나 | `shot["품질등급"].isin(["불량", "주의"])` |
| `s.str.startswith/contains/strip/upper` | 글자 조건·정리 | `shot["설비ID"].str.startswith("DIE-A")` |
| `df.query("조건")` | 조건을 글자로 (안에서는 and) | `shot.query("형체력 > @limit")` |
| `isna()` / `notna()` | 비었나 / 값 있나 | `shot["형체력"].isna().sum()` → 14 |
| `.copy()` | 따로 쓰는 새 표 | `part = shot.loc[mask].copy()` |
| `sort_values(열, ascending=False, kind="stable")` | 줄 세우기 | `shot.sort_values(["품질등급", "형체력"], ascending=[True, False])` |
| `na_position="first"` | 빈 칸을 앞으로 | `sort_values("형체력", na_position="first")` |
| `sort_index()` | 이름표 순으로 | `top.sort_index()` |
| `nlargest(n, 열)` / `nsmallest` | 큰/작은 n개 (빈 칸 자동 제외) | `shot.nlargest(5, "형체력", keep="all")` |
| `pd.merge(왼, 오, on=, how=)` | 키로 옆에 붙이기 | `pd.merge(shot, master, on="설비ID", how="left")` |
| `indicator=True` | `_merge` 열(both/left_only/right_only) | 안 붙은 줄 세기 |
| `validate="many_to_one"` | 오른쪽 키 중복이면 멈춤 | 기준표 붙일 때 |
| `left_on=` `right_on=` / `suffixes=` | 키 이름이 다를 때 / 겹치는 열 꼬리표 | `suffixes=("_측정", "_기준")` |
| `pd.concat([a, b], ignore_index=True)` | 아래로 쌓기 (`axis=1` 좌우) | 1월+2월 로그 |

---

## 2. 개념별 메모

### 2-1. loc - 이름표로
```python
small.loc[0]                    # 줄 하나 -> Series (세로로 섬)
small.loc[[0, 2, 4]]            # 목록 -> DataFrame (3, 8)
small.loc[0:2, "설비ID":"주조압력"]  # 구간 + 열 구간 -> (3, 3), 끝 포함
small.loc[:, "형체력"]           # 콜론 하나 = 전부
```

### 2-2. iloc - 번호로
```python
small.iloc[-1]["샷"]            # 30  (마지막 줄)
small.iloc[0:2, 1:4]            # 1·2·3번 열(설비ID·실린더압력·주조압력), 4 는 빠짐
small.iloc[25:]["샷"].tolist()  # [26, 27, 28, 29, 30]
```
- 열은 되도록 이름(loc)으로. 번호는 세어 봐야 안다.

### 2-3. 거르면 번호가 따라온다
```python
bad = small[small["품질등급"] == "불량"]
bad.index.tolist()      # [4, 9, 14, 19, 24, 29]  - 0,1,2 가 아님
bad.iloc[0]["샷"]       # 5  (표의 첫 줄)
bad.loc[0]              # KeyError: 0  (이름표 0 은 없음)
bad.reset_index(drop=True).index.tolist()   # [0, 1, 2, 3, 4, 5]
```
- **"표의 첫 줄" 은 언제나 `iloc[0]`.**
- `set_index("설비ID")` 하면 `loc["DIE-A-01"]` 로 그 설비 5줄을 한 번에 (평균 255.20).

### 2-4. 마스크로 줄 고르기
```python
mask = shot["형체력"] > 300      # 길이 200 의 bool Series, True 80개
shot.loc[mask].shape             # (80, 8)
shot.loc[mask, "형체력"].mean()  # 367.57
shot.loc[~mask].shape            # (120, 8)  80 + 120 = 200
```

### 2-5. 조건 여러 개
```python
heavy = shot["형체력"] > 350      # 77줄
slow  = shot["사이클타임"] > 30   # 84줄
(heavy & slow).sum()   # 77    둘 다
(heavy | slow).sum()   # 84    하나라도
(~heavy).sum()         # 123   반대 (빈 칸 14줄 포함)
```
- 검산: `&` 는 작은 쪽보다 클 수 없고, `|` 는 큰 쪽보다 작을 수 없다.

### 2-6. between · isin · str
```python
shot["사이클타임"].between(20, 21).sum()                      # 70 (양 끝 포함)
shot["사이클타임"].between(20, 21, inclusive="neither").sum()  # 64
shot["품질등급"].isin(["불량", "주의"]).sum()                  # 38
(~shot["설비ID"].isin(master["설비ID"])).sum()                 # 15  (대장에 없는 설비)
shot["설비ID"].str.split("-").str[1].value_counts().to_dict() # {'A': 111, 'B': 74, 'C': 15}
```
- `.str` 은 글자 열에만. 숫자 열에 쓰면 AttributeError.

### 2-7. query
```python
shot.query("형체력 > 350 and 사이클타임 > 30").shape   # (77, 8)  - 따옴표 안은 and
shot.query("품질등급 in ['불량', '주의']").shape       # (38, 8)
limit = 370; shot.query("형체력 > @limit").shape      # (38, 8)  - 밖의 변수는 @
spaced.query("`사이클 타임` < 21")                    # 공백 든 열 이름은 백틱
```

### 2-8. 정렬
```python
rank = shot.sort_values("형체력", ascending=False)   # 1등: 샷 172 (384.0)
rank.index[:5].tolist()                             # [171, 162, 166, 168, 169] - 줄이 통째로 이동
shot["설비ID"].value_counts().sort_values()          # Series 는 열 이름 없이
shot.nlargest(5, "형체력")["샷"].tolist()            # [172, 163, 167, 169, 170]
```
- 원본은 그대로다. `rank = ...` 처럼 변수에 담아 쓴다.
- `nlargest(..., keep="all")` : 경계 동점을 전부 넣어 5개가 6줄이 될 수 있다.

### 2-9. merge
```python
joined = pd.merge(shot, master, on="설비ID")     # (185, 12)  열: 8 + 5 - 키 1
joined["형체력비율"] = (joined["형체력"] / joined["정격형체력"] * 100).round(1)
```
- 대장의 한 줄이 로그의 여러 줄에 복사된다 (DIE-A-01 정격형체력: 대장 1번 → 63번).
- `pd.merge(a, b, ...)` 와 `a.merge(b, ...)` 는 같다.

| how | 줄 수 | 뜻 |
|---|---|---|
| inner (기본) | 185 | 양쪽에 다 있는 키만 |
| left | 200 | 왼쪽(로그) 전부 |
| right | 186 | 오른쪽(대장) 전부 |
| outer | 201 | 양쪽 전부 |

```python
chk = pd.merge(shot, master, on="설비ID", how="outer", indicator=True)
chk["_merge"].value_counts()   # both 185 / left_only 15 / right_only 1
```

### 2-10. concat
```python
pd.concat([small.iloc[:3], small.iloc[-2:]]).index.tolist()                    # [0, 1, 2, 28, 29]
pd.concat([small.iloc[:3], small.iloc[-2:]], ignore_index=True).index.tolist() # [0, 1, 2, 3, 4]
```
- **merge 뒤엔 줄 수, concat 뒤엔 열 수와 빈 칸 수**를 센다.

---

## 3. 자주 틀리는 것 (원본의 함정 ①~⑧)

여덟 중 오류가 꼭 나는 건 ③ 하나. 나머지는 줄 수나 값만 조용히 달라진다.

**① 같은 0:5 인데 줄 수가 다르다**
```python
len(small.loc[0:5])    # 6  (끝 포함)
len(small.iloc[0:5])   # 5  (끝 제외)
```
섞어 쓰면: `iloc[0, "형체력"]` ValueError / `loc[0, 2]` KeyError / `iloc[100]` IndexError. **KeyError = 이름 문제(loc), IndexError = 번호 문제(iloc).**

**② 거른 표에서 loc 에 번호를 짐작해 넣기**
```python
bad.loc[0]      # 틀림: KeyError (이름표가 [4, 9, ...])
bad.iloc[0]     # 맞음
```

**③ and 를 쓰거나 괄호를 빼면 터진다**
```python
shot[(shot["형체력"] > 350) and (shot["사이클타임"] > 30)]   # ValueError: truth value ... ambiguous
shot[shot["형체력"] > 350 & shot["사이클타임"] > 30]         # TypeError: ... 'rand_' ...
shot[(shot["형체력"] > 350) & (shot["사이클타임"] > 30)]     # 맞음: 77줄
```
`&` 가 `>` 보다 먼저 계산돼서 괄호가 필수. 메시지에 `rand_` 가 보이면 괄호 빠진 것. (query 안에서만 `and`.)

**④ 정렬하면 빈 칸은 맨 뒤 = '제일 큰 값' 자리**
```python
shot.sort_values("형체력")["형체력"].tail(3).tolist()   # 틀림: [nan, nan, nan]
shot["형체력"].max()                                     # 맞음: 384.0
shot.sort_values("품질등급")                              # 같은 값끼리 순서 보장 X
shot.sort_values("품질등급", kind="stable")               # 맞음: 원래 순서 유지
```
"제일 큰 것" 은 `max()` · `nlargest()` 로 묻는다. 결과를 남길 정렬엔 `kind="stable"`.

**⑤ how 를 안 적으면 inner - 짝 없는 줄이 조용히 사라진다**
```python
pd.merge(shot, master, on="설비ID")              # 185줄 (15줄 증발)
pd.merge(shot, master, on="설비ID", how="left")  # 200줄 - "모든 샷에 정보를"
```
어느 how 인지는 **질문이 정한다**. 합치기 전(`isin` 15)과 후(`left_only` 15)를 맞춰 본다.

**⑥ 빈 칸이 생기면 정수 열이 실수로 (2024 → 2024.0)**
```python
pd.merge(shot, master, on="설비ID", how="left")["도입연도"].dtype   # float64
full["도입연도"].astype("Int64")                                    # 대문자 I: 정수 + <NA>
```
값은 같지만(2024 == 2024.0) 글자로 바꾸면 '2024.0'. merge 뒤엔 dtype 확인.

**⑦ 키가 중복이면 줄이 곱해진다**
```python
pd.merge(shot, dup, on="설비ID").shape   # (248, 12)  185 + 63 - 샷 1번이 두 번
len(dup) == dup["설비ID"].nunique()      # False -> 중복 있음
pd.merge(shot, dup, on="설비ID", validate="many_to_one")   # MergeError 로 멈춤 (맞음)
```

**⑧ 안 보이는 공백·대소문자로 조용히 안 붙는다**
```python
[repr(v) for v in dirty["설비ID"]]   # "'DIE-A-01 '" ← 끝에 공백
dirty["설비ID"] = dirty["설비ID"].str.strip().str.upper()   # 고친 뒤 indicator 로 다시 센다
```
순서: `indicator=True` → left_only 세기 → `repr()` 로 키 보기 → 양쪽 dtype → strip/upper → 다시 세기.

**기타**
- 빈 칸은 `> 300` 에도 `<= 300` 에도 안 들어간다 (80 + 106 = 186 ≠ 200). 합이 안 맞으면 빈 칸부터 의심.
- `~(조건)` 은 빈 칸 줄을 반대쪽에 넣는다 (80 + 120 = 200). 어느 쪽으로 셌는지 밝힌다.
- 거른 표를 고쳐도 원본은 그대로 (pandas 3 Copy-on-Write). 새 열 더할 거면 `.copy()`.
- `concat(axis=1)` 은 순서가 아니라 **이름표**로 짝을 맞춘다. 어긋나면 (6, 3) 처럼 빈 칸투성이.
- `value_counts()` 는 빈 칸을 안 센다 → `value_counts(dropna=False)`.

---

## 4. 30초 복습 체크리스트

- [ ] `loc` 은 끝 포함, `iloc` 은 끝 제외 - 고른 뒤 `len()` 을 찍었나?
- [ ] 거른 표의 첫 줄은 `iloc[0]` 으로 꺼냈나?
- [ ] 조건마다 괄호, 연결은 `&` `|` `~` (query 안에서만 `and`)?
- [ ] 조건으로 나눠 센 합이 전체와 다르면 빈 칸을 의심했나?
- [ ] 최댓값을 정렬 꼬리(tail)가 아니라 `max()` / `nlargest()` 로 구했나?
- [ ] 결과를 남기는 정렬에 `kind="stable"` 을 붙였나?
- [ ] merge 에 `how` 를 적었나? 붙이기 전·후 줄 수를 맞춰 봤나?
- [ ] `indicator=True` 로 안 붙은 줄을 세 봤나? 기준표엔 `validate="many_to_one"`?
- [ ] merge 뒤 정수 열이 float64 가 됐는지 dtype 을 봤나?
