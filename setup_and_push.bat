@echo off
echo ============================================
echo  Setting up git for ml-stock-forecasting
echo ============================================
echo.

cd /d "%~dp0"

echo Step 1: Removing broken .git folder...
rmdir /s /q .git 2>nul

echo Step 2: Initialising fresh git repo...
git init -b main
git config user.email "savitapanwar0428@gmail.com"
git config user.name "Shivi0428"

echo Step 3: Adding all files...
git add .
git commit -m "Initial commit: Prophet + Dash stock price forecasting dashboard"

echo Step 4: Setting remote to ml-stock-forecasting...
git remote add origin https://github.com/Shivi0428/ml-stock-forecasting.git

echo.
echo ============================================
echo  Ready to push!
echo  Make sure you have created the repo at:
echo  https://github.com/new  (name: ml-stock-forecasting)
echo ============================================
echo.
echo Running: git push -u origin main
echo (You will be asked for your GitHub username
echo  and a Personal Access Token as password)
echo.
git push -u origin main

echo.
pause
