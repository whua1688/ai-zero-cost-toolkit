@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=C:\SharkAgent\.venv\Scripts\python.exe
if not exist "%PY%" set PY=python
echo ============================================================
echo  一键短视频素材生成  ( story.txt -^> 配音 + 字幕 + 分镜提示词 )
echo ============================================================
"%PY%" -X utf8 make.py
echo.
echo 按任意键关闭...
pause >nul
