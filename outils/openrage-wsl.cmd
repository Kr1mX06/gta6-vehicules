@echo off
rem openrage-cli (binaire Linux) via WSL, sans Docker
rem VIMOD_RAW transmis seulement si defini : vide compte comme actif
set WSLENV=
if defined VIMOD_RAW set WSLENV=VIMOD_RAW
wsl -d Ubuntu-24.04 --cd "%CD%" -e ./bin/openrage-cli %*
