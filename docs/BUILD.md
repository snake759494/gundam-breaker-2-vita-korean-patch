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
| `tools/mkv3k.py` | 실기용 006 묶음에 고친 셰이더 2개를 더해 Vita3K용 006 묶음을 만듦 |
| `tools/gxpfix.py`, `tools/dxtfix.py`, `tools/usse.py`, `tools/gxpscan.py` | Vita3K용 셰이더 고치기와 셰이더 읽기 |
| `tools/pack.py` | 실기용과 Vita3K용 꾸러미를 함께 만들고 xdelta를 되돌려 맞춰 봄 |

## 두 가지 버전

배포판은 언제나 실기용(PSVita)과 Vita3K용 두 벌입니다. 만드는 순서는 `build.py` → `mkv3k.py` → `pack.py`이고, `pack.py` 한 번에 두 벌이 나옵니다. 둘의 차이는 `masterPSP2/GxArchivedFile006.dat` 하나이며, Vita3K용에는 아래 셰이더 2개가 더 들어 있습니다.

### 1. 행거의 어두운 회갈색
- 셰이더: `texCombineColor` (묶음 키 `a0b392df_cd5c6610`)
- 도색용 그림 16장을 texture buffer로 넘기는데, Vita3K는 셰이더의 대응표(`texture_buffer_dependent_sampler`)를 보지 않고 버퍼 자리 번호를 그대로 텍스처 번호로 씁니다. 자리와 번호가 다른 14장이 뒤바뀌어, 색 대신 녹·때 그림이 곱해집니다.
- 텍스처 번호를 자리 순서와 같게 다시 매기고 대응표도 함께 고쳤습니다.

### 2. 전투의 청록 얼룩
- 셰이더: 도색 결과를 DXT로 압축하는 단계 (묶음 키 `a0b392df_664f95b0`)
- Vita3K는 임시 레지스터를 r0~r79의 80개만 만듭니다(`REG_TEMP_COUNT`). 이 셰이더는 r80~r82에 블록의 최소 색을 두므로 최소 빨강이 0이 되고, 압축된 색에서 빨강이 빠집니다.
- 레지스터 번호만 80개 안쪽의 빈자리로 옮겼습니다. 명령의 수와 순서는 같습니다. 무작위 블록 797개로 원래 셰이더와 같은 결과가 나오는 것을 확인했습니다.

두 문제 모두 Vita3K 4773판과 4790판에서 확인했습니다. 고친 셰이더는 실기에서 시험하지 않았으므로 실기용에는 넣지 않습니다.
