@echo off
echo ===================================================
echo       Upload to GitHub Repository Helper
echo ===================================================
echo.
echo This script will help you upload the mini-gcs project
echo to your GitHub repository at:
echo https://github.com/nirajkumaryadav/mini-gcs
echo.
echo First, let's clean up any unnecessary files...

REM Run cleanup script if it exists
if exist cleanup.bat (
    call cleanup.bat
) else (
    echo Cleanup script not found, continuing without cleanup...
)

echo.
echo ===================================================
echo Now preparing to upload to GitHub...
echo ===================================================
echo.

REM Check if Git is installed
where git >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Git not found! Please install Git first.
    echo You can download Git from https://git-scm.com/downloads
    pause
    exit /b 1
)

echo Git is installed. Setting up repository...

REM Initialize Git repository if .git doesn't exist
if not exist .git (
    git init
    echo Initialized new Git repository
)

REM Configure Git if needed (optional step - user can skip)
echo.
echo Do you want to configure Git with your name and email? (Y/N)
set /p configure=

if /i "%configure%"=="Y" (
    echo.
    echo Enter your name:
    set /p gitname=
    git config user.name "%gitname%"
    
    echo Enter your email:
    set /p gitemail=
    git config user.email "%gitemail%"
    echo Git configured with your information
)

REM Stage all files
echo.
echo Staging all files...
git add .
echo Files staged successfully

REM Commit changes
echo.
echo Enter a commit message (default: "Update with WebSocket support"):
set commit_message=Update with WebSocket support
set /p custom_message=

if not "%custom_message%"=="" (
    set commit_message=%custom_message%
)

git commit -m "%commit_message%"
echo Changes committed with message: "%commit_message%"

REM Setup remote
echo.
echo Setting up remote repository...
git remote -v | find "origin" >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    git remote add origin https://github.com/nirajkumaryadav/mini-gcs.git
    echo Remote 'origin' added successfully
) else (
    echo Remote 'origin' already exists
)

REM Push to GitHub
echo.
echo Ready to push to GitHub repository. 
echo NOTE: You may be prompted to enter your GitHub credentials.
echo.
echo Choose push option:
echo 1. Normal push (git push -u origin master)
echo 2. Force push (git push -u origin master -f) - WARNING: This will overwrite remote history!
echo.
set /p push_option=Enter option (1 or 2): 

if "%push_option%"=="1" (
    echo Pushing to GitHub (normal)...
    git push -u origin master
) else if "%push_option%"=="2" (
    echo Force pushing to GitHub...
    echo WARNING: This will overwrite any existing content in the repository!
    echo Press Ctrl+C to cancel or any key to continue...
    pause >nul
    git push -u origin master -f
) else (
    echo Invalid option. Defaulting to normal push...
    git push -u origin master
)

echo.
echo ===================================================
echo Process complete! Check above for any errors.
echo.
echo Your code should now be available at:
echo https://github.com/nirajkumaryadav/mini-gcs
echo ===================================================
echo.
pause