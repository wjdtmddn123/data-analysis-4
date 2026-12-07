# 22단원 git 협업 - 실습문제 정답

문제 파일: `실습/단원별_문제/22_git_협업.md` (그 파일의 [준비] 를 먼저 하세요. 모든 명령은 `~/git-practice-22` 안에서만 칩니다.)

커밋 번호(`1111111` 모양)와 `.../` 로 줄인 경로는 사람마다 다릅니다.

---

## 문제 1. 새 브랜치 만들고 옮겨 가기

```bash
cd ~/git-practice-22/a
git checkout -b hello      # -b = 만들고(branch) 바로 옮겨 가기
git branch                 # 브랜치 목록. * 가 지금 서 있는 곳
```

```text
Switched to a new branch 'hello'
* hello
  main
```

**해설:** `git branch hello` 는 만들기만 하고, `git checkout hello` 는 옮겨 가기만 합니다. `-b` 를 붙이면 두 일을 한 번에 합니다. 새 git 의 `git switch -c hello` 도 같습니다.

**비유**: 조별 보고서의 원본(main)은 그대로 두고, 내 복사본(hello)을 만들어 그 책상으로 옮겨 앉은 것입니다.

문제 파일의 '원래대로' 블록

```bash
cd ~/git-practice-22/a
git checkout main          # 원본 책상으로 돌아가기
git branch -d hello        # 다 쓴 복사본 버리기
```

---

## 문제 2. 짝이 올린 것 받아 오기

A 가 먼저 올립니다(문제에 있는 블록).

```bash
cd ~/git-practice-22/a
echo "wafer: 25" > lot.txt
git add lot.txt
git commit -q -m "lot 파일 추가"
git push -q origin main
```

B 가 받습니다.

```bash
cd ~/git-practice-22/b
git pull origin main       # origin 의 main 을 받아서 내 main 에 합치기
cat lot.txt                # 파일 내용 찍어 보기
```

```text
Fast-forward
 lot.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 lot.txt
wafer: 25
```

**해설:** `pull` = 받아 오기(fetch) + 합치기(merge). B 는 그동안 한 일이 없어서 A 쪽으로 '앞으로 감기(Fast-forward)' 만 했습니다.

**비유**: 사물함에 짝이 넣어 둔 공책을 꺼내 내 공책을 최신으로 만든 것입니다.

---

## 문제 3. 거절당한 push 풀기

A 가 앞서서 올립니다(문제에 있는 블록).

```bash
cd ~/git-practice-22/a
echo "wafer count: 24" > lot.txt
git add lot.txt
git commit -q -m "웨이퍼 수 고치기"
git push -q origin main
```

B 의 정답입니다.

```bash
cd ~/git-practice-22/b
echo "temp: 350" > recipe.txt     # 파일 만들기
git add recipe.txt                # 담기
git commit -m "레시피 추가"       # 찍기
git push origin main              # 거절당합니다 (일부러)
git pull --no-edit origin main    # A 의 것을 받아 합치기. --no-edit = 편집 창 열지 말기
git push origin main              # 이제 올라갑니다
cat lot.txt                       # A 가 고친 내용이 들어왔나
git log --oneline                 # 커밋 목록
```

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

**해설:** `(fetch first)` = "네가 아직 안 받은 커밋이 있으니 먼저 받아라". A 와 B 가 다른 파일을 고쳤으므로 충돌 없이 자동으로 합쳐지고, '합친 커밋(Merge)' 이 하나 생깁니다. 거절돼도 내 커밋은 그대로 있습니다. 강제로 미는 `--force` 는 짝의 커밋을 지울 수 있으니 절대 쓰지 않습니다.

**비유**: 같이 쓰는 공책에 짝이 먼저 쓴 쪽이 있으면, 그 쪽을 받아 끼운 다음에 내 쪽을 붙입니다.

---

## 문제 4. 브랜치의 한평생

(1) A: 만들고 올리기

```bash
cd ~/git-practice-22/a
git pull -q origin main              # 시작 전에 최신 받기 (좋은 습관)
git checkout -b sensor               # 연습장(브랜치) 만들기
echo "pressure: 5" > sensor.txt
git add sensor.txt
git commit -m "센서 파일 추가"
git push -u origin sensor            # -u = 내 sensor 와 origin 의 sensor 를 이어서 기억
```

(2) B: 소식 받아 두기(문제에 있는 블록)

```bash
cd ~/git-practice-22/b
git fetch -q origin
```

(3) A: 합치고 두 곳에서 지우기

```bash
cd ~/git-practice-22/a
git checkout main                    # 받을 쪽(main)에 먼저 선다
git merge sensor                     # sensor 를 main 으로 합치기
git push origin main                 # 합친 main 올리기
git branch -d sensor                 # 내 컴퓨터의 sensor 지우기
git push origin -d sensor            # origin 의 sensor 지우기
git branch -a                        # 내 것과 원격 기록 모두 보기
```

(4) B: 옛 기록 정리

```bash
cd ~/git-practice-22/b
git fetch -p origin                  # -p = prune. 사라진 브랜치의 옛 기록 쳐 내기
git branch -a
```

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

**해설:** 브랜치는 세 군데에 흔적이 남습니다 - 내 컴퓨터 / origin(GitHub) / 짝 컴퓨터의 옛 기록. 지우는 명령도 셋: `branch -d` / `push origin -d` / `fetch -p`. GitHub 에서는 (3) 의 merge 를 웹의 Pull Request 로 하고, 짝의 승인을 받습니다.

**비유**: 연습장에 써 보고, 공책에 옮겨 적고, 내 책상과 사물함의 연습장을 버리고, 짝이 적어 둔 '연습장 목록' 까지 지우는 것입니다.

---

## 문제 5. 충돌 만들고 풀기

준비(문제에 있는 블록)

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

정답

```bash
cd ~/git-practice-22/a
git checkout main                  # 받을 쪽에 선다
git merge day                      # 문제없이 합쳐짐 (Fast-forward)
git merge night                    # 같은 줄을 다르게 고쳐서 충돌!
cat etch.txt                       # 충돌 표시 읽기
printf '에칭 조건\n낮 시간: 50초\n밤 시간: 70초\n' > etch.txt   # 둘 다 남기고 표시 줄은 없앤 내용으로 새로 쓰기
git add etch.txt                   # '다 풀었어' 표시
git commit -m "충돌 해결: 낮과 밤 둘 다 남김"
git push origin main
git log --oneline --graph -4       # 갈래 그림
```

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

**해설:** `<<<<<<< HEAD` ~ `=======` 는 지금 서 있는 main 의 내용, `=======` ~ `>>>>>>> night` 는 들어오는 night 의 내용입니다. 남길 내용으로 고치고, **표시 줄 세 개를 지우고**, add → commit 하면 끝입니다.

생각해 볼 것의 답: `day` 를 합칠 때 main 은 그동안 바뀐 게 없었습니다. 앞으로 감기만 하면 되니 충돌이 날 수 없습니다. `night` 때는 main 이 이미 `50초` 로 바뀐 뒤라, 같은 줄을 두고 `50초` 와 `70초` 가 부딪쳤습니다.

**비유**: 같은 빈칸에 두 친구가 다른 답을 쓰면, 선생님(git)이 두 답을 나란히 적어 놓고 "너희가 정해" 하는 것입니다.
