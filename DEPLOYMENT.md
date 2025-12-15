# 🚀 Deployment Guide

## Prerequisites

- Git installed
- Heroku CLI installed ([download](https://devcenter.heroku.com/articles/heroku-cli))
- GitLab account (if using GitLab)
- Heroku account

---

## 📦 Step 1: Prepare Repository

### Check Git Status
```bash
cd /home/harish/Work/personal/stock_storm_view
git status
```

### Add All Files
```bash
git add .
git commit -m "Prepare for deployment: Clean repo with Stock Magic feature"
```

---

## 🦊 Step 2: Push to GitLab

### Option A: New Repository

```bash
# Create new repo on GitLab first, then:
git remote add origin https://gitlab.com/YOUR_USERNAME/stock-storm-view.git
git branch -M main
git push -u origin main
```

### Option B: Existing Repository

```bash
# If you already have a GitLab remote
git push origin main
```

### Verify
Visit your GitLab repository to confirm files are uploaded.

---

## 🟣 Step 3: Deploy to Heroku

### Login to Heroku
```bash
heroku login
```

### Create Heroku App
```bash
# Create new app (choose a unique name)
heroku create stock-storm-view

# Or use auto-generated name
heroku create
```

### Add Buildpack (if needed)
```bash
heroku buildpacks:set heroku/python
```

### Deploy
```bash
git push heroku main
```

### Wait for Build
The build process will:
1. Detect Python app
2. Install dependencies from `requirements.txt`
3. Use Python version from `runtime.txt`
4. Start app with `Procfile` command

### Open App
```bash
heroku open
```

---

## ⚙️ Step 4: Configure Heroku (Optional)

### Set Dyno Type
```bash
# Use hobby dyno (free tier)
heroku ps:scale web=1

# Or upgrade to basic ($7/month)
heroku ps:type basic
```

### View Logs
```bash
heroku logs --tail
```

### Restart App
```bash
heroku restart
```

---

## 🔍 Step 5: Verify Deployment

### Check All Pages Work

1. **Dashboard**: `https://your-app.herokuapp.com/`
2. **52 Week Highs**: `https://your-app.herokuapp.com/sector-highs`
3. **Stock Magic**: `https://your-app.herokuapp.com/stock-magic`

### Test Features

- ✅ Charts load
- ✅ Data fetches from Yahoo Finance
- ✅ Downloads work (JSON/HTML)
- ✅ Filters work
- ✅ Navigation works

---

## 🐛 Troubleshooting

### Build Fails

**Check logs:**
```bash
heroku logs --tail
```

**Common issues:**
- Missing dependency in `requirements.txt`
- Wrong Python version in `runtime.txt`
- Syntax errors in code

### App Crashes

**Check dyno status:**
```bash
heroku ps
```

**Restart:**
```bash
heroku restart
```

### Slow Performance

**Upgrade dyno:**
```bash
heroku ps:type basic
```

**Check memory:**
```bash
heroku logs --tail | grep "Memory"
```

### Data Not Loading

**Check if Yahoo Finance is accessible:**
- Some regions may block Yahoo Finance
- Try using a VPN

**Check cache:**
- First load is always slow (fetching 503 stocks)
- Subsequent loads should be fast (cached)

---

## 🔄 Updating Your App

### After Making Changes

```bash
# Commit changes
git add .
git commit -m "Your update message"

# Push to GitLab
git push origin main

# Deploy to Heroku
git push heroku main
```

### Update Stock Picks

```bash
# Run locally
python3 parse_momentum_sheet.py

# Commit updated CSV
git add data/stock_picks.csv
git commit -m "Update stock picks"
git push heroku main
```

---

## 📊 Monitoring

### View App Metrics
```bash
heroku addons:create papertrail
heroku addons:open papertrail
```

### Check Dyno Hours (Free Tier)
```bash
heroku ps -a your-app-name
```

### Database Usage (if added later)
```bash
heroku pg:info
```

---

## 💰 Cost Breakdown

### Free Tier
- **Dyno Hours**: 550 hours/month (enough for 1 app)
- **Limitations**: Sleeps after 30 min inactivity
- **Cost**: $0

### Hobby Tier ($7/month)
- **Dyno Hours**: Always on
- **No sleep**: Instant response
- **Cost**: $7/month

### Basic Tier ($25/month)
- **Better performance**: More memory/CPU
- **Metrics**: Built-in monitoring
- **Cost**: $25/month

---

## 🎯 Production Checklist

Before going live:

- [ ] Test all pages locally
- [ ] Update stock picks data
- [ ] Verify all charts work
- [ ] Test downloads (JSON/HTML)
- [ ] Check mobile responsiveness
- [ ] Review error handling
- [ ] Set up monitoring (Papertrail)
- [ ] Configure custom domain (optional)
- [ ] Set up SSL (automatic on Heroku)
- [ ] Add analytics (optional)

---

## 🔐 Security Notes

### No Secrets Required
- All data sources are public (Yahoo Finance, Finviz, Google Sheets)
- No API keys needed
- No environment variables required

### Best Practices
- Keep dependencies updated
- Monitor logs for errors
- Use HTTPS (automatic on Heroku)

---

## 📱 Custom Domain (Optional)

### Add Domain
```bash
heroku domains:add www.your-domain.com
```

### Configure DNS
Point your domain's CNAME to the Heroku DNS target shown.

### Enable SSL
```bash
heroku certs:auto:enable
```

---

## 🎉 You're Ready!

### Quick Deploy Commands

```bash
# 1. Commit changes
git add .
git commit -m "Ready for deployment"

# 2. Push to GitLab
git push origin main

# 3. Deploy to Heroku
git push heroku main

# 4. Open app
heroku open
```

---

## 📞 Support

### Heroku Issues
- [Heroku Dev Center](https://devcenter.heroku.com/)
- [Heroku Status](https://status.heroku.com/)

### App Issues
- Check `app.log` locally
- Run `heroku logs --tail` on Heroku
- Review error messages in browser console

---

**Happy Deploying! 🚀**
