# GitLab Setup Guide - Stock Storm View

## Current Status

✅ Code committed to local git repository  
✅ Deployed to Heroku: https://git.heroku.com/stock-storm-view.git  
⏳ Ready to push to GitLab

---

## Option 1: Push to Existing GitLab Repository

If you already have a GitLab repository created:

### Step 1: Add GitLab Remote

```bash
# Replace with your actual GitLab repository URL
git remote add gitlab https://gitlab.com/YOUR_USERNAME/stock-storm-view.git

# Or if using SSH:
git remote add gitlab git@gitlab.com:YOUR_USERNAME/stock-storm-view.git
```

### Step 2: Push to GitLab

```bash
# Push main branch to GitLab
git push gitlab main

# Or if you want to set it as default upstream:
git push -u gitlab main
```

---

## Option 2: Create New GitLab Repository

If you haven't created a GitLab repository yet:

### Step 1: Create Repository on GitLab

1. Go to https://gitlab.com
2. Click **"New project"** or **"+"** → **"New project/repository"**
3. Choose **"Create blank project"**
4. Fill in details:
   - **Project name:** `stock-storm-view`
   - **Visibility:** Public or Private (your choice)
   - **Initialize with README:** ❌ **Uncheck this** (we already have code)
5. Click **"Create project"**

### Step 2: Copy Repository URL

GitLab will show you the repository URL. It will look like:
- **HTTPS:** `https://gitlab.com/YOUR_USERNAME/stock-storm-view.git`
- **SSH:** `git@gitlab.com:YOUR_USERNAME/stock-storm-view.git`

### Step 3: Add GitLab Remote

```bash
# Using HTTPS (recommended for first time)
git remote add gitlab https://gitlab.com/YOUR_USERNAME/stock-storm-view.git

# Or using SSH (if you have SSH keys set up)
git remote add gitlab git@gitlab.com:YOUR_USERNAME/stock-storm-view.git
```

### Step 4: Push to GitLab

```bash
# Push to GitLab
git push gitlab main

# If GitLab asks for credentials (HTTPS):
# Username: your GitLab username
# Password: your GitLab personal access token (NOT your password)
```

---

## Option 3: Quick Commands (Copy-Paste)

**If you know your GitLab repository URL:**

```bash
# Add GitLab remote (replace URL with yours)
git remote add gitlab https://gitlab.com/YOUR_USERNAME/stock-storm-view.git

# Verify remotes
git remote -v

# Push to GitLab
git push gitlab main
```

**Expected output:**
```
Enumerating objects: 20, done.
Counting objects: 100% (20/20), done.
Delta compression using up to 8 threads
Compressing objects: 100% (16/16), done.
Writing objects: 100% (20/20), 25.50 KiB | 2.55 MiB/s, done.
Total 20 (delta 2), reused 0 (delta 0), pack-reused 0
To https://gitlab.com/YOUR_USERNAME/stock-storm-view.git
 * [new branch]      main -> main
```

---

## Verify Your Remotes

After adding GitLab, you should have both remotes:

```bash
git remote -v
```

**Expected output:**
```
gitlab  https://gitlab.com/YOUR_USERNAME/stock-storm-view.git (fetch)
gitlab  https://gitlab.com/YOUR_USERNAME/stock-storm-view.git (push)
heroku  https://git.heroku.com/stock-storm-view.git (fetch)
heroku  https://git.heroku.com/stock-storm-view.git (push)
```

---

## Push to Both Heroku and GitLab

### Future Updates

When you make changes, you can push to both:

```bash
# Make changes
git add .
git commit -m "Your commit message"

# Push to GitLab (for version control)
git push gitlab main

# Push to Heroku (for deployment)
git push heroku main
```

### Create Alias for Pushing to Both

Add this to your `~/.bashrc` or `~/.zshrc`:

```bash
alias git-push-all='git push gitlab main && git push heroku main'
```

Then you can just run:
```bash
git-push-all
```

---

## GitLab Personal Access Token

If using HTTPS and GitLab asks for password, you need a **Personal Access Token**:

### Create Token:

1. Go to https://gitlab.com/-/profile/personal_access_tokens
2. Click **"Add new token"**
3. Fill in:
   - **Token name:** `stock-storm-view-deploy`
   - **Expiration date:** (choose a date or leave blank)
   - **Scopes:** Check `write_repository`
4. Click **"Create personal access token"**
5. **Copy the token** (you won't see it again!)

### Use Token:

When git asks for password, paste the **token** (not your GitLab password).

---

## SSH Setup (Alternative to HTTPS)

If you prefer SSH (no password prompts):

### Step 1: Generate SSH Key (if you don't have one)

```bash
ssh-keygen -t ed25519 -C "harish.dasika@gmail.com"
# Press Enter for default location
# Press Enter for no passphrase (or set one)
```

### Step 2: Copy Public Key

```bash
cat ~/.ssh/id_ed25519.pub
```

### Step 3: Add to GitLab

1. Go to https://gitlab.com/-/profile/keys
2. Click **"Add new key"**
3. Paste your public key
4. Click **"Add key"**

### Step 4: Use SSH Remote

```bash
git remote add gitlab git@gitlab.com:YOUR_USERNAME/stock-storm-view.git
git push gitlab main
```

---

## Troubleshooting

### Issue: "remote gitlab already exists"

**Solution:**
```bash
# Remove existing remote
git remote remove gitlab

# Add it again with correct URL
git remote add gitlab https://gitlab.com/YOUR_USERNAME/stock-storm-view.git
```

### Issue: "Authentication failed"

**Solution:**
```bash
# Make sure you're using a Personal Access Token, not your password
# Or switch to SSH authentication
```

### Issue: "Repository not found"

**Solution:**
```bash
# Check the URL is correct
git remote -v

# Update the URL if needed
git remote set-url gitlab https://gitlab.com/CORRECT_USERNAME/stock-storm-view.git
```

### Issue: "Updates were rejected"

**Solution:**
```bash
# If GitLab has commits you don't have locally
git pull gitlab main --rebase
git push gitlab main
```

---

## What You Need to Provide

To complete the GitLab setup, I need:

1. **Your GitLab username** (or the URL to your GitLab repository)
2. **Repository name** (e.g., `stock-storm-view`)

Then I can give you the exact command to run!

---

## Quick Reference

```bash
# Check current remotes
git remote -v

# Add GitLab remote
git remote add gitlab <GITLAB_URL>

# Push to GitLab
git push gitlab main

# Push to Heroku
git push heroku main

# Push to both
git push gitlab main && git push heroku main
```

---

**Ready to proceed?** Just provide your GitLab repository URL and I'll give you the exact commands! 🚀
