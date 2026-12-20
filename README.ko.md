<p align="center"><img src="assets/hero.ko.png" alt="새 PC로 옮겨도 쓰던 환경이 하나도 빠지지 않게. 시뮬레이션 새 PC에서 심어 둔 문제 6,014개 중 6,014개를 잡았어요." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-338ced?style=flat-square" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/tests-13_passing-00a888?style=flat-square" alt="테스트 13개 통과">
  <img src="https://img.shields.io/badge/dependencies-none-e76624?style=flat-square" alt="의존성 없음">
</p>

<h1 align="center">🧳 "새 PC"에서 심어 둔 빈틈<br>6,014개 중 6,014개를 잡았어요.</h1>

<h3 align="center">pc-migrate-kit은 Windows PC를 목록(매니페스트)으로 적어 두고(앱, Python, 가상환경, PATH, 예약 작업, 폴더 연결), 새 PC를 항목별로 점검해요.<br>파이썬 파일 하나, 설치할 것 없음, 비밀은 절대 복사하지 않아요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 100%</h2><b>심어 둔 문제 6,014개를 모두 잡음</b><br><sub>시뮬레이션 새 PC 200대, 정상 항목 17,786개에서 오탐 0건</sub></td>
<td align="center" width="33%"><h2>⏱️ 2.5초</h2><b>실제 PC 목록 만들기</b><br><sub>항목 81개, 3회 중앙값 (winget 단계는 뺐어요, 한계 참고)</sub></td>
<td align="center" width="33%"><h2>🔒 0 / 8</h2><b>목록에 새어 나온 가짜 비밀</b><br><sub>환경 변수, .env, SSH 키, 쿠키, 작업 인자 등에 심었어요</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#-용어-풀이">📖 용어 풀이</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="항목별 잡기 결과, 속도, 비밀 유출 검사" width="100%"></p>

## 🌱 처음이라면

새 Windows PC로 옮길 때 어려운 건 파일이 아니에요. 설정해 둔 걸 잊어버린 작은 것들이에요. 어떤 앱을 깔았는지, Python은 몇 버전인지, 프로젝트마다 따로 둔 Python 환경은 어디 있는지, PATH에 추가한 폴더, 매일 밤 도는 작업, 바로가기 폴더 같은 것들요. 빠뜨린 건 몇 주 뒤 뭔가 고장 나고 나서야 알게 돼요. 이 도구는 옛 PC를 읽기만 해서 작은 텍스트 파일 하나로 저장해 둬요. 새 PC에서는 짐 싸기 목록처럼 항목을 하나씩 확인해요. **PASS**는 있다는 뜻, **FAIL**은 없다는 뜻이고, FAIL마다 고치는 명령도 같이 보여 줘요. 개발자가 아니어도 새 PC를 세팅하는 누구나 쓸 수 있어요. 대표 숫자 **6,014개 중 6,014개**는, 일부러 항목을 지우거나 망가뜨린 가짜 새 PC 200대에서 하나도 놓치지 않았고 멀쩡한 항목을 잘못 지적한 적도 없다는 뜻이에요. 가짜 PC는 시뮬레이션이고, 속도와 비밀 숫자는 실제 실행 결과예요.

> [!IMPORTANT]
> **비밀은 절대 복사하지 않아요.** API 키, 비밀번호, 토큰, 쿠키, `.env` 파일, 브라우저 프로필, SSH 키, 자격 증명 저장소를 옮기지 않아요. 열어 보지도 않아요. 새 PC에서 다시 로그인하면 돼요. 정확히 무엇을 읽는지는 [한계](#%EF%B8%8F-한계)를 보세요.

<p align="center"><img src="assets/flow.ko.gif" alt="옛 PC를 읽고, manifest.json을 만들고, 새 PC를 항목별로 점검해요" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="전: 기억으로 적은 빈 점검표. 후: 항목마다 PASS/FAIL과 해결 명령이 나오는 점검기의 실제 출력." width="100%"></p>

왼쪽은 보통 기억에 의존해 적는 점검표예요. 오른쪽은 빈틈을 심은 가짜 새 PC에서 `python pcmigrate.py check`가 실제로 출력한 결과예요(출력 자체는 영어). `python analysis/make_demo.py`와 `python assets/src/render.py --ko`로 다시 만들 수 있어요.

## 🤔 왜 만들었나

PC를 옮길 때는 머릿속 목록에 의존하게 되고 "그거 어디 있었지?"가 반복돼요. 디스크를 통째로 복사하면 비밀번호와 오래된 찌꺼기까지 따라와요. 이 도구는 아무것도 복사하지 않아요. *무엇이 있었는지*만 적어 두고, 점검기가 아직 없는 걸 알려 줘요.

| 항목 | 읽는 방법 | 점검기가 확인하는 것 | FAIL일 때 보여 주는 해결책 |
|---|---|---|---|
| 📦 winget 앱 | `winget export`(JSON) | 패키지 id가 설치돼 있는지 | `winget install --id ... -e` |
| 🐍 Python 버전 | `py -0p` | 각 `주.부` 버전이 있는지 | `winget install --id Python.Python.3.12 -e` |
| 🟩 Node.js | `node --version` | 주 버전이 같은지 | `winget install --id OpenJS.NodeJS -e` |
| 🧪 가상환경 | `pyvenv.cfg`가 있는 폴더 | 폴더 존재, 같은 Python, 같은 패키지 | `py -3.12 -m venv ...`, `pip install ...` |
| 🛤️ PATH | 사용자 PATH 변수 | 각 폴더가 PATH에 있고 실제로 존재하는지 | 추가하는 방법 |
| ⏰ 예약 작업 | `schtasks /query` | 작업 이름이 있는지 (Microsoft 기본 작업은 제외) | 작업 스케줄러에서 다시 만들기 |
| 🔗 폴더 연결(junction) | 폴더 훑기 | 연결이 있고 같은 대상을 가리키는지 | `mklink /J ...` |
| 🏷️ 환경 변수 이름 (선택) | `--env-names` | 변수가 설정돼 있는지 (값은 저장 안 함) | `setx 이름 <값>` |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="목록 만들기, 점검, 테스트의 실제 출력" width="88%"></p>

Python 3.12 이상만 있으면 돼요. 따로 설치할 것은 없어요(표준 라이브러리만 써요).

```sh
git clone https://github.com/Cray5TP/pc-migrate-kit
cd pc-migrate-kit

# 1) 옛 PC에서: 읽기만 하는 스캔, 파일 하나가 만들어져요
python pcmigrate.py inventory -o manifest.json

# 2) manifest.json을 새 PC로 옮기고(비밀이 없어요, 아래 참고) 실행해요
python pcmigrate.py check manifest.json --md checklist.md
```

내 PC를 건드리지 않고 가짜 데모 파일로 먼저 해 볼 수 있어요.

```sh
python pcmigrate.py check examples/demo-manifest.json --against examples/demo-new-pc.json
```

옵션: `--root 폴더`(가상환경·폴더 연결을 찾을 곳, 기본은 사용자 폴더), `--depth N`(기본 3), `--skip winget,tasks,...`, `--env-names`, `--remap 옛=새`(폴더가 옮겨졌을 때), `--json`. 하나라도 실패하면 종료 코드가 1이라 스크립트에서도 쓸 수 있어요.

## 📊 결과

2026-12-16, Windows 11 PC 한 대, Python 3.12에서 `python analysis/measure.py`로 쟀어요. 원본 숫자는 [analysis/results.json](analysis/results.json)에 있어요.

- **잡기 테스트 (시뮬레이션).** 가짜 119개 항목 목록을 "새 PC"로 바꾸면서 약 25%를 지우거나 망가뜨렸어요(없는 앱, 틀린 junction 대상, 패키지가 빠진 가상환경 등). 이런 PC 200대에서 **심은 문제 6,014개 중 6,014개를 잡았고**, 정상 항목 17,786개에서 **오탐은 0건**이에요.
- **속도 (실제 PC, 읽기 전용).** 목록 만들기 **2.0~2.7초**(중앙값 2.5초, 항목 81개). 다시 스캔하는 실시간 점검은 4.9초였고, 방금 만든 목록과 81/81 통과했어요. 그중 약 4.6초는 Windows가 예약 작업을 알려 주는 시간이에요. 폴더 300개와 패키지 150개짜리 가상환경 12개 훑기는 0.1초, 항목 953개 비교는 7.7밀리초예요.
- **비밀 유출 검사.** 가짜 비밀 8개를 환경 변수 값, `.env` 파일, SSH 키, `credentials.json`, 브라우저 쿠키, 브라우저 로그인 데이터, `pyvenv.cfg` 명령줄, 예약 작업 인자에 심었어요. 목록에 새어 나온 건 **0개**예요.

<table><tr>
<td width="50%"><img src="assets/flow.ko.gif" alt="그림 1 흐름"><br><sub><b>그림 1</b> 세 단계: 스캔, 목록, 점검.</sub></td>
<td width="50%"><img src="assets/results.ko.png" alt="그림 2 결과"><br><sub><b>그림 2</b> 항목 종류별 잡기 결과(시뮬레이션), 속도, 유출 검사.</sub></td>
</tr></table>

**좋은 결과와 나쁜 결과:** 잡기 테스트는 100% 미만이면 점검기가 못 보는 빈틈이 있다는 뜻이고, 오탐이 있으면 FAIL을 믿지 않게 돼요. 속도는 한 번 옮기는 용도라면 몇 초면 충분해요. 유출 검사는 0만 받아들일 수 있는 숫자예요.

## ⚙️ 동작 방식

- **수집.** Windows 기본 도구(`winget export`, `py -0p`, `schtasks`)를 호출하고, 폴더를 한 번 훑으며 `pyvenv.cfg`(Python 환경 표시)와 junction을 찾아요. 경로는 `%USERPROFILE%` 같은 자리표시자로 저장해서 사용자 이름이 달라도 목록이 통해요.
- **비교.** `check`가 새 PC에서 같은 사실을 모아 목록과 항목별로 비교해요. 비교는 데이터를 넣으면 결과 줄이 나오는 단순한 구조라 실제 PC 없이도 테스트돼요.
- **안전장치.** 쓰기 전에 목록에 키나 토큰처럼 보이는 문자열이 있는지 검사해요. 있으면 아무것도 쓰지 않아요.

## 🛠️ 설정

- `--root`로 더 많은 곳을 훑고, `--skip`으로 단계를 빼고, 프로젝트 폴더가 다른 드라이브로 옮겨졌다면 `--remap`을 써요.
- `--md checklist.md`는 인쇄할 수 있는 체크박스 목록을 만들어요.

## ⚠️ 한계

- **정확히 읽는 것:** 패키지 id, 버전 숫자, 폴더 경로, 작업 이름, 그리고 가상환경마다 `pyvenv.cfg`(버전 줄만)와 `*.dist-info` 폴더의 *이름*뿐이에요. 그 밖의 파일은 열지 않아요. `AppData`, `.ssh`, `.aws`, `.gnupg`, `node_modules` 같은 폴더는 건너뛰어요.
- **측정한 실제 PC 실행에서는 winget을 돌리지 않았어요.** winget이 이 저장소 밖에 자체 로그 파일을 남겨서 `--skip winget`으로 쟀어요. winget 해석기는 실제 실행이 아니라 내보내기 형식 견본으로 테스트했어요. `winget export`는 winget 저장소에서 온 패키지만 보여 줘요.
- 잡기 테스트는 **시뮬레이션** PC로 한 거라, 비교 로직이 맞다는 증거일 뿐 모든 Windows 환경을 다룬다는 뜻은 아니에요. 앱 설정, 라이선스, 파일, 드라이버처럼 기록하지 않는 것들도 있어요.
- 예약 작업은 이름으로만 맞춰요. 작업의 프로그램과 인자는 일부러 저장하지 않아요(인자에 토큰이 있을 수 있어서). 작업은 직접 다시 만들어야 해요.
- 가상환경은 패키지가 있는지만 보고, 실행이 되는지는 보지 않아요. 환경 변수 *값*은 저장하지 않으니 다시 설정해야 해요.
- Windows 전용이에요. 실제 PC 시간은 Windows 작업 조회에 따라 달라요(제 실행에서 1.4~8.4초).

## 📖 용어 풀이

- **매니페스트(목록)**: 옛 PC에 무엇이 있었는지 적은 텍스트 파일(JSON) 하나예요. 짐 싸기 목록이라고 생각하면 돼요.
- **인벤토리**: 그 목록을 채우려고 옛 PC를 읽는 일이에요. 보기만 하고 아무것도 바꾸지 않아요.
- **winget**: Windows에 들어 있는 앱 설치 도구예요. 터미널에서 `winget install`을 치면 앱 스토어처럼 앱을 깔아 줘요.
- **Python / Node.js**: 많은 프로그램이 필요로 하는 프로그래밍 언어예요. 여러 버전이 나란히 있을 수 있어요.
- **venv(가상환경)**: 프로젝트마다 따로 쓰는 Python과 추가 패키지를 담은 폴더예요. 프로젝트끼리 서로 방해하지 않게 해 줘요.
- **패키지**: Python에 덧붙이는 부품(예: `requests`)이에요.
- **PATH**: 명령어를 치면 Windows가 프로그램을 찾아보는 폴더 목록이에요. 폴더가 PATH에 없으면 "찾을 수 없음"이라고 나와요.
- **예약 작업**: 정해진 시간에 Windows가 알아서 실행하는 일이에요(예: 매일 밤 백업). 작업 스케줄러에서 볼 수 있어요.
- **junction(폴더 연결)**: 실제로는 다른 폴더를 가리키는 폴더예요. 복사 없이 같은 파일이 두 곳에 보여요.
- **환경 변수**: 프로그램이 읽을 수 있는 이름 붙은 설정(예: `MY_SETTING`)이에요. 비밀이 들어 있는 것도 있어서 이 도구는 이름만 기록해요(그것도 선택).
- **비밀(secret)**: 내가 누구인지 증명하는 비밀번호, 키, 토큰, 쿠키예요. 여기서는 절대 저장하지 않아요.
- **JSON**: 사람도 프로그램도 읽을 수 있는 목록·설정용 단순한 텍스트 형식이에요.
- **시뮬레이션 / 가짜(synthetic)**: 어떤 문제를 심었는지 정확히 알도록 스크립트로 일부러 만든 데이터예요.
- **오탐(false alarm)**: 점검기가 멀쩡한 항목에 FAIL이라고 하는 것이에요.
- **종료 코드**: 프로그램이 끝날 때 돌려주는 숫자예요. 0은 성공, 1은 FAIL이 하나 이상 있다는 뜻이에요.
- **중앙값**: 결과를 줄 세웠을 때 가운데 값이에요. 유난히 느리거나 빠른 한 번에 휘둘리지 않아요.

## ⭐ 도움이 됐다면

저장소에 별을 눌러 다른 사람도 찾게 해 주세요. 내 PC에 있었는데 이 도구가 못 본 것이 있다면 이슈로 알려 주세요.

## 📄 라이선스

MIT
