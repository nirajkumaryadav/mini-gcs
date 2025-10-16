@echo off
echo This script will remove node_modules from Git tracking without deleting your files.
echo It will make your repository much smaller for future pushes.
echo.
pause
echo.

cd "%~dp0"
git rm -r --cached frontend/node_modules
echo node_modules directory removed from Git tracking but kept on filesystem.
echo.
git commit -m "Remove node_modules from Git tracking"
echo.
echo Next steps:
echo 1. Push to GitHub with: git push -u origin master
echo 2. This will now be much faster since node_modules is no longer included.
echo.
pause