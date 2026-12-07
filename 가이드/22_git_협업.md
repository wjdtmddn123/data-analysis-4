# 22 git 협업 - 브랜치·Pull Request·충돌·Fork (교재 30단원)

원본: `22_git_협업.md` (약 870줄) / 이 가이드는 원본 섹션 [1]~[19]를 **같은 순서로 전부** 담았다.

> 실제 화면은 원본 상자에서 옮긴 것이다. 일부는 GitHub 웹 화면이 필요해 다시 실행하지 못했다. 브랜치·push 거절·충돌([7]·[8]·[12]·[14]·[15])은 같은 원리를 실습문제에서 윈도우 git 으로 실행 확인했다.

---

## 머리말

### 이 단원에서 배우는 것
- 협업 방법론 [1]·[2] → 협력자로 같이 쓰기 [3]~[8] → Fork 개념·규칙·Pull Request·정리 [9]~[13]
- 충돌 만들고 풀기 [14]·[15], 협력자 삭제 [16] → Fork 실습·동기화 [17]·[18] → 점검표 [19]

### 앞 단원에서 뭐가 불편했나
- 혼자 쓸 때는 add → commit → push 면 끝이었다. 그런데 **둘이 같은 파일을 고치면** push 가 거절되고 내용이 겹친다.
- 파일을 메신저로 주고받으면 `보고서_최종_진짜최종.txt` 가 된다. 브랜치와 Pull Request 가 이걸 없애 준다.

### 기억할 문장
> **"내 브랜치에서 작업하고, PR 로 검토받고, 끝나면 main 을 pull 한다."**
> push 가 거절돼도 내 커밋은 사라지지 않는다. pull 로 합치고 다시 push.

### 쓰는 데이터
| 이름 | 역할 |
|---|---|
| A (`partner-a`) | 저장소 주인. `~/pc-a` 로 시작하는 블록을 친다 |
| B (`partner-b`) | 협력자. `~/pc-b` 로 시작하는 블록을 친다 |
| `team` | 둘이 같이 쓰는 저장소 |

- 화면 속 커밋 번호(`a1b2c3d`)·폴더 경로·아이디는 사람마다 다르다. push·pull 때의 진행 줄(`Enumerating objects` 등)은 뺐다.
- 줄 끝 `# ...` 은 설명이라 안 쳐도 된다. 윈도우는 **Git Bash** 에서 친다. 맥 기본 터미널(zsh)은 `#` 설명까지 명령으로 읽으니 빼고 친다.

### 준비 코드
```bash
pwd              # 지금 어느 폴더인지 확인. 수업 저장소(data-analysis-4) 안이면 나간다!
git --version    # git 이 깔려 있는지 확인
```

**함정**: 다른 저장소 안에서 이 단원 명령을 치면 그 저장소가 바뀐다. 명령 전에 늘 `pwd` 와 `git branch` 로 자리를 확인한다.

---

# ① 협업 방법론 (읽기)

## [1] Waterfall 과 Agile

**하는 것 / 왜:** 순서대로 한 번에 만드는 방식과, 작게 나눠 자주 만드는 방식의 차이를 안다.

| | Waterfall(폭포수) | Agile(애자일, '민첩한') |
|---|---|---|
| 방법 | 조사 → 분석 → 설계 → 코딩 → 테스트 → 인도 → 유지보수를 순서대로 | 짧은 주기로 설계·개발·테스트·배포를 반복 |
| 장점 | 단순, 문서 남기기 좋음, 진행이 한눈에 | 빨리 보여 주고 피드백을 일찍 받음 |
| 단점 | 중간에 바꾸기 어렵고 끝에서야 돌려 봄 | 계속 소통해야 함 |

**읽는 법**

- Waterfall 은 앞 단계가 끝나야 다음으로 간다(바로 앞 단계로 돌아가 고치는 일은 있다). 큰 프로젝트일수록 일정이 밀리기 쉽다.

**비유**: 자동차 만들기다. Waterfall 은 바퀴 → 차대 → 차라서 마지막 날에야 탄다. Agile 은 스케이트보드 → 킥보드 → 자전거 → 오토바이 → 차라서 **매 단계 탈 것이 있다.** 그래서 "이게 아닌데" 를 일찍 듣는다.

---

## [2] Scrum · Sprint · Kanban

**하는 것 / 왜:** Agile 을 실제로 굴리는 두 방법의 말을 익힌다. 면접·회사에서 자주 나온다.

| 말 | 뜻 |
|---|---|
| 스프린트(Sprint) | 보통 2~4주 반복 주기. 시작하면 기간을 안 바꾸고 목표 하나를 끝낸다 |
| 제품 백로그 / 스프린트 백로그 | 할 일 전체 목록 / 이번 스프린트에 할 것만 |
| 스프린트 계획 회의 | 이번에 무엇을 할지 정한다 |
| 데일리 스크럼 | 매일 15분 안팎. 진행 상황과 막힌 곳 공유 |
| 스프린트 리뷰 / 회고 | 결과물 보여 주기 / 일한 과정에서 고칠 점 이야기 |
| 칸반(Kanban) | To Do → In Progress → Done 칸으로 카드를 옮긴다. 하는 중인 일의 수를 제한하고, 흐름을 재서 관리 |

**읽는 법**

- 둘 다 '작게 나눠 자주 합친다'. 여럿이 자주 합치려면 git 의 브랜치와 Pull Request 가 필요하다.

**비유**: 스프린트는 '2주 안에 이 단원 끝내기' 같은 학습 계획, 데일리 스크럼은 조회 시간, 칸반은 냉장고에 붙인 '할 일 / 하는 중 / 끝' 포스트잇 판이다.

---

# ② 협력자(Collaborator)로 같이 쓰기

## [3] 브랜치와 두 협업 방식

**하는 것 / 왜:** 브랜치가 무엇인지 알고, 같이 일하는 두 방식을 비교한다.

| | Collaborator(협력자) | Fork(복제) |
|---|---|---|
| 방법 | 저장소 하나를 같이 쓴다. 주인이 push 권한을 준다 | 남의 저장소를 내 계정으로 통째 복사해 작업하고 합쳐 달라고 요청 |
| 맞는 규모 | 소규모 팀 | 대규모(100명이 넘을 때) |

**읽는 법**

- 합칠 때 git 은 양쪽이 바꾼 **줄**을 비교해 알아서 합친다. 같은 줄(또는 붙은 줄)을 서로 다르게 고쳤을 때만 사람에게 묻는다. 그게 충돌([14]).
- 용어: **협업** = 두 명 이상이 한 프로젝트에서 서로 다른 일을 하는 것.
- 용어: **브랜치(branch)** = main 에서 갈라져 나와 따로 작업하는 줄기. 끝나면 main 에 합친다(merge).

**비유**: 브랜치는 조별 보고서를 **각자 복사본에 고쳐 쓰는 것**. 원본(main)은 그대로 두고 다 고치면 옮겨 적는다. 다른 점: git 은 통째로 베끼지 않고 지금 커밋을 가리키는 이름표만 하나 만든다.

---

## [4] 연습 무대 만들기 (혼자 연습할 때)

**하는 것 / 왜:** 짝이 없으면 GitHub 과 두 사람을 내 컴퓨터의 폴더로 흉내 낸다. 인터넷으로 아무것도 안 나간다.

```bash
# 짝과 GitHub 으로 할 때: A 는 pc-a, B 는 pc-b 폴더만 만들어 두면 된다
mkdir -p ~/pc-a      # A 의 컴퓨터에서
mkdir -p ~/pc-b      # B 의 컴퓨터에서
```

**실제 화면** (원본에 화면 없음)

**읽는 법**

- 혼자 할 때는 원본처럼 `github` 폴더(가짜 GitHub)·`pc-a`·`pc-b` 폴더를 만든다. 원본 방법은 그 창에서만 집 폴더(HOME)를 임시 폴더로 바꿔 진짜 git 설정을 지킨다. 다만 원본은 윈도우 Git Bash 에서 확인하지 않았다고 적혀 있다.
- **대장은 `실습/단원별_문제/22_git_협업.md` 의 [준비] 를 쓰면 된다.** 전역 설정을 전혀 안 바꾸고, 윈도우에서 확인한 방법이다. 핵심은 아래 세 줄.
- 원본의 `# [연습 무대]` 블록은 혼자 할 때 웹 화면 단계를 대신하는 것이다.
- GitHub 계정을 두 개 만들어 혼자 두 사람 몫을 하지 않는다(한 사람 무료 계정 하나가 약관).
- 용어: **bare 저장소** = 작업 파일 없이 커밋 기록만 든 저장소. 여럿이 push·pull 하는 '가운데 사물함' 역할.

```bash
mkdir ~/git-practice-22 && cd ~/git-practice-22   # 새 폴더로 들어가고
git init --bare -b main github.git                # 가짜 GitHub (가운데 사물함)
git clone github.git a                            # A 의 컴퓨터 흉내
```

**비유**: 연극 연습이다. 진짜 무대(GitHub) 대신 교실 책상으로 무대를 만들어 동선을 맞춰 본다.

---

## [5] 공유 저장소 만들기 - git init 은 master 로 나올 수 있다

**하는 것 / 왜:** A 가 빈 저장소를 만들고 첫 커밋을 **main** 으로 올린다. 웹(A): GitHub 에서 저장소 `team` 을 README 없이 빈 채로 만든다.

```bash
cd ~/pc-a
mkdir team
cd team
git init          # 이 폴더를 git 저장소로 만들기
```

**실제 화면**

```text
$ git init
hint: Using 'master' as the name for the initial branch. This default branch name
hint: will change to "main" in Git 3.0. To configure the initial branch name
hint: to use in all of your new repositories, which will suppress this warning,
hint: call:
hint:
hint: 	git config --global init.defaultBranch <name>
hint:
hint: Names commonly chosen instead of 'master' are 'main', 'trunk' and
hint: 'development'. The just-created branch can be renamed via this command:
hint:
hint: 	git branch -m <name>
hint:
hint: Disable this message with "git config set advice.defaultBranchName false"
Initialized empty Git repository in ~/pc-a/team/.git/
```

**읽는 법**

- `hint:` 는 에러가 아니라 안내. 첫 브랜치 이름이 `master` 라는 뜻이다. GitHub 은 `main` 이라 이름이 갈린다.
- 환경마다 다르다(맥·설정에 따라 처음부터 main, 윈도우 기본 설치는 hint 없이 master). 어느 쪽이든 첫 커밋 뒤 `git branch -M main` 을 친다.
- 화면 속 `git config --global` 은 안내문일 뿐이다. 치지 않아도 된다.

이어서 첫 파일을 올린다. (원본 화면의 `git -c core.autocrlf=true add` 는 윈도우를 흉내 낸 줄이라 우리는 그냥 `git add`)

```bash
echo "# team" > README.md         # > 는 파일을 새로 쓰기
git add README.md                 # 담기
git commit -m "first commit"      # 찍기
git branch -M main                # 브랜치 이름을 main 으로
git branch                        # 확인. * 가 지금 브랜치
git remote add origin https://github.com/partner-a/team.git   # 주소에 origin 이라는 별명
git push -u origin main           # 올리기. -u = 다음부터 git push 만 쳐도 되게 이어 두기
```

**실제 화면**

```text
$ git -c core.autocrlf=true add README.md
warning: in the working copy of 'README.md', LF will be replaced by CRLF the next time Git touches it
$ git commit -m "first commit"
[master (root-commit) 465dc5b] first commit
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
$ git branch
* main
$ git push -u origin main
To https://github.com/partner-a/team.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

**읽는 법**

- `warning: ... LF will be replaced by CRLF` 는 **에러가 아니다.** 윈도우와 맥의 줄 끝 표시가 달라 바꿔 준다는 알림.
- `origin` = GitHub 저장소 주소의 별명. `set up to track` = 내 main 과 origin 의 main 을 이어 뒀다.

**비유**: origin 은 휴대폰 연락처의 '엄마' 같은 별명이다. 긴 번호(주소) 대신 이름으로 부른다.

**함정**: GitHub 은 계정 **비밀번호를 안 받는다.** 윈도우는 브라우저 로그인 창이 뜨고, 터미널이 `Password` 를 물으면 **토큰(personal access token)** 을 넣는다.

---

## [6] 협력자 등록과 clone (교재 실습 1)

**하는 것 / 왜:** 저장소에 직접 push 할 수 있는 건 주인과 협력자뿐. A 가 B 를 등록하고 B 가 받아 온다.

- 웹(A): Settings → Access 아래 Collaborators → Add people → 짝의 아이디 → Add
- 웹(B): 초대 메일에서 Accept invitation

```bash
cd ~/pc-b
git clone https://github.com/partner-a/team.git   # 저장소를 통째로 내려받기
cd team                                           # 생긴 폴더로 들어가기
```

**실제 화면**

```text
$ git clone https://github.com/partner-a/team.git
Cloning into 'team'...
done.
```

**읽는 법**

- `clone` 은 같은 이름의 폴더를 만들고, 받아 온 곳을 자동으로 `origin` 으로 등록한다.
- 교재 실습 1: 옆 사람과 서로 2명씩 등록하고, 저장소마다 **다른 이름의 폴더**에 clone.

**비유**: 협력자 등록은 사물함 열쇠를 복사해 주는 것, clone 은 사물함 내용을 통째로 내 책상에 복사해 오는 것이다.

---

## [7] 둘이 같은 main 에 올리면 push 가 거절된다

**하는 것 / 왜:** 내가 커밋하는 사이 짝이 먼저 push 하면 내 push 는 거절된다. 일부러 겪어 보고 푼다.

먼저 A 가 올린다. `>>` 는 파일 끝에 **덧붙이기**, `>` 는 **새로 쓰기**(있던 내용이 지워짐).

```bash
cd ~/pc-a/team
echo "회의는 매주 월요일" >> README.md
git add README.md
git commit -m "회의 요일 적기"
git push origin main
```

**실제 화면**

```text
$ git commit -m "회의 요일 적기"
[main a17b273] 회의 요일 적기
 1 file changed, 1 insertion(+)
$ git push origin main
To https://github.com/partner-a/team.git
   465dc5b..a17b273  main -> main
```

B 는 A 의 변경을 **받지 않은 채** 올린다.

```bash
cd ~/pc-b/team
echo "할 일: 센서 데이터 모으기" > todo.txt
git add todo.txt
git commit -m "할 일 파일 추가"
git push origin main            # 거절된다 (실패 예시)
```

**실제 화면**

```text
$ git commit -m "할 일 파일 추가"
[main 34ee2e1] 할 일 파일 추가
 1 file changed, 1 insertion(+)
 create mode 100644 todo.txt
$ git push origin main
To https://github.com/partner-a/team.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to 'https://github.com/partner-a/team.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
```

`(fetch first)` = "네가 안 받은 커밋이 있으니 먼저 받아라". 힌트대로 pull 한다.

```bash
git pull origin main              # 합치는 방식을 안 정했으면 여기서 멈춘다 (실패 예시)
git config pull.rebase false      # 이 저장소에서는 merge 로 합치자고 정해 두기
git pull --no-edit origin main    # --no-edit = 메시지 편집 창을 열지 않기
git push origin main              # 이제 된다
```

**실제 화면**

```text
$ git pull origin main
From https://github.com/partner-a/team
 * branch            main       -> FETCH_HEAD
   465dc5b..a17b273  main       -> origin/main
hint: You have divergent branches and need to specify how to reconcile them.
hint: You can do so by running one of the following commands sometime before
hint: your next pull:
hint:
hint:   git config pull.rebase false  # merge
hint:   git config pull.rebase true   # rebase
hint:   git config pull.ff only       # fast-forward only
hint:
hint: You can replace "git config" with "git config --global" to set a default
hint: preference for all repositories. You can also pass --rebase, --no-rebase,
hint: or --ff-only on the command line to override the configured default per
hint: invocation.
fatal: Need to specify how to reconcile divergent branches.
$ git pull --no-edit origin main
From https://github.com/partner-a/team
 * branch            main       -> FETCH_HEAD
Merge made by the 'ort' strategy.
 README.md | 1 +
 1 file changed, 1 insertion(+)
$ git push origin main
To https://github.com/partner-a/team.git
   a17b273..e314a22  main -> main
```

**읽는 법**

- 첫 pull 의 `fatal` = 두 갈래를 어떻게 합칠지 묻고 멈춘 것. 내 커밋은 그대로다.
- `Merge made by the 'ort' strategy.` = 두 갈래를 합친 커밋을 새로 만들었다('ort' 는 방법 이름).
- **commit 전에 pull** 하는 습관이 거절을 줄인다.
- 원본은 `git config --global` 로 컴퓨터 전체에 적용하지만, 여기서는 `--global` 을 빼고 이 저장소에만 적용했다. 윈도우 Git 은 이미 이렇게 되어 있어 `fatal` 없이 바로 합쳐진다.

**비유**: 둘이 같이 쓰는 공책에 짝이 먼저 한 쪽을 썼다. 내 옛 공책으로 덮으면 짝의 글이 사라지니, git 이 "먼저 짝이 쓴 쪽을 받아 끼워" 하고 막아 준 것이다.

**함정**: pull 뒤에 Vim 편집 창이 열리면 당황하지 말고 `Esc` → `:wq` → Enter.

---

## [8] 내 이름 브랜치로 올리기 (교재 실습 1)

**하는 것 / 왜:** main 에 바로 올리지 않고 내 브랜치에 올린다. 그래야 검토받고 합칠 수 있다.

```bash
git checkout -b partner-b              # -b = 브랜치를 만들고 바로 옮겨 가기
echo "안녕하세요. 저는 partner-b 입니다." > partner-b.txt
git add partner-b.txt
git commit -m "partner-b 자기소개"
git push -u origin partner-b           # main 이 아니라 내 브랜치를 올린다
```

**실제 화면**

```text
$ git checkout -b partner-b
Switched to a new branch 'partner-b'
$ git commit -m "partner-b 자기소개"
[partner-b de765c5] partner-b 자기소개
 1 file changed, 1 insertion(+)
 create mode 100644 partner-b.txt
$ git push -u origin partner-b
To https://github.com/partner-a/team.git
 * [new branch]      partner-b -> partner-b
branch 'partner-b' set up to track 'origin/partner-b'.
```

**읽는 법**

- 새 git 의 `git switch -c 이름` 도 같은 일.
- Git Bash 는 명령줄 앞에 지금 브랜치를 `(partner-b)` 처럼 보여 준다. 맥은 `git branch` 로 확인.
- main 에 합치는 건 Pull Request 로 한다([11]).

**비유**: 조별 보고서를 바로 최종본에 쓰지 않고, 내 이름이 적힌 초안 파일에 써서 올린 것이다.

**함정**: 브랜치·파일 이름은 **영어**로. 한글은 화면에 숫자로 나온다([17]). 또 VS Code 터미널이 PowerShell 이면 `echo >` 한글이 깨질 수 있으니 Git Bash 를 쓰거나 편집기에서 만든다.

---

# ③ Fork 개념 · 규칙 · Pull Request

## [9] Fork 란

**하는 것 / 왜:** 권한이 없는 남의 저장소에 기여하는 방법. upstream 과 origin 을 구별한다.

| 이름 | 무엇 | 어디 |
|---|---|---|
| upstream | 원본 저장소 | 남의 GitHub (partner-a/team) |
| origin | 내 복사본(Fork 한 것) | 내 GitHub (partner-b/team) |
| 로컬 | origin 을 clone 한 것 | 내 컴퓨터 |

**읽는 법**

- 복사본을 고쳐도 원본은 그대로. 원본에 넣고 싶으면 PR 을 보내고 주인이 받아 준다. public 저장소는 누구나 Fork 가능.
- 용어: **Fork** = 남의 원격 저장소를 내 계정으로 통째 복사(커밋 기록까지).

**비유**: 도서관 책을 통째로 복사해 내 책장에 꽂는 것. 복사본에 밑줄을 그어도 도서관 책은 그대로다. 다른 점: Fork 는 원본의 새 내용을 받아 올 수 있다(저절로는 아니고 동기화 [18]).

**함정**: 교재 몇 곳이 원본을 origin 이라고 부른다. git 에서 Fork 의 **origin 은 내 복사본**이다.

---

## [10] 브랜치 규칙 만들기 (Ruleset)

**하는 것 / 왜:** 아무나 main 에 바로 합치면 깨질 수 있다. **검토를 거쳐야 합쳐지게** 규칙을 건다. 웹(A): Settings → Rulesets(또는 Rules) → New ruleset → New branch ruleset

| 칸 | 뜻 |
|---|---|
| Ruleset Name | 규칙 이름 |
| Enforcement status | 켤지 말지. **Active** 로 |
| Bypass list | 규칙에서 빼 줄 팀·권한·앱 |
| Target branches | 규칙을 걸 브랜치. main 을 넣는다(비우면 어디에도 안 걸림) |
| Require a pull request before merging | 합치기 전에 PR 을 꼭 거치게 |
| Required approvals | 몇 명이 승인해야 하나(교재는 1) |
| Dismiss stale pull request approvals when new commits are pushed | 승인 뒤 코드가 바뀌면 다시 승인 |
| Require review from Code Owners | 코드 소유자의 승인 필요 |
| Require approval of the most recent reviewable push | 마지막으로 올린 사람 말고 다른 사람의 승인 필요 |
| Require conversation resolution before merging | 리뷰 대화가 모두 해결돼야 함 |

**읽는 법**

- Disabled 면 규칙이 안 걸린다. 무료 계정은 **public 저장소에서만** 된다.
- 규칙을 켜면 [7] 처럼 main 에 바로 push 하는 것이 막힌다. 그래서 [7] 을 먼저 했다.

**비유**: 학급 게시판에 글을 붙이려면 선생님 도장을 받아야 한다는 규칙이다.

---

## [11] Pull Request - 합치기 전에 검토 받기

**하는 것 / 왜:** 내 브랜치를 main 에 합쳐 달라고 요청하고, 짝이 검토해서 합친다.

- 웹(B, 요청): ① **Compare & pull request** 버튼(또는 Pull requests 탭 → New pull request) ② **base: main ← compare: partner-b** 방향 확인 ③ 제목·설명 쓰고 오른쪽 Reviewers 에 짝(Assignees·Labels 는 선택) ④ **Create pull request**
- 웹(A, 리뷰어): Files changed → Review changes → Comment(의견) · Approve(승인) · Request changes(고쳐 달라) → Submit review → **Merge pull request → Confirm merge → Delete branch**

```bash
# 혼자 연습할 때만: 위 웹 단계(합치고 브랜치 지우기)를 대신하는 블록. A 가 친다
cd ~/pc-a/team
git pull -q --no-edit origin main          # 최신 main 받기 (-q = 조용히)
git fetch -q origin                        # 원격 브랜치 소식 받기
git merge -q --no-ff origin/partner-b -m "Merge pull request #1 from partner-a/partner-b"
git push -q origin main                    # 합친 main 올리기
git push -q origin -d partner-b            # 원격의 partner-b 지우기
```

**실제 화면** (-q 라서 찍히는 것 없음)

**읽는 법**

- **base 로 compare 가 들어간다.** `Able to merge` = 바로 합칠 수 있음, `Can't automatically merge` = 충돌부터 풀어야 함([15]).
- **Draft pull request** = '아직 작업 중'. 그 상태로는 merge 못 한다.
- 용어: **Pull Request(PR)** = merge 하기 전에 바뀐 것을 보여 주고 허락받는 요청.

**비유**: 조장에게 내미는 "이렇게 고쳤는데 봐 주세요" 쪽지. 다른 점: PR 은 낸 뒤에도 그 브랜치에 push 하면 내용이 바뀐다. 그래서 '승인 뒤 바뀌면 승인 취소' 규칙이 있다.

**함정**: **자기 PR 은 자기가 Approve 할 수 없다.** 승인 1명 규칙이면 짝이 꼭 필요하다.

---

## [12] PR 이 끝난 뒤 내 컴퓨터 정리

**하는 것 / 왜:** 합친 곳은 GitHub 이다. **내 컴퓨터의 main 에는 아직 없다.** 교재가 '매우 중요' 라고 강조하는 단계. B 가 친다.

```bash
cd ~/pc-b/team
git checkout main          # main 으로 옮겨 가기
git pull origin main       # 합쳐진 내용 받기
git branch -a              # 내 브랜치 + 원격 기록 다 보기 (a = all)
```

**실제 화면**

```text
$ git checkout main
Switched to branch 'main'
Your branch is up to date with 'origin/main'.
$ git pull origin main
From https://github.com/partner-a/team
 * branch            main       -> FETCH_HEAD
   e314a22..126d3c5  main       -> origin/main
Updating e314a22..126d3c5
Fast-forward
 partner-b.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 partner-b.txt
$ git branch -a
* main
  partner-b
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
  remotes/origin/partner-b
```

이제 다 쓴 브랜치를 지운다.

```bash
git branch -d partner-b         # 내 컴퓨터의 브랜치 지우기
git push origin -d partner-b    # GitHub 의 브랜치 지우기 (이미 지워서 에러: 실패 예시)
git fetch -p origin             # 사라진 브랜치의 옛 기록 정리 (p = prune, 가지치기)
git branch -a
```

**실제 화면**

```text
$ git branch -d partner-b
Deleted branch partner-b (was de765c5).
$ git push origin -d partner-b
error: unable to delete 'partner-b': remote ref does not exist
error: failed to push some refs to 'https://github.com/partner-a/team.git'
$ git fetch -p origin
From https://github.com/partner-a/team
 - [deleted]         (none)     -> origin/partner-b
$ git branch -a
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
```

**읽는 법**

- `remote ref does not exist` = GitHub 에서 이미 Delete branch 로 지워서 난 에러. 정상이다.
- 지우는 곳이 셋: 내 컴퓨터(`branch -d`) / GitHub(`push origin -d`) / 내 컴퓨터의 옛 기록(`fetch -p`).

**비유**: 선생님이 교실 게시판(GitHub)을 새로 붙여도 내 공책은 저절로 안 바뀐다. 게시판을 보고 옮겨 적어야(pull) 한다.

**함정**: `Your branch is up to date with 'origin/main'` 은 'GitHub 과 같다' 가 아니라 **마지막으로 받아 온 기록과 같다**는 뜻. 그래서 바로 pull 했더니 새 파일이 들어왔다.

---

## [13] 교재 글자를 복사해 붙이면 안 된다

**하는 것 / 왜:** 교재의 `-` 가 하이픈이 아니라 긴 줄표로 인쇄된 곳이 있다. 복사하면 명령이 틀리게 돈다.

```bash
git fetch –p origin             # 교재 글자 그대로 (긴 줄표라서 실패하는 예)
```

**실제 화면**

```text
$ git fetch –p origin
fatal: '–p' does not appear to be a git repository
fatal: Could not read from remote repository.

Please make sure you have the correct access rights
and the repository exists.
```

**읽는 법**

- 문제의 세 줄: `git branch -d`, `git push origin -d`, `git fetch -p origin`.
- fetch 는 에러라도 난다. 나머지 둘은 **에러 없이 엉뚱한 일**을 한다: branch 는 이상한 이름의 새 브랜치를 만들고, push 는 지운 partner-b 를 GitHub 에 되살린다.
- 그래서 명령은 **직접 친다.** 하이픈은 숫자 0 오른쪽 키.

**비유**: 숫자 0 과 영어 O 는 눈에는 비슷해도 비밀번호에 넣으면 틀린다. 하이픈과 긴 줄표도 그렇다.

---

# ④ 충돌

## [14] 충돌 만들기

**하는 것 / 왜:** dog·cat 두 브랜치에서 같은 자리를 다르게 고쳐 **일부러** 충돌을 낸다. 한번 겪어 보면 안 무섭다. A 혼자 한다.

순서: ① dog·cat 만들기 ② dog 에서 고쳐 올리기 ③ dog 를 main 에 합치고 삭제 ④ cat 으로 가기 ⑤ cat 에서 같은 자리를 고쳐 올리기 ⑥ cat 을 합치면 충돌

```bash
cd ~/pc-a/team
git pull origin main                # 커밋 전에 pull 하는 습관
printf '안녕하세요.\n\n저는 git을 학습중에 있습니다.\n\n' > my.txt    # \n = 줄 바꿈
git add my.txt
git commit -m "my.txt 추가"
git push origin main
git branch dog                      # 만들기만 하고 옮겨 가지는 않는다
git branch cat
```

**실제 화면**

```text
$ git pull origin main
From https://github.com/partner-a/team
 * branch            main       -> FETCH_HEAD
Already up to date.
$ git commit -m "my.txt 추가"
[main 3f6ca0a] my.txt 추가
 1 file changed, 4 insertions(+)
 create mode 100644 my.txt
$ git push origin main
To https://github.com/partner-a/team.git
   126d3c5..3f6ca0a  main -> main
```

dog 에서 한 줄 쓰고 main 에 합친다.

```bash
git checkout dog
echo "저는 강아지를 좋아합니다." >> my.txt    # >> = 끝에 덧붙이기
git add my.txt
git commit -m "dog: 강아지 한 줄"
git push -u origin dog
git checkout main                   # 받을 쪽(main)에 서서
git merge dog                       # dog 를 합친다
git push origin main
git branch -d dog                   # 다 쓴 dog 지우기 (내 컴퓨터)
git push origin -d dog              # 다 쓴 dog 지우기 (GitHub)
```

**실제 화면**

```text
$ git checkout dog
Switched to branch 'dog'
$ git commit -m "dog: 강아지 한 줄"
[dog 9ee20cc] dog: 강아지 한 줄
 1 file changed, 1 insertion(+)
$ git push -u origin dog
To https://github.com/partner-a/team.git
 * [new branch]      dog -> dog
branch 'dog' set up to track 'origin/dog'.
$ git checkout main
Switched to branch 'main'
Your branch is up to date with 'origin/main'.
$ git merge dog
Updating 3f6ca0a..9ee20cc
Fast-forward
 my.txt | 1 +
 1 file changed, 1 insertion(+)
$ git push origin main
To https://github.com/partner-a/team.git
   3f6ca0a..9ee20cc  main -> main
$ git branch -d dog
Deleted branch dog (was 9ee20cc).
$ git push origin -d dog
To https://github.com/partner-a/team.git
 - [deleted]         dog
```

cat 으로 간다. cat 은 dog 를 합치기 **전에** 만들어서 강아지 줄이 없다.

```bash
git checkout cat
cat my.txt                          # cat 파일 = 내용 찍기 (브랜치 이름과 우연히 같음)
echo "저는 고양이를 좋아합니다." >> my.txt
git add my.txt
git commit -m "cat: 고양이 한 줄"
git push -u origin cat
```

**실제 화면**

```text
$ git checkout cat
Switched to branch 'cat'
$ cat my.txt
안녕하세요.

저는 git을 학습중에 있습니다.
$ git commit -m "cat: 고양이 한 줄"
[cat 4a02bc9] cat: 고양이 한 줄
 1 file changed, 1 insertion(+)
$ git push -u origin cat
To https://github.com/partner-a/team.git
 * [new branch]      cat -> cat
branch 'cat' set up to track 'origin/cat'.
```

이제 합치면 충돌이 난다. (웹에서는 PR 에 `Can't automatically merge` 가 뜬다)

```bash
git checkout main
git merge cat                   # 충돌로 멈춘다 (실패 예시)
git status
cat my.txt
```

**실제 화면**

```text
$ git checkout main
Switched to branch 'main'
Your branch is up to date with 'origin/main'.
$ git merge cat
Auto-merging my.txt
CONFLICT (content): Merge conflict in my.txt
Automatic merge failed; fix conflicts and then commit the result.
$ git status
On branch main
Your branch is up to date with 'origin/main'.

You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   my.txt

no changes added to commit (use "git add" and/or "git commit -a")
$ cat my.txt
안녕하세요.

저는 git을 학습중에 있습니다.

<<<<<<< HEAD
저는 강아지를 좋아합니다.
=======
저는 고양이를 좋아합니다.
>>>>>>> cat
```

**읽는 법**

- `Fast-forward` = main 이 그동안 안 바뀌어서 앞으로 감기만 했다. 충돌이 날 수 없는 합치기.
- 다섯째 줄을 main 은 '강아지', cat 은 '고양이' 로 썼다. 같은 자리 → 충돌.
- [10] 규칙을 켠 저장소에서는 `git push origin main` 이 막힌다. 그때는 PR 로 합친다.
- 용어: **충돌(conflict)** = 같은 파일의 같은 부분을 서로 다르게 고쳐 git 이 혼자 못 정하는 것.

**비유**: 조별 보고서의 같은 빈칸에 두 친구가 다른 답을 썼다. 선생님(git)은 마음대로 안 고르고 "너희가 정해" 한다.

---

## [15] 충돌 읽고 풀기

**하는 것 / 왜:** 표시 줄을 읽고, 둘 다 남기는 쪽으로 고쳐 커밋한다.

| 표시 | 뜻 |
|---|---|
| `<<<<<<< HEAD` | 여기부터 **지금 서 있는 브랜치**(main)의 내용 |
| `=======` | 경계. 여기부터 들어오는 쪽 |
| `>>>>>>> cat` | 여기까지 **들어오는 브랜치**(cat)의 내용 |

```bash
# ① 남길 내용으로 고치고 ② 표시 줄 세 개를 지운 결과를 한 번에 쓴다
printf '안녕하세요.\n\n저는 git을 학습중에 있습니다.\n\n저는 고양이를 좋아합니다.\n저는 강아지를 좋아합니다.\n' > my.txt
git add my.txt                                     # ③ '다 풀었어' 표시
git commit -m "dog 와 cat 충돌 해결: 둘 다 남김"   # ④ 커밋하면 끝
git push origin main
git branch -d cat
git push origin -d cat
git log --oneline --graph -4                       # 갈래 그림으로 보기
```

**실제 화면**

```text
$ git commit -m "dog 와 cat 충돌 해결: 둘 다 남김"
[main 4f8b5a1] dog 와 cat 충돌 해결: 둘 다 남김
$ git push origin main
To https://github.com/partner-a/team.git
   9ee20cc..4f8b5a1  main -> main
$ git branch -d cat
Deleted branch cat (was 4a02bc9).
$ git push origin -d cat
To https://github.com/partner-a/team.git
 - [deleted]         cat
$ git log --oneline --graph -4
*   4f8b5a1 (HEAD -> main, origin/main, origin/HEAD) dog 와 cat 충돌 해결: 둘 다 남김
|\  
| * 4a02bc9 cat: 고양이 한 줄
* | 9ee20cc dog: 강아지 한 줄
|/  
* 3f6ca0a my.txt 추가
```

**읽는 법**

- 그림에서 dog 와 cat 두 갈래가 맨 위 커밋에서 다시 만난다.
- VS Code 로 열면 버튼이 뜬다: Accept Current(지금 것) · Accept Incoming(들어오는 것) · **Accept Both(둘 다)** · Compare(비교).
- 되돌리고 싶으면 commit 전에 `git merge --abort`.
- 웹에서 풀기: PR 아래 **Resolve conflicts** → 고침 → **Mark as resolved** → **Commit merge** → Merge. 줄이 겹친 간단한 충돌만 된다. 해결 커밋은 compare 브랜치(cat)에 들어간다.
- 기호는 **일곱 개씩**(교재 글의 다섯 개는 틀림).

**비유**: 빨간 펜으로 '둘 중 골라' 라고 표시된 답안지다. 답을 고르고, 빨간 펜 자국(표시 줄)까지 지워야 깨끗한 답안지가 된다.

**함정**: GitHub 웹에서는 cat 이 위, main 이 아래로 **순서가 반대**다. '위 = 지금 서 있는 브랜치, 아래 = 들어오는 브랜치' 로 읽으면 둘 다 맞다.

---

## [16] 협력자 삭제

**하는 것 / 왜:** 프로젝트가 끝나면 권한을 거둔다. 웹(A): Settings → Collaborators → 지울 사람 줄의 오른쪽 버튼.

**비유**: 빌려준 사물함 열쇠를 돌려받는 것. 이미 clone 해 간 복사본까지 사라지지는 않는다.

---

# ⑤ Fork 실습

## [17] Fork 하고 clone 하고 PR 보내기

**하는 것 / 왜:** 원본을 내 계정으로 복사(Fork)하고, 고쳐서 원본에 PR 을 보낸다.

- 웹(B): 원본 화면 오른쪽 위 **Fork** → Owner·이름 확인('Copy the main branch only' = main 만 복사) → **Create fork**. 복사본 이름 아래에 'forked from partner-a/team'.
- 주인은 Insights → Forks 에서 누가 Fork 했는지 본다.
- 혼자 할 때는 원본의 `git clone --bare` 블록이 Fork 버튼을 대신한다.

```bash
cd ~/pc-b
git clone https://github.com/partner-b/team.git       # 같은 이름 폴더가 있어 거절 (실패 예시)
git clone https://github.com/partner-b/team.git my-fork   # 뒤에 새 폴더 이름을 붙이면 된다
cd my-fork
git remote -v                                         # origin 이 '내 아이디' 주소인지 확인
echo "포크에서 보내는 인사" > 인사.txt
git status --short                                    # ?? = git 이 아직 모르는 새 파일
git config core.quotepath false                       # 이 저장소에서 한글 이름을 그대로 보여 주기
git status --short
git add 인사.txt
git commit -m "fork: 인사 파일 추가"
git push origin main                                  # 내 복사본에 올라간다
```

**실제 화면**

```text
$ git clone https://github.com/partner-b/team.git
fatal: destination path 'team' already exists and is not an empty directory.
$ git clone https://github.com/partner-b/team.git my-fork
Cloning into 'my-fork'...
done.
$ git remote -v
origin	https://github.com/partner-b/team.git (fetch)
origin	https://github.com/partner-b/team.git (push)
$ git status --short
?? "\354\235\270\354\202\254.txt"
$ git status --short
?? 인사.txt
$ git commit -m "fork: 인사 파일 추가"
[main 69c79e3] fork: 인사 파일 추가
 1 file changed, 1 insertion(+)
 create mode 100644 인사.txt
$ git push origin main
To https://github.com/partner-b/team.git
   4f8b5a1..69c79e3  main -> main
```

**읽는 법**

- 주소가 원본 주인이 아니라 **내 아이디**다.
- 한글 파일 이름이 `"\354\235\270..."` 로 보이는 건 깨진 게 아니라 글자를 번호로 보여 준 것. `core.quotepath false` 로 푼다(원본은 `--global`, 여기서는 이 저장소만).
- 웹(B → A): 내 복사본에서 **Contribute → Open pull request** → base `partner-a/team` main ← head `partner-b/team` main → Create. 승인 전에는 `Review required`·`Merging is blocked`. A 는 **원본의 Pull requests 탭**에서 merge.
- 혼자 할 때 A 가 merge 를 대신하는 명령: `git fetch 복사본주소 main` → `git merge --no-ff FETCH_HEAD` → `git push origin main`.

**비유**: 도서관 책의 복사본에 좋은 설명을 적고, 사서에게 "다음 판에 이걸 넣어 주세요" 하고 제안서를 내는 것이다.

---

## [18] 복제 저장소 동기화 (Sync fork)

**하는 것 / 왜:** 원본에 새 커밋이 생겨도 내 복사본은 저절로 안 따라간다. 받아 온다. 웹: **Sync fork → Update branch**, 그다음 `git pull origin main`. 같은 일을 명령으로 하면

```bash
cd ~/pc-b/my-fork
git remote add upstream https://github.com/partner-a/team.git   # 원본에 upstream 이라는 별명 (한 번만)
git remote -v
git fetch upstream            # ① 원본의 새 소식 받기
git checkout main
git merge upstream/main       # ② 내 main 에 합치기
git push origin main          # ③ 내 복사본(GitHub)에 올리기
```

**실제 화면**

```text
$ git remote -v
origin	https://github.com/partner-b/team.git (fetch)
origin	https://github.com/partner-b/team.git (push)
upstream	https://github.com/partner-a/team.git (fetch)
upstream	https://github.com/partner-a/team.git (push)
$ git fetch upstream
From https://github.com/partner-a/team
 * [new branch]      main       -> upstream/main
$ git checkout main
Already on 'main'
Your branch is up to date with 'origin/main'.
$ git merge upstream/main
Updating 69c79e3..683d865
Fast-forward
$ git push origin main
To https://github.com/partner-b/team.git
   69c79e3..683d865  main -> main
```

**읽는 법**

- origin = 내 복사본, upstream = 원본. [9] 의 표 그대로.
- **fetch upstream → merge upstream/main → push origin main** 세 박자.
- PR 에서 충돌이 나면 [15] 와 똑같이 푼다.

**비유**: 교과서 개정판이 나왔다고 내 복사본이 바뀌지 않는다. 개정판을 빌려 와(fetch) 바뀐 쪽을 옮겨 적고(merge) 책장에 다시 꽂는다(push).

---

## [19] 정리와 점검표

**하는 것 / 왜:** 명령을 표로 정리하고 하나씩 확인한다.

| 하고 싶은 일 | 명령 |
|---|---|
| 저장소 받기 | `git clone 주소` (폴더가 있으면 `git clone 주소 새이름`) |
| 브랜치 만들고 옮겨 가기 / 옮겨 가기 | `git checkout -b 이름` / `git checkout 이름` |
| 내 브랜치 올리기 | `git push -u origin 이름` |
| GitHub 의 새 내용 받기 | `git pull origin main` (commit 전에) |
| 브랜치 지우기: 내 컴퓨터 / GitHub / 옛 기록 | `git branch -d 이름` / `git push origin -d 이름` / `git fetch -p origin` |
| 원본(upstream) 따라잡기 | `git fetch upstream` → `git merge upstream/main` → `git push origin main` |

**읽는 법**

- `git branch` 로 지금 브랜치를 확인했다(master 면 `git branch -M main`)
- commit 전에 `git pull origin main` 했다. 거절되면 pull 하고 다시 push 했다
- PR 은 base ← compare 방향을 확인하고 짝에게 승인받았다. 끝나면 main 에서 pull 했다
- 충돌 표시 세 줄을 다 지우고 add·commit 했다
- 명령은 교재에서 복사하지 않고 직접 쳤다
- Fork 에서 origin 은 내 복사본, upstream 은 원본이다

**비유**: 등교 전 준비물 점검표와 같다. 외우는 게 아니라 매번 훑어본다.

---

# 맨 끝 정리

## 핵심 문법 표

| 명령 | 뜻 | 한 줄 비유 |
|---|---|---|
| `git init` / `git clone 주소` | 새 저장소 / 내려받기 | 새 공책 / 공책 통째 복사 |
| `git add` → `git commit -m` | 담기 → 찍기 | 사진 찍을 것 고르기 → 찰칵 |
| `git push` / `git pull` | 올리기 / 받아 합치기 | 사물함에 넣기 / 꺼내기 |
| `git fetch` | 소식만 받기(합치지 않음) | 게시판 보기만 |
| `git branch` / `git checkout -b` | 목록 / 만들고 옮기기 | 복사본 만들기 |
| `git merge 이름` | 지금 브랜치에 합치기 | 원본에 옮겨 적기 |
| `git merge --abort` | 합치기 취소 | 처음으로 |
| `git status` | 지금 상태 | 거울 보기 |
| `git log --oneline --graph` | 커밋 갈래 그림 | 가계도 |
| `git remote -v` | 별명과 주소 | 연락처 보기 |

## 함정 모음 (한 줄씩)
- 다른 저장소 안에서 명령 치기 → 먼저 `pwd`, `git branch`.
- 첫 브랜치가 master → `git branch -M main`.
- push 거절에 놀라 강제로 밀기 → 짝 것이 사라진다. pull 하고 다시 push.
- `>` 와 `>>` 헷갈리기 → `>` 는 있던 내용을 지운다.
- 'up to date' 를 GitHub 과 같다고 믿기 → 마지막으로 받은 기록 기준.
- PR 방향 반대 → base(받는 쪽) ← compare(들어가는 쪽).
- PR 합친 뒤 pull 안 하기 → 내 컴퓨터는 옛날 그대로.
- 충돌 표시 줄을 남긴 채 커밋 → 파일에 `<<<<<<<` 가 남는다.
- 교재 글자 복사 → 긴 줄표 함정.

## 30초 복습 OX 퀴즈

1. 브랜치는 main 에서 갈라져 나온 작업 줄기다. ( O / X )
2. push 가 거절되면 내 커밋이 사라진다. ( O / X )
3. git checkout -b 이름 은 브랜치를 만들고 바로 옮겨 간다. ( O / X )
4. PR 을 낸 사람은 자기 PR 을 승인할 수 있다. ( O / X )
5. GitHub 에서 PR 을 합치면 내 컴퓨터 main 도 저절로 바뀐다. ( O / X )
6. 같은 줄을 서로 다르게 고치면 충돌이 날 수 있다. ( O / X )
7. 충돌을 풀 때 표시 줄은 남겨 둬도 된다. ( O / X )
8. 파일 끝에 덧붙이는 기호는 >> 다. ( O / X )
9. Fork 에서 origin 은 원본 저장소다. ( O / X )
10. git fetch -p 는 사라진 브랜치의 옛 기록을 정리한다. ( O / X )
11. Agile 은 작게 나눠 자주 보여 주는 방식이다. ( O / X )
12. git add 의 LF/CRLF warning 은 에러다. ( O / X )

### OX 정답

1. O
2. X - 그대로 있다. pull 하고 다시 push
3. O
4. X - 짝이 승인해야 한다
5. X - main 으로 가서 pull 해야 한다
6. O
7. X - 세 줄 다 지우고 add·commit
8. O
9. X - origin 은 내 복사본, 원본은 upstream
10. O
11. O
12. X - 줄 끝 표시를 바꾼다는 알림일 뿐
