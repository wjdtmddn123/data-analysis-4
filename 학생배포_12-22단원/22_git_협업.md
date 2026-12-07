# 22단원. git 협업 - 브랜치·Pull Request·충돌·Fork 로 같이 고칩니다  (교재 30단원)

공부하는 법: 위에서부터 `bash` 블록의 명령을 한 줄씩 직접 치고, 바로 아래 [실제 화면] 과 내 화면을 비교하세요.
그다음 블록 아래 설명을 읽습니다. **웹 화면 단계** 는 터미널이 아니라 GitHub 웹에서 누르는 단계입니다.

## 무엇을 하나

혼자 쓰던 저장소를 이번에는 짝과 둘이 같이 씁니다.
둘이 같은 파일을 고치면 무엇이 겹치는지, 겹치면 어떻게 푸는지를 배웁니다.

이 파일에서 할 것 (섹션 19개)
- [1]·[2] 협업 방법론: Waterfall·Agile·Scrum·Kanban (명령 없이 읽기만)
- [3]~[8] 협력자(Collaborator): 브랜치, 짝을 저장소에 들이기, push 거절, 내 브랜치 올리기. [4] 는 혼자 연습할 때의 준비, [5] 는 공유 저장소 준비입니다
- [9]~[13] Fork 개념, 브랜치 규칙, Pull Request, PR 뒤 정리, 교재 글자 복사 주의
- [14]~[16] 충돌 만들기·읽고 풀기, 협력자 삭제
- [17]~[19] Fork 실습, 복제 저장소 동기화, 정리와 점검표

교재 30단원 순서를 따라갑니다. [4]·[5]·[19] 는 교재에 없는 준비와 정리입니다.

화면 읽는 법
- 윈도우는 **Git Bash**, 맥은 **터미널** 에서 칩니다. 명령은 같습니다.
- 줄 끝의 `# ...` 은 설명이라 치지 않습니다.
  **주의:** 맥 터미널(기본 zsh)은 줄 끝 `#` 설명까지 명령으로 읽습니다. 같이 붙여 넣으면 에러가 나거나 `#`·`=` 같은 이상한 이름의 폴더가 생깁니다. zsh 에서는 한 줄씩, `#` 앞까지만 붙여 넣으세요(bash 에서는 같이 붙여 넣어도 됩니다).
- [실제 화면] 에는 무언가를 찍은 명령만 `$ 명령` 줄과 함께 적었습니다. 아무것도 찍지 않는 명령(`cd`·`echo ... >` 등)은 화면에 없습니다.
- 커밋 번호(해시, 예: `a1b2c3d`)는 사람마다, 칠 때마다 다릅니다. 폴더 경로와 주소 속 아이디(`partner-a` 자리)도 사람마다 다릅니다.
- push·pull 때 실제 터미널에는 `Enumerating objects`·`Unpacking objects` 처럼 진행 상황을 알리는 줄이 몇 줄 더 나옵니다(앞에 `remote:` 가 붙기도 하고, 숫자는 그때그때 다름). GitHub 과 주고받을 때는 `remote:` 로 시작하는 줄이 더 나올 수 있습니다. 여기서는 뺐습니다.
- [실제 화면] 은 git 2.56.1 로, GitHub 대신 내 컴퓨터의 폴더를 쓰는 연습 무대([4])에서 받았습니다. 그 폴더 경로가 찍힌 자리는 GitHub 주소(`https://github.com/...`)와 `~` 로 바꿔 적었습니다.
- 화면 글은 영어입니다. git 판(버전)이 다르면 `hint:` 안내 글이 조금 다를 수 있습니다.

## [1] 협업 방법론: Waterfall 과 Agile

**할 일:** 순서대로 한 번에 만드는 Waterfall 과, 작게 나눠 자주 만드는 Agile 의 차이를 읽습니다.

**Waterfall(폭포수 모델)** 은 타당성 조사 → 요구 분석 → 설계 → 코딩 → 테스트 → 인도 → 유지보수를 순서대로 밟습니다. 여러 단계를 함께 하지 않고, 앞 단계가 끝나야 다음 단계로 넘어갑니다(다만 바로 앞 단계로 돌아가 고치는 일은 있습니다).
장점은 단순하고, 단계마다 문서를 남기기 좋고, 진행 상황이 한눈에 보인다는 것입니다. 단점은 중간에 바꾸기 어렵고, 끝 무렵에야 실제로 돌려 보고, 큰 프로젝트일수록 일정이 밀리기 쉽다는 것입니다.

**Agile(애자일)** 은 「민첩한」 이라는 뜻입니다. 짧은 주기로 설계·개발·테스트·배포를 반복합니다. 작게 만들어 빨리 보여 주고, 피드백을 받아 고칩니다.

자동차를 만드는 순서로 보면 둘의 차이가 보입니다. Waterfall 은 바퀴 → 차대 → 차 순서라 마지막 날에야 탈 수 있습니다.
Agile 은 스케이트보드 → 킥보드 → 자전거 → 오토바이 → 차 순서라 **매 단계 탈 것이 있습니다.** 그래서 「이게 아닌데」 를 일찍 듣습니다.

## [2] Scrum·Sprint·Kanban

**할 일:** Agile 을 실제로 굴리는 두 방법, Scrum 과 Kanban 에서 쓰는 말을 익힙니다.

Agile 을 실제로 굴리는 대표 방법이 Scrum(스크럼)과 Kanban(칸반)입니다.
**Scrum** 은 스프린트(Sprint)라는 반복 주기로 일합니다.

| 말 | 뜻 |
|---|---|
| 스프린트(Sprint) | 보통 2~4주로 정한 반복 주기. 시작하면 기간을 바꾸지 않고, 목표 하나를 정해 끝냅니다 |
| 제품 백로그 / 스프린트 백로그 | 제품에 필요한 일 전체 목록 / 그중 이번 스프린트에서 할 것만 뽑은 목록 |
| 스프린트 계획 회의(Sprint Planning) | 이번 스프린트에 무엇을 할지 정합니다 |
| 데일리 스크럼(Daily Scrum) | 매일 15분 안팎. 각자 진행 상황과 막힌 곳을 나눕니다 |
| 스프린트 리뷰 / 회고(Retrospective) | 결과물을 보여 주고 피드백 받기 / 일한 과정에서 고칠 점 이야기하기 |

**Kanban** 은 판을 To Do(할 일) → In Progress(하는 중) → Done(끝) 칸으로 나누고 업무 카드를 옮깁니다.
업무 흐름이 눈에 보이고, 하는 중인 일의 수를 제한하고, 규칙을 판에 드러내고, 흐름을 재서 관리합니다.

두 방법 모두 「작게 나눠 자주 합친다」 입니다. 여럿이 자주 합치려면 git 의 브랜치와 Pull Request 가 필요합니다.

## [3] 브랜치와 두 협업 방식

**할 일:** 브랜치가 무엇인지 알고, 같이 일하는 두 방식(Collaborator·Fork)을 비교합니다.

**용어:** 협업 = 두 명 이상이 한 프로젝트에서 서로 다른 일을 하는 것

**용어:** 브랜치(branch) = main 에서 갈라져 나와 따로 작업하는 줄기. 작업이 끝나면 main 에 합칩니다(merge).

**비유:** 브랜치는 조별 보고서를 **각자 복사본에 고쳐 쓰는 것** 입니다. 원본(main)은 그대로 두고, 다 고치면 원본에 옮겨 적습니다.
**비유와 다른 점:** 종이는 통째로 베끼지만, git 은 브랜치를 만들 때 파일을 베끼지 않고 지금 커밋을 가리키는 이름표만 하나 만듭니다.

합칠 때 git 은 갈라진 뒤 양쪽이 바꾼 줄을 비교해 줄 단위로 알아서 합칩니다.
git 이 혼자 못 정하고 사람에게 묻는 대표적인 경우가 **둘이 같은 곳(같은 줄이나 바로 붙은 줄)을 다르게 고쳤을 때** 입니다. 그게 충돌(conflict)입니다([14]).

| | Collaborator(협력자) | Fork(복제) |
|---|---|---|
| 방법 | 저장소 하나를 같이 씁니다. 주인이 짝을 협력자로 등록해 push 권한을 줍니다 | 남의 저장소를 내 계정으로 통째 복사해 작업하고, 원본에 합쳐 달라고 요청합니다 |
| 맞는 규모 | 소규모 팀 | 대규모(사람이 100명이 넘어 브랜치를 감당하기 어려울 때) |

## [4] 연습 무대 만들기 (혼자 연습할 때)

**할 일:** 짝과 GitHub 으로 할지, 짝 없이 내 컴퓨터 하나로 연습할지 정하고 준비합니다.

이 단원은 두 사람이 필요합니다. A 는 저장소 주인(`partner-a`), B 는 협력자(`partner-b`)입니다.
`cd ~/pc-a` 로 시작하는 블록은 A 가, `cd ~/pc-b` 로 시작하는 블록은 B 가 칩니다. `cd` 가 없는 블록은 바로 앞 블록을 친 사람이 이어서 칩니다.

### 짝과 GitHub 으로 할 때

이 섹션의 블록은 치지 않습니다. A 는 자기 컴퓨터에서 `mkdir -p ~/pc-a`, B 는 자기 컴퓨터에서 `mkdir -p ~/pc-b` 를 한 번 쳐 두면 문서의 `cd` 줄을 그대로 칠 수 있습니다.
주소의 `partner-a`·`partner-b` 자리에는 각자의 GitHub 아이디를 넣습니다. `# [연습 무대]` 로 시작하는 블록은 모두 건너뛰고, 그 자리의 웹 화면 단계를 합니다.

### 혼자 연습할 때

짝이 없으면 GitHub 과 두 사람을 내 컴퓨터의 폴더로 흉내 냅니다. `github` 폴더가 GitHub, `pc-a`·`pc-b` 폴더가 두 사람의 컴퓨터입니다. 인터넷으로는 아무것도 나가지 않습니다.
1. 터미널 창을 새로 엽니다(윈도우는 Git Bash). 맥은 먼저 `bash` 를 치고 return 을 누릅니다. 맥 기본 zsh 는 줄 끝 `#` 설명을 명령으로 읽기 때문입니다.
2. 아래 블록부터 문서의 `bash` 블록을 **하나도 빼지 않고 순서대로** 칩니다. 블록 안 첫 줄 설명과 달리, 혼자 연습할 때는 `# [연습 무대]` 로 시작하는 블록도 칩니다. 그 블록이 웹 화면 단계를 대신하므로 웹 화면 단계는 읽기만 합니다.
3. 화면은 [실제 화면] 과 거의 같게 나옵니다. 해시가 다르고, `https://github.com/` 과 `~` 자리에는 임시 폴더의 긴 경로가 찍힙니다(진행 줄과 git 판 차이는 위 「화면 읽는 법」).
4. 다 끝나면 그 창을 닫습니다. 아래 블록의 첫 명령(`export HOME=...`)이 그 창에서만 집 폴더(HOME)를 빈 임시 폴더로 바꾸므로, 내 컴퓨터의 진짜 git 설정(이름·메일)은 바뀌지 않습니다.

이 방법은 맥의 bash 에서 처음부터 끝까지 돌려 본 것입니다. 윈도우 Git Bash 에서는 돌려 보지 않았습니다. 막히면 짝과 GitHub 으로 하세요.
GitHub 계정을 두 개 만들어 혼자 두 사람 몫을 하는 방법은 쓰지 마세요. GitHub 약관은 한 사람이 무료 계정을 하나만 갖게 합니다.
```bash
# [연습 무대] 강사 리허설 전용입니다. 수업에서는 치지 않습니다
export HOME="$(mktemp -d)" && cd ~                    # 빈 집에서 시작합니다
export GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file   # 이 컴퓨터의 시스템 설정을 끄고, 인터넷으로는 못 나가게 막습니다
git config --global user.name "partner-a"
git config --global user.email "partner-a@example.com"
git config --file ~/b.gitconfig user.name "partner-b"
git config --file ~/b.gitconfig user.email "partner-b@example.com"
git config --global includeIf."gitdir:~/pc-b/".path ~/b.gitconfig       # pc-b 폴더 안에서는 B 이름으로 커밋합니다
git config --global url."$HOME/github/".insteadOf "https://github.com/"   # GitHub 주소를 이 컴퓨터의 github 폴더로 돌립니다
mkdir -p github/partner-a pc-a pc-b                    # github = GitHub 대역, pc-a·pc-b = 두 사람의 컴퓨터
git init -q --bare -b main github/partner-a/team.git   # A 가 GitHub 에서 빈 저장소 team 을 만든 것 대신입니다
```

## [5] 공유 저장소 만들기: git init 은 master 로 나올 수 있습니다

**할 일:** A 가 빈 저장소를 만들고, 첫 커밋을 main 브랜치로 올립니다.

**웹 화면 단계** (A): GitHub 에서 새 저장소 `team` 을 README 없이 빈 저장소로 만듭니다. GitHub 이 새로 만드는 저장소의 기본 브랜치 이름은 `main` 입니다.
A 는 자기 컴퓨터에서 첫 파일을 만들어 올립니다. 이미 쓰던 저장소가 있으면 이 섹션은 건너뜁니다.
```bash
cd ~/pc-a
mkdir team
cd team
git init
```
[실제 화면]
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

`hint:` 는 에러가 아니라 안내입니다. 첫 줄이 핵심입니다. **새 저장소의 첫 브랜치 이름으로 'master' 를 쓴다** 는 뜻입니다.
GitHub 은 `main` 인데 내 컴퓨터는 `master` 라 이름이 갈립니다. 그대로 올리면 GitHub 에도 `master` 로 올라가 교재의 `main` 과 이름이 달라집니다. 마지막 줄의 경로는 사람마다 다릅니다.

**주의:** `git init` 화면은 환경마다 다릅니다.
짝과 GitHub 으로 할 때, 윈도우 Git 을 설치 화면의 기본 선택(「Let Git decide」) 그대로 설치했으면 설치 프로그램이 시스템 설정에 `init.defaultBranch=master` 를 적어 둡니다. 이때는 hint 없이 `Initialized empty Git repository in ...` 한 줄만 나오고 `master` 로 시작합니다.
맥에서 Xcode 명령줄 도구로 설치된 git 은 애플이 시스템 설정에 `main` 을 넣어 두어 hint 없이 `main` 으로 시작합니다.
혼자 연습할 때는 [4] 의 `GIT_CONFIG_NOSYSTEM=1` 이 이런 시스템 설정을 꺼서, 위 화면처럼 hint 와 함께 `master` 로 시작합니다(hint 글은 git 판마다 조금 다릅니다).
그래서 어느 쪽이든 첫 commit 뒤 `git branch -M main` 을 칩니다(이미 `main` 이어도 에러 없이 그대로입니다).

첫 파일을 만들어 커밋하고, 브랜치 이름을 `main` 으로 바꿔 올립니다.
둘째 줄은 연습 무대에서 윈도우 화면을 흉내 내는 줄입니다. 짝과 GitHub 으로 할 때는 블록 안 설명대로 `git add README.md` 로 칩니다.
```bash
echo "# team" > README.md
git -c core.autocrlf=true add README.md       # [연습 무대] 윈도우 설치 기본값을 흉내 낸 줄. 학생은 git add README.md
git commit -m "first commit"
git branch -M main
git branch
git remote add origin https://github.com/partner-a/team.git
git push -u origin main
```
[실제 화면]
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

- `warning:` 줄은 윈도우에서 `git add` 할 때 나옵니다. **에러가 아니니 그대로 진행합니다.** 줄 끝 표시가 윈도우(CRLF)와 맥·리눅스(LF)가 달라, git 이 「꺼낼 때 윈도우식으로 바꿔 줄게」 하고 알리는 것입니다.
  윈도우 Git 은 이 변환(core.autocrlf=true)이 설치 기본값이라 뒤 섹션의 `git add` 에서도 이 줄이 나올 수 있습니다. 맥에서 `git add README.md` 로 치면 나오지 않습니다.
- 커밋 줄 `[master (root-commit) ...]` 에서 아직 master 였던 게 보입니다. `git branch -M main` 이 이름을 main 으로 바꿉니다. `git branch` 의 `*` 가 지금 브랜치입니다.
- `git remote add origin <주소>`: GitHub 저장소 주소를 `origin` 이라는 별명으로 등록합니다. 주소의 `partner-a` 자리에 자기 GitHub 아이디를 넣습니다.
- `git push -u origin main`: main 을 origin 에 올립니다. `-u` 는 내 main 과 origin 의 main 을 이어서 기억하게 합니다(화면 마지막 줄 `set up to track`). 다음부터는 `git push` 만 쳐도 됩니다.

**주의:** GitHub 은 git 명령에 계정 **비밀번호를 받지 않습니다.**
윈도우 Git 은 로그인이 필요한 첫 순간(보통 첫 push, 비공개 저장소면 clone)에 **브라우저 로그인 창** 을 띄웁니다(Git Credential Manager, 설치 기본값). 로그인하면 다음부터는 묻지 않습니다.
터미널이 `Password` 를 물으면(맥에서 흔함) 계정 비밀번호가 아니라 GitHub 에서 만든 **토큰(personal access token)** 을 넣습니다. 혼자 연습할 때는 GitHub 에 접속하지 않으니 로그인을 묻지 않습니다.

## [6] 협력자 등록과 clone (교재 실습 1)

**할 일:** A 가 짝을 협력자로 등록하고, B 가 저장소를 자기 컴퓨터로 받습니다(clone).

GitHub 저장소에 직접 push 할 수 있는 사람은 주인과, 주인이 등록한 협력자뿐입니다.

**웹 화면 단계** (A, 저장소 주인): Settings → 왼쪽 Access 아래 Collaborators → Add people → 짝의 GitHub 아이디 검색 → 「Add (아이디) to (저장소)」. 짝에게 초대 메일이 갑니다.
**웹 화면 단계** (B, 초대받은 사람): 초대 메일을 열고 Accept invitation 을 누릅니다. 이제 B 도 이 저장소에 push 할 수 있습니다.

교재 실습 1 은 옆 사람과 아이디를 나눠 서로 2명씩 협력자로 등록하고, 초대받은 저장소마다 **다른 이름의 폴더** 에 clone 합니다. 아래는 B 가 칩니다.
```bash
cd ~/pc-b
git clone https://github.com/partner-a/team.git
cd team
```
[실제 화면]
```text
$ git clone https://github.com/partner-a/team.git
Cloning into 'team'...
done.
```

`git clone <주소>` 는 저장소를 통째로 받아 같은 이름의 폴더(`team`)를 만듭니다. 받아 온 곳은 자동으로 `origin` 이 됩니다.

## [7] 둘이 같은 main 에 올리면: push 가 거절됩니다

**할 일:** A 가 먼저 push 한 뒤 B 가 push 해서 거절을 직접 겪고, pull 로 합쳐 다시 올립니다.

내가 커밋하는 사이에 **다른 사람이 먼저 push** 하면 내 push 는 거절됩니다. 직접 겪어 봅니다.
먼저 A 가 README 에 한 줄을 더해 올립니다. `>>` 는 파일 끝에 **덧붙이고**, `>` 하나는 파일을 **새로 씁니다**(있던 내용이 지워짐).
```bash
cd ~/pc-a/team
echo "회의는 매주 월요일" >> README.md
git add README.md
git commit -m "회의 요일 적기"
git push origin main
```
[실제 화면]
```text
$ git commit -m "회의 요일 적기"
[main a17b273] 회의 요일 적기
 1 file changed, 1 insertion(+)
$ git push origin main
To https://github.com/partner-a/team.git
   465dc5b..a17b273  main -> main
```

B 는 A 의 변경을 받지 않은 채 자기 파일을 커밋하고 올립니다.
```bash
cd ~/pc-b/team
echo "할 일: 센서 데이터 모으기" > todo.txt
git add todo.txt
git commit -m "할 일 파일 추가"
git push origin main            # 거절됩니다 (실패 예시)
```
[실제 화면]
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

`! [rejected] ... (fetch first)`: 「원격에 네가 아직 안 받은 커밋이 있으니 먼저 받아 와라」 입니다. 힌트대로 pull 합니다.
```bash
git pull origin main            # 합치는 방식을 안 정했으면 여기서 멈춥니다 (실패 예시)
git config --global pull.rebase false     # 받아 온 것과 내 것을 merge 로 합치라고 한 번 정해 둡니다
git pull --no-edit origin main
git push origin main
```
[실제 화면]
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

- 첫 `git pull` 의 `fatal`: A 의 커밋과 B 의 커밋이 서로 다른 갈래(divergent)라서 git 이 **어떻게 합칠지** 묻고 멈춘 것입니다. 내 커밋은 그대로 있습니다.
- `git config --global pull.rebase false` 로 「merge 로 합쳐」 를 한 번 정해 두면, 다음 pull 은 `Merge made by the 'ort' strategy.`(두 갈래를 합친 커밋을 새로 만듦, 'ort' 는 합치는 방법 이름)로 끝나고 push 도 됩니다.
- **commit 전에 pull** 해 두면, 그 뒤로 아무도 push 하지 않은 한 내 push 는 거절되지 않습니다. 그사이 누가 먼저 push 했다면 다시 거절되니, 그때는 위처럼 pull 하고 다시 push 합니다.

**주의:** 윈도우 Git 은 설치 기본값에 `pull.rebase false` 가 이미 들어 있습니다. 그래서 짝과 GitHub 으로 할 때는 첫 `git pull origin main` 이 `fatal` 없이 바로 합치고, 합친 커밋의 메시지 편집 창(기본 Vim)이 열립니다.
`Esc` 를 누르고 `:wq` 를 친 뒤 Enter(맥은 return) 하면 닫히고 합치기가 끝납니다. 이미 합쳤으니 다음 `git pull --no-edit origin main` 은 `Already up to date.` 로 끝납니다.

## [8] 내 이름 브랜치로 올리기 (교재 실습 1)

**할 일:** 본인 이름으로 브랜치를 만들고, 자기소개 파일을 커밋해 그 브랜치를 올립니다.

실습 1 의 나머지입니다. B 가 이어서 칩니다. **본인 이름으로 브랜치** 를 만들고, 자기소개 파일을 써서 그 브랜치를 올립니다.
```bash
git checkout -b partner-b
echo "안녕하세요. 저는 partner-b 입니다." > partner-b.txt
git add partner-b.txt
git commit -m "partner-b 자기소개"
git push -u origin partner-b
```
[실제 화면]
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

- `git checkout -b 이름`: 브랜치를 **만들고 바로 옮겨 갑니다.** 새 git 의 `git switch -c 이름` 도 같은 일을 합니다.
- 올린 것은 main 이 아니라 `partner-b` 브랜치입니다. main 에 합치는 건 Pull Request 로 합니다([11]).
- Git Bash 는 명령줄 앞에 지금 브랜치를 `(partner-b)` 처럼 보여 줍니다. main 에 있으면 `(main)` 입니다. 맥 터미널은 기본 설정에서 브랜치를 보여 주지 않으니 `git branch` 로 확인합니다.

**주의:** 브랜치·파일 이름은 **영어 아이디** 로 지으면 덜 막힙니다. 한글 파일 이름은 기본 설정에서 화면에 숫자로 나옵니다([17]).

**주의:** `echo ... >` 줄은 Git Bash 기준입니다. VS Code 터미널이 윈도우 기본 PowerShell(5.1)이면 `>`·`>>` 가 UTF-16 이라는 다른 글자 방식으로 써서 한글이 깨질 수 있습니다. 파일은 VS Code 편집기에서 만들고 고치면 안전합니다(교재도 그렇게 합니다).

## [9] Fork 란

**할 일:** Fork 가 무엇인지, upstream 과 origin 이 각각 어느 저장소인지 정리합니다.

**용어:** Fork = 남의 원격 저장소를 **내 계정으로 통째 복사** 하는 것. 커밋 기록까지 복사돼 원격 저장소가 하나 더 생깁니다.

복사본을 고쳐도 원본에는 영향이 없습니다. 원본에 넣고 싶으면 Pull Request 를 보내고 원본 주인이 받아 줍니다. public(공개) 저장소는 누구나 Fork 할 수 있습니다.

| 이름 | 무엇 | 어디 |
|---|---|---|
| upstream | 원본 저장소 | 남의 GitHub (예: partner-a/team) |
| origin | 내 복사본(Fork 한 것) | 내 GitHub (예: partner-b/team) |
| 로컬 | origin 을 clone 한 것 | 내 컴퓨터 |

**주의:** 교재의 Fork 설명과 PR 설명 몇 곳은 원본 저장소를 「origin」 이라고 부릅니다. git 에서 origin 은 「내가 clone 해 온 곳」 이라 Fork 에서는 **내 복사본** 이 origin 입니다. 위 표대로 읽으세요.

**비유:** Fork 는 도서관 책을 **통째로 복사해 내 책장에 꽂는 것** 입니다. 복사본에 밑줄을 그어도 도서관 책은 그대로입니다.
**비유와 다른 점:** 종이 복사본은 도서관 책이 개정돼도 그대로지만, Fork 는 원본의 새 내용을 받아 올 수 있습니다. 저절로는 안 되고 따로 해야 하는데, 그게 동기화(Sync)입니다([18]).

## [10] 브랜치 규칙 만들기 (Ruleset)

**할 일:** main 에 합치려면 검토를 거치게 하는 규칙을 GitHub 웹에서 만듭니다.

아무나 main 에 바로 합치면 코드가 깨질 수 있습니다. 규칙을 만들어 **main 에 합치려면 검토를 거치게** 합니다.

**웹 화면 단계** (A): Settings → 왼쪽 Rulesets(화면에 따라 Rules) → Rulesets → New ruleset → New branch ruleset

| 칸 | 뜻 |
|---|---|
| Ruleset Name | 규칙 이름 |
| Enforcement status | 규칙을 켤지. **Active** 로 둡니다 |
| Bypass list | 이 규칙에서 빼 줄 팀·권한·앱 |
| Target branches | 규칙을 걸 브랜치. main(기본 브랜치)을 넣습니다. 비워 두면 어디에도 안 걸립니다 |
| Require a pull request before merging | 합치기 전에 Pull Request 를 꼭 거치게 합니다 |
| Required approvals | 몇 명이 승인해야 합칠 수 있는지 (교재는 1) |
| Dismiss stale pull request approvals when new commits are pushed | 승인 뒤에 코드가 바뀌면 다시 승인받게 합니다 |
| Require review from Code Owners / approval of the most recent reviewable push / conversation resolution before merging | 코드 소유자의 승인 / 마지막으로 올린 사람 말고 다른 사람의 승인 / 리뷰 대화가 모두 해결돼야 합칠 수 있음 |

**주의:** Enforcement status 가 Disabled 면 규칙이 걸리지 않습니다. Active 로 바꿉니다.

**주의:** 규칙은 무료 계정이면 **public(공개) 저장소에서만** 됩니다. 비공개 저장소에서는 규칙이 걸리지 않습니다.

**주의:** 규칙을 켜면 [7] 처럼 main 에 바로 push 하는 것이 막힙니다. 그래서 [7] 은 규칙을 켜기 전에 합니다.

## [11] Pull Request: 합치기 전에 검토 받기

**할 일:** 내 브랜치를 main 에 합쳐 달라는 PR 을 만들고, 짝이 리뷰해서 합칩니다.

**용어:** Pull Request(PR) = merge 하기 전에 바뀐 것을 보여 주고 허락을 받는 요청. Fork 에서 원본으로 합칠 때도, 한 저장소 안에서 「내 브랜치 → main」 으로 합칠 때도 씁니다.

**비유:** PR 은 조별 보고서를 최종본에 붙이기 전에 조장에게 내미는 **「이렇게 고쳤는데 봐 주세요」 쪽지** 입니다.
**비유와 다른 점:** 쪽지는 내면 끝이지만 PR 은 낸 뒤에도 그 브랜치에 push 하면 내용이 계속 바뀝니다. 그래서 「승인 뒤 코드가 바뀌면 승인 취소」 규칙이 따로 있습니다([10]).

**웹 화면 단계** (B, 요청하는 사람)
1. 브랜치를 막 push 했으면 저장소 화면 위에 **Compare & pull request** 버튼이 뜹니다. 아니면 Pull requests 탭 → New pull request.
2. **base: main ← compare: partner-b**. compare 의 브랜치가 base 로 합쳐진다는 뜻입니다. `Able to merge` 면 바로 합칠 수 있고, `Can't automatically merge` 면 충돌부터 풀어야 합니다([15]).
3. 제목과 설명(무엇을 했는지)을 씁니다. 오른쪽 Reviewers 에 짝을 넣습니다. Assignees(담당자, 보통 본인)·Labels(분류 딱지)는 선택입니다.
4. **Create pull request**. 옆 화살표의 **Draft pull request** 는 「아직 작업 중」 이라는 표시라 그 상태로는 merge 할 수 없습니다.

**웹 화면 단계** (A, 리뷰어): PR 의 Files changed 탭 → Review changes → Comment(의견만) · Approve(승인) · Request changes(고쳐 달라) 중 하나 → Submit review.
승인되면 **Merge pull request → Confirm merge**, 합친 브랜치는 **Delete branch** 로 지웁니다.

**주의:** PR 을 낸 사람은 **자기 PR 을 Approve 할 수 없습니다.** 승인 1명 규칙이면 짝이 꼭 승인해 줘야 합니다.

**혼자 연습할 때만** 아래 블록을 칩니다. 위 웹 화면 단계(PR 만들기부터 Delete branch 까지)를 대신합니다.
```bash
# [연습 무대] A 가 웹에서 Merge pull request → Confirm merge → Delete branch 를 누른 것 대신입니다
cd ~/pc-a/team
git pull -q --no-edit origin main
git fetch -q origin
git merge -q --no-ff origin/partner-b -m "Merge pull request #1 from partner-a/partner-b"
git push -q origin main
git push -q origin -d partner-b
```

## [12] PR 이 끝난 뒤 내 컴퓨터 정리

**할 일:** 합쳐진 main 을 내 컴퓨터로 받고, 다 쓴 브랜치와 옛 기록을 지웁니다.

PR 은 GitHub 에서 합쳤습니다. **내 컴퓨터의 main 에는 아직 안 들어와 있습니다.** main 으로 가서 pull 합니다. 교재가 「매.우.중.요」 라고 강조하는 단계입니다.
팀원이 여럿이면 병합이 다 끝난 뒤 모두 pull 합니다. 아래는 B 가 칩니다.
```bash
cd ~/pc-b/team
git checkout main
git pull origin main
git branch -a
```
[실제 화면]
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

- **주의:** `Your branch is up to date with 'origin/main'` 은 「GitHub 과 같다」 가 아니라 **마지막으로 받아 온 기록과 같다** 입니다. 그 뒤에 GitHub 에서 합친 건 모릅니다. 그래서 바로 다음 pull 에서 `partner-b.txt` 가 들어옵니다.
- `git branch -a` 는 내 브랜치와 원격 브랜치 기록을 다 보여 줍니다. `remotes/origin/partner-b` 는 GitHub 에서는 이미 지운 브랜치의 **옛 기록** 이 내 컴퓨터에 남은 것입니다.

**주의:** 아래 블록의 앞 세 명령(`git branch -d`·`git push origin -d`·`git fetch -p`)은 교재에서 복사해 붙이지 말고 직접 치세요. 까닭은 [13] 에 있습니다.
```bash
git branch -d partner-b
git push origin -d partner-b    # GitHub 에서 이미 지워서 에러 (실패 예시)
git fetch -p origin
git branch -a
```
[실제 화면]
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

- `git branch -d 이름`: 내 컴퓨터의 브랜치를 지웁니다(delete).
- `git push origin -d 이름`: GitHub 의 브랜치를 지우는 명령입니다. 이미 Delete branch 로 지웠으니 `remote ref does not exist`(그런 브랜치 없음) 에러가 납니다. 교재 설명대로입니다.
- `git fetch -p origin`: GitHub 에서 사라진 브랜치의 옛 기록을 내 컴퓨터에서도 정리합니다. `-p` 는 prune(가지치기)입니다.

## [13] 교재 글자를 복사해 붙이면 안 됩니다

**할 일:** 교재 글자를 그대로 복사하면 명령이 어떻게 틀리게 도는지 보고, 명령은 직접 칩니다.

**주의:** 교재 본문의 브랜치 정리 명령 세 줄은 `-` 자리에 하이픈 대신 조금 더 긴 줄표(en dash)가 인쇄돼 있습니다. 복사해 붙이지 말고 직접 치세요.

세 명령은 `git branch -d`, `git push origin -d`, `git fetch -p origin` 입니다. 눈으로는 하이픈과 거의 같습니다.
PDF 에서 복사해 붙이면 git 은 그 줄표 글자를 옵션이 아니라 **이름** 으로 읽습니다.
아래 블록은 교재 글자를 그대로 복사한 **틀린 예** 입니다. 쳐 봐도 에러만 나고 아무것도 바뀌지 않습니다.

<!-- en dash 허용 시작 -->
```bash
git fetch –p origin             # 교재 글자 그대로입니다 (실패 예시)
```
[실제 화면]
```text
$ git fetch –p origin
fatal: '–p' does not appear to be a git repository
fatal: Could not read from remote repository.

Please make sure you have the correct access rights
and the repository exists.
```
<!-- en dash 허용 끝 -->

이건 에러라도 납니다. 나머지 둘은 **에러 없이 엉뚱한 일을 합니다**.
- branch 명령: partner-b 를 지우지 않습니다. 대신 「줄표+d」 라는 이상한 이름의 **새 브랜치를 만듭니다.**
- push 명령: 그 이상한 브랜치를 GitHub 에 올리고, 리뷰어가 지운 **partner-b 를 GitHub 에 되살립니다.**

그래서 명령은 교재에서 복사하지 말고 **직접 칩니다.** 하이픈은 키보드 숫자 0 오른쪽 키입니다.

## [14] 충돌 만들기 (교재 Pull request 충돌)

**할 일:** dog·cat 두 브랜치에서 my.txt 의 같은 자리를 다르게 고쳐 충돌을 만듭니다.

충돌은 두 사람(또는 두 브랜치)이 **같은 파일의 같은 부분** 을 다르게 고쳤을 때 생깁니다. 교재의 충돌 실습 순서를 A 혼자 따라 합니다.
① main 에서 dog, cat 브랜치 만들기 ② dog 에서 my.txt 를 고쳐 올리기 ③ dog 를 main 에 합치기(교재는 PR, 합친 뒤 dog 삭제) ④ cat 으로 옮겨 가기 ⑤ cat 에서 my.txt 의 같은 자리를 고쳐 올리기 ⑥ cat 을 main 에 합치려 하면 충돌

**주의:** [10] 규칙을 켠 저장소에서는 아래의 `git push origin main` 줄이 막힙니다. 그때는 교재처럼 PR 로 합치고(승인은 짝이), 충돌은 웹에서 풉니다([15] 끝).

먼저 main 에 my.txt 를 만들어 올립니다. 내용은 네 줄입니다(안녕하세요. / 빈 줄 / 저는 git을 학습중에 있습니다. / 빈 줄).
VS Code 로 만들어도 되고, 아래 `printf` 한 줄로 만들어도 됩니다(`\n` 이 줄 바꿈).
```bash
cd ~/pc-a/team
git pull origin main
printf '안녕하세요.\n\n저는 git을 학습중에 있습니다.\n\n' > my.txt
git add my.txt
git commit -m "my.txt 추가"
git push origin main
git branch dog
git branch cat
```
[실제 화면]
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

commit 전에 pull 부터 했습니다([7] 의 습관). `git branch 이름` 은 브랜치를 만들기만 하고 옮겨 가지는 않습니다.

dog 로 옮겨 다섯째 줄을 쓰고 올립니다. 그다음 교재는 PR(dog → main)로 합치고 dog 를 지웁니다(웹 화면 단계). 뒤의 다섯 줄이 같은 일을 로컬에서 합니다.
```bash
git checkout dog
echo "저는 강아지를 좋아합니다." >> my.txt
git add my.txt
git commit -m "dog: 강아지 한 줄"
git push -u origin dog
git checkout main
git merge dog
git push origin main
git branch -d dog
git push origin -d dog
```
[실제 화면]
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

`Fast-forward`: main 은 그동안 바뀐 게 없어서 dog 쪽으로 **앞으로 감기만** 했습니다. 충돌이 날 수 없는 합치기입니다.
이번 `git push origin -d dog` 는 GitHub 에 dog 가 아직 있어서 지워졌습니다([12] 와 비교).

이제 cat 으로 옮겨 갑니다. cat 은 dog 를 합치기 **전에** 만든 브랜치라 강아지 줄이 없습니다.
`git checkout cat` 은 브랜치를 옮기고, `cat my.txt` 는 파일 내용을 찍는 명령입니다(이름만 같은 서로 다른 것).
```bash
git checkout cat
cat my.txt
echo "저는 고양이를 좋아합니다." >> my.txt
git add my.txt
git commit -m "cat: 고양이 한 줄"
git push -u origin cat
```
[실제 화면]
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

**웹 화면 단계:** PR(cat → main)을 만들면 `Can't automatically merge` 가 뜹니다. 로컬에서 같은 합치기를 해 봅니다.
```bash
git checkout main
git merge cat                   # 충돌로 멈춥니다 (실패 예시)
git status
cat my.txt
```
[실제 화면]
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

## [15] 충돌 읽고 풀기

**할 일:** 충돌 표시를 읽고, 둘 다 남기는 쪽으로 고쳐 커밋합니다.

`CONFLICT (content): Merge conflict in my.txt`: my.txt 에 git 이 혼자 못 정한 곳이 있습니다. `git status` 도 `both modified`(둘 다 고침)라고 합니다.
git 은 파일 안에 **표시 줄 세 개** 를 끼워 넣고 사람에게 고르라고 합니다. 기호는 **일곱 개씩** 입니다.

**주의:** 교재 글은 표시 기호를 다섯 개(`<<<<<`)로 적었지만, 실제로는 위 화면처럼 일곱 개(`<<<<<<<`)입니다.

| 표시 | 뜻 |
|---|---|
| `<<<<<<< HEAD` | 여기서부터 **지금 서 있는 브랜치**(main)의 내용 |
| `=======` | 경계. 여기서부터 들어오는 쪽 |
| `>>>>>>> cat` | 여기까지가 **합쳐 들어오는 브랜치**(cat)의 내용 |

**주의:** GitHub 웹 화면에서는 cat 이 위, main 이 아래입니다. GitHub 은 **cat 브랜치 위에서** main 을 끌어와 합치기 때문입니다.
로컬에서 main 위에서 cat 을 합치면 반대로 main 이 위입니다. 「위 = 지금 서 있는 브랜치, 아래 = 들어오는 브랜치」 로 읽으면 둘 다 맞습니다.

푸는 법은 세 단계입니다. ① 남길 내용을 정해 파일을 고칩니다 ② 표시 줄 세 개를 지웁니다 ③ `git add` 하고 commit 합니다.
교재처럼 **둘 다 남깁니다.** VS Code 로 my.txt 를 열면 충돌 위에 버튼이 뜹니다(영어 화면 기준).
Accept Current Change(지금 브랜치 것만) · Accept Incoming Change(들어오는 것만) · **Accept Both Changes(둘 다)** · Compare Changes(비교). 아래 `printf` 줄은 둘 다 남긴 결과를 한 줄로 쓴 것입니다.
```bash
printf '안녕하세요.\n\n저는 git을 학습중에 있습니다.\n\n저는 고양이를 좋아합니다.\n저는 강아지를 좋아합니다.\n' > my.txt
git add my.txt
git commit -m "dog 와 cat 충돌 해결: 둘 다 남김"
git push origin main
git branch -d cat
git push origin -d cat
git log --oneline --graph -4
```
[실제 화면]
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

- `git log --oneline --graph` 는 커밋을 한 줄씩 갈래 그림과 같이 보여 줍니다. dog 와 cat 두 갈래가 맨 위 커밋에서 다시 만납니다.
- 다 끝난 cat 은 [12] 처럼 지웠습니다. GitHub 에서 PR 로 합쳤다면 Delete branch 버튼이 `git push origin -d cat` 을 대신합니다. 내 컴퓨터의 cat 과 옛 기록은 [12] 처럼 `git branch -d cat` · `git fetch -p origin` 으로 지웁니다.
- 충돌을 풀다가 처음으로 되돌리고 싶으면 commit 전에 `git merge --abort` 를 칩니다(`git status` 안내에도 있습니다).

**웹에서 풀 때** (웹 화면 단계): PR 아래 **Resolve conflicts** → 표시를 지우고 내용을 고침 → **Mark as resolved** → **Commit merge** → 그다음은 보통의 Merge pull request 와 같습니다.
- 웹 편집기는 이번처럼 **줄이 겹친 간단한 충돌만** 풉니다. 나머지는 위처럼 로컬에서 풉니다.
- 웹에서 풀면 해결 커밋이 **compare 브랜치(cat)** 에 들어갑니다. 그 브랜치가 규칙으로 보호돼 있으면 새 브랜치를 만들라고 합니다.

## [16] 협력자 삭제

**할 일:** 협력자를 저장소에서 빼는 곳을 확인합니다.

**웹 화면 단계** (A): Settings → Collaborators → 지울 사람 줄의 오른쪽 버튼으로 권한을 뺍니다.

## [17] Fork 실습: 복제하고 clone 하고 PR 보내기

**할 일:** 원본을 Fork 하고, 내 복사본을 clone 해 고친 뒤 원본에 PR 을 보냅니다.

**웹 화면 단계** (B)
1. 원본 저장소(partner-a/team) 화면 오른쪽 위 **Fork** → Create a new fork 화면에서 Owner(내 계정)·Repository name 확인
2. 「Copy the main branch only」 를 켜면 main 브랜치만 복사합니다. **Create fork** 를 누르면 복사본 이름 아래에 「forked from partner-a/team」 이 적힙니다.
3. 원본 주인은 원본 저장소의 Insights → Forks 에서 누가 Fork 했는지 봅니다.

**혼자 연습할 때만** 아래 블록을 칩니다. 위 웹 화면 단계(Fork)를 대신합니다.
```bash
# [연습 무대] B 가 웹에서 Fork 를 누른 것 대신입니다(main 만 복사)
mkdir -p ~/github/partner-b
git clone -q --bare --single-branch -b main https://github.com/partner-a/team.git ~/github/partner-b/team.git
```

B 는 **내 복사본** 을 clone 합니다. 주소의 아이디가 원본 주인이 아니라 **내 아이디** 입니다.
```bash
cd ~/pc-b
git clone https://github.com/partner-b/team.git       # 같은 이름 폴더가 이미 있어 거절됩니다 (실패 예시)
git clone https://github.com/partner-b/team.git my-fork
cd my-fork
git remote -v
echo "포크에서 보내는 인사" > 인사.txt
git status --short
git config --global core.quotepath false
git status --short
git add 인사.txt
git commit -m "fork: 인사 파일 추가"
git push origin main
```
[실제 화면]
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

- 실습 1 에서 받은 `team` 폴더가 이미 있어서 첫 clone 은 거절됩니다. 주소 뒤에 **새 폴더 이름**(`my-fork`)을 붙이면 그 이름으로 받습니다.
- `git remote -v` 로 이 폴더의 origin 이 **내 복사본**(partner-b/team)인 것을 확인합니다.
- 교재 실습은 복사본에 「본인이름.txt」 를 만들어 올립니다. 여기서는 한글 이름 `인사.txt` 로 만들었습니다. `??` 는 git 이 아직 모르는 새 파일이라는 표시입니다.
- 기본 설정에서는 한글 파일 이름이 `"\354\235\270..."` 같은 숫자로 나옵니다. 깨진 게 아니라 글자를 번호로 보여 준 것입니다. `core.quotepath false` 를 한 번 해 두면 한글로 보입니다.

**웹 화면 단계** (B → A)
1. 내 복사본 화면의 **Contribute → Open pull request**
2. 비교 화면: base repository `partner-a/team` · base `main` ← head repository `partner-b/team` · compare `main` → Create pull request
3. 원본에 승인 규칙이 있으면 승인 전까지 `Review required` · `Merging is blocked` 가 뜹니다. A 는 **원본 저장소의 Pull requests 탭** 에서 그 요청을 열어 리뷰하고 merge 합니다.

**혼자 연습할 때만** 아래 블록을 칩니다. 위 웹 화면 단계(PR 만들기부터 merge 까지)를 대신합니다.
```bash
# [연습 무대] A 가 원본 저장소에서 B 의 PR 을 merge 한 것 대신입니다
cd ~/pc-a/team
git fetch -q https://github.com/partner-b/team.git main
git merge -q --no-ff FETCH_HEAD -m "Merge pull request #2 from partner-b/main"
git push -q origin main
```

## [18] 복제 저장소 동기화 (Sync fork)

**할 일:** 원본에 새로 생긴 커밋을 내 복사본으로 받아 옵니다.

PR 이 원본에 합쳐지면 원본에는 「합친 커밋」 이 하나 생깁니다. 내 복사본에는 그게 없습니다. 복사본은 저절로 따라가지 않습니다([9] 비유와 다른 점).

**웹 화면 단계** (B): 내 복사본 화면 → **Sync fork** → **Update branch**. 그다음 내 컴퓨터에서 `git pull origin main`.

같은 일을 명령으로 하면 이렇습니다. 원본을 `upstream` 이라는 이름으로 한 번 등록해 두고, 거기서 받아 합칩니다.
```bash
cd ~/pc-b/my-fork
git remote add upstream https://github.com/partner-a/team.git
git remote -v
git fetch upstream
git checkout main
git merge upstream/main
git push origin main
```
[실제 화면]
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

- `git remote -v` 에 origin(내 복사본)과 upstream(원본)이 같이 보입니다. [9] 의 표 그대로입니다.
- `git fetch upstream` 으로 원본을 받아 오고, `git merge upstream/main` 으로 내 main 에 합치고, `git push origin main` 으로 내 복사본(GitHub)에 올립니다. Sync fork 버튼을 누른 것과 같은 결과가 됩니다.
- 복제 저장소의 PR 에서 충돌이 나면 [15] 와 같은 방법으로 풉니다.

## [19] 정리와 점검표

**할 일:** 명령을 표로 정리하고, 점검표를 하나씩 확인합니다.

| 하고 싶은 일 | 명령 |
|---|---|
| 저장소 받기 | `git clone 주소` (같은 이름 폴더가 있으면 `git clone 주소 새이름`) |
| 브랜치 만들고 옮겨 가기 / 옮겨 가기 | `git checkout -b 이름` / `git checkout 이름` |
| 내 브랜치 올리기 | `git push -u origin 이름` |
| GitHub 의 새 내용 받기 | `git pull origin main` (commit 전에) |
| 브랜치 지우기: 내 컴퓨터 / GitHub / 옛 기록 정리 | `git branch -d 이름` / `git push origin -d 이름` / `git fetch -p origin` |
| 원본(upstream) 따라잡기 | `git fetch upstream` → `git merge upstream/main` → `git push origin main` |

- [ ] `git branch` 로 지금 브랜치를 확인했다(master 면 `git branch -M main`)
- [ ] commit 전에 `git pull origin main` 했다. push 가 거절되면 pull 하고 다시 push 했다
- [ ] PR 은 base ← compare 방향을 확인하고 짝에게 승인을 받았다. 끝나면 내 컴퓨터 main 으로 가서 pull 했다
- [ ] 충돌 표시 세 줄(`<<<<<<<` · `=======` · `>>>>>>>`)을 다 지우고 add·commit 했다
- [ ] 명령은 교재 PDF 에서 복사하지 않고 직접 쳤다
- [ ] Fork 에서 origin 은 내 복사본, upstream 은 원본이다

push 가 거절돼도 내 커밋은 사라지지 않습니다. 내 컴퓨터에 그대로 있으니, pull 로 합친 뒤 다시 push 하면 됩니다([7]).
