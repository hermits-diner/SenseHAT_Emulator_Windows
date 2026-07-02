# GitHub에 올리기

`.gitignore`는 준비되어 있습니다(임시파일·생성파일 자동 제외).
아래 두 방법 중 편한 것을 사용하세요.

## 방법 1 — GitHub Desktop (권장, 클릭만으로)

1. github.com 로그인 → 우측 상단 **+** → **New repository**
   - 이름 예: `sensehat-emulator-windows` → Create
2. GitHub Desktop 실행 → **File > Add local repository**
   → 이 폴더(`SenseHAT_Emulator_Windows`) 선택
   → "create a repository" 안내가 나오면 그대로 생성
3. 왼쪽 아래 Summary에 `첫 업로드: 에뮬레이터 + 예제 32종` 입력
   → **Commit to main** → 상단 **Publish repository**

## 방법 2 — 명령줄 (cmd 또는 PowerShell)

폴더에서 아래를 순서대로 실행합니다.
(1번에서 만든 저장소 주소로 `<주소>` 부분을 바꾸세요)

```
cd SenseHAT_Emulator_Windows
git init
git add .
git commit -m "첫 업로드: 에뮬레이터 + 예제 32종 + 특강 자료"
git branch -M main
git remote add origin https://github.com/<계정명>/sensehat-emulator-windows.git
git push -u origin main
```

## 참고

- README.md가 저장소 첫 화면에 그대로 표시되므로 별도 작업이 필요 없습니다.
- 이후 예제가 추가될 때마다: GitHub Desktop에서 Commit→Push,
  또는 `git add . && git commit -m "메시지" && git push`
- 학생 배포 팁: 저장소의 **Code > Download ZIP** 주소를 알려주면
  학생들이 git 없이도 최신 버전을 받을 수 있습니다.
- 라이선스를 추가하려면 저장소 페이지에서 Add file > Create new file →
  `LICENSE` → Choose a license template (교육 자료는 MIT 권장).
