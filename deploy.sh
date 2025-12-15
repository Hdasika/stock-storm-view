#!/bin/bash
# Quick deployment script for Stock Storm View

echo "🚀 Stock Storm View - Deployment Script"
echo "========================================"
echo ""

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "❌ Error: app.py not found. Are you in the right directory?"
    exit 1
fi

echo "📦 Step 1: Checking git status..."
git status --short

echo ""
echo "📝 Step 2: Adding all changes..."
git add .

echo ""
read -p "Enter commit message: " commit_msg
if [ -z "$commit_msg" ]; then
    commit_msg="Update: $(date '+%Y-%m-%d %H:%M')"
fi

git commit -m "$commit_msg"

echo ""
echo "🦊 Step 3: Push to GitLab?"
read -p "Push to GitLab? (y/n): " push_gitlab

if [ "$push_gitlab" = "y" ]; then
    echo "Pushing to GitLab..."
    git push origin main
    echo "✅ Pushed to GitLab"
else
    echo "⏭️  Skipped GitLab push"
fi

echo ""
echo "🟣 Step 4: Deploy to Heroku?"
read -p "Deploy to Heroku? (y/n): " deploy_heroku

if [ "$deploy_heroku" = "y" ]; then
    echo "Deploying to Heroku..."
    git push heroku main
    echo ""
    echo "✅ Deployed to Heroku!"
    echo ""
    read -p "Open app in browser? (y/n): " open_app
    if [ "$open_app" = "y" ]; then
        heroku open
    fi
else
    echo "⏭️  Skipped Heroku deployment"
fi

echo ""
echo "🎉 Done!"
echo ""
echo "Useful commands:"
echo "  heroku logs --tail    # View logs"
echo "  heroku restart        # Restart app"
echo "  heroku open           # Open in browser"
