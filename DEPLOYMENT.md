# Deployment Guide

## Overview
This guide covers deploying the Code Mentor Agent extension and backend for production use.

## Backend Deployment

### Option 1: Railway (Recommended)

1. **Create Railway Account**
   - Go to https://railway.app
   - Sign up with GitHub account

2. **Deploy Backend**
   ```bash
   # Install Railway CLI
   npm install -g @railway/cli
   
   # Login to Railway
   railway login
   
   # Initialize project
   cd backend
   railway init
   
   # Set environment variables
   railway variables set OPENAI_API_KEY=your_api_key_here
   railway variables set PORT=8000
   
   # Deploy
   railway up
   ```

3. **Update Extension**
   - Copy the Railway deployment URL
   - Edit `extension/popup.js`
   - Replace `http://localhost:8000` with your Railway URL

### Option 2: Heroku

1. **Create Heroku App**
   ```bash
   # Install Heroku CLI
   # Create new app
   heroku create your-code-mentor-api
   
   # Set environment variables
   heroku config:set OPENAI_API_KEY=your_api_key_here
   heroku config:set PORT=8000
   
   # Deploy
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
   ```

2. **Procfile** (create in backend folder)
   ```
   web: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

### Option 3: DigitalOcean App Platform

1. **Create App**
   - Go to DigitalOcean App Platform
   - Connect your GitHub repository
   - Select the backend folder

2. **Environment Variables**
   ```
   OPENAI_API_KEY=your_api_key_here
   PORT=8000
   ```

3. **Build Settings**
   ```yaml
   # app.yaml
   name: code-mentor-api
   services:
   - name: api
     source_dir: /backend
     github:
       repo: your-username/code-mentor-extension
       branch: main
     run_command: uvicorn main:app --host 0.0.0.0 --port $PORT
     environment_slug: python
     instance_count: 1
     instance_size_slug: basic-xxs
     envs:
     - key: OPENAI_API_KEY
       value: your_api_key_here
       type: SECRET
   ```

### Option 4: Google Cloud Run

1. **Prepare for Cloud Run**
   ```dockerfile
   # Dockerfile (create in backend folder)
   FROM python:3.9-slim
   
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY . .
   
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
   ```

2. **Deploy**
   ```bash
   # Build and deploy
   gcloud run deploy code-mentor-api \
     --source . \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars OPENAI_API_KEY=your_api_key_here
   ```

## Extension Distribution

### Chrome Web Store

1. **Prepare Extension Package**
   ```bash
   # Run the package creation script
   ./create-package.sh  # or create-package.bat on Windows
   
   # Zip only the extension folder for store submission
   cd extension
   zip -r code-mentor-extension-store.zip .
   ```

2. **Chrome Developer Dashboard**
   - Go to https://chrome.google.com/webstore/devconsole/
   - Pay $5 developer registration fee (one-time)
   - Click "Add new item"
   - Upload your extension zip file

3. **Store Listing Requirements**
   - **Icons**: 16x16, 48x48, 128x128 PNG files
   - **Screenshots**: 1280x800 or 640x400 pixels
   - **Privacy Policy**: Required if extension handles user data
   - **Description**: Clear, detailed description of functionality

4. **Example Store Listing**
   ```
   Title: Code Mentor Agent - AI Programming Assistant
   
   Summary: Get progressive hints and personalized guidance for LeetCode problems with AI-powered assistance.
   
   Description:
   🧠 Code Mentor Agent is your intelligent programming companion that helps you learn and solve coding problems more effectively.
   
   ✨ Features:
   • Progressive hint system (concept → pattern → approach → pseudo → code)
   • Personalized guidance based on your preferences
   • Supports multiple programming languages
   • Works seamlessly with LeetCode
   • Local storage for your settings
   
   🎯 Perfect for:
   • Software engineering students
   • Job interview preparation
   • Competitive programming practice
   • Learning new algorithms and data structures
   
   📚 How it works:
   1. Navigate to any LeetCode problem
   2. Click the extension icon
   3. Get progressive hints without spoilers
   4. Learn at your own pace
   
   Privacy: Your code and preferences stay local. Only problem descriptions are sent to our AI service for hint generation.
   ```

### Self-Distribution

1. **GitHub Releases**
   ```bash
   # Create release package
   ./create-package.sh
   
   # Upload to GitHub releases
   # Users can download and install manually
   ```

2. **Enterprise Distribution**
   - Package extension for enterprise deployment
   - Use Chrome Enterprise policies
   - Deploy via Group Policy or MDM

## SSL/HTTPS Considerations

### For Production Backend
- Most cloud platforms provide HTTPS automatically
- If self-hosting, use Let's Encrypt for free SSL certificates
- Update extension to use HTTPS URLs only

### Certificate Issues
```javascript
// In popup.js, update backend URL
const backendUrl = 'https://your-api-domain.com';  // Use HTTPS in production
```

## Environment Configuration

### Production Environment Variables
```bash
# Required
OPENAI_API_KEY=your_production_api_key
PORT=8000

# Optional
DEBUG=False
ENVIRONMENT=production
MAX_REQUESTS_PER_MINUTE=60
```

### Extension Configuration
Update `extension/popup.js` for production:
```javascript
class CodeMentorPopup {
  constructor() {
    // Use production backend URL
    this.backendUrl = 'https://your-production-api.com';
    // ... rest of constructor
  }
}
```

## Monitoring and Analytics

### Backend Monitoring
1. **Health Checks**
   - Monitor `/health` endpoint
   - Set up uptime monitoring (UptimeRobot, etc.)

2. **Error Tracking**
   - Integrate Sentry or similar service
   - Monitor OpenAI API usage and errors

3. **Performance Monitoring**
   - Track response times
   - Monitor API rate limits
   - Set up alerts for high error rates

### Extension Analytics
1. **Usage Tracking**
   ```javascript
   // Add to popup.js
   async saveAnalytics(eventType, data) {
     // Track extension usage patterns
     const analytics = await chrome.storage.local.get(['analytics']);
     // ... implementation
   }
   ```

2. **Error Reporting**
   - Track extension errors
   - Monitor feature usage
   - Collect feedback from users

## Security Best Practices

### Backend Security
1. **API Security**
   - Implement rate limiting
   - Validate all inputs
   - Use HTTPS only
   - Monitor for abuse

2. **OpenAI API Key**
   - Use environment variables only
   - Rotate keys regularly
   - Monitor usage and costs
   - Set spending limits

### Extension Security
1. **Content Security Policy**
   - Already configured in manifest.json
   - No inline scripts allowed
   - Restricted resource loading

2. **Permissions**
   - Minimal required permissions
   - Host permissions only for LeetCode
   - No unnecessary API access

## Scaling Considerations

### Backend Scaling
1. **Horizontal Scaling**
   - Deploy multiple instances
   - Use load balancer
   - Session-less design enables easy scaling

2. **Caching**
   ```python
   # Add caching for common requests
   from functools import lru_cache
   
   @lru_cache(maxsize=100)
   def generate_cached_hint(problem_hash, hint_type):
       # Cache common hint requests
       pass
   ```

3. **Database Integration**
   - Store user preferences
   - Cache problem analyses
   - Track usage patterns

### Extension Optimization
1. **Performance**
   - Minimize content script impact
   - Efficient DOM queries
   - Lazy loading of features

2. **Storage Management**
   - Clean up old analytics data
   - Optimize settings storage
   - Handle storage quota limits

## Maintenance

### Regular Tasks
1. **Update Dependencies**
   ```bash
   # Backend
   pip list --outdated
   pip install -r requirements.txt --upgrade
   
   # Test after updates
   python test_api.py
   ```

2. **Monitor Costs**
   - Track OpenAI API usage
   - Set up billing alerts
   - Optimize prompt efficiency

3. **User Feedback**
   - Monitor store reviews
   - Track support requests
   - Update based on user needs

### Version Management
1. **Semantic Versioning**
   - Use semver for releases
   - Document changes in changelog
   - Test thoroughly before release

2. **Rollback Strategy**
   - Keep previous versions available
   - Quick rollback capability
   - Monitor after deployments

## Cost Optimization

### OpenAI API Costs
1. **Optimize Prompts**
   - Shorter, more efficient prompts
   - Use appropriate models (GPT-3.5 vs GPT-4)
   - Implement caching for repeated requests

2. **Usage Limits**
   ```python
   # Implement usage tracking
   async def check_rate_limit(user_id):
       # Limit requests per user/IP
       pass
   ```

3. **Alternative Models**
   - Consider local models for basic hints
   - Use GPT-4 only for complex analysis
   - Implement model fallbacks

This deployment guide should help you successfully deploy and maintain the Code Mentor Agent in production!
