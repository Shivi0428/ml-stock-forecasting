# How to push this project to GitHub

## Step 1 — Create the repo on GitHub (30 seconds)

1. Go to https://github.com/new
2. Repository name: **ml-stock-forecasting**
3. Description: *Stock price forecasting dashboard using Prophet + Dash*
4. Set to **Public**
5. **Do NOT tick** "Add README", "Add .gitignore", or "Choose a licence" (the files are already here)
6. Click **Create repository**

---

## Step 2 — Open a terminal in this folder

On Windows:
- Open **File Explorer** → navigate to `Desktop > SAVITA > Job CV > ml-stock-forecasting`
- In the address bar, type `cmd` and press **Enter**
- A Command Prompt opens already in this folder

---

## Step 3 — Run these commands (copy-paste one at a time)

```bash
git init -b main
git config user.email "savitapanwar0428@gmail.com"
git config user.name "Shivi0428"
git add .
git commit -m "Initial commit: Prophet + Dash stock price forecasting dashboard"
git remote add origin https://github.com/Shivi0428/ml-stock-forecasting.git
git push -u origin main
```

GitHub will ask for your **username** and a **password** — use a **Personal Access Token** (not your account password):
- GitHub → Settings → Developer Settings → Personal access tokens → Tokens (classic)
- Generate new token → tick **repo** scope → copy the token
- Paste it as the password when prompted

---

## After pushing

Your repo will be live at:  
👉 **https://github.com/Shivi0428/ml-stock-forecasting**

Your CV and UCL application can reference:  
*"ML Forecasting Application: time series forecasting using Prophet and Dash,  
trained on live market data — https://github.com/Shivi0428/ml-stock-forecasting"*
