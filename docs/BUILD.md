# 제작 방법

이 저장소의 소스는 패치를 어떻게 만들었는지 보여 주기 위한 것입니다. 일본어 원문이 들어 있는 대조표는 공개하지 않으므로, 저장소만으로 완성 파일을 그대로 다시 만들 수는 없습니다. 패치를 적용하려는 분은 릴리즈의 xdelta를 쓰면 됩니다.

## 준비물
- Python 3.10 이상, NumPy, Pillow, OpenCV
- 나눔스퀘어 네오 Bd·EB·Hv (작업 폴더의 상위 폴더에 둠)
- 일본판 PCSG00412의 복호화된 원본

## 구조
| 도구 | 하는 일 |
| --- | --- |
| `tools/gdat.py`, `tools/tdt.py`, `tools/view.py` | `GxArchivedFile*.dat` 묶음과 글 표(2dt) 읽기·다시 싸기 |
| `tools/mkfont.py` | 게임 글꼴의 2수준 한자 자리에 한글을 넣어 글꼴을 다시 만듦 |
| `tools/build.py` | `text/ko`의 번역과 글꼴·그림을 새 묶음 `GxArchivedFile006.dat`로 만듦 |
| `tools/eb.py` | 실행 파일이 006 묶음을 가장 먼저 읽게 하고 실행 파일 속 글을 바꿈 |
| `tools/draw.py`, `tools/mktex.py`, `tools/un.py`, `tools/how.py`, `tools/title.py` | 단추·이름표·알림·도움말 삽화·로고의 글자를 원본 자리에 다시 그림 |
| `tools/usm.py`, `tools/mvsub.py` | USM 동영상의 자막(@SBT)을 바꿈 |
| `tools/m1v.py`, `tools/mvplate.py` | 영상에 박힌 이름표를 바꿈. 영상을 다시 압축하지 않고 MPEG-1 조각에서 이름표가 있는 칸만 갈아 끼움 |
| `tools/man.py` | 전자 설명서 그림 |
| `tools/pack.py` | 배포 꾸러미를 만들고 xdelta를 되돌려 맞춰 봄 |
