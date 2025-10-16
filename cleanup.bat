@echo off
echo ===================================================
echo             Project Cleanup Script
echo ===================================================
echo.
echo This script will remove extra files and directories
echo that shouldn't be included in your GitHub repository.
echo.
echo WARNING: This will permanently delete files!
echo Press Ctrl+C to cancel if you're unsure.
echo.
pause

echo.
echo Cleaning up Python cache files...
del /s /q *.pyc 2>nul
del /s /q *.pyo 2>nul
del /s /q *.pyd 2>nul
rmdir /s /q __pycache__ 2>nul
rmdir /s /q .pytest_cache 2>nul
rmdir /s /q .coverage 2>nul
rmdir /s /q htmlcov 2>nul

echo.
echo Cleaning up logs and temporary files...
del /s /q *.log 2>nul
del /s /q *.tmp 2>nul

echo.
echo Cleaning up build artifacts...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
rmdir /s /q *.egg-info 2>nul

echo.
echo Checking for large files (>10MB) that might not be suitable for GitHub...
for /r %%F in (*) do (
    set "size=%%~zF"
    if !size! gtr 10485760 (
        echo LARGE FILE FOUND: %%F
        echo Size: !size! bytes
        echo.
    )
)

echo.
echo ===================================================
echo Cleanup complete!
echo.
echo Remember that .venv, node_modules, and other directories
echo listed in .gitignore will not be uploaded to GitHub.
echo ===================================================
pause