@echo off
title Student Performance Analysis System

cd /d "%~dp0"

python student_analysis.py

echo.
echo =====================================
echo       PROGRAM EXECUTION FINISHED
echo =====================================
pause
