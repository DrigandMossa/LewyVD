@echo off
REM Fallback launcher. Only needed if double-clicking LewyVD.pyw does nothing.
setlocal
cd /d "%~dp0"

where pythonw >nul 2>nul && (start "" pythonw "%~dp0LewyVD.pyw" & goto :eof)
where py      >nul 2>nul && (start "" py -3 "%~dp0lewy_vector_designer.py" & goto :eof)
where python  >nul 2>nul && (start "" python "%~dp0lewy_vector_designer.py" & goto :eof)

echo Python was not found on this PC.
echo.
echo Get it from https://www.python.org/downloads/
echo IMPORTANT: tick "Add python.exe to PATH" on the first installer screen.
echo Then double-click LewyVD.pyw again.
echo.
pause
