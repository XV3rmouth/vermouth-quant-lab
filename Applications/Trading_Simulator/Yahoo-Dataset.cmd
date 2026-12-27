@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "ROOT=%LOCALAPPDATA%\Dune\Yahoo"
if not exist "%ROOT%" mkdir "%ROOT%" || goto failed
set "PY=%ROOT%\builder-env\Scripts\python.exe"
if not exist "%PY%" (
  py -3.12 -m venv "%ROOT%\builder-env" || python -m venv "%ROOT%\builder-env" || goto failed
)
"%PY%" -c "import sys,tkinter; assert sys.version_info >= (3,11)" || goto failed
"%PY%" -c "import yfinance as yf, exchange_calendars as xc, pandas as pd; assert yf.__version__=='1.9.0' and xc.__version__=='4.11.3' and pd.__version__=='2.3.3'" 2>nul
if errorlevel 1 (
  echo Installing optional local Yahoo dataset tools.
  "%PY%" -m pip install --disable-pip-version-check yfinance==1.9.0 exchange_calendars==4.11.3 pandas==2.3.3 || goto failed
)
"%PY%" -X utf8 "%~dp0yahoo_builder.py" %* || goto failed
exit /b 0
:failed
echo Yahoo preparation incomplete. See README.md and local run reports.
pause
exit /b 1
