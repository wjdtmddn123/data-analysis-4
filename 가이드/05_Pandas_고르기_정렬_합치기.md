# 05단원. Pandas - 고르기 · 정렬 · 합치기 (교재 13단원)

원본: `05_Pandas_고르기_정렬_합치기.py`. 이 가이드는 원본의 섹션을 같은 순서로 따라가며, 코드 · 실제 화면 · 읽는 법을 정리한 복습용 교재입니다. 출력은 모두 원본 [실제 화면] 그대로입니다(pandas 3 기준).

---

## 머리말

### 앞 단원(04)에서 못 한 일 네 가지

04단원에서는 표를 열고 구조를 봤습니다. 그런데 이런 일은 아직 못 했습니다.

1. 열은 이름으로 골랐지만, **줄은 고르지 못했습니다.**
2. "불량인 줄만 보기" 를 코드로 쓰지 못했습니다.
3. 큰 값부터 줄 세우지 못했습니다. `describe()` 는 요약만 줍니다.
4. 따로 있는 설비 대장을 로그 표에 붙이지 못했습니다.

이 단원에서 넷을 다 합니다. 06~10단원은 여기서 배운 도구를 설명 없이 씁니다.

용어: 로그(log) = 일이 생길 때마다 한 줄씩 쌓이는 기록 표. 여기서는 설비가 부품을 한 번 찍을 때마다 한 줄씩 남긴 표입니다.

### 기억할 문장 셋

1. **"이름으로 고를 때는 loc, 번호로 고를 때는 iloc."**
2. **"조건 두 개는 & 로 엮고, 각 조건은 괄호로 감싼다."**
3. **"합친 다음에는 줄 수를 센다."**

함정 ①~⑧ 중 오류가 꼭 나는 것은 ③ 하나뿐입니다. 나머지는 오류 없이 지나가면서 줄 수나 값만 달라집니다. 그래서 고르거나 합친 뒤에는 줄 수를 세어 봅니다.

### 쓰는 데이터 (세 개, 주조 다이캐스팅 설비)

녹인 금속을 금형에 고압으로 밀어 넣어 부품을 찍는 설비입니다. 한 번 밀어 넣는 것을 "샷" 이라 하고, 샷마다 압력 · 두께 · 형체력을 기록합니다.

용어: 형체력 = 금형을 닫고 있는 힘. 부족하면 금속이 틈으로 샙니다. 설비마다 버틸 수 있는 설계값인 "정격형체력" 이 있고, 그 값은 로그가 아니라 **설비 대장**에 적혀 있습니다.

| 변수 | 파일 | 크기 | 내용 |
|---|---|---|---|
| `shot` | `data/13_diecasting_shot.csv` | 200행 8열, 빈 칸 70개 | 주로 쓰는 로그. 샷 · 설비ID · 실린더압력 · 주조압력 · 사이클타임 · 비스킷두께 · 형체력 · 품질등급. 숫자 열 5개에 빈 칸 14개씩(같은 14줄이 통째로 빔). 품질등급: 양품 162 · 불량 20 · 주의 18 |
| `master` | `data/13_diecasting_master.csv` | 5행 5열 | 설비 대장(기준표). 설비ID · 라인 · 도입연도 · 정격형체력 · 담당반. 설비마다 한 줄 |
| `small` | `data/13_diecasting_small.csv` | 30행 8열, 빈 칸 0 | 로그와 구조가 같은 작은 표. 눈으로 세어 확인용(0~4번 섹션) |

- 로그에는 `DIE-C-01` 이 있는데 대장에는 없고, 대장에는 `DIE-D-01` 이 있는데 로그에는 없습니다. 이 어긋남이 14 · 15번 섹션의 함정을 만듭니다.
- 단위: 압력 bar · 형체력 ton · 사이클타임 초 · 비스킷두께 mm.
- 빈 칸 70개는 이 단원에서 채우지 않습니다(07단원에서).
- 이 파일이 만드는 파일: `outputs/05_Pandas/불량_정렬표.csv`(실습 ②), `outputs/05_Pandas/설비별_점검표.csv`(실습 ③).
- 이 단원에서 안 하는 것: 묶어서 집계 · 상관(06), 빈 칸 처리(07), 이상치 · 중복(08), 그림(09 · 10).

### 시작 코드

```python
import os
import pandas as pd   # 이 단원은 numpy 를 안 씁니다. 도구가 전부 Pandas 안에 있습니다

def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (01~04 와 같은 함수)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)

SHOT = dp("13_diecasting_shot.csv")
MASTER = dp("13_diecasting_master.csv")
SMALL = dp("13_diecasting_small.csv")

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "05_Pandas")
OUT_SHOW = "outputs/05_Pandas"      # 화면에 찍을 경로(윈도우 역슬래시 방지용)
os.makedirs(OUT, exist_ok=True)     # exist_ok=True 가 없으면 두 번째 실행에서 FileExistsError
```

---

## [0] 쓸 표 셋을 열고 생김새 보기

**하는 것 / 왜**: 04단원의 `read_csv` 로 세 파일을 열고, 두 표의 설비ID 가 어긋나는 곳을 찾습니다. 새로 보는 것은 줄이 5개뿐인 설비 대장입니다. 이 어긋남이 뒤의 merge 함정의 원인이라 처음부터 눈으로 봐 둡니다.

**비유**: 도서관 대출대장은 빌릴 때마다 한 줄씩 늘고(= 로그), 책 목록표는 책 한 권에 한 줄입니다(= 대장). 두 공책은 책의 등록번호로 짝을 맞춥니다(= 키).

용어: 기준표 = 자주 안 바뀌는 고정 정보를 모은 작은 표(설비 대장, 품목 마스터, 코드표).
용어: 키(key) = 두 표를 이어 붙일 때 짝을 맞추는 기준 열. 여기서는 `설비ID`. 키는 믿지 말고 확인하고 씁니다(중복 → 16번, 공백 → 18번).

```python
shot = pd.read_csv(SHOT, encoding="utf-8-sig")
master = pd.read_csv(MASTER, encoding="utf-8-sig")
small = pd.read_csv(SMALL, encoding="utf-8-sig")
print("    로그 shape    :", shot.shape, "/ 빈 칸", int(shot.isna().sum().sum()), "개")
print("    대장 shape    :", master.shape, "/ 빈 칸", int(master.isna().sum().sum()), "개")
print("    작은 표 shape :", small.shape, "/ 빈 칸", int(small.isna().sum().sum()), "개")
print("    로그 열 이름:", list(shot.columns))
print("    대장 열 이름:", list(master.columns))

# [0-1] 대장은 다섯 줄이라 통째로
print(master.to_string(index=False))     # index=False: 왼쪽 행 번호 빼고 찍기

# [0-2] 두 표의 설비ID 맞춰 보기
print("    로그의 설비ID:", sorted(shot["설비ID"].unique()))
print("    대장의 설비ID:", sorted(master["설비ID"].unique()))
print("    로그에만 있는 것:", sorted(set(shot["설비ID"]) - set(master["설비ID"])))
print("    대장에만 있는 것:", sorted(set(master["설비ID"]) - set(shot["설비ID"])))

# [0-3] 04단원까지는 열만 골랐습니다. 줄은?
print("    열 하나:", type(shot["형체력"]).__name__, "/ 열 목록:", shot[["샷", "형체력"]].shape)
print("    줄 세 개를 번호로:", small[0:3].shape)
print(small[0:3].to_string())
```

**실제 화면**

```text
[0] 04단원 방식으로 오늘 쓸 표 셋 열기
    기관 단원 13_01 · 13_02 · 13_03 을 한 파일로 봅니다
    로그 shape    : (200, 8) / 빈 칸 70 개
    대장 shape    : (5, 5) / 빈 칸 0 개
    작은 표 shape : (30, 8) / 빈 칸 0 개
    로그 열 이름: ['샷', '설비ID', '실린더압력', '주조압력', '사이클타임', '비스킷두께', '형체력', '품질등급']
    대장 열 이름: ['설비ID', '라인', '도입연도', '정격형체력', '담당반']

[0-1] 대장은 다섯 줄이라 통째로 볼 수 있습니다
    설비ID 라인  도입연도  정격형체력 담당반
DIE-A-01  A  2018    280  1반
DIE-A-02  A  2019    280  1반
DIE-B-01  B  2020    320  2반
DIE-B-02  B  2021    320  2반
DIE-D-01  D  2024    350  3반

[0-2] 두 표의 설비ID 를 맞춰 보면 - 어긋나는 게 있습니다
    로그의 설비ID: ['DIE-A-01', 'DIE-A-02', 'DIE-B-01', 'DIE-B-02', 'DIE-C-01']
    대장의 설비ID: ['DIE-A-01', 'DIE-A-02', 'DIE-B-01', 'DIE-B-02', 'DIE-D-01']
    로그에만 있는 것: ['DIE-C-01']
    대장에만 있는 것: ['DIE-D-01']

[0-3] 04단원까지는 열만 골랐습니다. 줄은요?
    열 하나: Series / 열 목록: (200, 2)
    줄 세 개를 번호로: (3, 8)
   샷      설비ID  실린더압력    주조압력  사이클타임  비스킷두께    형체력 품질등급
0  1  DIE-B-02  214.0  1037.0   20.7   10.0  258.0   양품
1  2  DIE-C-01  217.0  1052.0   20.7   11.0  257.0   양품
2  3  DIE-A-02  215.0  1040.0   20.7   21.0  253.0   주의
```

**읽는 법**

- 로그 (200, 8) 은 샷마다 한 줄로 계속 늘어나는 표, 대장 (5, 5) 는 설비 다섯 대의 고정 정보, 작은 표 (30, 8) 은 눈으로 셀 수 있는 연습용입니다.
- 빈 칸은 로그에만 70개. 조건을 걸 때 빈 칸 줄이 어떻게 되는지는 5번 섹션에서 봅니다.
- 설비ID 가 하나씩 어긋납니다: 로그에만 `DIE-C-01`(대장에 아직 안 올림), 대장에만 `DIE-D-01`(올렸지만 아직 안 돌림). 이 때문에 14번에서 합친 줄 수가 185 · 200 · 186 · 201 로 갈립니다.
- `set(앞) - set(뒤)` 는 숫자 빼기가 아니라 "앞에는 있고 뒤에는 없는 이름" 입니다. `sorted()` 로 감싸면 매번 같은 순서로 찍힙니다.
- 줄은 아직 `small[0:3]` 처럼 번호 구간으로만 고를 수 있습니다. "4 · 9 · 14번 줄만"(1번), "불량인 줄만"(5~6번), "DIE-A-01 의 줄만"(4번)은 아직 못 합니다.

---

## [1] loc - 이름표로 행·열 고르기 (at 까지)

**하는 것 / 왜**: 표 왼쪽의 이름표(인덱스)로 줄을, 열 이름으로 열을 고릅니다. 도구는 `loc` 입니다. 표를 찍으면 왼쪽에 붙는 0 1 2 ... 가 인덱스(행 이름표)입니다.

**비유**: 사물함을 "김하나 칸" 처럼 이름표로 찾으면 loc, "왼쪽에서 세 번째 칸" 처럼 자리로 찾으면 iloc. 지금은 이름표가 0,1,2... 차례라 둘이 같은 칸이지만, 4번 섹션에서 갈라집니다.

용어: 라벨(label) = 이름표. 행 이름표가 인덱스, 열 이름표가 열 이름.
용어: loc = location 에서 온 이름이지만 **이름표로** 고릅니다. "loc 은 이름" 으로 기억. 괄호가 아니라 대괄호 `loc[...]`.

```python
one = small.loc[0]                       # 줄 하나
print("    small.loc[0] 종류:", type(one).__name__, "/ 길이", len(one), "/ dtype", one.dtype)
print(one.to_string())

# [1-1] 줄 여러 개 - 목록으로
picked = small.loc[[0, 2, 4]]
print("    small.loc[[0, 2, 4]] ->", type(picked).__name__, picked.shape)
print(picked.to_string())

# [1-2] 줄 구간 - 콜론으로.  loc[줄, 열]
print("    small.loc[0:2] 줄 수:", len(small.loc[0:2]))
print(small.loc[0:2, ["설비ID", "형체력", "품질등급"]].to_string())

# [1-3] 행과 열을 같이 - 사각형
box = small.loc[0:2, "설비ID":"주조압력"]
print("    small.loc[0:2, '설비ID':'주조압력'] ->", box.shape)
print(box.to_string())
print("    열도 목록으로:", small.loc[0:2, ["샷", "형체력"]].shape)

# [1-4] 칸 하나 - loc 과 at
print("    small.loc[0, '형체력'] :", small.loc[0, "형체력"])
print("    small.at[0, '형체력']  :", small.at[0, "형체력"])
print("    열 하나만 골라 목록으로:", small.loc[0:3, "형체력"].tolist())
```

**실제 화면**

```text
[1] loc - 이름표로 고르기
    small.loc[0] 종류: Series / 길이 8 / dtype object
샷               1
설비ID     DIE-B-02
실린더압력       214.0
주조압력       1037.0
사이클타임        20.7
비스킷두께        10.0
형체력         258.0
품질등급           양품

[1-1] 줄 여러 개 - 목록으로 주기
    small.loc[[0, 2, 4]] -> DataFrame (3, 8)
   샷      설비ID  실린더압력    주조압력  사이클타임  비스킷두께    형체력 품질등급
0  1  DIE-B-02  214.0  1037.0   20.7   10.0  258.0   양품
2  3  DIE-A-02  215.0  1040.0   20.7   21.0  253.0   주의
4  5  DIE-C-01  108.0   522.0  652.3   14.0  222.0   불량

[1-2] 줄 구간 - 콜론으로 주기
    small.loc[0:2] 줄 수: 3
       설비ID    형체력 품질등급
0  DIE-B-02  258.0   양품
1  DIE-C-01  257.0   양품
2  DIE-A-02  253.0   주의

[1-3] 행과 열을 같이 - 사각형이 남습니다
    small.loc[0:2, '설비ID':'주조압력'] -> (3, 3)
       설비ID  실린더압력    주조압력
0  DIE-B-02  214.0  1037.0
1  DIE-C-01  217.0  1052.0
2  DIE-A-02  215.0  1040.0
    열도 목록으로: (3, 2)

[1-4] 칸 하나 - loc 과 at
    small.loc[0, '형체력'] : 258.0
    small.at[0, '형체력']  : 258.0
    열 하나만 골라 목록으로: [258.0, 257.0, 253.0, 254.0]
```

**읽는 법**

| 쓴 것 | 준 것 | 결과 |
|---|---|---|
| `loc[0]` | 줄 하나 | Series 길이 8 |
| `loc[[0, 2, 4]]` | 줄 목록 | DataFrame (3, 8) |
| `loc[0:2]` | 줄 구간 | DataFrame 3줄 |
| `loc[0:2, [...]]` | 줄과 열 | DataFrame 사각형 |

- 하나를 주면 Series, 목록이나 구간을 주면 DataFrame. 그래서 `loc[[0]]` 처럼 하나만 든 목록도 (1, 8) 표가 됩니다.
- `loc[0:2]` 가 2줄이 아니라 **3줄**입니다. loc 은 끝(2)을 포함합니다(3번 섹션).
- `loc[0]` 은 줄 하나가 세로로 섭니다. 글자와 숫자가 섞여 dtype 이 `object` 라 `.mean()` 을 쓸 수 없습니다.
- `loc[줄, 열]` 은 쉼표 앞이 줄, 뒤가 열(엑셀의 "3행 B열" 순서). 열만 고르려면 `loc[:, "형체력"]` 처럼 줄 자리에 콜론만. 콜론 하나 = "전부".
- `'설비ID':'주조압력'` 은 표에 적힌 순서대로 세 열을 자릅니다(가나다순 아님). 열 이름으로 구간 잡기는 loc 만 됩니다.
- `loc[0, "형체력"]` 과 `at[0, "형체력"]` 은 같은 258.0. 차이는 속도뿐입니다.

용어: at = 칸 하나만 꺼내는 전용 도구. 여러 칸을 주면 오류(구간 → KeyError, 목록 → InvalidIndexError). loc 만 써도 충분하고, 남의 코드에서 at 이 보이면 "칸 하나 꺼내는구나" 로 읽으면 됩니다.

팁: `small.loc[0:3, "형체력"].tolist()` 같은 긴 줄은 가장 안쪽 대괄호부터 한 겹씩 읽습니다(① 이름표 0~3 의 형체력 Series → ② 파이썬 목록으로).

---

## [2] iloc - 번호로 행·열 고르기 (iat 까지)

**하는 것 / 왜**: 이름표가 아니라 **위에서 몇 번째인지(위치)**로 고릅니다. 이름표를 안 보니 "맨 오른쪽 칸" 처럼 뒤에서 세는 말도 됩니다(`iloc[-1]`).

용어: iloc = integer location(정수 위치). 02단원에서 배열을 `arr[0]` 으로 고른 것과 같은 방식입니다.

**비유**: iloc 은 급식 줄에서 "앞에서 세 번째 사람", "맨 뒤 사람(-1)" 처럼 서 있는 자리로 부르는 것입니다. 그 사람 이름표에 뭐라고 적혀 있는지는 보지 않습니다.

```python
print("    small.iloc[0] 의 샷 :", small.iloc[0]["샷"], "/ loc[0] 의 샷:", small.loc[0]["샷"])
print("    small.iloc[-1] 의 샷:", small.iloc[-1]["샷"], " 뒤에서 첫 줄입니다")
print("    small.iloc[[0, 2, 4]] 의 샷:", small.iloc[[0, 2, 4]]["샷"].tolist())

# [2-1] 행과 열을 번호로 - 쉼표 순서는 loc 과 같음
print(small.iloc[0:2, 1:4].to_string())
print(small.iloc[[0, 2, 4], [1, 6]].to_string())

# [2-2] 칸 하나 - iloc 과 iat
print("    small.iloc[0, 6] :", small.iloc[0, 6], "/ small.iat[0, 6] :", small.iat[0, 6])
print("    6번 열이 뭔지 세어 보면:", small.columns[6])

# [2-3] 앞에서 몇 줄 · 몇 번째부터 끝까지
print("    small.iloc[:5] 의 샷 :", small.iloc[:5]["샷"].tolist())
print("    small.iloc[25:] 의 샷:", small.iloc[25:]["샷"].tolist())
print("    small.iloc[:5] 와 small.head(5) 가 같나:", small.iloc[:5].equals(small.head(5)))
```

**실제 화면**

```text
[2] iloc - 번호로 고르기
    small.iloc[0] 의 샷 : 1 / loc[0] 의 샷: 1
    small.iloc[-1] 의 샷: 30  뒤에서 첫 줄입니다
    small.iloc[[0, 2, 4]] 의 샷: [1, 3, 5]

[2-1] 행과 열을 번호로 - 쉼표 순서는 loc 과 같습니다
    small.iloc[0:2, 1:4]
       설비ID  실린더압력    주조압력
0  DIE-B-02  214.0  1037.0
1  DIE-C-01  217.0  1052.0
    small.iloc[[0, 2, 4], [1, 6]]
       설비ID    형체력
0  DIE-B-02  258.0
2  DIE-A-02  253.0
4  DIE-C-01  222.0

[2-2] 칸 하나 - iloc 과 iat
    small.iloc[0, 6] : 258.0 / small.iat[0, 6] : 258.0
    6번 열이 뭔지 세어 보면: 형체력

[2-3] 앞에서 몇 줄 · 몇 번째부터 끝까지
    small.iloc[:5] 의 샷 : [1, 2, 3, 4, 5]
    small.iloc[25:] 의 샷: [26, 27, 28, 29, 30]
    small.iloc[:5] 와 small.head(5) 가 같나: True
```

**읽는 법**

- 지금은 `iloc[0]` 과 `loc[0]` 이 같은 줄(샷 1)입니다. 이름표가 0,1,2... 차례라 "0번 이름표" 와 "0번째 줄" 이 같기 때문입니다. 4번 섹션에서 갈라집니다.
- `iloc[-1]` 은 마지막 줄(샷 30). 반면 `loc[-1]` 은 "이름표가 -1 인 줄" 을 찾다가 KeyError 가 납니다.
- 열 번호도 0부터. `1:4` 는 1 · 2 · 3번 열(설비ID · 실린더압력 · 주조압력)이고 4번(사이클타임)은 빠집니다.
- 어느 번호가 어느 열인지는 세어 봐야 압니다. 그래서 **열은 loc 으로 이름을** 쓰고, iloc 의 열 번호는 "앞 두 열" 처럼 위치 자체가 뜻일 때만 씁니다.
- `iloc[:5]` 는 `head(5)` 와 같습니다(True). "위치 25부터 끝까지"(`iloc[25:]`)는 head 로 못 하니 iloc 으로. 07단원에서 `iloc[:125]` · `iloc[125:]` 로 표를 반으로 가릅니다.

용어: iat = at 의 번호 버전. 번호로 칸 하나를 꺼냅니다.

---

## [3] 같은 0:5 인데 줄 수가 다릅니다 (함정 ①)

**하는 것 / 왜**: `loc[0:5]` 와 `iloc[0:5]` 의 줄 수를 비교하고, 둘을 섞어 썼을 때 나는 오류 넷을 봅니다. **이 단원에서 제일 많이 틀리는 자리**입니다. 오류 없이 숫자만 다르게 나옵니다.

**비유**: "12쪽부터 15쪽까지" 는 15쪽도 풉니다(끝 포함 = loc). "12쪽부터 15쪽 앞까지" 는 14쪽까지만(끝 빠짐 = iloc). 그런데 코드는 둘 다 `0:5` 로 똑같이 생겨서 눈으로는 구별이 안 됩니다.

```python
print("    loc[0:5]  :", len(small.loc[0:5]), "줄")
print("    iloc[0:5] :", len(small.iloc[0:5]), "줄")
print("    loc[0:5]  의 샷:", small.loc[0:5, "샷"].tolist())
print("    iloc[0:5] 의 샷:", small.iloc[0:5]["샷"].tolist())

# [3-1] 왜 그런가
print("    파이썬 목록도 같습니다:", [10, 11, 12, 13, 14, 15][0:5])

# [3-2] 섞어 쓰면 - 넷 다 터집니다 (일부러 오류를 내므로 try/except)
try:
    small.iloc[0, "형체력"]
except Exception as e:
    print("    iloc 에 열 이름 ->", type(e).__name__)
try:
    small.loc[0, 2]
except Exception as e:
    print("    loc 에 열 번호  ->", type(e).__name__, ":", e)
try:
    small.loc[100]
except Exception as e:
    print("    loc 에 없는 이름->", type(e).__name__, ":", e)
try:
    small.iloc[100]
except Exception as e:
    print("    iloc 범위 밖    ->", type(e).__name__, ":", e)
```

**실제 화면**

```text
[3] loc 과 iloc 의 끝
    loc[0:5]  : 6 줄
    iloc[0:5] : 5 줄
    loc[0:5]  의 샷: [1, 2, 3, 4, 5, 6]
    iloc[0:5] 의 샷: [1, 2, 3, 4, 5]

[3-1] 왜 그런가 - 세는 방식이 다릅니다
    loc 은 이름표 구간입니다  : '0 번 이름표부터 5 번 이름표까지'
    iloc 은 파이썬 슬라이스예요: '0 번째부터 5 번째 앞까지'
    파이썬 목록도 같습니다: [10, 11, 12, 13, 14]

[3-2] 섞어 쓰면 어떻게 되나 - 넷 다 터집니다
    iloc 에 열 이름 -> ValueError
    loc 에 열 번호  -> KeyError : 2
    loc 에 없는 이름-> KeyError : 100
    iloc 범위 밖    -> IndexError : single positional indexer is out-of-bounds
```

**읽는 법**

- `loc[0:5]` 는 6줄(끝 5 포함), `iloc[0:5]` 는 5줄(끝 제외, 파이썬 목록 자르기와 같음). loc 쪽에만 샷 6 이 하나 더 있습니다.
- 오류 없이 한 줄만 달라서, 나중에 평균이 조금 이상하게 나오는 식으로 드러납니다. 기억할 것은 하나: **"loc 만 끝을 포함한다."**
- 피하는 법: ① 고른 뒤 `len()` / `.shape` 를 찍는다 ② 구간은 iloc 으로(loc 구간은 이름표가 날짜일 때처럼 꼭 필요할 때만) ③ loc 에는 구간 대신 목록 `[...]` 을 준다.
- 오류 이름으로 원인을 압니다.
  - `ValueError`: iloc 에 열 이름을 줌. iloc 은 번호만 받습니다.
  - `KeyError : 2`: loc 이 2 를 "2번 열" 이 아니라 "이름이 2 인 열" 로 찾았는데 없음.
  - `KeyError : 100`: 이름표 100 이 없음.
  - `IndexError : ... out-of-bounds`: 30줄 표에서 위치 100 을 달라고 함.
- 짝으로 기억: **KeyError 는 이름 문제(loc), IndexError 는 번호 문제(iloc).**

함정: `small.loc[0:5]` 로 "앞 5줄" 을 기대 → 6줄. 맞는 예: `small.iloc[0:5]` (또는 `small.head(5)`).

---

## [4] 번호가 0,1,2 가 아니게 되는 순간 (함정 ②)

**하는 것 / 왜**: 줄을 골라낸 표의 이름표가 어떻게 되는지 봅니다. 줄을 골라내면 **원래 이름표가 그대로 따라오고** 0,1,2... 로 다시 매겨지지 않습니다. 이때부터 loc 과 iloc 이 다른 줄을 가리킵니다. 이름표를 다시 매기는 `reset_index`, 원하는 열을 이름표로 올리는 `set_index` 도 배웁니다.

**비유**: 몇 명이 전학 간 뒤에도 남은 사물함 번호는 그대로라 띄엄띄엄해집니다. 그러면 "첫 번째 칸" 과 "1번 칸" 이 다른 칸이 됩니다.

```python
bad = small[small["품질등급"] == "불량"]     # 조건 거르기는 5~6번에서. 지금은 "불량만 골랐다"
print("    불량 줄만 고르면 shape:", bad.shape)
print("    그 표의 이름표:", bad.index.tolist())
print("    그 표의 샷    :", bad["샷"].tolist())

# [4-1] 같은 0 이 다른 줄
print("    bad.iloc[0] 의 샷:", bad.iloc[0]["샷"], " 골라낸 표의 첫 줄")
print("    bad.loc[4]  의 샷:", bad.loc[4]["샷"], " 이름표가 4 인 줄 - 같은 줄입니다")
try:
    bad.loc[0]
except Exception as e:
    print("    bad.loc[0]        ->", type(e).__name__, ":", e, " 이름표 0 은 없습니다")

# [4-2] 안 터지는 경우
front = small.iloc[0:10]
chosen = front[front["품질등급"] == "불량"]
print("    앞 10줄에서 불량만:", chosen.shape, "/ 이름표", chosen.index.tolist())
print("    chosen.iloc[0] 의 샷:", chosen.iloc[0]["샷"])
print("    chosen.loc[4]  의 샷:", chosen.loc[4]["샷"])
print("    이름표 9 도 있나:", 9 in chosen.index, "/ 이름표 0 은:", 0 in chosen.index)

# [4-3] 번호 다시 매기기 - reset_index
print("    reset_index(drop=True) 뒤 이름표:", bad.reset_index(drop=True).index.tolist())
print("    그때 샷                        :", bad.reset_index(drop=True)["샷"].tolist())
print("    drop=True 를 빼면 열이 생깁니다:", list(bad.reset_index().columns)[:3])

# [4-4] 반대 방향 - 원하는 열을 이름표로 (set_index)
byid = small.set_index("설비ID")
print("    set_index 뒤 shape:", byid.shape, "/ 이름표 앞 4개:", byid.index[:4].tolist())
print("    byid.loc['DIE-A-01'] shape:", byid.loc["DIE-A-01"].shape)
print("    그 설비의 형체력:", byid.loc["DIE-A-01", "형체력"].tolist())
print("    평균 형체력: %.2f" % byid.loc["DIE-A-01", "형체력"].mean())
```

**실제 화면**

```text
[4] 고른 뒤에는 번호가 어떻게 되나
    불량 줄만 고르면 shape: (6, 8)
    그 표의 이름표: [4, 9, 14, 19, 24, 29]
    그 표의 샷    : [5, 10, 15, 20, 25, 30]

[4-1] 그래서 같은 0 이 다른 줄을 가리킵니다
    bad.iloc[0] 의 샷: 5  골라낸 표의 첫 줄
    bad.loc[4]  의 샷: 5  이름표가 4 인 줄 - 같은 줄입니다
    bad.loc[0]        -> KeyError : 0  이름표 0 은 없습니다

[4-2] 안 터지는 경우 - 이름표 0 이 살아 있으면
    앞 10줄에서 불량만: (2, 8) / 이름표 [4, 9]
    chosen.iloc[0] 의 샷: 5
    chosen.loc[4]  의 샷: 5
    이름표 9 도 있나: True / 이름표 0 은: False

[4-3] 번호를 다시 매기는 법 - reset_index
    reset_index(drop=True) 뒤 이름표: [0, 1, 2, 3, 4, 5]
    그때 샷                        : [5, 10, 15, 20, 25, 30]
    drop=True 를 빼면 열이 생깁니다: ['index', '샷', '설비ID']

[4-4] 반대 방향 - 내가 원하는 열을 이름표로 (set_index)
    set_index 뒤 shape: (30, 7) / 이름표 앞 4개: ['DIE-B-02', 'DIE-C-01', 'DIE-A-02', 'DIE-B-01']
    byid.loc['DIE-A-01'] shape: (5, 7)
    그 설비의 형체력: [250.0, 257.0, 259.0, 255.0, 255.0]
    평균 형체력: 255.20
```

**읽는 법**

- 이름표가 `[4, 9, 14, 19, 24, 29]` 입니다. 골라낸 6줄이 원래 이름표를 그대로 달고 왔습니다(작은 표는 이름표 + 1 = 샷).
- 이 표의 첫 줄은 이름표 4. `bad.iloc[0]` 과 `bad.loc[4]` 가 같은 줄(샷 5)이고, `bad.loc[0]` 은 KeyError. **"표의 첫 줄" 은 언제나 `iloc[0]`.**
- [4-2] 오류 없이 틀리는 경우: 줄이 2개뿐인데 `loc[4]` 가 첫 줄(샷 5)을 줍니다. "다섯 번째 줄" 을 바라고 `loc[4]` 를 썼다면 엉뚱한 줄을 받고도 모릅니다. 거른 표에서 위치는 iloc 으로, loc 에는 실제로 있는 이름표만.
- 더 알아보기: 거르기만 한 표는 순서가 그대로라 이름표 0 이 남아 있으면 그 줄이 늘 첫 줄입니다. `loc[0]` 과 `iloc[0]` 이 진짜 다른 줄이 되는 건 정렬로 순서를 바꾼 뒤입니다(10번).
- `reset_index(drop=True)` 는 이름표를 0~5 로 다시 매기고 샷은 그대로. drop 을 빼면 옛 이름표가 `index` 라는 열로 내려옵니다. "원래 몇 번째였나" 가 필요하면 drop 을 빼세요.
- `set_index("설비ID")` 뒤 shape 가 (30, 7): 설비ID 가 이름표로 올라가 열이 하나 줄었습니다. 이름표는 겹쳐도 되고, 그러면 `loc["DIE-A-01"]` 이 그 이름의 줄(5줄)을 전부 줍니다. 평균 255.20. 설비마다 이 일을 한 번에 하는 도구가 06단원의 groupby 입니다.

용어: 인덱스 = 위치가 아니라 **이름표**. 이것을 알면 이 섹션이 모두 풀립니다.
용어: reset_index = 이름표를 0,1,2... 로 다시 매기는 함수. `drop=True` 면 옛 이름표를 버림.
용어: set_index = 어떤 열을 행 이름표로 올리는 함수. 읽을 때 `index_col`(04단원)로 하던 일을 읽은 뒤에 합니다.

함정: 거른 표에서 `bad.loc[0]` 으로 첫 줄 → KeyError(또는 엉뚱한 줄). 맞는 예: `bad.iloc[0]`.

---

## 실습 ① - 필요한 구간만 네 가지 방법으로 뽑기

**문제** (1~4번 내용만, 작은 표 `small` 사용)

1. 이름표 10~14번, 열은 설비ID · 형체력 · 품질등급만. 줄 수도 찍기.
2. ①과 같은 사각형을 iloc 으로 다시 고르고, 두 결과가 같은지 확인.
3. 뒤에서 세 줄, 열은 전부 골라 샷 목록 찍기.
4. 이름표를 설비ID 로 바꾼 뒤 DIE-C-01 의 줄 수와 형체력 평균(소수 둘째 자리).
5. 검산: ①표 첫 줄의 형체력을 iloc 과 loc 두 가지로 꺼내 같은지. loc 에는 몇 번을 넣어야 할까?

**풀이 코드**

```python
answer = small.loc[10:14, ["설비ID", "형체력", "품질등급"]]          # ①
print("    ①", len(answer), "줄 / 이름표", answer.index.tolist())
print(answer.to_string())

same = small.iloc[10:15, [1, 6, 7]]                                   # ②
print("    ② iloc[10:15] 와 같나:", answer.equals(same), "/ 줄 수", len(same))

print("    ③ 뒤에서 세 줄의 샷:", small.iloc[-3:]["샷"].tolist())        # ③

byid2 = small.set_index("설비ID")                                      # ④
print("    ④ DIE-C-01", len(byid2.loc["DIE-C-01"]),
      "줄 / 형체력 평균 %.2f" % byid2.loc["DIE-C-01", "형체력"].mean())

print("    ⑤ ①표 첫 줄의 형체력 - iloc[0]:", answer.iloc[0]["형체력"],    # ⑤
      "/ loc[10]:", answer.loc[10, "형체력"])
```

힌트 요약: ② iloc 은 끝을 빼니 `10:15`, 열 번호는 `small.columns` 를 찍어 세면 `[1, 6, 7]` / ④ DIE-C-01 이 여러 줄이라 loc 이 표를 돌려주니 `len()` 으로 셈 / ⑤ answer 의 첫 줄 이름표는 10. `loc[0]` 은 KeyError.

**실제 화면**

```text
[실습 ①] 필요한 구간만 네 가지 방법으로 뽑기
    ① 5 줄 / 이름표 [10, 11, 12, 13, 14]
        설비ID    형체력 품질등급
10  DIE-A-01  250.0   양품
11  DIE-C-01  258.0   양품
12  DIE-A-02  354.0   주의
13  DIE-B-02  258.0   양품
14  DIE-C-01  258.0   불량
    ② iloc[10:15] 와 같나: True / 줄 수 5
    ③ 뒤에서 세 줄의 샷: [28, 29, 30]
    ④ DIE-C-01 9 줄 / 형체력 평균 262.89
    ⑤ ①표 첫 줄의 형체력 - iloc[0]: 250.0 / loc[10]: 250.0
```

**포인트**

- 같은 5줄인데 끝 숫자가 다릅니다: `loc[10:14]`(14 포함) vs `iloc[10:15]`(15 제외). `equals` 가 True. 눈으로만 비교하지 말고 `equals` 로 확인합니다.
- ②의 열 번호 `[1, 6, 7]` 은 세어 봐야 압니다. 그래서 열은 가능하면 이름(loc)으로.
- ③ `iloc[-3:]` 는 뒤에서 세 줄. loc 으로는 이름표를 알아야 해서 번거롭습니다.
- ④ 이름표가 겹쳐서 loc 이 9줄 표를 줬고 그 평균이 262.89. 손으로 센 수도 9 면 믿을 수 있습니다.
- ⑤ loc 에는 0 이 아니라 10. `loc[0]` 에서 KeyError 가 났다면 함정 ②를 직접 겪은 것입니다.

---

## [5] 불리언 Series - 조건이 만드는 참·거짓 목록

**하는 것 / 왜**: "불량인 줄만" 같은 조건 고르기의 첫 단계입니다. 표의 열에 조건을 걸면 줄마다 True/False 가 적힌 목록이 나옵니다(02단원 `arr > 100` 과 같음). 그리고 **빈 칸인 줄이 조건에서 어떻게 되는지** 셉니다.

**비유**: 출석부에 "도서관 갈 사람?" 의 답을 이름마다 ○× 로 적어 두는 것. 아직 아무도 움직이지 않았습니다. 결석한 아이(빈 칸)는 어떤 질문을 해도 × 가 적혀서, "가는 사람" + "안 가는 사람" 이 반 전체가 안 됩니다.

용어: 불리언(boolean) = True 와 False 둘만 있는 자료형. dtype 은 `bool`.
용어: 불리언 Series = 값이 참 · 거짓뿐인 Series. 길이가 원래 표의 줄 수와 같습니다.
용어: 마스크(mask) = 그 참 · 거짓 목록의 다른 이름. True 자리만 통과시키는 가림판.

```python
mask = shot["형체력"] > 300
print("    mask 종류:", type(mask).__name__, "/ 길이", len(mask), "/ dtype", mask.dtype)
print("    앞 5개:", mask.head(5).tolist())
print("    True 개수:", int(mask.sum()), "/ False 개수:", int((~mask).sum()))
# True 는 1, False 는 0 으로 더해져서 sum() = True 개수

# [5-1] 빈 칸은 조건에서 어떻게 되나
print("    형체력 > 300  :", int((shot["형체력"] > 300).sum()), "줄")
print("    형체력 <= 300 :", int((shot["형체력"] <= 300).sum()), "줄")
print("    두 개를 더하면:", int((shot["형체력"] > 300).sum() + (shot["형체력"] <= 300).sum()), "줄")
print("    표의 줄 수는  :", len(shot), "줄")
print("    형체력의 빈 칸:", int(shot["형체력"].isna().sum()), "개")
print("    빈 칸 줄에서 mask 값:", mask[shot["형체력"].isna()].unique().tolist())

# [5-2] 빈 칸인 줄은 어떻게 고르나 - isna · notna
print("    isna()  True 개수:", int(shot["형체력"].isna().sum()))
print("    notna() True 개수:", int(shot["형체력"].notna().sum()))
print("    둘을 더하면:", int(shot["형체력"].isna().sum() + shot["형체력"].notna().sum()))
```

**실제 화면**

```text
[5] 조건은 참·거짓 목록을 만든다
    mask 종류: Series / 길이 200 / dtype bool
    앞 5개: [False, False, False, False, False]
    True 개수: 80 / False 개수: 120

[5-1] 빈 칸은 조건에서 어떻게 되나 - 여기가 오늘 두 번째 중요한 자리
    형체력 > 300  : 80 줄
    형체력 <= 300 : 106 줄
    두 개를 더하면: 186 줄
    표의 줄 수는  : 200 줄
    형체력의 빈 칸: 14 개
    빈 칸 줄에서 mask 값: [False]

[5-2] 그럼 빈 칸인 줄은 어떻게 고르나 - isna · notna
    isna()  True 개수: 14
    notna() True 개수: 186
    둘을 더하면: 200
```

**읽는 법**

- mask 는 길이 200 의 bool Series. 아직 줄을 고르지 않았습니다. True 80 + False 120 = 200.
- **80 + 106 = 186, 200 이 아닙니다.** 빠진 14줄은 형체력이 빈 칸인 줄입니다. 빈 칸 줄의 mask 값은 `[False]` 뿐.
- 빈 칸은 "300보다 크냐" 에도 False, "300 이하냐" 에도 False 입니다. 모르는 값은 비교할 수 없어 Pandas 가 False 로 둡니다. 그래서 양쪽에서 다 빠집니다.
- 조건으로 나눠 센 숫자를 더해 전체가 안 되면 **먼저 빈 칸을 의심**하세요.
- `isna` 14 + `notna` 186 = 200. "비었나 / 안 비었나" 는 둘로만 갈려서 합이 정확히 맞습니다.

용어: notna = isna 의 반대. "값이 있나".

---

## [6] 그 목록으로 줄 고르기 · 거른 결과는 새 표

**하는 것 / 왜**: 5번의 mask 로 실제로 줄을 고르고, 거른 표를 고쳐도 원본은 그대로인지 확인합니다. `loc[마스크, 열]` 이 앞으로의 기본형입니다.

**비유**: 5번의 ○× 출석부를 들고 "○ 인 사람만 앞으로 나와" 라고 부르는 것이 `shot[mask]` 입니다. ○ 가 80개면 80명이 나옵니다.

```python
heavy = shot[mask]
print("    shot[mask] shape      :", heavy.shape)
print("    shot.loc[mask] shape  :", shot.loc[mask].shape)
print("    둘이 같나:", heavy.equals(shot.loc[mask]))
print("    조건을 변수에 안 담고 한 줄로:", shot[shot["형체력"] > 300].shape)

# [6-1] loc 이면 줄과 열을 한 번에
print("    shot.loc[mask, '형체력'] 평균: %.2f" % shot.loc[mask, "형체력"].mean())
print(shot.loc[mask, ["샷", "설비ID", "형체력"]].head(3).to_string())
print("    열 하나만 - 종류:", type(shot.loc[mask, "형체력"]).__name__)

# [6-2] 반대로 고르기 - 물결표(~)
rest = shot.loc[~mask]
print("    shot.loc[~mask] shape:", rest.shape)
print("    고른 것 + 반대 =", len(heavy) + len(rest), "/ 표의 줄 수", len(shot))

# [6-3] 거른 결과는 새 표 - copy 의 뜻
part = shot.loc[mask]
part2 = shot.loc[mask].copy()
part2["판정"] = "점검대상"
print("    원본 열 수:", shot.shape[1], "/ 복사본 열 수:", part2.shape[1])
print("    원본에 '판정' 열이 생겼나:", "판정" in shot.columns)
part["형체력"] = 0.0
print("    part 의 형체력 앞 3개:", part["형체력"].head(3).tolist())
print("    원본 그 줄의 형체력  :", shot.loc[mask, "형체력"].head(3).tolist())
```

**실제 화면**

```text
[6] 마스크로 줄 고르기
    shot[mask] shape      : (80, 8)
    shot.loc[mask] shape  : (80, 8)
    둘이 같나: True
    조건을 변수에 안 담고 한 줄로: (80, 8)

[6-1] loc 을 쓰면 줄과 열을 한 번에 고를 수 있습니다
    shot.loc[mask, '형체력'] 평균: 367.57
    shot.loc[mask, ['샷', '설비ID', '형체력']] 앞 3줄
       샷      설비ID    형체력
108  109  DIE-A-01  363.0
109  110  DIE-A-02  352.0
110  111  DIE-A-02  361.0
    열 하나만 - 종류: Series

[6-2] 반대로 고르기 - 물결표(~)
    shot.loc[~mask] shape: (120, 8)
    고른 것 + 반대 = 200 / 표의 줄 수 200

[6-3] 거른 결과는 새 표입니다 - copy 의 뜻
    원본 열 수: 8 / 복사본 열 수: 9
    원본에 '판정' 열이 생겼나: False
    part 의 형체력 앞 3개: [0.0, 0.0, 0.0]
    원본 그 줄의 형체력  : [363.0, 352.0, 361.0]
```

**읽는 법**

- 세 가지 쓰는 법(`shot[mask]`, `shot.loc[mask]`, 조건을 바로 적기)이 모두 (80, 8). **마스크의 True 개수 = 골라진 줄 수.**
- `loc[마스크, 열]` 은 거르기와 열 고르기를 한 번에 합니다. 형체력 > 300 인 80줄의 형체력 평균은 367.57. 열 자리에 이름 하나면 Series, 목록이면 표.
- **80 + 120 = 200 - 여기서는 합이 맞습니다.** `<= 300` 은 빈 칸 14줄을 빼지만, `~(> 300)` 은 넣습니다. False 였던 빈 칸 줄이 뒤집혀 True 가 됐기 때문입니다. 숫자를 보고할 때는 어느 쪽으로 셌는지 밝히세요.
- 거른 표를 고쳐도 원본은 그대로입니다. 복사본에 "판정" 열을 더해도 원본은 8열, part 의 형체력을 0 으로 바꿔도 원본은 [363.0, 352.0, 361.0].

**비유**: `~` 는 ○× 출석부의 ○ 와 × 를 전부 바꿔 적는 것입니다. 결석생(빈 칸)에게 적혀 있던 × 도 ○ 로 바뀌어서, `<= 300` 으로 물었을 때는 빠지던 결석생이 `~(> 300)` 에서는 '반대쪽' 에 들어갑니다.

**비유**: 거른 표는 원본 공책을 복사기로 뽑은 복사본입니다. 복사본에 칸을 더 그리거나 숫자를 고쳐도 원본 공책은 그대로입니다. `.copy()` 는 "이건 복사본" 이라고 표지에 써 붙이는 것입니다.

용어: ~ (물결표) = 참 · 거짓을 뒤집습니다. 숫자 1 왼쪽 키(윈도우 한글 키보드는 Shift+`).
용어: copy = 원본과 상관없는 새 표를 만듭니다. `.copy()` 를 붙여 "따로 쓰는 표" 라는 뜻을 코드에 드러내세요. 07 · 08단원에서 거른 표에 `.copy()` 가 보이면 이 뜻입니다.

더 알아보기: pandas 3 은 Copy-on-Write(고칠 때 복사) 방식이라 거른 표를 고치는 순간 복사됩니다. 옛 자료의 "copy() 를 안 쓰면 경고가 난다" 는 pandas 3 에서는 해당하지 않습니다.

함정: 거른 표를 고쳐 놓고 "원본을 고쳤다" 고 믿기 → 오류도 경고도 없이 원본은 그대로.

---

## [7] and 를 쓰면 터집니다. 괄호를 빼면 다른 데서 터집니다 (함정 ③)

**하는 것 / 왜**: 조건 두 개를 `&` · `|` · `~` 로 엮습니다. 여덟 함정 중 **오류가 꼭 나는 유일한 것**입니다. `and` 를 쓰거나 괄호를 빼면 각각 다른 오류가 납니다.

**비유**: ○× 출석부 두 장을 나란히 놓고 줄마다 "둘 다 ○ 인가" 를 보는 것이 `&`. `and` 는 "이 출석부 한 장이 통째로 참이냐" 를 묻기 때문에, 200개짜리 목록으로는 답할 수 없다며 거절합니다.

```python
try:
    shot[(shot["형체력"] > 350) and (shot["사이클타임"] > 30)]     # ① and
except Exception as e:
    print("    ① and 로 엮으면 ->", type(e).__name__)
    print("      ", str(e).split(". ")[0] + ".")

try:
    shot[shot["형체력"] > 350 & shot["사이클타임"] > 30]           # ② 괄호 없음
except Exception as e:
    print("    ② & 는 썼는데 괄호를 빼면 ->", type(e).__name__)
    print("      ", e)

both = (shot["형체력"] > 350) & (shot["사이클타임"] > 30)           # ③ 맞는 법
print("    ③ 괄호 + & 로 쓰면 ->", int(both.sum()), "줄")

# [7-1] 세 가지 연결 기호
heavy_mask = shot["형체력"] > 350
slow = shot["사이클타임"] > 30
print("    형체력 > 350          :", int(heavy_mask.sum()), "줄")
print("    사이클타임 > 30       :", int(slow.sum()), "줄")
print("    & 둘 다 (and)         :", int((heavy_mask & slow).sum()), "줄")
print("    | 하나라도 (or)       :", int((heavy_mask | slow).sum()), "줄")
print("    ~ 반대 (not)          :", int((~heavy_mask).sum()), "줄")
print("    섞어서 - 느린데 안 무거운 줄:", int((slow & ~heavy_mask).sum()), "줄")

# [7-2] 거른 결과 보기
print(shot.loc[both, ["샷", "설비ID", "사이클타임", "형체력", "품질등급"]].head(5).to_string())
print("    등급 분포:", shot.loc[both, "품질등급"].value_counts().to_dict())
```

**실제 화면**

```text
[7] 조건 두 개를 엮는 법
    ① and 로 엮으면 -> ValueError
       The truth value of a Series is ambiguous.
    ② & 는 썼는데 괄호를 빼면 -> TypeError
       Cannot perform 'rand_' with a dtyped [float64] array and scalar of type [bool]
    ③ 괄호 + & 로 쓰면 -> 77 줄

[7-1] 세 가지 연결 기호
    형체력 > 350          : 77 줄
    사이클타임 > 30       : 84 줄
    & 둘 다 (and)         : 77 줄
    | 하나라도 (or)       : 84 줄
    ~ 반대 (not)          : 123 줄
    섞어서 - 느린데 안 무거운 줄: 7 줄

[7-2] 거른 결과를 실제로 보기
       샷      설비ID  사이클타임    형체력 품질등급
108  109  DIE-A-01   36.4  363.0   양품
109  110  DIE-A-02   36.6  352.0   양품
110  111  DIE-A-02   37.0  361.0   양품
111  112  DIE-B-02   36.9  355.0   양품
112  113  DIE-A-01   33.9  363.0   양품
    등급 분포: {'양품': 55, '주의': 15, '불량': 7}
```

**읽는 법**

- ① `and` → ValueError "Series 의 참 · 거짓이 애매하다". and 는 양쪽을 참 하나 · 거짓 하나로 판단하는데, 200개짜리 목록은 하나로 답할 수 없습니다. `&` 는 줄마다 짝지어 200개 답을 만듭니다.
- ② 괄호 없음 → TypeError. 파이썬에서 `&` 가 `>` 보다 먼저 계산되어 `shot["형체력"] > (350 & shot["사이클타임"]) > 30` 으로 읽힙니다. **메시지에 `rand_` 가 보이면 괄호를 빠뜨린 것.**
- 고치는 법은 하나: **조건마다 괄호, 연결은 `&`.**
- 검산 규칙: `&` 는 두 조건 중 작은 쪽(77)보다 클 수 없고, `|` 는 큰 쪽(84)보다 작을 수 없습니다. 여기서는 형체력 350 초과 줄이 모두 사이클타임도 30 초과라 & 와 | 가 각 조건의 수와 똑같습니다.
- `~` 는 200 - 77 = 123. 빈 칸 14줄도 여기 들어 있습니다(6-2번).
- 거른 77줄 = 양품 55 · 주의 15 · 불량 7. 형체력이 크다고 불량은 아닙니다. 조건으로 거른 결과는 판정이 아니라 **"더 살펴볼 목록"** 입니다.

기호: `&` 둘 다(and) · `|` 하나라도(or, Shift+역슬래시 키, 한글 키보드에선 ₩ 키) · `~` 반대(not).

함정:
```python
shot[(shot["형체력"] > 350) and (shot["사이클타임"] > 30)]   # 틀림: ValueError
shot[shot["형체력"] > 350 & shot["사이클타임"] > 30]         # 틀림: TypeError (rand_)
shot[(shot["형체력"] > 350) & (shot["사이클타임"] > 30)]     # 맞음: 77줄
```

---

## [8] between · isin · 글자 조건 - 읽기 쉽게 쓰는 법

**하는 것 / 왜**: `&` 와 `|` 로 모든 조건을 쓸 수 있지만 길어지고, 길면 오타가 납니다. 자주 쓰는 조건을 짧게 쓰는 `between` · `isin` · `.str` 을 씁니다.

**비유**: between 은 "키 140 이상 150 이하" 처럼 범위를 한 번에 말하는 것(기본은 양 끝 포함)이고, isin 은 "1반·3반 학생만" 처럼 명단에 있는지만 보는 것입니다. 둘 다 `&` · `|` 로 길게 쓸 말을 줄여 줄 뿐, 결과는 같습니다.

```python
long_way = (shot["사이클타임"] >= 20) & (shot["사이클타임"] <= 21)
mid = shot["사이클타임"].between(20, 21)
print("    & 두 개로         :", int(long_way.sum()), "줄")
print("    between(20, 21) 로:", int(mid.sum()), "줄")
print("    둘이 같나:", long_way.equals(mid))
print("    양쪽 끝을 빼면    :",
      int(shot["사이클타임"].between(20, 21, inclusive="neither").sum()), "줄")

# [8-1] isin - 여러 값 중 하나면
pick3 = shot["품질등급"].isin(["불량", "주의"])
print("    isin(['불량','주의']):", int(pick3.sum()), "줄")
print("    | 두 개로 쓰면      :",
      int(((shot["품질등급"] == "불량") | (shot["품질등급"] == "주의")).sum()), "줄")
print("    설비 두 대만        :", int(shot["설비ID"].isin(["DIE-A-01", "DIE-C-01"]).sum()), "줄")
print("    대장에 없는 설비    :", int((~shot["설비ID"].isin(master["설비ID"])).sum()), "줄")
print("      어느 설비인가:",
      shot.loc[~shot["설비ID"].isin(master["설비ID"]), "설비ID"].unique().tolist())

# [8-2] 글자 조건 - .str 뒤에 붙여 씀 (이름만 알아 두기)
print("    A 라인 설비:", int(shot["설비ID"].str.startswith("DIE-A").sum()), "줄")
print("    이름에 'B-' 가 든 설비:", int(shot["설비ID"].str.contains("B-").sum()), "줄")
print("    가운데 글자만 떼어 세기:", shot["설비ID"].str.split("-").str[1].value_counts().to_dict())
print("    앞머리를 걷어낸 짧은 이름:",
      shot["설비ID"].str.replace("DIE-", "", regex=False).unique().tolist())
```

**실제 화면**

```text
[8] 조건을 짧게 쓰는 도구들
    & 두 개로         : 70 줄
    between(20, 21) 로: 70 줄
    둘이 같나: True
    양쪽 끝을 빼면    : 64 줄

[8-1] isin - 여러 값 중 하나면
    isin(['불량','주의']): 38 줄
    | 두 개로 쓰면      : 38 줄
    설비 두 대만        : 78 줄
    대장에 없는 설비    : 15 줄
      어느 설비인가: ['DIE-C-01']

[8-2] 글자 조건 - str 뒤에 붙여 씁니다 (이름만 알아 두세요)
    A 라인 설비: 111 줄
    이름에 'B-' 가 든 설비: 74 줄
    가운데 글자만 떼어 세기: {'A': 111, 'B': 74, 'C': 15}
    앞머리를 걷어낸 짧은 이름: ['A-01', 'B-01', 'B-02', 'A-02', 'C-01']
```

**읽는 법**

- `between(20, 21)` 은 `&` 두 개와 같은 70줄. 열 이름을 두 번 안 적어도 됩니다. **기본은 양쪽 끝 포함**(loc 처럼). `inclusive="neither"` 면 64줄 → 70 - 64 = 6줄이 끝값(20 또는 21)이었습니다.
- `isin` 도 `|` 두 개와 같은 38줄. 값이 다섯 개면 `|` 로는 열 이름을 다섯 번 적어야 하지만 isin 은 목록 하나면 됩니다.
- isin 에는 다른 표의 열(`master["설비ID"]`)을 그대로 줄 수 있습니다. **대장에 없는 설비(DIE-C-01)의 줄 = 15줄.** 이 15 를 기억하세요. 14번에서 합치면 짝 못 찾는 줄이 정확히 15줄 나옵니다. 합치기 전에 세고, 합친 뒤에 또 세서 맞춰 보는 것이 안전한 순서입니다.
- 가운데 글자로 세면 A 111 · B 74 · C 15 = 200. 설비ID 에는 빈 칸이 없어서 합이 맞습니다(5-1번과 비교).
- `.str.split("-").str[1]` 은 안쪽부터: 줄마다 "-" 로 쪼갬(`['DIE', 'A', '01']`) → 둘째 조각 'A' → 값마다 세기.

용어: between = "이 값과 이 값 사이냐". 기본 양쪽 끝 포함.
용어: isin = "이 목록 안에 있냐".
용어: .str = Series 의 글자 전용 창구. startswith(~로 시작) · contains(~를 포함) · split(쪼개기) · replace(바꾸기). `.str.strip()` 은 18번에서 씁니다.
용어: regex = 정규 표현식. `regex=False` 는 "DIE-" 를 적힌 글자 그대로 찾으라는 뜻.

주의: 숫자 열에 `.str` 을 붙이면 AttributeError("Can only use .str accessor with string values").

---

## [9] query - 한글 열 이름도 되나

**하는 것 / 왜**: 조건을 따옴표 안에 글자로 적는 `query` 를 써 보고, 어떤 열 이름에서 안 되는지 봅니다. `shot["형체력"]` 대신 `형체력` 만 적으면 되니 짧습니다.

**비유**: 사서에게 "쪽수 300 넘는 책" 이라고 쪽지를 써 주는 것. 쪽지 안은 파이썬이 아니라 사서가 읽는 말이라 `and` · `or` 를 그대로 씁니다.

```python
asked = shot.query("형체력 > 300")
print("    query('형체력 > 300')      :", asked.shape)
print("    loc 으로 쓴 것과 같나      :", asked.equals(shot.loc[shot["형체력"] > 300]))
print("    query('품질등급 == \"불량\"'):", shot.query("품질등급 == '불량'").shape)
print("    백틱으로 감싸도 됩니다     :", shot.query("`형체력` > 300").shape)

# [9-1] query 안에서는 and - 7번과 반대
print("    query('형체력 > 350 and 사이클타임 > 30'):",
      shot.query("형체력 > 350 and 사이클타임 > 30").shape)
print("    loc 으로 쓴 것과 같나:", shot.query("형체력 > 350 and 사이클타임 > 30").equals(
      shot.loc[(shot["형체력"] > 350) & (shot["사이클타임"] > 30)]))
print("    or 도 그대로 됩니다   :", shot.query("품질등급 == '불량' or 품질등급 == '주의'").shape)
print("    목록도 됩니다        :", shot.query("품질등급 in ['불량', '주의']").shape)

# [9-2] 밖의 변수는 골뱅이(@)
limit = 370
print("    query('형체력 > @limit'):", shot.query("형체력 > @limit").shape)

# [9-3] 안 되는 경우 - 열 이름에 공백
spaced = shot.rename(columns={"사이클타임": "사이클 타임"})   # 일부러 공백 든 이름 만들기
try:
    spaced.query("사이클 타임 < 21")
except Exception as e:
    print("    공백 있는 이름 그대로 ->", type(e).__name__)
print("    백틱으로 감싸면       :", spaced.query("`사이클 타임` < 21").shape)
```

**실제 화면**

```text
[9] query - 조건을 글자로 적기
    query('형체력 > 300')      : (80, 8)
    loc 으로 쓴 것과 같나      : True
    query('품질등급 == "불량"'): (20, 8)
    백틱으로 감싸도 됩니다     : (80, 8)

[9-1] query 안에서는 and 를 씁니다 - 7번과 반대예요
    query('형체력 > 350 and 사이클타임 > 30'): (77, 8)
    loc 으로 쓴 것과 같나: True
    or 도 그대로 됩니다   : (38, 8)
    목록도 됩니다        : (38, 8)

[9-2] 밖의 변수를 쓰려면 골뱅이(@)
    query('형체력 > @limit'): (38, 8)

[9-3] 안 되는 경우 - 열 이름에 공백이 있으면
    공백 있는 이름 그대로 -> SyntaxError
    백틱으로 감싸면       : (64, 8)
```

**읽는 법**

- 한글 열 이름도 그대로 됩니다. 공백 · 괄호 · 연산 기호만 없으면 됩니다. 80 은 5 · 6번의 80 과 같습니다. 문법이 달라도 같은 질문이면 답이 같습니다.
- 값이 글자면 안쪽 따옴표를 바깥과 다른 모양으로: `"품질등급 == '불량'"`.
- **따옴표 안이면 `and`, 따옴표 밖이면 `&`.** query 안은 전용 문법이라 and · or · in 을 쓰고 괄호도 필요 없습니다. 7번과 반대라 헷갈리기 쉽습니다.
- `@limit` = "밖에 있는 변수 limit(370)". 370 초과는 38줄. `@` 를 빼면 limit 이라는 열을 찾다가 UndefinedVariableError.
- 기준을 350 → 370 으로 올리니 77줄 → 38줄. 기준 숫자 하나가 점검 대상 수를 크게 바꾸니, 결과를 적을 때 기준 숫자도 같이 적으세요.
- 열 이름에 공백이 있으면 SyntaxError("사이클" 과 "타임" 을 두 덩어리로 읽음). 백틱(`)으로 감싸면 64줄. 그래서 **기본은 loc, query 는 짧은 조건 하나일 때만.**

용어: query = 조건을 따옴표 안에 글자로 적는 함수.
용어: rename = 열 이름을 바꾸는 함수(`columns={옛: 새}`). 17번에서 다시 씁니다.
용어: SyntaxError = "문장이 말이 안 된다".

주의: 백틱(`)은 숫자 1 왼쪽 키(작은따옴표 아님). 윈도우 한글 키보드의 ₩ 키는 백틱이 아니라 역슬래시 키입니다.

---

## [10] sort_values - 줄 세우기

**하는 것 / 왜**: 한 열의 값을 기준으로 표 전체의 줄을 세웁니다. 04단원의 `describe()` 는 최댓값은 알려 줘도 **그게 어느 샷인지**는 안 알려 줬습니다. 정렬하면 보입니다.

**비유**: 운동회에서 번호표를 단 채 키 순서로 다시 서면 번호표도 몸과 같이 움직입니다. 표를 정렬하면 줄이 통째로 움직입니다.

```python
rank = shot.sort_values("형체력", ascending=False)
print(rank[["샷", "설비ID", "사이클타임", "형체력", "품질등급"]].head(5).to_string())
print("    원본은 그대로인가 - 원본 앞 3줄의 샷:", shot.head(3)["샷"].tolist())

# [10-1] 정렬은 기준 열만 옮기는 게 아님
print("    정렬 전 첫 줄: 샷", shot.iloc[0]["샷"], "/", shot.iloc[0]["설비ID"], "/ 형체력", shot.iloc[0]["형체력"])
print("    정렬 후 첫 줄: 샷", rank.iloc[0]["샷"], "/", rank.iloc[0]["설비ID"], "/ 형체력", rank.iloc[0]["형체력"])
print("    정렬 후 이름표 앞 5개:", rank.index[:5].tolist())

# [10-2] Series 정렬은 열 이름 없이
print("    등급 많은 순:", shot["품질등급"].value_counts().sort_values(ascending=False).to_dict())
print("    설비 적은 순:", shot["설비ID"].value_counts().sort_values().to_dict())

# [10-3] 열 두 개로 정렬 - 1차, 2차 기준
two = shot.sort_values(["품질등급", "형체력"], ascending=[True, False])
print(two[["샷", "설비ID", "형체력", "품질등급"]].head(6).to_string())
print("    등급만으로 정렬한 앞 6줄의 형체력:", shot.sort_values("품질등급")["형체력"].head(6).tolist())
```

**실제 화면**

```text
[10] sort_values - 줄 세우기
    형체력 큰 순서 앞 5줄
       샷      설비ID  사이클타임    형체력 품질등급
171  172  DIE-A-01   36.1  384.0   양품
162  163  DIE-A-01   36.0  382.0   양품
166  167  DIE-B-01   35.9  382.0   양품
168  169  DIE-A-01   36.1  382.0   양품
169  170  DIE-A-01   36.1  382.0   양품
    원본은 그대로인가 - 원본 앞 3줄의 샷: [1, 2, 3]

[10-1] 정렬은 기준 열만 옮기는 게 아닙니다
    정렬 전 첫 줄: 샷 1 / DIE-A-01 / 형체력 258.0
    정렬 후 첫 줄: 샷 172 / DIE-A-01 / 형체력 384.0
    정렬 후 이름표 앞 5개: [171, 162, 166, 168, 169]

[10-2] 열 하나짜리 Series 를 정렬할 때는 이름을 안 줍니다
    등급 많은 순: {'양품': 162, '불량': 20, '주의': 18}
    설비 적은 순: {'DIE-C-01': 15, 'DIE-B-01': 36, 'DIE-B-02': 38, 'DIE-A-02': 48, 'DIE-A-01': 63}

[10-3] 열 두 개로 정렬 - 1차 기준, 2차 기준
    품질등급 가나다순 -> 그 안에서 형체력 큰 순 (앞 6줄)
       샷      설비ID    형체력 품질등급
195  196  DIE-A-01  381.0   불량
198  199  DIE-B-02  372.0   불량
193  194  DIE-C-01  370.0   불량
191  192  DIE-B-01  366.0   불량
192  193  DIE-A-02  355.0   불량
196  197  DIE-A-01  355.0   불량
    등급만으로 정렬한 앞 6줄의 형체력: [237.0, 372.0, 222.0, 258.0, 259.0, 255.0]
```

**읽는 법**

- 형체력이 가장 큰 샷은 **172번(384.0)**. describe() 로는 384 만 알았지만, 정렬하면 현장에 확인할 샷 번호가 나옵니다.
- 원본 앞 3줄의 샷은 [1, 2, 3] 그대로. 정렬 결과는 새 표입니다. `shot.sort_values(...)` 만 쓰고 shot 을 보면 정렬 안 된 표가 나오니 `rank = ...` 처럼 변수에 담으세요.
- 정렬 전 · 후 첫 줄을 보면 형체력만이 아니라 샷 · 설비ID 도 따라왔습니다. **줄이 통째로 움직입니다.** 엑셀에서 한 열만 정렬해 어긋나는 사고가 Pandas 에선 안 납니다.
- 이름표가 [171, 162, 166, 168, 169] 로 뒤섞였습니다. 이름표는 줄을 따라다닙니다(4번).
- Series 는 열이 하나뿐이라 `sort_values()` 에 열 이름을 안 넣습니다. value_counts() 결과도 Series 라 또 정렬할 수 있습니다.
- [10-3] 불량이 맨 앞인 건 **가나다순**(불량 · 양품 · 주의)이라서. Pandas 는 등급의 뜻을 모릅니다. 같은 등급 안에서는 형체력 381 · 372 · 370 ... 큰 순(`ascending=[True, False]` = 앞 기준은 오름, 뒤 기준은 내림).
- 등급만으로 정렬하면 형체력이 뒤죽박죽입니다. 2차 기준이 없으면 같은 등급 안의 순서는 정해지지 않습니다(11번 함정 ④).

용어: sort_values = 어떤 열의 값 기준으로 줄을 세웁니다.
용어: ascending = "올라가는". True 면 작은 것부터(오름차순, 기본), False 면 큰 것부터(내림차순).

---

## [11] 빈 칸은 뒤로 가고, 같은 값의 순서는 보장이 없습니다 (함정 ④)

**하는 것 / 왜**: 정렬에 숨은 함정 두 개를 봅니다. 둘 다 오류가 안 납니다. ① 빈 칸(nan)은 맨 뒤로 갑니다 ② 같은 값끼리의 순서는 정해져 있지 않습니다.

**비유**: 키 순서로 세울 때 키를 안 잰 사람은 맨 끝에 세웁니다. 그런데 맨 끝은 "제일 큰 사람" 자리라, 뒤의 세 명을 제일 큰 사람으로 읽으면 틀립니다.

```python
up = shot.sort_values("형체력")
print("    작은 것부터 정렬 - 앞 3줄의 형체력:", up["형체력"].head(3).tolist())
print("    그 표의 뒤 3줄의 형체력      :", up["형체력"].tail(3).tolist())
print("    뒤 3줄의 샷                     :", up["샷"].tail(3).tolist())
print("    na_position='first' 로 주면 앞 3줄:",
      shot.sort_values("형체력", na_position="first")["형체력"].head(3).tolist())
print("    그때 앞 3줄의 샷                  :",
      shot.sort_values("형체력", na_position="first")["샷"].head(3).tolist())

# [11-1] '제일 큰 값' 을 tail() 로 찾으면 틀림
print("    tail(1) 의 형체력:", up["형체력"].tail(1).tolist(), " 빈 칸입니다")
print("    진짜 최댓값      :", shot["형체력"].max())
print("    빈 칸을 빼고 세우면 뒤 3줄:",
      shot.dropna(subset=["형체력"]).sort_values("형체력")["형체력"].tail(3).tolist())

# [11-2] 같은 값끼리의 순서
tie = shot.sort_values("품질등급")
tie_stable = shot.sort_values("품질등급", kind="stable")
print("    기본 정렬 앞 6줄의 샷    :", tie["샷"].head(6).tolist())
print("    kind='stable' 앞 6줄의 샷:", tie_stable["샷"].head(6).tolist())
print("    두 결과가 같나:", tie["샷"].tolist() == tie_stable["샷"].tolist())
print("    불량 20줄의 샷이 커지는 순서인가 - stable:",
      tie_stable.loc[tie_stable["품질등급"] == "불량", "샷"].is_monotonic_increasing,
      "/ 기본:", tie.loc[tie["품질등급"] == "불량", "샷"].is_monotonic_increasing)
```

**실제 화면**

```text
[11] 정렬의 조용한 두 가지
    작은 것부터 정렬 - 앞 3줄의 형체력: [222.0, 237.0, 247.0]
    그 표의 뒤 3줄의 형체력      : [nan, nan, nan]
    뒤 3줄의 샷                     : [188, 189, 190]
    na_position='first' 로 주면 앞 3줄: [nan, nan, nan]
    그때 앞 3줄의 샷                  : [95, 96, 97]

[11-1] 그래서 '제일 큰 값' 을 tail() 로 찾으면 틀립니다
    tail(1) 의 형체력: [nan]  빈 칸입니다
    진짜 최댓값      : 384.0
    빈 칸을 빼고 세우면 뒤 3줄: [382.0, 382.0, 384.0]

[11-2] 같은 값끼리의 순서 - 기본 정렬은 보장하지 않습니다
    기본 정렬 앞 6줄의 샷    : [200, 199, 181, 183, 184, 185]
    kind='stable' 앞 6줄의 샷: [181, 182, 183, 184, 185, 186]
    두 결과가 같나: False
    불량 20줄의 샷이 커지는 순서인가 - stable: True / 기본: False
```

**읽는 법**

- 앞 3줄 [222.0, 237.0, 247.0] 은 맞게 나왔지만, 뒤 3줄은 제일 큰 값이 아니라 `[nan, nan, nan]`. 형체력이 빈 칸인 14줄이 모두 맨 뒤로 갔습니다. 그래서 head() 로 보면 멀쩡하고 tail() 로 보면 빈 칸이 나옵니다.
- `na_position="first"` 면 빈 칸이 맨 앞(샷 95, 96, 97). 빈 칸을 먼저 확인하고 싶을 때 씁니다.
- 같은 표인데 "제일 큰 값" 이 둘: `tail(1)` 은 [nan], `max()` 는 384.0. 맞는 답은 384.0(max 는 빈 칸을 빼고 계산). 기억할 규칙: **"제일 큰 것" 은 `max()` · `nlargest()` 로 묻고, 정렬한 표의 꼬리로 찾지 않는다.**
- [11-2] 둘 다 등급 순서로는 맞지만(앞쪽이 모두 불량), 불량끼리의 순서가 다릅니다. stable 은 181, 182, 183 ... 원래 순서를 지켰고, 기본 정렬은 200 · 199 를 앞으로 보냈습니다.
- 기본 정렬은 같은 값끼리의 순서를 약속하지 않습니다. 데이터나 환경이 조금 바뀌면 "상위 5개" 가 달라질 수 있으니, **결과를 남길 정렬에는 `kind="stable"`.** 08단원은 모든 sort_values 에 이걸 붙입니다. 차이는 등급 · 설비ID 처럼 같은 값이 많은 열에서 크게 납니다.

용어: na_position = 빈 칸을 어디에 둘지. 기본 "last", "first" 면 맨 앞.
용어: dropna(subset=[...]) = 그 열이 빈 칸인 줄을 뺍니다(07단원에서 제대로).
용어: kind = 줄 세우는 방법. 기본 "quicksort" 는 빠르지만 같은 값끼리의 순서 보장 없음, "stable" 은 원래 순서 유지.
용어: is_monotonic_increasing = 값이 앞에서 뒤로 한 번도 작아지지 않으면 True.

함정:
```python
shot.sort_values("형체력")["형체력"].tail(1)      # 틀림: [nan]
shot["형체력"].max()                              # 맞음: 384.0
shot.sort_values("품질등급")                       # 같은 값 순서가 흔들림
shot.sort_values("품질등급", kind="stable")        # 맞음: 원래 순서 유지
```

---

## [12] sort_index · nlargest · nsmallest

**하는 것 / 왜**: 정렬에 딸린 도구 셋입니다. 이름표로 다시 세우기(`sort_index`), 큰 것 · 작은 것 N개를 바로 뽑기(`nlargest` · `nsmallest`). 동점이 경계에 걸릴 때 `keep` 도 봅니다.

**비유**: nlargest(5) 는 "반 전체를 키 순서로 세우고 앞 5명 나와" 를 한 번에 하는 것입니다. 5등이 공동으로 두 명이면 keep 이 누구를 들일지 정합니다(first 는 먼저 서 있던 사람, last 는 나중 사람, all 은 둘 다 들여 6명). sort_index 는 키 순서로 섰던 아이들을 다시 출석번호 순으로 세우는 것입니다.

```python
top_rows = shot.sort_values("형체력", ascending=False).head(5)
print("    형체력 큰 5줄의 이름표      :", top_rows.index.tolist())
print("    sort_index() 로 되돌리면    :", top_rows.sort_index().index.tolist())
print("    그때 샷                     :", top_rows.sort_index()["샷"].tolist())

# [12-1] nlargest - 상위 N개를 한 줄로
top5 = shot.nlargest(5, "형체력")
low3 = shot.nsmallest(3, "사이클타임")
print("    nlargest(5, '형체력') 의 샷:", top5["샷"].tolist())
print("    sort_values + head(5) 와 같나:",
      top5["샷"].tolist() == shot.sort_values("형체력", ascending=False).head(5)["샷"].tolist())
print(low3[["샷", "설비ID", "사이클타임"]].to_string())

# [12-2] 같은 값이 N번째 경계에 걸리면 - keep
print("    keep='first'(기본) 의 샷:", shot.nlargest(5, "형체력")["샷"].tolist())
print("    keep='last' 의 샷       :", shot.nlargest(5, "형체력", keep="last")["샷"].tolist())
print("    keep='all' 의 샷        :", shot.nlargest(5, "형체력", keep="all")["샷"].tolist())
print("    keep='all' 은 몇 줄     :", len(shot.nlargest(5, "형체력", keep="all")), "줄")
```

**실제 화면**

```text
[12] 이름표로 정렬 · 상위 N개 바로 뽑기
    형체력 큰 5줄의 이름표      : [171, 162, 166, 168, 169]
    sort_index() 로 되돌리면    : [162, 166, 168, 169, 171]
    그때 샷                     : [163, 167, 169, 170, 172]

[12-1] nlargest - 상위 N개를 한 줄로
    nlargest(5, '형체력') 의 샷: [172, 163, 167, 169, 170]
    sort_values + head(5) 와 같나: True
    nsmallest(3, '사이클타임')
   샷      설비ID  사이클타임
3  4  DIE-B-02   20.6
4  5  DIE-A-01   20.6
5  6  DIE-A-01   20.6

[12-2] 같은 값이 N번째 경계에 걸리면 - keep
    keep='first'(기본) 의 샷: [172, 163, 167, 169, 170]
    keep='last' 의 샷       : [172, 180, 170, 169, 167]
    keep='all' 의 샷        : [172, 163, 167, 169, 170, 180]
    keep='all' 은 몇 줄     : 6 줄
```

**읽는 법**

- `sort_index` 는 값이 아니라 이름표로 세웁니다. 같은 5줄을 작은 번호부터 다시 세운 것이라 샷도 [163, 167, 169, 170, 172] 로 커지는 순서가 됩니다. 07단원도 요약표를 찍기 전에 `sort_index()` 로 순서를 고정합니다.
- `nlargest` 는 "정렬 + head" 를 줄인 것(True). 빈 칸을 알아서 빼므로 11-1번처럼 꼬리로 찾는 것보다 안전합니다.
- `nsmallest(3, '사이클타임')` 은 샷 4 · 5 · 6, 셋 다 20.6. 이렇게 같은 값이 경계에 걸리는 경우가 12-2번입니다.
- 형체력 382.0 인 줄이 다섯 개(샷 163 · 167 · 169 · 170 · 180). 1등 384.0 을 빼면 남은 네 자리에 다섯 줄이 몰렸습니다.
  - `first`: 앞에 있던 넷(180 빠짐) / `last`: 뒤에 있던 넷(163 빠짐) / `all`: 다섯 다 넣어 **6줄**.
- 결과를 남길 때는 `keep="all"` 로 뽑고 "상위 5개(동점 포함 6줄)" 처럼 늘어난 줄 수를 같이 적으면 정확합니다. 세 목록은 찍힌 순서가 아니라 "누가 들어갔나" 로 비교하세요.

용어: sort_index = 이름표로 줄을 세웁니다. 뒤섞인 번호를 원래 순서로 되돌릴 때.
용어: nlargest / nsmallest = 큰 것 N개 / 작은 것 N개.
용어: keep = N번째 경계 동점 처리. "first" 앞쪽, "last" 뒤쪽, "all" 전부(N개보다 많아질 수 있음).

---

## 실습 ② - 조건과 정렬로 불량 점검표 만들기

**문제** (5~12번 내용만, 로그 `shot` 사용. 빈 칸 70개를 기억)

1. 품질등급이 불량이고 비스킷두께가 15 를 넘는 줄 고르기. 줄 수 찍기.
2. ①을 비스킷두께 큰 순서로(같은 값 순서 고정). 앞 5줄을 샷 · 설비ID · 비스킷두께 · 형체력만.
3. 검산: ①의 줄 수를 다른 방법으로(불량 전체 → 그중 두께 조건) 다시 세기.
4. 비스킷두께가 빈 칸인 불량 줄 수. ①에 들어갔는지 코드로 확인.
5. ①을 `outputs/05_Pandas/불량_정렬표.csv` 로 저장(번호 없이), 다시 읽어 shape.

**풀이 코드**

```python
thick_bad = (shot["품질등급"] == "불량") & (shot["비스킷두께"] > 15)      # ①
report = shot.loc[thick_bad]
print("    ①", len(report), "줄")

ranked = report.sort_values("비스킷두께", ascending=False, kind="stable")  # ②
print(ranked[["샷", "설비ID", "비스킷두께", "형체력"]].head(5).to_string())

only_bad = shot.loc[shot["품질등급"] == "불량"]                            # ③
print("    ③ 불량 전체", len(only_bad), "줄 / 그중 두께 15 초과",
      int((only_bad["비스킷두께"] > 15).sum()), "줄 / ①과 같나:",
      len(report) == int((only_bad["비스킷두께"] > 15).sum()))

blank_bad = only_bad["비스킷두께"].isna()                                  # ④
print("    ④ 두께가 빈 칸인 불량", int(blank_bad.sum()), "줄 / ①에 들어갔나:",
      bool(report["비스킷두께"].isna().any()))
print("       쪼개서 더해 보면: 초과", int((only_bad["비스킷두께"] > 15).sum()),
      "+ 이하", int((only_bad["비스킷두께"] <= 15).sum()),
      "+ 빈 칸", int(blank_bad.sum()), "=", len(only_bad))
print("       ~ 로 세면: 초과", len(report),
      "+ 그 반대", int((~(only_bad["비스킷두께"] > 15)).sum()), "=", len(only_bad))

ranked.to_csv(os.path.join(OUT, "불량_정렬표.csv"), index=False, encoding="utf-8-sig")  # ⑤
back = pd.read_csv(os.path.join(OUT, "불량_정렬표.csv"), encoding="utf-8-sig")
print("    ⑤ 저장 후 다시 읽은 shape:", back.shape, "/ 폴더:", OUT_SHOW)
```

**실제 화면**

```text
[실습 ②] 조건과 정렬로 불량 점검표 만들기
    ① 8 줄
    ② 두께 큰 순 앞 5줄
       샷      설비ID  비스킷두께    형체력
197  198  DIE-A-01   27.0  354.0
191  192  DIE-B-01   26.0  366.0
196  197  DIE-A-01   20.0  355.0
192  193  DIE-A-02   19.0  355.0
193  194  DIE-C-01   19.0  370.0
    ③ 불량 전체 20 줄 / 그중 두께 15 초과 8 줄 / ①과 같나: True
    ④ 두께가 빈 칸인 불량 3 줄 / ①에 들어갔나: False
       쪼개서 더해 보면: 초과 8 + 이하 9 + 빈 칸 3 = 20
       ~ 로 세면: 초과 8 + 그 반대 12 = 20
    ⑤ 저장 후 다시 읽은 shape: (8, 8) / 폴더: outputs/05_Pandas
```

**포인트**

- ① 조건마다 괄호, `&` 로 엮어 8줄. 괄호를 빼면 7번의 TypeError.
- ② 두께 27.0 · 26.0 · 20.0 · 19.0 · 19.0. 19.0 처럼 같은 값이 있어 `kind="stable"` 로 순서 고정.
- ③ 같은 8 을 다른 길로 다시 셌고 True. 한 번만 세면 틀려도 모릅니다.
- ④ **이 실습에서 가장 중요한 줄.** 불량 20 = 초과 8 + 이하 9 + 빈 칸 3. 빈 칸 3줄은 "15 초과" 에도 "15 이하" 에도 안 들어가서 ①에도 없습니다(False). `~` 로 세면 8 + 12 = 20 인데, 이 12 에는 두께를 안 잰 3건이 섞여 있습니다. "두께 정상 12건" 이라고 쓰면 틀립니다.
- ⑤ (8, 8) 이면 맞음. (8, 9) 가 나왔다면 `index=False` 를 빠뜨려 `Unnamed: 0` 열이 생긴 것(04단원 함정 ⑨). utf-8-sig 라 엑셀로 열어도 한글이 안 깨집니다.
- 리포트 만들기 기본 3단계: **거르고 → 세우고 → 저장한다.**

---

## [13] 표가 둘이면 분석이 막힙니다 - merge 로 대장 붙이기

**하는 것 / 왜**: 여기부터 마지막 주제, 표 합치기입니다. 형체력은 로그에, 정격형체력은 대장에 있어서 "정격의 몇 %" 를 계산할 수 없습니다. 두 표를 키(설비ID)로 붙여서 계산합니다.

**비유**: 대출대장에는 책 등록번호만 있고 서가 번호는 책 목록표에 있습니다. 사서가 대출 기록마다 등록번호로 목록표를 찾아 옆 칸에 옮겨 적는 일이 merge 입니다.

용어: merge = 두 표를 키로 짝지어 옆으로 붙이는 함수. 엑셀의 "VLOOKUP 을 한 줄로" 라고 생각하면 됩니다.
용어: 조인(join) = merge 의 다른 이름(데이터베이스 용어). 그래서 `how=` 에 inner · outer 같은 이름이 나옵니다.
용어: on = "이 열을 키로 써라". 양쪽 표에 같은 이름으로 있어야 합니다(다르면 17번).

```python
print("    로그 열:", list(shot.columns))
print("    대장 열:", list(master.columns))
print("    공통 열:", sorted(set(shot.columns) & set(master.columns)))

joined = pd.merge(shot, master, on="설비ID")
print("    pd.merge(shot, master, on='설비ID') ->", joined.shape)
print("    열 수 계산: 로그", shot.shape[1], "+ 대장", master.shape[1],
      "- 겹치는 키 1 =", shot.shape[1] + master.shape[1] - 1)
print("    붙은 표의 열:", list(joined.columns))

# [13-1] 대장 값이 줄마다 복사됨
print(joined.loc[0:3, ["샷", "설비ID", "형체력", "라인", "정격형체력", "담당반"]].to_string())
print("    DIE-A-01 의 정격형체력이 몇 번 적혔나:", int((joined["설비ID"] == "DIE-A-01").sum()), "번")
print("    대장에는 몇 번 적혀 있었나:", int((master["설비ID"] == "DIE-A-01").sum()), "번")

# [13-2] 붙였으니 계산이 됨
joined["형체력비율"] = (joined["형체력"] / joined["정격형체력"] * 100).round(1)
print(joined.loc[0:3, ["샷", "설비ID", "형체력", "정격형체력", "형체력비율"]].to_string())
print("    형체력비율 평균: %.1f %%" % joined["형체력비율"].mean())
print("    비율이 100 을 넘는 줄:", int((joined["형체력비율"] > 100).sum()), "줄")

# [13-3] 쓰는 방법 두 가지
print("    pd.merge(shot, master, on='설비ID') :", pd.merge(shot, master, on="설비ID").shape)
print("    shot.merge(master, on='설비ID')     :", shot.merge(master, on="설비ID").shape)
print("    두 결과가 같나:", pd.merge(shot, master, on="설비ID").equals(shot.merge(master, on="설비ID")))
```

**실제 화면**

```text
[13] merge - 대장을 로그에 붙이기
    로그 열: ['샷', '설비ID', '실린더압력', '주조압력', '사이클타임', '비스킷두께', '형체력', '품질등급']
    대장 열: ['설비ID', '라인', '도입연도', '정격형체력', '담당반']
    공통 열: ['설비ID']
    pd.merge(shot, master, on='설비ID') -> (185, 12)
    열 수 계산: 로그 8 + 대장 5 - 겹치는 키 1 = 12
    붙은 표의 열: ['샷', '설비ID', '실린더압력', '주조압력', '사이클타임', '비스킷두께', '형체력', '품질등급', '라인', '도입연도', '정격형체력', '담당반']

[13-1] 붙은 결과를 보면 - 대장 값이 줄마다 복사됩니다
   샷      설비ID    형체력 라인  정격형체력 담당반
0  1  DIE-A-01  258.0  A    280  1반
1  2  DIE-B-01  257.0  B    320  2반
2  3  DIE-B-01  254.0  B    320  2반
3  4  DIE-B-02  253.0  B    320  2반
    DIE-A-01 의 정격형체력이 몇 번 적혔나: 63 번
    대장에는 몇 번 적혀 있었나: 1 번

[13-2] 붙였으니 드디어 계산이 됩니다
   샷      설비ID    형체력  정격형체력  형체력비율
0  1  DIE-A-01  258.0    280   92.1
1  2  DIE-B-01  257.0    320   80.3
2  3  DIE-B-01  254.0    320   79.4
3  4  DIE-B-02  253.0    320   79.1
    형체력비율 평균: 103.1 %
    비율이 100 을 넘는 줄: 74 줄

[13-3] 쓰는 방법이 두 가지입니다 - 결과는 같습니다
    pd.merge(shot, master, on='설비ID') : (185, 12)
    shot.merge(master, on='설비ID')     : (185, 12)
    두 결과가 같나: True
```

**읽는 법**

- **열 수: 8 + 5 - 1 = 12.** 키 열(설비ID)은 한 번만 남습니다. merge 뒤 열 수가 이 계산과 다르면 열 이름이 겹친 것입니다(17번).
- **줄 수 185 - 로그는 200줄인데 15줄이 사라졌습니다.** 8-1번의 "대장에 없는 설비 15줄" 과 같은 숫자. 이유는 14번에서.
- DIE-A-01 의 정격형체력이 대장에는 1번, 붙인 표에는 63번. 로그 줄마다 그 설비의 대장 값을 찾아 채운 것입니다(VLOOKUP 을 아래로 끌어 채운 것과 같음). 대장에 같은 설비가 두 줄이면 그 설비의 줄이 두 배가 됩니다(16번).
- 첫 줄: 258.0 ÷ 280 × 100 = 92.1%. 붙이기 전에는 두 숫자가 다른 표에 있어서 못 하던 계산입니다.
- 평균 103.1%, 100 을 넘는 줄이 185줄 중 74줄. "정격을 넘는 샷이 74건인데 정상인가?" 라는 질문이 생깁니다. 숫자에서 확인할 질문을 찾는 것이 분석입니다.
- 주의: 나누기는 두 열의 단위가 같아야 뜻이 있습니다. 정격형체력이 같은 ton 인지는 원 자료로 확인되지 않았으니 이 비율을 바로 결론으로 쓰지 마세요.
- `pd.merge(왼, 오)` 와 `왼.merge(오)` 는 같습니다. 06단원은 뒤쪽 모양(`hyd.merge(std_tbl, on=..., how="left")`)을 씁니다.

---

## [14] how 를 바꾸면 줄 수가 달라집니다 (함정 ⑤)

**하는 것 / 왜**: 13번에서 200줄이 185줄이 됐습니다. `how` 하나만 바꿔 줄 수 네 가지를 만들고, 사라진 15줄이 어디로 갔는지 `indicator` 로 확인합니다. **이 단원 뒤 절반의 핵심**이고, 오류는 한 번도 안 납니다.

**비유**: 대출대장과 책 목록표를 맞추면 한쪽에만 있는 책이 생깁니다. 양쪽에 다 있는 것만 → inner / 대출 기록은 하나도 안 뺀다 → left / 한쪽에만 있는 것까지 다 → outer.

용어: how = "어느 쪽 줄을 다 남길지" 정하는 손잡이. inner · left · right · outer.
용어: 내부조인(inner) = 양쪽에 다 있는 키만. **기본값**이고 짝 못 찾은 줄은 버립니다.
용어: 왼쪽조인(left) = 왼쪽 표의 줄은 다 남김. 짝이 없으면 오른쪽 칸을 빈 칸으로.

```python
print("    로그 줄 수:", len(shot), "/ 대장 줄 수:", len(master))
for how in ["inner", "left", "right", "outer"]:
    print("    how='%-6s' ->" % how, pd.merge(shot, master, on="설비ID", how=how).shape)

# [14-1] indicator=True - 어느 쪽에서 온 줄인지 표시
checked = pd.merge(shot, master, on="설비ID", how="outer", indicator=True)
print("    outer 로 붙이고 표시를 켜면:", checked.shape)
print(checked["_merge"].value_counts().to_string())
print("    left_only  = 로그에만 있던 줄 ->",
      checked.loc[checked["_merge"] == "left_only", "설비ID"].unique().tolist())
print("    right_only = 대장에만 있던 줄 ->",
      checked.loc[checked["_merge"] == "right_only", "설비ID"].unique().tolist())

# [14-2] 8-1번에서 미리 센 숫자와 맞춰 보기
print("    merge 전에 isin 으로 센 '대장에 없는 설비' :",
      int((~shot["설비ID"].isin(master["설비ID"])).sum()), "줄")
print("    merge 후 left_only 로 센 것               :",
      int((checked["_merge"] == "left_only").sum()), "줄")
print("    같나:", int((~shot["설비ID"].isin(master["설비ID"])).sum())
      == int((checked["_merge"] == "left_only").sum()))
print("    inner 185 + left_only 15 =", 185 + 15, "= 로그 줄 수", len(shot))
print("    inner 185 + right_only 1 =", 185 + 1, "= right 줄 수",
      len(pd.merge(shot, master, on="설비ID", how="right")))
print("    inner 185 + 15 + 1       =", 185 + 15 + 1, "= outer 줄 수",
      len(pd.merge(shot, master, on="설비ID", how="outer")))

# [14-3] 어느 how 를 쓰나 - 질문에 따라
print("    '모든 샷에 설비 정보를 붙여라'        -> left  :", pd.merge(shot, master, on="설비ID", how="left").shape)
print("    '대장에 등록된 설비의 샷만 분석하라'  -> inner :", pd.merge(shot, master, on="설비ID", how="inner").shape)
print("    '등록됐지만 샷이 없는 설비도 보여라'  -> outer :", pd.merge(shot, master, on="설비ID", how="outer").shape)
```

**실제 화면**

```text
[14] how 네 가지 - 줄 수를 세어 보기
    로그 줄 수: 200 / 대장 줄 수: 5
    how='inner ' -> (185, 12)
    how='left  ' -> (200, 12)
    how='right ' -> (186, 12)
    how='outer ' -> (201, 12)

[14-1] indicator=True - 어느 쪽에서 온 줄인지 표시해 줍니다
    outer 로 붙이고 표시를 켜면: (201, 13)
_merge
both          185
left_only      15
right_only      1
    both       = 양쪽에 다 있던 줄
    left_only  = 로그에만 있던 줄 -> ['DIE-C-01']
    right_only = 대장에만 있던 줄 -> ['DIE-D-01']

[14-2] 8-1번에서 미리 센 숫자와 맞춰 보기
    merge 전에 isin 으로 센 '대장에 없는 설비' : 15 줄
    merge 후 left_only 로 센 것               : 15 줄
    같나: True
    inner 185 + left_only 15 = 200 = 로그 줄 수 200
    inner 185 + right_only 1 = 186 = right 줄 수 186
    inner 185 + 15 + 1       = 201 = outer 줄 수 201

[14-3] 어느 how 를 쓰나 - 질문에 따라 다릅니다
    '모든 샷에 설비 정보를 붙여라'        -> left  : (200, 12)
    '대장에 등록된 설비의 샷만 분석하라'  -> inner : (185, 12)
    '등록됐지만 샷이 없는 설비도 보여라'  -> outer : (201, 12)
```

**읽는 법**

| how | 줄 수 | 뜻 |
|---|---|---|
| inner (기본) | 185 | 양쪽에 다 있는 키만 → 15줄 사라짐 |
| left | 200 | 왼쪽(로그) 줄 다 남김 |
| right | 186 | 오른쪽(대장) 줄 다 남김 → 대장에만 있는 1줄 더해짐 |
| outer | 201 | 양쪽 다 남김 → 15줄과 1줄 모두 |

- 네 결과 모두 오류 없이 나오고, 틀린 것도 없습니다. **묻는 것이 다를 뿐**입니다.
- both 185 · left_only 15(DIE-C-01) · right_only 1(DIE-D-01) 이 네 줄 수를 모두 설명합니다. 0번에서 본 어긋남이 숫자로 나온 것.
- 계산 검산: 185 + 15 = 200(left), 185 + 1 = 186(right), 185 + 15 + 1 = 201(outer).
- merge 전 isin 으로 센 15 와 merge 뒤 left_only 15 가 같습니다. 기억할 문장 3) **"합친 다음에는 줄 수를 센다"** 가 이것입니다.
- 어느 how 를 쓸지는 데이터가 아니라 **질문이 정합니다.**
- `how="left"` 로 붙이면 짝 못 찾은 15줄의 대장 칸이 빈 칸이 됩니다. 빈 칸은 센서 고장뿐 아니라 표를 붙이다가도 생깁니다(07단원에서 다시).

용어: indicator = "어디서 온 줄인지 표시해 줘". `_merge` 열이 생기고 값은 both · left_only · right_only. merge 뒤 줄 수가 예상과 다르면 켜 보세요.

함정: `pd.merge(shot, master, on="설비ID")` → how 를 안 적으면 inner 라 15줄이 오류 없이 사라짐. 맞는 예: 질문에 맞춰 `how="left"` 처럼 **항상 how 를 적는다**(inner 도 적어 두면 일부러 고른 것이 보입니다).

---

## [15] 2024 가 2024.0 이 됩니다 (함정 ⑥)

**하는 것 / 왜**: merge 로 빈 칸이 생기면 정수 열 전체가 실수 열로 바뀌는 것(2024 → 2024.0)을 보고, 되돌리는 법까지 봅니다. 07단원에서 이 장면을 다시 꺼냅니다.

**비유**: 정수 칸은 숫자 도장만 있는 칸이라 '모름' 도장을 찍을 자리가 없습니다. 모름(NaN)이 하나라도 생기면 '모름' 도장이 있는 소수 칸으로 열 전체를 옮기는데, 그 칸은 2024 도 2024.0 으로 찍습니다. 값은 같고 찍히는 모양만 달라집니다.

```python
print("    대장의 도입연도 dtype:", master["도입연도"].dtype)
print("    대장의 도입연도 값   :", master["도입연도"].tolist())
for how in ["inner", "left", "right", "outer"]:
    r = pd.merge(shot, master, on="설비ID", how=how)
    print("    how='%-6s' 뒤 도입연도 dtype: %-8s / 빈 칸 %d 개"
          % (how, r["도입연도"].dtype, int(r["도입연도"].isna().sum())))

# [15-1] outer 의 꼬리 두 줄
full = pd.merge(shot, master, on="설비ID", how="outer", indicator=True)
print(full.loc[:, ["샷", "설비ID", "형체력", "라인", "도입연도", "정격형체력", "_merge"]].tail(2).to_string())
print("    outer 의 도입연도에 있는 값:", sorted(full["도입연도"].dropna().unique().tolist()))
print("    샷 열도 보세요 - dtype:", full["샷"].dtype, "/ 첫 값", full["샷"].iloc[0])

# [15-2] 왜 그런가
print("    int64 열에 빈 칸을 넣으면:", pd.Series([1, 2, None]).dtype)
print("    글자 열에 빈 칸을 넣으면:", pd.Series(["가", "나", None]).dtype)
print("    값이 달라졌나 - 2024 == 2024.0 :", 2024 == 2024.0)
print("    보기 좋게 되돌리려면:", full["도입연도"].astype("Int64").dropna().unique().tolist())
```

**실제 화면**

```text
[15] 빈 칸 하나가 정수 열을 소수로 올립니다
    대장의 도입연도 dtype: int64
    대장의 도입연도 값   : [2018, 2019, 2020, 2021, 2024]
    how='inner ' 뒤 도입연도 dtype: int64    / 빈 칸 0 개
    how='left  ' 뒤 도입연도 dtype: float64  / 빈 칸 15 개
    how='right ' 뒤 도입연도 dtype: int64    / 빈 칸 0 개
    how='outer ' 뒤 도입연도 dtype: float64  / 빈 칸 15 개

[15-1] 화면에 어떻게 찍히나 - outer 의 꼬리 두 줄
         샷      설비ID    형체력   라인    도입연도  정격형체력      _merge
199  194.0  DIE-C-01  370.0  NaN     NaN    NaN   left_only
200    NaN  DIE-D-01    NaN    D  2024.0  350.0  right_only
    outer 의 도입연도에 있는 값: [2018.0, 2019.0, 2020.0, 2021.0, 2024.0]
    샷 열도 보세요 - dtype: float64 / 첫 값 1.0

[15-2] 왜 그런가 - 정수 칸에는 빈 칸을 넣을 자리가 없습니다
    int64 열에 빈 칸을 넣으면: float64
    글자 열에 빈 칸을 넣으면: str
    값이 달라졌나 - 2024 == 2024.0 : True
    보기 좋게 되돌리려면: [2018, 2019, 2020, 2021, 2024]
```

**읽는 법**

- 빈 칸이 0개인 inner · right 는 int64 그대로, 빈 칸이 15개 생긴 left · outer 는 float64. left 에서도 바뀝니다(짝 못 찾은 DIE-C-01 15줄의 도입연도가 빈 칸).
- 대장에는 2024 였는데 붙인 뒤 2024.0. 샷 열도 float64 가 되어 첫 값이 1.0. 마지막 줄(DIE-D-01)은 로그에 없던 설비라 샷이 빈 칸이고, 그 빈 칸 하나 때문에 샷 열 전체가 실수가 됐습니다.
- 이유: 보통 정수형(int64)에는 빈 칸을 표시할 자리가 없습니다. 빈 칸 표시 NaN 은 실수로만 나타낼 수 있어서, 하나라도 섞이면 열 전체가 실수로 바뀝니다.
- 글자 열은 빈 칸을 넣어도 str 그대로입니다.
- `2024 == 2024.0` 이 True 라 값과 계산은 그대로이고 찍히는 모양만 바뀝니다. 리포트에 2024.0 이 싫으면 `astype("Int64")`(대문자 I)로 되돌립니다. 빈 칸은 `<NA>` 로 찍힙니다.
- 주의: 이 열을 글자로 바꾸면 '2024' 가 아니라 '2024.0' 이 됩니다. **merge 뒤에는 dtype 을 한 번 확인**하세요.

용어: 실수(float) = 소수점이 있는 수. float64 가 실수 열.
용어: Int64(대문자) = 빈 칸을 담을 수 있는 정수형(07단원에서 제대로).

함정: left/outer merge 뒤 `full["도입연도"]` 가 2024.0 으로 찍힘 → 맞는 예: `full["도입연도"].astype("Int64")`.

---

## [16] 키가 중복이면 줄이 곱해집니다 (함정 ⑦)

**하는 것 / 왜**: 대장에 같은 설비가 두 줄 있으면 merge 결과의 줄이 늘어나는 것을 보고, 미리 막는 법 두 가지를 씁니다. 원본 대장에는 중복이 없어서, 설명용 표를 일부러 만듭니다(data 폴더는 안 바뀜).

**비유**: 책 목록표에 같은 책이 두 줄(옛 줄을 안 지움) 있으면, 대출 기록 한 줄을 두 줄로 옮겨 적게 됩니다. 한 번 빌린 책이 두 번 빌린 것처럼 남습니다.

```python
print("    원본 대장 - 줄 수:", len(master), "/ 설비 종류:", master["설비ID"].nunique(),
      "/ 중복:", int(master["설비ID"].duplicated().sum()), "개")

# 대장 첫 줄(DIE-A-01)을 복사해 담당반만 4반으로 바꿔 붙임 = "옛 줄을 안 지운 대장"
dup = pd.concat([master, master.iloc[[0]].assign(라인="A", 담당반="4반")], ignore_index=True)
print("    설명용 대장 - 줄 수:", len(dup), "/ 설비 종류:", dup["설비ID"].nunique(),
      "/ 중복:", int(dup["설비ID"].duplicated().sum()), "개")
print(dup.to_string(index=False))

# [16-1] 그 대장으로 붙이면
blown = pd.merge(shot, dup, on="설비ID", how="inner")
print("    깨끗한 대장으로 inner:", pd.merge(shot, master, on="설비ID", how="inner").shape)
print("    중복 대장으로  inner:", blown.shape, " 늘었습니다")
print("    늘어난 줄 수:", len(blown) - 185)
print("    DIE-A-01 이 로그에 몇 줄:", int((shot["설비ID"] == "DIE-A-01").sum()))
print("    185 +", int((shot["설비ID"] == "DIE-A-01").sum()), "=", 185 + int((shot["설비ID"] == "DIE-A-01").sum()))
print("    샷 1 번이 결과에 몇 번 나오나:", int((blown["샷"] == 1).sum()), "번")
print(blown.loc[blown["샷"] == 1, ["샷", "설비ID", "형체력", "담당반"]].to_string())

# [16-2] 미리 막는 법 두 가지
print("    ① merge 전에 세기 - 줄 수", len(dup), "/ 종류", dup["설비ID"].nunique(),
      "/ 같나:", len(dup) == dup["설비ID"].nunique())
try:
    pd.merge(shot, dup, on="설비ID", how="inner", validate="many_to_one")
except Exception as e:
    print("    ② validate='many_to_one' ->", type(e).__name__)
    print("      ", str(e).split("\n")[0])
print("    깨끗한 대장에 같은 validate 를 걸면:",
      pd.merge(shot, master, on="설비ID", how="inner", validate="many_to_one").shape)
```

**실제 화면**

```text
[16] 대장에 같은 설비가 두 번 적혀 있으면
    원본 대장 - 줄 수: 5 / 설비 종류: 5 / 중복: 0 개
    설명용 대장 - 줄 수: 6 / 설비 종류: 5 / 중복: 1 개
    설비ID 라인  도입연도  정격형체력 담당반
DIE-A-01  A  2018    280  1반
DIE-A-02  A  2019    280  1반
DIE-B-01  B  2020    320  2반
DIE-B-02  B  2021    320  2반
DIE-D-01  D  2024    350  3반
DIE-A-01  A  2018    280  4반

[16-1] 그 대장으로 붙이면 - 줄이 늘어납니다
    깨끗한 대장으로 inner: (185, 12)
    중복 대장으로  inner: (248, 12)  늘었습니다
    늘어난 줄 수: 63
    DIE-A-01 이 로그에 몇 줄: 63
    185 + 63 = 248
    샷 1 번이 결과에 몇 번 나오나: 2 번
   샷      설비ID    형체력 담당반
0  1  DIE-A-01  258.0  1반
1  1  DIE-A-01  258.0  4반

[16-2] 미리 막는 법 두 가지
    ① merge 전에 세기 - 줄 수 6 / 종류 5 / 같나: False
    ② validate='many_to_one' -> MergeError
       Merge keys are not unique in right dataset; not a many-to-one merge
    깨끗한 대장에 같은 validate 를 걸면: (185, 12)
```

**읽는 법**

- 원본 대장은 줄 수 5 / 종류 5 로 같아서 중복 0, 설명용 대장은 6 / 5 로 달라서 중복 1. **줄 수와 종류 수가 다르면 키가 중복된 것**입니다.
- 중복 대장으로 붙이니 185 → 248줄. DIE-A-01 의 로그 63줄이 대장의 두 줄과 각각 짝을 지어 126줄이 됐습니다. 그래서 185 + 63 = 248.
- 샷 1번이 1반 줄과 4반 줄로 두 번 나옵니다. 이대로 평균을 내면 DIE-A-01 이 두 번 세어져 **오류 없이 숫자가 틀립니다.**
- 막는 법 ① merge 전에 `len(dup) == dup["설비ID"].nunique()` 확인(False 면 중복).
- 막는 법 ② `validate="many_to_one"`: 대장 쪽 키가 한 줄씩이 아니면 MergeError 로 멈춥니다. "Merge keys are not unique in right dataset" = "오른쪽 표의 키가 겹친다". 깨끗한 대장은 (185, 12) 로 그냥 통과하니, 평소에는 방해가 없습니다.
- 중복을 지우는 `drop_duplicates` 는 08단원. 지우기 전에 어느 줄이 맞는지(1반인지 4반인지)부터 확인해야 합니다.

용어: assign = 열을 바꾸거나 더한 새 표를 만듭니다(원래 표는 그대로).
용어: duplicated = 앞에서 이미 나온 값이면 True.
용어: validate = "키 관계가 내 생각과 맞는지 검사해 줘". 어기면 MergeError.
용어: many_to_one = 왼쪽은 여러 줄, 오른쪽은 한 줄(로그 : 대장 관계). 기준표를 붙일 때는 붙여 두세요.

함정: 대장 키가 중복인데 그냥 merge → 줄이 곱해짐. 맞는 예: `pd.merge(shot, master, on="설비ID", how="inner", validate="many_to_one")`.

---

## [17] 키 이름이 다를 때 · 열 이름이 겹칠 때

**하는 것 / 왜**: 양쪽 키 열의 이름이 다를 때(설비ID · 장비코드)와, 키가 아닌 열의 이름이 겹칠 때 어떻게 붙이는지 봅니다. 실제 데이터는 키 이름이 서로 다른 경우가 흔합니다.

**비유**: 한 명단엔 '번호', 다른 명단엔 '출석번호' 라고 적혀 있으면 "왼쪽은 번호, 오른쪽은 출석번호로 맞춰라" 라고 따로 말해 줘야 합니다(left_on / right_on). 같은 이름이 두 명이면 "김하나(1반)" 처럼 꼬리를 붙여 구별합니다(suffixes).

```python
renamed = master.rename(columns={"설비ID": "장비코드"})
print("    이름을 바꾼 대장 열:", list(renamed.columns))
try:
    pd.merge(shot, renamed, on="설비ID", how="left")
except Exception as e:
    print("    그냥 on='설비ID' 로 붙이면 ->", type(e).__name__, ":", e)

wide = pd.merge(shot, renamed, left_on="설비ID", right_on="장비코드", how="left")
print("    left_on / right_on 으로 붙이면:", wide.shape)
print("    키 열이 두 개 남았습니다:", [c for c in wide.columns if c in ("설비ID", "장비코드")])
print(wide.loc[0:1, ["샷", "설비ID", "장비코드", "라인", "담당반"]].to_string())
print("    한쪽을 지우면:", wide.drop(columns=["장비코드"]).shape)

# [17-1] 열 이름이 겹치면 - 꼬리표
spec = master.rename(columns={"정격형체력": "형체력"})
print("    바꾼 대장 열:", list(spec.columns), " 형체력이 양쪽에 있습니다")
clash = pd.merge(shot, spec, on="설비ID", how="left")
print("    그냥 붙이면 형체력 열이:", [c for c in clash.columns if "형체력" in c])
named = pd.merge(shot, spec, on="설비ID", how="left", suffixes=("_측정", "_기준"))
print("    suffixes 를 주면      :", [c for c in named.columns if "형체력" in c])
print(named.loc[0:1, ["샷", "설비ID", "형체력_측정", "형체력_기준"]].to_string())
```

**실제 화면**

```text
[17] 이름이 안 맞을 때
    이름을 바꾼 대장 열: ['장비코드', '라인', '도입연도', '정격형체력', '담당반']
    그냥 on='설비ID' 로 붙이면 -> KeyError : '설비ID'
    left_on / right_on 으로 붙이면: (200, 13)
    키 열이 두 개 남았습니다: ['설비ID', '장비코드']
   샷      설비ID      장비코드 라인 담당반
0  1  DIE-A-01  DIE-A-01  A  1반
1  2  DIE-B-01  DIE-B-01  B  2반
    한쪽을 지우면: (200, 12)

[17-1] 열 이름이 겹치면 - 꼬리표가 붙습니다
    바꾼 대장 열: ['설비ID', '라인', '도입연도', '형체력', '담당반']  형체력이 양쪽에 있습니다
    그냥 붙이면 형체력 열이: ['형체력_x', '형체력_y']
    suffixes 를 주면      : ['형체력_측정', '형체력_기준']
   샷      설비ID  형체력_측정  형체력_기준
0  1  DIE-A-01   258.0   280.0
1  2  DIE-B-01   257.0   320.0
```

**읽는 법**

- 대장 키를 장비코드로 바꿨으니 `on='설비ID'` 가 대장에서 그 열을 못 찾아 KeyError. merge 에서 KeyError 가 나면 양쪽 표의 열 이름부터 찍어 보세요.
- `left_on / right_on` 으로 붙이면 (200, 13). `on=` 일 때(12열)보다 하나 많습니다. 이름이 달라서 설비ID 와 장비코드가 둘 다 남았기 때문(값은 같음). `drop(columns=["장비코드"])` 로 지우면 (200, 12). 붙였으면 바로 다음 줄에서 한쪽을 지우세요.
- 이름이 겹친 형체력에 기본 꼬리 `_x` · `_y` 가 붙었습니다. 뜻이 없어서 나중에 누가 누군지 모릅니다. `suffixes=("_측정", "_기준")` 을 주면 바로 압니다. `_y` 를 측정값으로 잘못 읽고 리포트에 쓰면 숫자가 전부 틀립니다.
- 258.0 은 실제 걸린 힘, 280.0 은 설계된 힘. 기준값이 280 이 아니라 280.0 인 건, how="left" 로 짝 못 찾은 15줄이 빈 칸이 되어 실수로 바뀌었기 때문(15번 함정 ⑥).

용어: left_on / right_on = "왼쪽 표에서는 이 열, 오른쪽 표에서는 이 열을 키로".
용어: drop = 열이나 줄을 빼는 함수. `columns=` 를 주면 열을 뺍니다.
용어: suffixes = 겹치는 열 이름 뒤에 붙일 꼬리표 두 개(왼쪽에 첫째, 오른쪽에 둘째). 기본 `("_x", "_y")`.

---

## [18] 눈에 안 보이는 공백 하나 (함정 ⑧)

**하는 것 / 왜**: 키 값에 섞인 공백 하나 때문에 merge 가 **조용히 안 붙는** 것을 보고, 찾아서 고칩니다. 찾는 도구는 글자 수(len) · 있는 그대로 보기(repr) · 안 붙은 줄 세기(indicator). 실제 로그와 대장에는 이런 값이 없어서(첫 두 줄로 확인) 설명용 작은 표를 만듭니다.

**비유**: 명단의 "김하나" 와 "김하나 "(끝에 한 칸)는 사람 눈에는 같지만, 컴퓨터는 글자를 하나씩 비교하므로 다른 사람으로 봅니다.

```python
print("    실제 데이터 확인 - 설비ID 중 앞뒤 공백이 있는 값:",
      [v for v in shot["설비ID"].unique() if v != v.strip()], " <- 비었으면 없는 것")
print("    대장도 확인:", [v for v in master["설비ID"].unique() if v != v.strip()])

dirty = pd.DataFrame(
    {"설비ID": ["DIE-A-01 ", "DIE-A-02", "die-b-01", "DIE-B-02"], "샷수": [12, 9, 7, 5]}
)
print(dirty.to_string(index=False))
print("     ", [repr(v) for v in dirty["설비ID"]])
print("    글자 수:", [len(v) for v in dirty["설비ID"]])
print("    'DIE-A-01' 과 같은 값인가:", (dirty["설비ID"] == "DIE-A-01").tolist())

# [18-1] 그 표로 붙이면 - 조용히 안 붙음
step1 = pd.merge(dirty, master, on="설비ID", how="left", indicator=True)
print(step1[["설비ID", "샷수", "라인", "담당반", "_merge"]].to_string(index=False))
print("    붙은 줄:", int((step1["_merge"] == "both").sum()),
      "/ 안 붙은 줄:", int((step1["_merge"] == "left_only").sum()))

# [18-2] 고치는 순서 - strip 먼저, 그다음 대소문자
fixed = dirty.copy()
fixed["설비ID"] = fixed["설비ID"].str.strip()
step2 = pd.merge(fixed, master, on="설비ID", how="left", indicator=True)
print("    ① strip 뒤 repr:", [repr(v) for v in fixed["설비ID"]])
print("       붙은 줄:", int((step2["_merge"] == "both").sum()),
      "/ 안 붙은 줄:", int((step2["_merge"] == "left_only").sum()))
fixed["설비ID"] = fixed["설비ID"].str.upper()
step3 = pd.merge(fixed, master, on="설비ID", how="left", indicator=True)
print("    ② upper 뒤 repr:", [repr(v) for v in fixed["설비ID"]])
print("       붙은 줄:", int((step3["_merge"] == "both").sum()),
      "/ 안 붙은 줄:", int((step3["_merge"] == "left_only").sum()))
print(step3[["설비ID", "샷수", "라인", "담당반"]].to_string(index=False))
```

**실제 화면**

```text
[18] 화면으로는 똑같은데 안 붙는 값
    실제 데이터 확인 - 설비ID 중 앞뒤 공백이 있는 값: []  <- 비었으면 없는 것
    대장도 확인: []
    설명용으로 만든 표 (실제 데이터가 아닙니다)
     설비ID  샷수
DIE-A-01   12
 DIE-A-02   9
 die-b-01   7
 DIE-B-02   5
    화면으로는 멀쩡해 보입니다. repr 로 보면
      ["'DIE-A-01 '", "'DIE-A-02'", "'die-b-01'", "'DIE-B-02'"]
    글자 수: [9, 8, 8, 8]
    'DIE-A-01' 과 같은 값인가: [False, False, False, False]

[18-1] 그 표로 붙이면 - 조용히 안 붙습니다
     설비ID  샷수  라인 담당반    _merge
DIE-A-01   12 NaN NaN left_only
 DIE-A-02   9   A  1반      both
 die-b-01   7 NaN NaN left_only
 DIE-B-02   5   B  2반      both
    붙은 줄: 2 / 안 붙은 줄: 2

[18-2] 고치는 순서 - strip 먼저, 그다음 대소문자
    ① strip 뒤 repr: ["'DIE-A-01'", "'DIE-A-02'", "'die-b-01'", "'DIE-B-02'"]
       붙은 줄: 3 / 안 붙은 줄: 1
    ② upper 뒤 repr: ["'DIE-A-01'", "'DIE-A-02'", "'DIE-B-01'", "'DIE-B-02'"]
       붙은 줄: 4 / 안 붙은 줄: 0
    설비ID  샷수 라인 담당반
DIE-A-01  12  A  1반
DIE-A-02   9  A  1반
DIE-B-01   7  B  2반
DIE-B-02   5  B  2반
```

**읽는 법**

- 빈 대괄호 `[]` = 실제 데이터에는 앞뒤 공백 값이 하나도 없음. 아래 표는 함정을 보여 주려고 만든 값입니다.
- 화면으로는 구별이 안 되지만, repr 로 보면 첫 값만 `'DIE-A-01 '` 처럼 닫는 따옴표 앞에 빈칸이 있고 글자 수도 [9, 8, 8, 8] 로 하나 깁니다. 그래서 `'DIE-A-01'` 과 비교하면 False.
- 붙이면 **오류 없이 반만 붙습니다**(붙은 2 / 안 붙은 2). 줄 수는 4 그대로이고, 안 붙은 줄은 라인 · 담당반이 NaN, `_merge` 가 left_only. indicator 를 안 켰다면 "DIE-A-01 은 대장에 없는 설비" 라는 틀린 결론을 내기 쉽습니다.
- 원인이 둘이었습니다: 공백(strip 으로 해결)과 소문자 die-b-01(upper 로 해결). 붙은 줄 2 → 3 → 4. strip 만 하고 멈췄다면 1줄이 남았을 것입니다.
- **merge 가 안 붙을 때 확인 순서**
  1. `indicator=True` 를 켜고 left_only 가 몇 줄인지 센다
  2. 그 줄의 키 값을 `repr()` 로 찍어 공백 · 대소문자를 본다
  3. 양쪽 키의 dtype 을 본다(한쪽 숫자, 한쪽 글자면 ValueError)
  4. `.str.strip()` · `.str.upper()` 로 맞추고 1번으로 돌아가 **다시 센다**

용어: repr = "보이는 대로가 아니라 있는 그대로". 따옴표까지 찍어 끝 공백이 보입니다.
용어: .str.strip() = 양쪽 끝 공백 떼기. .str.upper() = 전부 대문자로. 07단원에서 strip 을 다시 쓸 때 이 장면을 가리킵니다.

함정: `"DIE-A-01 "` 키로 merge → 조용히 left_only. 맞는 예: `df["설비ID"] = df["설비ID"].str.strip().str.upper()` 후 indicator 로 다시 세기.

---

## [19] concat - 같은 모양의 표를 쌓기 · 좌우로 붙이기 · join

**하는 것 / 왜**: merge 가 열(정보)을 더했다면 concat 은 **줄을 더합니다.** 1월 로그와 2월 로그를 한 표로 모으는 것 같은 일입니다. 위아래 쌓기 · 좌우 붙이기 · join 을 봅니다.

**비유**: merge 가 번호를 보고 짝을 찾아 옆 칸에 적는 일이라면, concat 은 1반 명단 아래에 2반 명단을 그냥 이어 붙이는 일입니다.

용어: concat = concatenate(이어 붙이기). 키를 안 봐서 쓰기 쉽지만, 그만큼 잘못 붙어도 알아채기 어렵습니다.

```python
part1 = small.iloc[:3]
part2 = small.iloc[-2:]
stacked = pd.concat([part1, part2])            # 표를 목록에 담아 넘김 - 셋, 넷도 가능
print("    앞 3줄 + 뒤 2줄 ->", stacked.shape)
print(stacked[["샷", "설비ID", "형체력"]].to_string())
print("    이름표를 보세요:", stacked.index.tolist())
print("    ignore_index=True 로 주면:", pd.concat([part1, part2], ignore_index=True).index.tolist())

# [19-1] 열이 다르면 조용히 빈 칸
short = small.iloc[:2].drop(columns=["형체력", "품질등급"])
print("    앞 표 열 수:", small.iloc[:2].shape[1], "/ 뒤 표 열 수:", short.shape[1])
mixed = pd.concat([small.iloc[:2], short], ignore_index=True)
print("    붙이면:", mixed.shape)
print(mixed[["샷", "설비ID", "형체력", "품질등급"]].to_string())
print("    새로 생긴 빈 칸:", int(mixed.isna().sum().sum()), "개")

# [19-2] 좌우로 붙이기 - axis=1 과 인덱스 맞추기
left_part = small.iloc[:3][["샷", "설비ID"]]
right_part = small.iloc[:3][["형체력", "품질등급"]]
side = pd.concat([left_part, right_part], axis=1)
print("    같은 줄끼리 좌우로:", side.shape)
print(side.to_string())
right_bad = small.iloc[-3:][["형체력"]]
broken = pd.concat([left_part, right_bad], axis=1)
print("    이름표가 어긋난 표와 붙이면:", broken.shape, " 3줄 + 3줄인데요")
print(broken.to_string())

# [19-3] join - 이름표로 붙이는 merge
spec_idx = master.set_index("설비ID")
joined2 = small.iloc[:4].join(spec_idx, on="설비ID")
print("    small.head(4).join(대장, on='설비ID') ->", joined2.shape)
print(joined2[["샷", "설비ID", "라인", "도입연도", "담당반"]].to_string())
print("    merge 로 쓴 것과 같나:",
      joined2.equals(pd.merge(small.iloc[:4], master, on="설비ID", how="left")))

# [19-4] merge 와 concat - 언제 무엇을
print("    같은 모양의 표를 모은다  -> concat  (줄이 늘고, 열은 그대로)")
print("    정보를 더한다            -> merge   (열이 늘고, 줄은 그대로여야 정상)")
print("    concat 뒤에 세는 것      -> 열 수와 빈 칸 수")
print("    merge  뒤에 세는 것      -> 줄 수")
```

**실제 화면**

```text
[19] concat - 표를 이어 붙이기
    앞 3줄 + 뒤 2줄 -> (5, 8)
     샷      설비ID    형체력
0    1  DIE-B-02  258.0
1    2  DIE-C-01  257.0
2    3  DIE-A-02  253.0
28  29  DIE-B-02  255.0
29  30  DIE-A-02  253.0
    이름표를 보세요: [0, 1, 2, 28, 29]
    ignore_index=True 로 주면: [0, 1, 2, 3, 4]

[19-1] 열이 다르면 조용히 빈 칸이 생깁니다
    앞 표 열 수: 8 / 뒤 표 열 수: 6
    붙이면: (4, 8)
   샷      설비ID    형체력 품질등급
0  1  DIE-B-02  258.0   양품
1  2  DIE-C-01  257.0   양품
2  1  DIE-B-02    NaN  NaN
3  2  DIE-C-01    NaN  NaN
    새로 생긴 빈 칸: 4 개

[19-2] 좌우로 붙이기 - axis=1 과 인덱스 맞추기
    같은 줄끼리 좌우로: (3, 4)
   샷      설비ID    형체력 품질등급
0  1  DIE-B-02  258.0   양품
1  2  DIE-C-01  257.0   양품
2  3  DIE-A-02  253.0   주의
    이름표가 어긋난 표와 붙이면: (6, 3)  3줄 + 3줄인데요
      샷      설비ID    형체력
0   1.0  DIE-B-02    NaN
1   2.0  DIE-C-01    NaN
2   3.0  DIE-A-02    NaN
27  NaN       NaN  355.0
28  NaN       NaN  255.0
29  NaN       NaN  253.0

[19-3] join - 이름표로 붙이는 merge
    small.head(4).join(대장, on='설비ID') -> (4, 12)
   샷      설비ID   라인    도입연도  담당반
0  1  DIE-B-02    B  2021.0   2반
1  2  DIE-C-01  NaN     NaN  NaN
2  3  DIE-A-02    A  2019.0   1반
3  4  DIE-B-01    B  2020.0   2반
    merge 로 쓴 것과 같나: True

[19-4] merge 와 concat - 언제 무엇을
    같은 모양의 표를 모은다  -> concat  (줄이 늘고, 열은 그대로)
    정보를 더한다            -> merge   (열이 늘고, 줄은 그대로여야 정상)
    concat 뒤에 세는 것      -> 열 수와 빈 칸 수
    merge  뒤에 세는 것      -> 줄 수
```

**읽는 법**

- 위아래로 쌓은 표의 이름표가 [0, 1, 2, 28, 29]. 원래 번호가 그대로 따라왔습니다. `ignore_index=True` 면 [0, 1, 2, 3, 4]. 1월 · 2월 파일은 둘 다 0번부터라 그냥 쌓으면 이름표가 겹쳐 `loc[0]` 이 두 줄을 돌려줍니다. **쌓을 때는 대개 `ignore_index=True`.**
- [19-1] 뒤 표에 없던 형체력 · 품질등급이 NaN 으로 채워짐(2줄 × 2열 = 4개). shape (4, 8) 은 열 수가 그대로라 shape 만 봐서는 모릅니다. 예: 2월 파일에 센서 열 하나가 빠졌는데 그대로 쌓으면 그 열의 평균이 1월 값만으로 계산되는데도 멀쩡해 보입니다.
- [19-2] `axis=1` 은 순서가 아니라 **이름표로 짝을 맞춥니다.** 왼쪽 이름표 0, 1, 2 와 오른쪽 27, 28, 29 는 짝이 하나도 없어서, 옆이 아니라 아래로 늘어서 6줄이 되고 빈 칸이 생겼습니다. 샷이 1.0 · 2.0 이 된 건 빈 칸이 섞여 실수로 바뀐 것(함정 ⑥). 순서대로 붙이려면 양쪽에 `reset_index(drop=True)` 를 먼저 하고, 키가 있으면 merge 가 더 안전합니다.
- [19-3] `join` 결과는 `merge(how='left')` 와 같습니다(True). DIE-C-01 줄은 대장에 없어서 NaN. 이 단원에서는 how 를 눈에 보이게 적을 수 있는 merge 를 씁니다.
- [19-4] merge 뒤에는 "줄은 그대로여야 정상". 줄이 늘었으면 16번(키 중복), 줄었으면 14번(inner)을 의심하세요.

용어: ignore_index = "옛 이름표는 버리고 0부터 다시 매겨라".
용어: axis = 방향. 0 은 위아래(기본), 1 은 좌우(02단원 배열의 그 손잡이).
용어: join = 오른쪽 표의 이름표를 키로 써서 붙임. 오른쪽을 set_index 해 둬야 하고, 기본 how 가 left(merge 기본은 inner). 외울 필요는 없고 "merge 와 비슷한 것" 으로 읽으면 됩니다. `os.path.join` 과는 이름만 같은 다른 함수입니다.

함정: 이름표가 다른 두 표를 `concat(axis=1)` → 오류 없이 빈 칸투성이. 맞는 예: 양쪽 `reset_index(drop=True)` 후 붙이거나, 키로 merge.

---

## 실습 ③ - 대장을 붙여 설비별 점검표 만들고 검산하기

**문제** (고르기 · 조건 · 정렬 · 합치기 전부, `shot` 200행 + `master` 5행)

1. 로그에 대장을 붙이기. 모든 샷을 남겨야 함(how 는?). 줄 수 200 확인.
2. indicator 로 짝 못 찾은 줄 수와 어느 설비인지.
3. 형체력이 정격형체력을 넘는 줄만. 줄 수, 빈 칸 줄이 들어갔는지.
4. 초과량(형체력 - 정격형체력) 열을 만들고 큰 순서로(순서 고정). 앞 5줄.
5. 담당반별 줄 수, 담당반이 빈 칸인 줄 수.
6. 검산 세 줄: 붙인 줄 수 == 로그 줄 수 / 짝 못 찾은 수 == 8-1번 isin 숫자 / 담당반 센 합 + 빈 칸 == 전체.
7. ④를 `outputs/05_Pandas/설비별_점검표.csv` 로 저장(번호 없이), 다시 읽어 shape.

**풀이 코드**

```python
full_log = pd.merge(shot, master, on="설비ID", how="left", indicator=True)         # ①
print("    ① shape", full_log.drop(columns=["_merge"]).shape, "/ 원래 로그", shot.shape)

unmatched = full_log["_merge"] == "left_only"                                      # ②
print("    ② 짝 못 찾은 줄", int(unmatched.sum()), "줄 / 설비",
      full_log.loc[unmatched, "설비ID"].unique().tolist())

over = full_log["형체력"] > full_log["정격형체력"]                                   # ③ 열과 열 비교
check = full_log.loc[over].copy()                                                  # 새 열을 더할 거라 copy
print("    ③ 정격 초과", len(check), "줄 / 형체력이 빈 칸인 줄이 들어갔나:",
      bool(check["형체력"].isna().any()))

check["초과량"] = (check["형체력"] - check["정격형체력"]).round(1)                    # ④
ranked3 = check.sort_values("초과량", ascending=False, kind="stable")
print(ranked3[["샷", "설비ID", "형체력", "정격형체력", "초과량", "담당반"]].head(5).to_string())
print("       형체력 큰 순 5줄의 샷:", full_log.nlargest(5, "형체력")["샷"].tolist())
print("       초과량 큰 순 5줄의 샷:", ranked3.head(5)["샷"].tolist())

print("    ⑤ 담당반별 줄 수:", full_log["담당반"].value_counts().to_dict())             # ⑤
print("       담당반이 빈 칸인 줄:", int(full_log["담당반"].isna().sum()), "줄")
print("       빈 칸까지 세려면   :", full_log["담당반"].value_counts(dropna=False).to_dict())

print("    ⑥ 검산 1 - 붙인 줄 수 == 원래 로그 줄 수:", len(full_log) == len(shot))       # ⑥
print("       검산 2 - 짝 못 찾은 줄 == isin 으로 센 것:",
      int(unmatched.sum()) == int((~shot["설비ID"].isin(master["설비ID"])).sum()))
print("       검산 3 - 담당반 센 합 + 빈 칸 == 전체:",
      int(full_log["담당반"].value_counts().sum()) + int(full_log["담당반"].isna().sum())
      == len(full_log))

ranked3.drop(columns=["_merge"]).to_csv(                                            # ⑦ 검산용 열 빼고 저장
    os.path.join(OUT, "설비별_점검표.csv"), index=False, encoding="utf-8-sig")
back3 = pd.read_csv(os.path.join(OUT, "설비별_점검표.csv"), encoding="utf-8-sig")
print("    ⑦ 저장 후 다시 읽은 shape:", back3.shape, "/ 폴더:", OUT_SHOW)
```

**실제 화면**

```text
[실습 ③] 대장을 붙여 설비별 점검표 만들고 검산하기
    ① shape (200, 12) / 원래 로그 (200, 8)
    ② 짝 못 찾은 줄 15 줄 / 설비 ['DIE-C-01']
    ③ 정격 초과 74 줄 / 형체력이 빈 칸인 줄이 들어갔나: False
    ④ 초과량 큰 순 앞 5줄
       샷      설비ID    형체력  정격형체력    초과량 담당반
171  172  DIE-A-01  384.0  280.0  104.0  1반
162  163  DIE-A-01  382.0  280.0  102.0  1반
168  169  DIE-A-01  382.0  280.0  102.0  1반
169  170  DIE-A-01  382.0  280.0  102.0  1반
141  142  DIE-A-01  381.0  280.0  101.0  1반
       형체력 큰 순 5줄의 샷: [172, 163, 167, 169, 170]
       초과량 큰 순 5줄의 샷: [172, 163, 169, 170, 142]
    ⑤ 담당반별 줄 수: {'1반': 111, '2반': 74}
       담당반이 빈 칸인 줄: 15 줄
       빈 칸까지 세려면   : {'1반': 111, '2반': 74, nan: 15}
    ⑥ 검산 1 - 붙인 줄 수 == 원래 로그 줄 수: True
       검산 2 - 짝 못 찾은 줄 == isin 으로 센 것: True
       검산 3 - 담당반 센 합 + 빈 칸 == 전체: True
    ⑦ 저장 후 다시 읽은 shape: (74, 13) / 폴더: outputs/05_Pandas
```

**포인트**

- ① 줄 200 그대로, 열 8 → 12. "열이 늘고 줄은 그대로" 가 merge 의 정상 모습. inner 였다면 185줄.
- ② 짝 못 찾은 15줄 = DIE-C-01. 8-1번 · 14번의 15 와 같습니다.
- ③ 열과 열을 줄마다 짝지어 비교해도 결과는 똑같이 불리언 Series. 빈 칸은 비교에서 빠지므로 74 는 두 값이 다 있는 줄 중에서 센 숫자입니다.
- ④ 맨 위 샷 172: 384.0 - 280.0 = 104.0. **형체력 큰 순과 초과량 큰 순의 명단이 다릅니다.** 샷 167 은 형체력 382 로 둘째지만 DIE-B-01 이라 정격이 320 → 초과량 62 라 다섯 안에 못 들고, 샷 142 가 들어왔습니다. "제일 센 샷" 과 "정격을 제일 많이 넘은 샷" 은 대장을 붙여야 보이는 차이입니다. 102.0 이 세 줄이라 stable 로 고정.
- ⑤ 111 + 74 = 185 로 200 이 안 됩니다. **`value_counts()` 는 빈 칸을 안 셉니다.** 빠진 15줄은 DIE-C-01. `value_counts(dropna=False)` 는 nan 까지 세어 합 200. 건수 보고에는 이쪽을 써야 200건을 185건으로 적지 않습니다.
- ⑥ 세 줄 모두 True 여야 합니다. merge 는 틀려도 오류를 안 내므로 이렇게 세어 맞춰 봐야 잡힙니다.
- ⑦ (74, 13) = 12열 + 초과량. 검산용 `_merge` 열은 지우고 저장합니다.
- 표를 합쳐 분석하는 다섯 단계: **붙이고 → 거르고 → 세우고 → 세어 보고 → 저장한다.**

---

## [20] 정리 - 다음 파일로 가는 다리

**하는 것 / 왜**: 이 단원에서 배운 도구와 직접 센 숫자를 한 화면에 모읍니다.

```python
print("    고르기   loc = 이름표 / iloc = 번호 / at · iat = 칸 하나")
print("    조건     (조건) & (조건) · | · ~ / between · isin / query 안에서는 and")
print("    정렬     sort_values(열, ascending, kind='stable') / nlargest · nsmallest")
print("    합치기   merge(on, how, indicator, validate) / concat(axis, ignore_index)")
# ... (숫자 요약과 다음 단원 안내)
```

**실제 화면**

```text
[20] 오늘 정리
    고르기   loc = 이름표 / iloc = 번호 / at · iat = 칸 하나
    조건     (조건) & (조건) · | · ~ / between · isin / query 안에서는 and
    정렬     sort_values(열, ascending, kind='stable') / nlargest · nsmallest
    합치기   merge(on, how, indicator, validate) / concat(axis, ignore_index)

    오늘 센 숫자 - 로그 200줄 · 대장 5줄 · 겹치는 설비 4종
      inner 185 / left 200 / right 186 / outer 201
      짝 못 찾은 줄 15 (DIE-C-01) · 대장에만 있는 설비 1 (DIE-D-01)

    다음 시간 06단원 그룹집계 · 07단원 빈 칸 · 08단원 이상치로 이어집니다
      09단원 그림 · 10단원 리포트 · 11단원 종합실습까지 오늘 도구를 씁니다
    만든 파일: outputs/05_Pandas 폴더에 2개
```

**읽는 법**

- 위 네 줄(고르기 · 조건 · 정렬 · 합치기)이 이 단원의 도구 요약입니다. 뒤 단원에서 막힐 때 꺼내 보세요.
- 여덟 함정 중 ③만 오류가 나고 나머지 일곱은 조용히 지나갑니다. 그래서 이 단원에서 가장 중요한 기술은 loc 이나 merge 보다 **세는 습관**입니다.
- 다음 단원과 이어지는 곳
  - 06(그룹집계): 4-4번에서 `loc["DIE-A-01"]` 로 손으로 한 일을 groupby 로 한 번에. 06의 25번 섹션에서 이 단원의 merge 를 그대로 씁니다.
  - 07(결측치): how='left' 로 생긴 빈 칸, 2024.0, `.str.strip()` 을 이 단원의 장면으로 다시 가리킵니다.
  - 08(이상치 · 중복): `sort_values(kind="stable")` · `nlargest`, 그리고 `drop_duplicates` 를 제대로 배웁니다.
  - 09 · 10(시각화): 그릴 데이터를 고를 때 loc 같은 도구를 씁니다.
- 특히 `loc[마스크, 열]` 한 줄은 손에 익을 때까지 반복하세요.

---

## 맨 끝 정리

### 핵심 문법 표

| 문법 | 뜻 | 예시 |
|---|---|---|
| `df.loc[줄, 열]` | 이름표로 고르기 (구간은 끝 포함) | `small.loc[0:2, ["설비ID", "형체력"]]` |
| `df.iloc[줄, 열]` | 번호로 고르기 (끝 제외, 음수 OK) | `small.iloc[-3:]` |
| `df.at[i, "열"]` / `df.iat[i, j]` | 칸 하나 | `small.at[0, "형체력"]` → 258.0 |
| `reset_index(drop=True)` | 이름표를 0,1,2… 로 다시 | `bad.reset_index(drop=True)` |
| `set_index("열")` | 열을 이름표로 올리기 | `small.set_index("설비ID").loc["DIE-A-01"]` |
| `df["열"] > 값` | 참 · 거짓 목록(마스크) | `mask = shot["형체력"] > 300` |
| `df.loc[마스크, 열]` | 조건으로 줄 고르기 (기본형) | `shot.loc[mask, "형체력"].mean()` → 367.57 |
| `&` `\|` `~` | 그리고 / 또는 / 반대 | `(a > 1) & (b < 2)` |
| `s.between(a, b)` | a 이상 b 이하 (양 끝 포함) | `shot["사이클타임"].between(20, 21)` |
| `s.isin([...])` | 목록 안에 있나 | `shot["품질등급"].isin(["불량", "주의"])` |
| `s.str.startswith / contains / split / replace / strip / upper` | 글자 조건 · 정리 | `shot["설비ID"].str.startswith("DIE-A")` |
| `df.query("조건")` | 조건을 글자로 (안에서는 and, 밖 변수는 @) | `shot.query("형체력 > @limit")` |
| `isna()` / `notna()` | 비었나 / 값 있나 | `shot["형체력"].isna().sum()` → 14 |
| `.copy()` | 따로 쓰는 새 표 | `check = full_log.loc[over].copy()` |
| `sort_values(열, ascending=False, kind="stable")` | 줄 세우기 | `shot.sort_values(["품질등급", "형체력"], ascending=[True, False])` |
| `na_position="first"` | 빈 칸을 앞으로 | `sort_values("형체력", na_position="first")` |
| `sort_index()` | 이름표 순으로 | `top_rows.sort_index()` |
| `nlargest(n, 열)` / `nsmallest` | 큰 / 작은 n개 (빈 칸 자동 제외) | `shot.nlargest(5, "형체력", keep="all")` |
| `pd.merge(왼, 오, on=, how=)` | 키로 옆에 붙이기 | `pd.merge(shot, master, on="설비ID", how="left")` |
| `indicator=True` | `_merge` 열 (both / left_only / right_only) | 안 붙은 줄 세기 |
| `validate="many_to_one"` | 오른쪽 키 중복이면 MergeError | 기준표 붙일 때 |
| `left_on=` `right_on=` | 키 이름이 다를 때 | `left_on="설비ID", right_on="장비코드"` |
| `suffixes=` | 겹치는 열 꼬리표 | `suffixes=("_측정", "_기준")` |
| `pd.concat([a, b], ignore_index=True)` | 아래로 쌓기 (`axis=1` 좌우, 이름표로 짝) | 1월 + 2월 로그 |
| `astype("Int64")` | 빈 칸 있는 정수 열 (2024.0 → 2024) | `full["도입연도"].astype("Int64")` |
| `value_counts(dropna=False)` | 빈 칸까지 세기 | `full_log["담당반"].value_counts(dropna=False)` |

### 함정 모음 (한 줄씩)

| 번호 | 함정 | 피하는 법 |
|---|---|---|
| ① | `loc[0:5]` 는 6줄, `iloc[0:5]` 는 5줄 | 고른 뒤 줄 수를 센다 |
| ② | 거르면 원래 번호가 따라온다 (`bad.loc[0]` KeyError) | 첫 줄은 `iloc[0]` |
| ③ | `and` 는 ValueError, 괄호 빼면 TypeError(`rand_`) | `(조건) & (조건)` |
| ④ | 정렬하면 빈 칸은 맨 뒤(= 제일 큰 값 자리), 동점 순서 보장 없음 | `max()` · `nlargest()`, `kind="stable"` |
| ⑤ | how 하나로 줄 수가 185 · 200 · 186 · 201 | how 를 항상 적고 indicator 로 센다 |
| ⑥ | 빈 칸이 생기면 2024 가 2024.0 | merge 뒤 dtype 확인, `astype("Int64")` |
| ⑦ | 키가 중복이면 185 가 248 | `validate="many_to_one"`, 줄 수 == 종류 수 확인 |
| ⑧ | 공백 · 대소문자 하나로 조용히 안 붙음 | indicator → repr → strip/upper → 다시 세기 |

그 밖에 꼭 기억할 것

- 빈 칸은 `> 300` 에도 `<= 300` 에도 안 들어간다(80 + 106 = 186 ≠ 200). 합이 안 맞으면 빈 칸부터 의심.
- `~(조건)` 은 빈 칸 줄을 반대쪽에 넣는다(80 + 120 = 200). 어느 쪽으로 셌는지 밝힌다.
- 거른 표를 고쳐도 원본은 그대로. 새 열 더할 거면 `.copy()`.
- query 안은 `and`, 밖은 `&`. 공백 든 열 이름은 백틱.
- `concat(axis=1)` 은 순서가 아니라 이름표로 짝을 맞춘다.
- `value_counts()` 는 빈 칸을 안 센다.
- 저장할 때 `index=False` 를 빼면 다시 읽을 때 `Unnamed: 0` 열이 생긴다.

### 30초 복습 OX 퀴즈

1. `small.loc[0:5]` 는 5줄을 고른다 ( O / X )
2. `iloc[0:5]` 는 끝 번호 5 를 빼고 5줄을 고른다 ( O / X )
3. 거른 표 `bad` 의 첫 줄은 언제나 `bad.loc[0]` 으로 꺼낼 수 있다 ( O / X )
4. Series 조건을 `(A) and (B)` 로 이으면 ValueError 가 난다 ( O / X )
5. `query("...")` 의 글자 안에서는 `and` 를 쓸 수 있다 ( O / X )
6. 빈 칸은 `> 300` 에도 `<= 300` 에도 들어가지 않는다 ( O / X )
7. `sort_values` 로 오름차순 정렬하면 빈 칸은 맨 앞에 온다 ( O / X )
8. merge 의 `how` 를 바꿔도 결과 줄 수는 같다 ( O / X )
9. merge 뒤 빈 칸이 생기면 정수 2024 가 2024.0 (float64) 이 된다 ( O / X )
10. `validate="many_to_one"` 은 왼쪽 키가 중복이면 MergeError 를 낸다 ( O / X )
11. `value_counts()` 는 기본으로 빈 칸 개수도 센다 ( O / X )

#### OX 정답

1. X - loc 은 끝 포함이라 6줄
2. O
3. X - 원래 번호가 따라와 KeyError 가 날 수 있다. `iloc[0]`
4. O
5. O
6. O
7. X - 기본은 맨 뒤. 그래서 tail 로 최댓값을 구하면 틀린다
8. X - inner 185 / left 200 / right 186 / outer 201
9. O
10. X - 오른쪽(기준표) 키가 중복일 때 MergeError
11. X - 빈 칸은 빠진다. `dropna=False` 를 줘야 센다
