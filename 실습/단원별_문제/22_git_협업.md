# 22단원 실습문제 - git 협업 (5문제, 쉬움 -> 어려움)

> 푸는 법
>
> 1. **Git Bash 창을 새로 엽니다.** (VS Code 터미널 말고 시작 메뉴의 Git Bash)
> 2. 아래 [준비] 를 한 번 하고, 문제 1 부터 **순서대로** 풉니다. 앞 문제의 결과를 뒤 문제가 씁니다.
> 3. 막히면 문제 바로 아래 힌트를 1단계부터 하나씩 펼칩니다. 그래도 막히면 `가이드/22_git_협업.md`.
> 4. 정답은 `실습/단원별_정답/22_git_협업_정답.md` 에 있습니다.

## 먼저 읽기 - 안전 규칙

- 연습은 전부 새 폴더 `~/git-practice-22` 안에서만 합니다. 수업 저장소 `data-analysis-4` 는 **건드리지 않습니다**.
- 문제마다 첫 줄이 `cd ~/git-practice-22/...` 입니다. 이 줄에서 `No such file or directory` 가 나오면 **멈추고** [준비] 를 다시 합니다.
- 인터넷(GitHub)으로는 아무것도 나가지 않습니다. 컴퓨터 전체 git 설정도 바꾸지 않습니다.

## 등장인물

| 폴더 | 역할 |
|---|---|
| `~/git-practice-22/github.git` | 가짜 GitHub (둘이 같이 쓰는 사물함) |
| `~/git-practice-22/a` | A 의 컴퓨터 |
| `~/git-practice-22/b` | B 의 컴퓨터 |

## [준비] 한 번만

**1단계.** 새 폴더를 만들고 들어가서 확인합니다.

```bash
mkdir ~/git-practice-22 && cd ~/git-practice-22
git status
```

```text
fatal: not a git repository (or any of the parent directories): .git
```

이 `fatal` 이 나와야 **정상**입니다. '여기는 아직 git 저장소가 아니다' = 다른 저장소를 건드리지 않는 안전한 자리라는 뜻입니다. 이 글이 안 나오면 멈추세요.

**2단계.** 가짜 GitHub 과 두 사람의 컴퓨터를 만듭니다. 그대로 붙여 넣으세요.

```bash
P=~/git-practice-22
git init -q --bare -b main $P/github.git
git clone -q $P/github.git $P/a
git -C $P/a config user.name "partner-a"
git -C $P/a config user.email "partner-a@example.com"
git -C $P/a config core.autocrlf false
echo "# team" > $P/a/README.md
git -C $P/a add README.md
git -C $P/a commit -q -m "first commit"
git -C $P/a push -q origin main
git clone -q $P/github.git $P/b
git -C $P/b config user.name "partner-b"
git -C $P/b config user.email "partner-b@example.com"
git -C $P/b config core.autocrlf false
git -C $P/b config pull.rebase false
git -C $P/b log --oneline
```

마지막에 이렇게 나오면 준비 끝입니다. (`warning: You appear to have cloned an empty repository.` 는 괜찮습니다.)

```text
1111111 first commit
```

> 기대 화면 읽는 법: `1111111` 처럼 숫자 7개로 적은 곳(커밋 번호)과 `.../` 로 줄인 폴더 경로는 사람마다 다릅니다. push 때 나오는 `Enumerating objects` 같은 진행 줄은 뺐습니다.

---

## 문제 1 (쉬움). 새 브랜치 만들고 옮겨 가기

배운 것: 가이드 22 [3]·[8] - `git checkout -b`, `git branch`

A 의 컴퓨터에서 `hello` 라는 브랜치를 **만들면서 바로 옮겨 가고**, 브랜치 목록을 찍어 보세요.

```bash
cd ~/git-practice-22/a
# 여기에 작성 (명령 2개)
```

기대 화면

```text
Switched to a new branch 'hello'
* hello
  main
```

`*` 가 지금 내가 서 있는 브랜치입니다.

### 문제 1 힌트: 막힐 때만, 1단계부터 하나씩 보세요

<details><summary>힌트 1</summary>

브랜치는 조별 보고서의 '내 복사본' 입니다. 복사본을 새로 만들고, 그 복사본 책상으로 자리를 옮기는 두 동작을 한 번에 하는 명령이 있습니다.

</details>
<details><summary>힌트 2</summary>

옮겨 가는 명령은 `git checkout 이름`. 여기에 '새로 만들기' 옵션 한 글자를 붙입니다. 목록은 `git` 다음에 영어로 '가지' 라는 단어를 씁니다.

</details>
<details><summary>마지막 힌트</summary>

```text
git checkout -_ hello
git branch
```

`_` 자리는 b(ranch)의 첫 글자입니다.

</details>

**다음 문제 전에 원래대로** (그대로 치기)

```bash
cd ~/git-practice-22/a
git checkout main
git branch -d hello
```

---

## 문제 2 (쉬움). 짝이 올린 것 받아 오기

배운 것: 가이드 22 [12] - `git pull`

먼저 A 가 파일을 하나 올립니다. 그대로 치세요.

```bash
cd ~/git-practice-22/a
echo "wafer: 25" > lot.txt
git add lot.txt
git commit -q -m "lot 파일 추가"
git push -q origin main
```

이제 B 의 컴퓨터로 가서 A 가 올린 것을 **받아 오세요.** 그리고 `cat lot.txt` 로 확인하세요.

```bash
cd ~/git-practice-22/b
# 여기에 작성 (명령 1개)
cat lot.txt
```

기대 화면 (앞쪽의 `From ...` 부터 `Updating ...` 까지는 사람마다 다름)

```text
Fast-forward
 lot.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 lot.txt
wafer: 25
```

### 문제 2 힌트: 막힐 때만, 1단계부터 하나씩 보세요

<details><summary>힌트 1</summary>

A 가 사물함(github)에 넣어 둔 것을 B 가 자기 책상으로 '당겨' 옵니다. 넣는 것은 push(밀기)였으니 당기는 것은?

</details>
<details><summary>힌트 2</summary>

모양은 `git 당기기 어디서 어느브랜치`. 어디서 = `origin`(사물함 별명), 어느 브랜치 = `main`.

</details>
<details><summary>마지막 힌트</summary>

```text
git p___ origin main
```

</details>

---

## 문제 3 (보통). 거절당한 push 풀기

배운 것: 가이드 22 [7] - push 거절, `git pull`, 다시 `git push`

먼저 **A 가 앞서서** 올립니다. 그대로 치세요.

```bash
cd ~/git-practice-22/a
echo "wafer count: 24" > lot.txt
git add lot.txt
git commit -q -m "웨이퍼 수 고치기"
git push -q origin main
```

B 는 그것을 **모르는 채로** 자기 일을 합니다.

1. B 폴더에서 `temp: 350` 이라고 적힌 `recipe.txt` 를 만들고, `레시피 추가` 라는 메시지로 커밋하세요.
2. 올려 보세요. **거절**당합니다(일부러 겪는 것).
3. A 의 것을 받아 합치고, 다시 올리세요.
4. `cat lot.txt` 와 `git log --oneline` 으로 확인하세요.

```bash
cd ~/git-practice-22/b
# 여기에 작성
```

기대 화면 (핵심 줄만)

```text
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '.../git-practice-22/github.git'

Merge made by the 'ort' strategy.

wafer count: 24

5555555 Merge branch 'main' of .../git-practice-22/github
4444444 레시피 추가
3333333 웨이퍼 수 고치기
2222222 lot 파일 추가
1111111 first commit
```

### 문제 3 힌트: 막힐 때만, 1단계부터 하나씩 보세요

<details><summary>힌트 1</summary>

둘이 함께 쓰는 공책에 A 가 먼저 한 쪽을 썼습니다. B 는 옛날 공책을 들고 있어서 그대로 덮어쓰면 A 의 글이 사라집니다. 그래서 git 이 "먼저 A 것을 받아 와" 하고 막은 것입니다. 거절돼도 내 커밋은 사라지지 않습니다.

</details>
<details><summary>힌트 2</summary>

순서: 파일 만들기 → 담기(add) → 찍기(commit) → 올리기(거절) → **받아 합치기** → 다시 올리기. 파일은 `echo "내용" > 파일이름` 으로 만듭니다.

</details>
<details><summary>힌트 3</summary>

합칠 때 메시지 편집 창(Vim)이 뜨지 않게 pull 에 '편집 안 함' 옵션 `--no-edit` 를 붙이면 편합니다. 혹시 창이 떴으면 `Esc`, `:wq`, Enter.

</details>
<details><summary>마지막 힌트</summary>

```text
echo "temp: 350" > recipe.txt
git ___ recipe.txt
git commit -m "레시피 추가"
git push origin main            (거절)
git ____ --no-edit origin main
git push origin main
cat lot.txt
git log --oneline
```

</details>

---

## 문제 4 (보통). 브랜치의 한평생 - 만들고, 올리고, 합치고, 지우기

배운 것: 가이드 22 [8]·[12]·[14] - `push -u`, `merge`, `branch -d`, `push origin -d`, `fetch -p`

**(1) A 가** 먼저 `git pull -q origin main` 으로 최신을 받은 뒤

- `sensor` 브랜치를 만들어 옮겨 가고
- `pressure: 5` 라고 적힌 `sensor.txt` 를 만들어 `센서 파일 추가` 로 커밋하고
- 그 브랜치를 origin 에 올리세요. (내 브랜치와 이어서 기억하게)

```bash
cd ~/git-practice-22/a
# 여기에 작성 (1)
```

**(2) B 가** 원격 소식을 받아 둡니다. 그대로 치세요. (B 컴퓨터에 sensor 기록이 남게 하려는 것)

```bash
cd ~/git-practice-22/b
git fetch -q origin
```

**(3) A 가** main 으로 돌아가 sensor 를 합쳐 올리고, 다 쓴 sensor 를 **내 컴퓨터와 origin 양쪽에서** 지우세요. 끝으로 `git branch -a` 로 확인.

```bash
cd ~/git-practice-22/a
# 여기에 작성 (3)
```

**(4) B 컴퓨터**에는 사라진 sensor 의 옛 기록이 남아 있습니다. 정리하고 `git branch -a` 로 확인하세요.

```bash
cd ~/git-practice-22/b
# 여기에 작성 (4)
```

기대 화면 (핵심 줄만)

```text
(1) branch 'sensor' set up to track 'origin/sensor'.

(3) Fast-forward
     sensor.txt | 1 +
    Deleted branch sensor (was 6666666).
     - [deleted]         sensor
    * main
      remotes/origin/main

(4)  - [deleted]         (none)     -> origin/sensor
    * main
      remotes/origin/HEAD -> origin/main
      remotes/origin/main
```

### 문제 4 힌트: 막힐 때만, 1단계부터 하나씩 보세요

<details><summary>힌트 1</summary>

'연습장에 써 보고(브랜치) → 공책에 옮기고(merge) → 연습장을 버린다(삭제)' 입니다. 연습장이 내 책상과 사물함 두 곳에 있으니 **두 번** 버려야 합니다.

</details>
<details><summary>힌트 2</summary>

(1) 올릴 때 '이어서 기억해' 옵션은 `-u`.
(3) 합치기는 **받을 쪽(main)에 서서** 합니다. 지우기 옵션은 둘 다 `-d` 인데 하나는 `git branch`, 하나는 `git push origin` 에 붙습니다.
(4) 소식을 받으면서(fetch) 사라진 가지를 쳐 내는 prune 옵션 한 글자.

</details>
<details><summary>힌트 3</summary>

(1) 의 순서: `pull` → `checkout -b sensor` → `echo` → `add` → `commit` → `push -u origin sensor`

</details>
<details><summary>마지막 힌트</summary>

```text
(3)
git checkout ____
git _____ sensor
git push origin main
git branch __ sensor
git push origin __ sensor
git branch -a

(4)
git fetch __ origin
git branch -a
```

</details>

---

## 문제 5 (어려움). 충돌 만들고 풀기

배운 것: 가이드 22 [14]·[15] - 충돌 표시 읽기, 고치기, `add` → `commit`

에칭 조건을 낮 조와 밤 조가 **같은 줄을 다르게** 고칩니다. 준비는 그대로 치세요.

```bash
cd ~/git-practice-22/a
printf '에칭 조건\n시간: 60초\n' > etch.txt
git add etch.txt
git commit -q -m "에칭 조건 추가"
git push -q origin main
git branch day
git branch night
git checkout -q day
printf '에칭 조건\n시간: 50초\n' > etch.txt
git add etch.txt
git commit -q -m "day: 50초"
git checkout -q night
printf '에칭 조건\n시간: 70초\n' > etch.txt
git add etch.txt
git commit -q -m "night: 70초"
```

이제 여러분 차례입니다.

1. main 으로 가서 `day` 를 합치고, 이어서 `night` 를 합치세요. **두 번째에서 충돌**이 납니다.
2. `cat etch.txt` 로 충돌 표시를 읽으세요.
3. 아래처럼 **둘 다 남겨** 파일을 고치세요. (메모장이나 VS Code 로 `etch.txt` 를 열어 고쳐도 되고, `printf` 로 새로 써도 됩니다. 표시 줄 세 개는 꼭 지우기)

   ```text
   에칭 조건
   낮 시간: 50초
   밤 시간: 70초
   ```

4. `충돌 해결: 낮과 밤 둘 다 남김` 으로 커밋하고 올리세요.
5. `git log --oneline --graph -4` 로 갈래 그림을 보세요.

```bash
cd ~/git-practice-22/a
# 여기에 작성
```

기대 화면 (핵심 줄만)

```text
CONFLICT (content): Merge conflict in etch.txt
Automatic merge failed; fix conflicts and then commit the result.

에칭 조건
<<<<<<< HEAD
시간: 50초
=======
시간: 70초
>>>>>>> night

[main 9999999] 충돌 해결: 낮과 밤 둘 다 남김

*   9999999 충돌 해결: 낮과 밤 둘 다 남김
|\
| * 8888888 night: 70초
* | 7777777 day: 50초
|/
* 6666666 에칭 조건 추가
```

(커밋 번호 뒤에 `(HEAD -> main, origin/main)` 같은 이름표가 더 붙어 나옵니다.)

생각해 볼 것: 왜 `day` 를 합칠 때는 충돌이 안 났을까요?

### 문제 5 힌트: 막힐 때만, 1단계부터 하나씩 보세요

<details><summary>힌트 1</summary>

두 친구가 같은 빈칸에 다른 답을 썼습니다. git 은 누가 맞는지 모르니 두 답을 나란히 적어 놓고 "사람이 골라 줘" 하고 멈춥니다. 고장이 아니라 질문입니다.

</details>
<details><summary>힌트 2</summary>

`<<<<<<< HEAD` 아래는 지금 서 있는 main(day 가 이미 들어온 것), `=======` 아래는 들어오는 night. 푸는 세 단계: ① 남길 내용으로 고치기 ② 표시 줄 지우기 ③ 다시 담고 커밋하기.

</details>
<details><summary>힌트 3</summary>

파일을 통째로 새로 쓰려면 준비에서 쓴 `printf '첫줄\n둘째줄\n' > 파일` 모양을 그대로 흉내 내면 됩니다. `\n` 이 줄 바꿈. 잘못했으면 커밋 전에 `git merge --abort` 로 합치기 전으로 돌아갑니다.

</details>
<details><summary>마지막 힌트</summary>

```text
git checkout ____
git merge day
git merge _____           (충돌)
cat etch.txt
printf '에칭 조건\n낮 시간: 50초\n밤 시간: 70초\n' > etch.txt
git ___ etch.txt
git ______ -m "충돌 해결: 낮과 밤 둘 다 남김"
git push origin main
git log --oneline --graph -4
```

</details>

---

다 풀었으면 탐색기에서 `C:\Users\내이름\git-practice-22` 폴더를 지워도 됩니다. 처음부터 다시 풀 때도 이 폴더를 지우고 [준비] 부터 합니다.
