# 03 NumPy - 센서데이터와 이상 탐지 - 문법 메모장

> **한 줄 요약**: 센서 열을 합치고(column_stack), 빈 칸(nan)을 다루고, 자를 맞춘 뒤(Z-score) 이상한 시점을 찾는다.
> 기억할 문장: **"이상한 값은 자기가 평균과 표준편차를 끌어올려 자기를 숨긴다."**

- 원본: `03_NumPy_센서데이터와_이상탐지.py` (교재 11단원)
- 데이터
  - `data/11_diecasting_series.csv` 50행 5열, 빈 칸 0, 열 이름 한글: 시점·사이클타임·실린더압력·주조압력·형체력
  - `data/11_hydraulic_cooler.csv` 50행 6열, vibration 에 빈 칸 6, 열 이름 영어, **맨 앞 BOM**: cycle·oil_temperature·vibration·cooling_efficiency·cooling_power·status(고장=1)
- 실습: `실습/단원별_문제/03_NumPy_센서데이터와_이상탐지.py`
- 이 단원 표준편차는 전부 NumPy 기본(분모 N).

---

## 1. 핵심 문법 표

| 문법 | 뜻 | 한 줄 예시 |
|---|---|---|
| `np.column_stack([a, b])` | 1차원들을 **칸**으로 세움 | (3,)+(3,) -> (3, 2) |
| `np.vstack([a, b])` | 위아래로 쌓음(**줄**) | -> (2, 3) |
| `np.hstack([a, b])` | 한 줄로 이어 붙임 | -> (6,) 길이 달라도 오류 없음 |
| `arr.T` | 행·열 뒤바꾸기(전치) | (4, 50) -> (50, 4) |
| `np.genfromtxt(f, delimiter=",", skip_header=1, encoding="utf-8-sig")` | 빈 칸을 nan 으로 읽기 | **skip_header** (skiprows 아님) |
| `np.isnan(arr)` | nan 인 자리 True | `np.isnan(vib).sum()` -> 6 |
| `np.nanmean` `nanstd` `nansum` `nanmin` `nanmax` | nan 빼고 계산 | `np.nanmean(vib)` |
| `~np.isnan(x)` | nan 아닌 자리 | 성한 값 개수 |
| `np.where(조건, A, B)` | 조건이면 A, 아니면 B | 결측을 평균으로 채우기 |
| `(x - min) / (max - min)` | 정규화(0~1) | 최소 0, 최대 1 |
| `np.clip(x, 0, 1)` | 범위 안으로 자르기 | 1.18 -> 1.0 |
| `(x - mean) / std` | 표준화 = Z-score | 평균 0, 표준편차 1 |
| `np.abs(z) > 3` | 3시그마 규칙 | 이상 후보 |
| `arr.argmax()` / `argmin()` | 최대/최소의 **자리** | `cycle[z.argmax()]` |
| `np.percentile(x, [25, 75])` | 1·3사분위수 | IQR = Q3 - Q1 |
| `np.convolve(x, np.ones(k)/k, mode="valid")` | 이동평균 | 개수 50 -> 50-k+1 |
| `np.diff(x)` | 차분(앞 값과의 차이) | 개수 50 -> 49 |
| `np.cumsum(x)` | 누적합 | 차분 되돌리기 |
| `np.concatenate([a, b])` | 배열 이어 붙이기 | `[[0.0], cumsum]` |
| `np.allclose(a, b)` | 아주 작은 오차는 같다고 비교 | 소수 비교용 |
| `.any(axis=1)` / `.all(axis=1)` | 하나라도 / 전부 True | 시점별 판정 |
| `np.ones(n, dtype=bool)` | 전부 True 인 표 | 반복 제거의 시작 |
| `"%.4f" % 값` / `"%-10s"` | % 서식 (소수 4자리 / 왼쪽 10칸) | `"%.4f / %.4f" % tuple(arr)` |
| `np.savetxt(f, arr, delimiter=",", header=.., comments="", fmt="%.3f", encoding="utf-8-sig")` | 배열을 CSV 로 저장 | comments="" 없으면 `# ` 붙음 |
| `np.set_printoptions(precision=2, suppress=True)` | 소수 2자리만 보이기 | 0.0044 가 `0.` 으로 보임 |
| `time.perf_counter()` | 정밀 시간 재기 | 전후 차이 |

---

## 2. 개념별 메모

### 2-1. 숨은 글자(BOM) 확인
```python
head = open("data/11_hydraulic_cooler.csv", encoding="utf-8").readline().strip()
print(repr(head.split(",")[0]))
```
```
'\ufeffcycle'
```
- `encoding="utf-8-sig"` 로 읽으면 `'cycle'`. 없는 파일에 붙여도 문제 없으니 늘 붙인다.

### 2-2. 흩어진 센서를 하나로 - column_stack
```python
DIE = "data/11_diecasting_series.csv"
tick, ct, cyl, inj, clamp = [np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=i, encoding="utf-8-sig") for i in range(5)]
sensors = np.column_stack([ct, cyl, inj, clamp])
print(sensors.shape, sensors.mean(axis=0))
```
```
(50, 4) [201.21 225.78 820.54 302.26]
```
- 합친 뒤 **size(200 = 50x4) 확인**. 사이클타임 평균 201 인데 값은 20 대 -> 6170 하나가 끌어올림.

### 2-3. 쌓는 방향 세 가지
```python
a, b = np.array([1.0, 2.0, 3.0]), np.array([10.0, 20.0, 30.0])
print(np.column_stack([a, b]).shape, np.vstack([a, b]).shape, np.hstack([a, b]).shape)
```
```
(3, 2) (2, 3) (6,)
```
- 센서를 vstack 하면 (4, 50) -> axis 방향이 뒤집힌다. `.T` 로 바꾸면 column_stack 과 같다.
- 길이 50 과 49: column_stack·vstack 은 ValueError(`... index 0 has size 50 and ... index 1 has size 49`), **hstack 은 (99,) 로 조용히 붙음.**

### 2-4. 빈 칸 있는 파일 - genfromtxt
```python
COOL = "data/11_hydraulic_cooler.csv"
cool = np.genfromtxt(COOL, delimiter=",", skip_header=1, encoding="utf-8-sig")
cycle, oil, vib, eff, power, status = cool.T   # 열 6개를 한 번에 나눠 담기
print(cool.shape, np.isnan(cool).sum(axis=0))
```
```
(50, 6) [0 0 6 0 0 0]
```
- 같은 파일을 loadtxt 로 읽으면 `ValueError - could not convert string '' to float64 at row 5, column 3.`
- 빈 칸 시점 `[ 6 13 20 27 34 41]` - 7칸마다 규칙적. 위치가 원인의 단서.

### 2-5. nan 은 전염된다 -> nan 함수로 피한다
```python
print(vib.mean(), "%.4f" % np.nanmean(vib))
alive = (~np.isnan(vib)).sum()
print(alive, "%.4f %.4f" % (np.nansum(vib) / alive, np.nansum(vib) / 50))
```
```
nan 0.5660
44 0.5660 0.4981
```
- nanmean 은 **성한 44개**로 나눈 평균(nansum / 44 와 같음).
- 서식 없이 찍으면 `0.5660000000000001` 처럼 끝자리 오차가 보인다. 보고용은 `"%.4f"` 나 `round()`.
- 44로 나눌지 50으로 나눌지는 빈 칸의 이유가 정한다(모름이면 44, 실제 0 이면 50).

### 2-6. 결측을 평균으로 채우면
```python
filled = np.where(np.isnan(vib), np.nanmean(vib), vib)
print("%.4f %.4f / %.4f %.4f" % (filled.mean(), filled.std(), np.nanmean(vib), np.nanstd(vib)))
```
```
0.5660 0.1101 / 0.5660 0.1173
```
- 평균은 그대로, **표준편차는 줄어든다** -> 이상 탐지 기준이 좁아진다. 채웠다면 적어 둔다.

### 2-7. 센서마다 자가 다르다 -> 표준화
```python
for x in (oil, eff):
    print((np.abs(x - np.nanmean(x)) > 2).sum(), end=" ")
print((np.abs(vib - np.nanmean(vib)) > 2).sum())
zvib = (vib - np.nanmean(vib)) / np.nanstd(vib)
print(zvib[-4:])
```
```
21 36 0
[2.93 3.1  3.19 3.36]
```
- "평균에서 2 이상" 규칙: 진동(0.5 근처)은 절대 안 걸리고 냉각효율은 36개. **자가 안 맞는 것.**
- Z-score 로 바꾸면 진동 고장 시점이 3 근처로 드러난다.
- 정규화(0~1)는 튀는 값이 자를 늘려 평소 값이 0 근처에 몰리고, 새 값이 1 을 넘는다(62.0 -> 1.1814, clip 하면 1.0).

### 2-8. 3시그마로 고르기 + argmax
```python
zoil = np.abs(oil - oil.mean()) / oil.std()
print(cycle[zoil > 3].astype(int), "%.4f" % zoil.max(), int(cycle[zoil.argmax()]))
```
```
[47 48 49 50] 3.3893 50
```
- max 는 "1등 기록", argmax 는 "1등이 몇 번째". nan 자리의 |Z| 는 nan -> 비교에서 조용히 빠진다(판정 못 한 것).

### 2-9. 이상치가 자기를 숨긴다 (이 단원 핵심)
```python
z0 = np.abs(ct - ct.mean()) / ct.std()
print("%.2f %.2f %.2f" % (ct.mean(), ct.std(), np.median(ct)), tick[z0 > 3].astype(int))
mask = np.ones(ct.size, dtype=bool)
for turn in range(1, 6):
    m, s = ct[mask].mean(), ct[mask].std()
    far = np.abs(ct - m) / s > 3
    print(turn, tick[far].astype(int))
    if np.array_equal(~far, mask):
        break
    mask = ~far
```
```
201.21 895.21 22.60 [50]
1 [50]
2 [48 50]
3 [43 48 50]
4 [43 46 48 50]
5 [43 46 48 50]
```
- 눈으로는 43·46·48·50 이 수상한데 1차는 50 하나. 6170 이 표준편차를 895 로 키워 문턱을 올렸다.
- 임계값을 2, 1.0 으로 내려도 해결 안 됨 -> **문제는 임계값이 아니라 자(표준편차)**.
- 걸린 것을 빼고 다시 재면 1 -> 2 -> 3 -> 4 개. 뺀 값은 **표시만** 하고 지우지 않는다.

### 2-10. 사분위수(IQR) - 극단값에 안 끌려가는 자
```python
q1, q3 = np.percentile(ct, [25, 75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print(q1, q3, tick[(ct < low) | (ct > high)].astype(int))
```
```
20.9 36.0 [43 46 48 50]
```
- 반복 없이 한 번에 같은 4개. **다른 방법으로 같은 답 = 검산.**
- 단, 값이 두 무리로 갈라진 데이터(예: 주조압력)는 IQR 도 Z 도 못 잡는다 -> 차분을 본다(실습 문제 4).

### 2-11. 이동평균 - 흐름용
```python
ma = np.convolve(oil, np.ones(5) / 5, mode="valid")
print(oil.size, ma.size, oil[-6:], ma[-6:])
```
```
50 46 [36.4 38.9 57.8 57.8 57.8 57.9] [36.34 36.86 41.16 45.44 49.74 54.04]
```
- 들쭉날쭉은 줄지만 **수직 점프가 완만한 경사로 뭉개진다**(3시그마 밖 4 -> 2개).
- 개수가 46 으로 줄고 `ma[0]` 은 1~5의 가운데인 3번 시점 값 -> 시점이 어긋난다.

### 2-12. 차분 - 급변용
```python
gap = np.diff(oil)
print(gap[-6:], "%.1f" % gap.max(), int(cycle[gap.argmax()]), "->", int(cycle[gap.argmax() + 1]))
back = oil[0] + np.concatenate([[0.0], np.cumsum(gap)])
print(np.allclose(back, oil))
```
```
[ 0.1  2.5 18.9  0.   0.   0.1] 18.9 46 -> 47
True
```
- 차분 = 고장이 **시작된 순간**, Z-score = 고장이 **이어지는 구간**. 둘을 같이 쓴다.
- nan 하나는 차분 두 개를 망친다(6개 -> 12개). **결측 처리 먼저**, 그다음 차분·이동평균.

### 2-13. 센서 판정 모으기 - axis 두 방향
```python
three = np.column_stack([oil, eff, power])
hits = np.abs((three - three.mean(axis=0)) / three.std(axis=0)) > 2
votes = hits.sum(axis=1)
print(hits.sum(axis=0), cycle[votes >= 1].astype(int), cycle[votes >= 2].astype(int))
print(np.array_equal(cycle[votes >= 2], cycle[status == 1]))
```
```
[4 4 3] [15 30 36 47 48 49 50] [47 48 49 50]
True
```
- axis=0 = 센서별 개수, axis=1 = 시점별 개수.
- 전력만 걸린 15·30·36 은 **거짓 경보**. "2개 이상" 으로 거르면 status 와 일치.
- any(하나라도) 와 all(전부) 사이에 "몇 개 이상" 기준을 둘 수 있다.

---

## 3. 자주 틀리는 것

**① nan 이 섞인 채로 계산 (함정 ①)**
```python
vib.mean()          # nan (mean·max·sum·std 전부 nan, 오류 없음)
np.nanmean(vib)     # 0.5660
```

**② nan 을 == 로 찾는다 (함정 ②)**
```python
(vib == np.nan).sum()   # 0  (nan == nan 은 False)
np.isnan(vib).sum()     # 6
```
- 조건으로 세면 nan 은 양쪽에서 빠진다: `(vib < 0.6).sum() + (vib >= 0.6).sum()` = 40 + 4 = **44** (50 아님).

**③ 손잡이 이름을 섞는다**
```python
np.genfromtxt(f, skiprows=1)      # TypeError (unexpected keyword)
np.genfromtxt(f, skip_header=1)   # 맞음. loadtxt 는 skiprows
```

**④ 배열 뒤집기에 not**
```python
not np.isnan(vib)    # ValueError (ambiguous)
~np.isnan(vib)       # 맞음
```

**⑤ 자를 안 맞추고 같은 기준 (함정 ③)**
- "평균에서 2 이상" -> 진동 0개, 냉각효율 36개. 표준화(Z) 후에 같은 기준을 쓴다.

**⑥ 3시그마 0개 = 이상 없음? (함정 ④)**
- 아니다. 평균과 중앙값이 크게 다르면(201.21 vs 22.60) Z 를 그대로 믿지 않는다.
- 값을 눈으로 보기 -> 빼고 다시 재기 -> IQR 로도 재기. 실린더압력도 1차 0개, 다시 재면 5개.

**⑦ 이동평균으로 이상 탐지 (함정 ⑤)**
- 급변이 뭉개져 4개 -> 2개, 개수 50 -> 46 으로 시점도 어긋남. **이상 탐지는 원본으로.**

**⑧ hstack 으로 합치고 안심**
```python
np.hstack([ct, cyl[:49]]).shape   # (99,)  길이 틀려도 조용함
np.column_stack([ct, cyl[:49]])   # ValueError -> 오히려 안전
```

**⑨ 화면에 0 이니까 0 이다?**
```python
np.set_printoptions(precision=2)
print(scaled[:5])                    # [0. 0. 0. 0. 0.]
print("%.4f" % scaled[1])            # 0.0044  실제 값
```

**⑩ vstack 결과에 axis=0**
- (4, 50) 에 `mean(axis=0)` -> 시점마다 초·압력·힘을 섞은 382.43 같은 뜻 없는 숫자. 쌓은 뒤 shape 부터.

**⑪ 차분 결과와 시점 짝짓기**
```python
cycle[np.abs(gap) > 1]        # 틀림: gap 은 49개, cycle 은 50개 -> 오류
cycle[:-1][np.abs(gap) > 1]   # 맞음: '시작 시점' (45 -> 46 이면 45)
```

**⑫ savetxt 헤더에 # 이 붙는다**
```python
np.savetxt(path, arr, delimiter=",", header="시점,값")               # 첫 줄 "# 시점,값"
np.savetxt(path, arr, delimiter=",", header="시점,값", comments="")  # 맞음
```

**⑬ 정답(status)을 보고 규칙을 만든다**
- 그건 채점이 아니다. 규칙은 status 없이 만들고 **마지막에** 맞춰 본다. 그리고 이건 '탐지' 지 '예측' 이 아니다.

---

## 4. 30초 복습 체크리스트

- [ ] column_stack = 칸으로(50, 4) / vstack = 줄로(4, 50) / hstack = 한 줄로
- [ ] 합친 뒤 shape·size 확인. 길이 다르면 hstack 만 조용히 붙는다
- [ ] 빈 칸 파일은 `genfromtxt(..., skip_header=1)` -> nan
- [ ] nan 은 `np.isnan()` 으로 찾는다 (== 안 됨)
- [ ] nan 이 섞이면 `np.nanmean` 등 nan 함수. 몇 개로 나눴는지 확인
- [ ] 결측을 평균으로 채우면 표준편차가 줄어든다
- [ ] 센서끼리 비교 전에 표준화: `(x - x.mean()) / x.std()`
- [ ] 3시그마: `np.abs(z) > 3`. 자리 찾기는 argmax/argmin
- [ ] 이상치는 표준편차를 키워 숨는다 -> 빼고 다시 재기, IQR 로 검산
- [ ] IQR: `q1, q3 = np.percentile(x, [25, 75])`, 경계 `q1 - 1.5*iqr`, `q3 + 1.5*iqr`
- [ ] 이동평균 = 흐름(급변 뭉개짐, 개수 줄어듦) / 차분 = 급변(개수 1 줄어듦)
- [ ] 결측 처리 -> 자 맞추기 -> 이상 탐지 순서
- [ ] `.sum(axis=0)` 센서별, `.sum(axis=1)` 시점별. "2개 이상" 으로 거짓 경보 거르기
