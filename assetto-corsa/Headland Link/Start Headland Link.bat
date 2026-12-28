@echo off
title Headland Link
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0headland-link.ps1"
if errorlevel 1 pause
