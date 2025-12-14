# Heroku Deployment Guide - Stock Storm View

## ✅ Pre-Deployment Checklist

- ✅ Application tested locally and working
- ✅ Yahoo Finance integration verified (yfinance 0.2.66)
- ✅ Finviz integration verified (83 metrics)
- ✅ Caching system verified
- ✅ Git repository initialized
- ✅ All files committed to git
- ✅ requirements.txt updated with working versions

## 🚀 Deployment Steps

### Step 1: Login to Heroku

```bash
heroku login -i
```

**Enter your credentials when prompted:**
- Email: harish.dasika@gmail.com
- Password: [Your Heroku password or API token]

### Step 2: Create Heroku App

```bash
heroku create stock-storm-view
```

**Or use a custom name:**
```bash
heroku create your-custom-name
```

**Note:** App name must be unique across all Heroku. If taken, try:
- `stock-storm-view-2024`
- `stock-market-dashboard-harish`
- `finance-dashboard-xyz`

### Step 3: Configure Environment Variables (Optional)

```bash
# Set cache TTL to 15 minutes (default)
heroku config:set CACHE_TTL_SECONDS=900

# Or set to 30 minutes for less API calls
heroku config:set CACHE_TTL_SECONDS=1800
```

### Step 4: Deploy to Heroku

```bash
# Deploy the main branch
git push heroku main

# If you're on master branch:
# git push heroku master
```

**Expected output:**
```
Enumerating objects: ...
Counting objects: ...
remote: Compressing source files...
remote: Building source:
remote: -----> Building on the Heroku-22 stack
remote: -----> Using buildpack: heroku/python
remote: -----> Python app detected
remote: -----> Installing python-3.11.7
remote: -----> Installing pip 24.x, setuptools 75.x and wheel 0.45.x
remote: -----> Installing SQLite3
remote: -----> Installing requirements with pip
remote:        Collecting dash==2.18.1
remote:        ...
remote: -----> Discovering process types
remote:        Procfile declares types -> web
remote: -----> Compressing...
remote: -----> Launching...
remote:        Released v1
remote:        https://your-app-name.herokuapp.com/ deployed to Heroku
```

### Step 5: Scale Web Dyno

```bash
heroku ps:scale web=1
```

**Expected output:**
```
Scaling dynos... done, now running web at 1:Free
```

### Step 6: Open Your App

```bash
heroku open
```

**This will open your browser to:**
```
https://your-app-name.herokuapp.com
```

### Step 7: Monitor Logs

```bash
heroku logs --tail
```

**Expected logs:**
```
2025-12-14T22:30:00.000000+00:00 app[web.1]: INFO - Starting Stock Storm View on port 8050
2025-12-14T22:30:00.000000+00:00 app[web.1]: Dash is running on http://0.0.0.0:8050/
2025-12-14T22:30:01.000000+00:00 heroku[web.1]: State changed from starting to up
```

---

## 🔍 Verification Steps

### 1. Check App Status

```bash
heroku ps
```

**Expected:**
```
=== web (Free): gunicorn app:server --preload --timeout 120 (1)
web.1: up 2025/12/14 14:30:00 -0800 (~ 1m ago)
```

### 2. Check Config Vars

```bash
heroku config
```

**Expected:**
```
=== your-app-name Config Vars
CACHE_TTL_SECONDS: 900
```

### 3. Test the App

Open the app URL and verify:
- ✅ Dashboard loads
- ✅ Default ticker (SPY) shows data
- ✅ Yahoo Finance chart displays
- ✅ Finviz snapshot displays
- ✅ Quick select buttons work
- ✅ Manual ticker input works

---

## 🐛 Troubleshooting

### Issue: "App name is already taken"

**Solution:**
```bash
heroku create stock-storm-view-$(date +%s)
# This creates a unique name with timestamp
```

### Issue: "No web processes running"

**Solution:**
```bash
heroku ps:scale web=1
```

### Issue: "Application Error" in browser

**Check logs:**
```bash
heroku logs --tail
```

**Common fixes:**
```bash
# Restart the app
heroku restart

# Check buildpack
heroku buildpacks
# Should show: heroku/python

# Verify Procfile
cat Procfile
# Should show: web: gunicorn app:server --preload --timeout 120
```

### Issue: "Push rejected, no Cedar-supported app detected"

**Solution:**
```bash
# Ensure requirements.txt exists
ls -la requirements.txt

# Ensure runtime.txt exists
ls -la runtime.txt

# Re-add and commit
git add requirements.txt runtime.txt
git commit -m "Add Python files"
git push heroku main
```

### Issue: Slow first load

**Expected behavior:**
- First load after deployment takes 10-30 seconds
- Heroku free dynos sleep after 30 min of inactivity
- Subsequent loads are faster

**Solution (if needed):**
```bash
# Keep dyno awake with external monitoring (optional)
# Use services like UptimeRobot (free tier available)
```

---

## 📊 Post-Deployment Monitoring

### View Recent Logs

```bash
heroku logs -n 100
```

### Monitor Real-Time Logs

```bash
heroku logs --tail
```

### Check Dyno Metrics

```bash
heroku ps
```

### View App Info

```bash
heroku info
```

---

## 🔧 Updating the App

### After making code changes:

```bash
# 1. Commit changes
git add .
git commit -m "Description of changes"

# 2. Deploy
git push heroku main

# 3. Monitor deployment
heroku logs --tail
```

---

## 💰 Cost Breakdown

**Heroku Basic (Free Tier):**
- ✅ 1 web dyno (free)
- ✅ 512 MB RAM
- ✅ Sleeps after 30 min inactivity
- ✅ 550 dyno hours/month (free)
- ✅ No credit card required

**Total Monthly Cost: $0**

---

## 🎯 Quick Command Reference

```bash
# Login
heroku login -i

# Create app
heroku create your-app-name

# Deploy
git push heroku main

# Scale
heroku ps:scale web=1

# Open app
heroku open

# Logs
heroku logs --tail

# Restart
heroku restart

# Config
heroku config:set KEY=value

# Status
heroku ps

# Info
heroku info
```

---

## ✅ Success Criteria

Your deployment is successful when:

1. ✅ `heroku open` loads the dashboard
2. ✅ Yahoo Finance chart shows data for SPY
3. ✅ Finviz snapshot shows metrics
4. ✅ Quick select buttons work
5. ✅ Manual ticker input works
6. ✅ Cache status badges display
7. ✅ No errors in `heroku logs --tail`

---

## 🔗 Useful Links

- **Heroku Dashboard:** https://dashboard.heroku.com/apps
- **Heroku CLI Docs:** https://devcenter.heroku.com/articles/heroku-cli
- **Python on Heroku:** https://devcenter.heroku.com/articles/python-support
- **Buildpack:** https://github.com/heroku/heroku-buildpack-python

---

## 📝 Next Steps After Deployment

1. **Share your app URL** with others
2. **Monitor usage** via Heroku dashboard
3. **Add custom domain** (optional, requires paid plan)
4. **Set up monitoring** with UptimeRobot (free)
5. **Consider upgrading** to Hobby tier if needed ($7/month for no sleep)

---

**Your app will be live at:** `https://your-app-name.herokuapp.com`

Good luck with your deployment! 🚀
