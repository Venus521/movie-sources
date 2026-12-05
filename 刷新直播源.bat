@echo off
title 刷新直播源
cd /d "C:\Users\Venus\WorkBuddy\2026-10-29-12-42-59\movie-conf"
set PYTHONIOENCODING=utf-8

set PY=
where python >nul 2>nul && set PY=python
if not defined PY (where py >nul 2>nul && set PY=py -3)
if not defined PY set PY=C:\Users\Venus\.workbuddy\binaries\python\envs\default\Scripts\python.exe

echo ============================================
echo  正在测活全部直播源，约 3-6 分钟...
echo  测完会自动重建并推送，App 里地址不用改
echo ============================================
%PY% refresh_live_all_local.py --push

echo.
echo 完成。按任意键关闭。
pause >nul
