@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"
echo ==============================================================
echo  건담 브레이커 2 PS Vita 한글패치 @VER@ [@ED@]
echo ==============================================================
echo.
echo  이 폴더에 다음을 함께 두세요.
echo   - xdelta3.exe (또는 xdelta.exe)
echo   - app\PCSG00412      복호화된 게임 폴더
echo   - patch\PCSG00412    복호화된 업데이트 폴더 (app에 이미 합쳤다면 없어도 됩니다)
echo  결과는 @OUT@, 선택_sce_sys 폴더에 만들어집니다.
echo.
set "XD="
for %%X in (xdelta3.exe xdelta.exe) do if not defined XD if exist "%%X" set "XD=%CD%\%%X"
if not defined XD (echo [오류] xdelta3.exe 가 없습니다. 이 폴더에 넣어 주세요. & goto :end)
if not exist "app\PCSG00412" (echo [오류] app\PCSG00412 폴더가 없습니다. & goto :end)
set FAIL=0
set DONE=0
set SKIP=0
for /f "usebackq tokens=1-4 delims=|" %%A in ("list.txt") do call :one "%%A" "%%B" %%C "%%D"
echo.
echo 완료 !DONE!개, 건너뜀 !SKIP!개, 실패 !FAIL!개
if "!FAIL!"=="0" (
@PSVita@  echo   - rePatch 폴더를 실기의 ux0: 에 복사하세요. ^(rePatch reDux0 플러그인 필요^)
@Vita3K@  echo   - Vita3K_app\PCSG00412 안의 내용을 Vita3K의 ux0\app\PCSG00412 에 덮어쓰세요.
) else (
  echo [실패] 위 오류를 확인하세요. 원본은 바뀌지 않았습니다.
)
:end
echo.
pause
exit /b

:one
set "S="
set "S=app\PCSG00412\%~4"
if exist "patch\PCSG00412\%~4" set "S=patch\PCSG00412\%~4"
set "O=@OUT@\PCSG00412\%~2"
if "%~1"=="sys" set "O=선택_sce_sys\PCSG00412\%~2"
if not exist "!S!" (
  if "%~1"=="app" (echo [오류] !S! 가 없습니다. & set /a FAIL+=1) else (set /a SKIP+=1)
  exit /b
)
set "H="
for /f "skip=1 delims=" %%h in ('certutil -hashfile "!S!" MD5') do if not defined H set "H=%%h"
set "H=!H: =!"
if /i not "!H!"=="%3" (echo [오류] !S! MD5가 다릅니다: !H! ^(필요: %3^) & set /a FAIL+=1 & exit /b)
for %%D in ("!O!") do if not exist "%%~dpD" mkdir "%%~dpD"
"%XD%" -d -f -s "!S!" "delta\%~1\%~2.xdelta" "!O!"
if errorlevel 1 (echo [오류] !S! 패치 실패 & set /a FAIL+=1 & exit /b)
set /a DONE+=1
echo [완료] !O!
exit /b
