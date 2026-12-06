@echo off
cd /d "%~dp0"
node --test tests/v40.test.mjs tests/v45-gear.test.mjs tests/v50.test.mjs tests/v51.test.mjs
pause
