# Troubleshooting Guide

## Common Issues and Solutions

### Backend Issues

#### 1. "OpenAI API error" or "Invalid API key"

**Problem**: Backend can't connect to OpenAI or API key is invalid.

**Solutions**:
- Check your `.env` file in the `backend` folder
- Ensure `OPENAI_API_KEY=your_actual_api_key` (no quotes)
- Verify your API key at https://platform.openai.com/api-keys
- Make sure you have billing set up on your OpenAI account
- Check if you have remaining credits

#### 2. "Connection refused" or "Backend not running"

**Problem**: Extension can't connect to the backend server.

**Solutions**:
- Make sure the backend is running: `cd backend && python main.py`
- Check if port 8000 is available: `netstat -an | findstr 8000`
- Try restarting the backend server
- Check Windows Firewall isn't blocking Python
- Verify the backend URL in popup.js is `http://localhost:8000`

#### 3. "Failed to install dependencies"

**Problem**: pip install fails during setup.

**Solutions**:
- Update pip: `python -m pip install --upgrade pip`
- Use Python 3.8+ (check with `python --version`)
- Try installing in a fresh virtual environment
- On Windows, ensure Python is added to PATH
- Check internet connection for package downloads

#### 4. "Module not found" errors

**Problem**: Python can't find installed modules.

**Solutions**:
- Activate virtual environment: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac)
- Reinstall dependencies: `pip install -r requirements.txt`
- Check you're running Python from the virtual environment
- Delete venv folder and recreate: `python -m venv venv`

### Extension Issues

#### 1. Extension not loading in Chrome

**Problem**: Extension fails to load or shows errors.

**Solutions**:
- Check Chrome version (needs Chrome 88+)
- Ensure Developer mode is enabled in chrome://extensions/
- Try reloading the extension
- Check for syntax errors in manifest.json
- Look for error messages in extension details page

#### 2. "Could not extract problem data"

**Problem**: Extension can't read LeetCode problem information.

**Solutions**:
- Make sure you're on a LeetCode problem page (not the problem list)
- Try refreshing the page and waiting for full load
- Check if LeetCode has updated their interface
- Clear browser cache and cookies for LeetCode
- Try a different LeetCode problem

#### 3. Extension popup shows blank or doesn't open

**Problem**: Clicking extension icon doesn't show popup.

**Solutions**:
- Right-click extension icon and check for errors
- Open Chrome DevTools on the popup (inspect popup)
- Check browser console for JavaScript errors
- Try reloading the extension
- Restart Chrome browser

#### 4. Settings not saving

**Problem**: User preferences don't persist between sessions.

**Solutions**:
- Check if Chrome sync is enabled
- Clear extension storage: chrome://settings/content/all
- Reload the extension
- Check Chrome storage permissions in manifest.json

### LeetCode Integration Issues

#### 1. Code not being extracted

**Problem**: Extension shows "No code found" when you have code in the editor.

**Solutions**:
- Make sure you've written code in the LeetCode editor
- Try clicking in the code editor to focus it
- Wait a few seconds after typing before getting hints
- Check if you're using a supported LeetCode interface
- Try refreshing the page

#### 2. Problem description incomplete

**Problem**: Only partial problem information is extracted.

**Solutions**:
- Scroll through the entire problem description
- Wait for the page to fully load before using extension
- Try a different problem to see if issue persists
- Check browser console for JavaScript errors

### Network and Connection Issues

#### 1. Slow response times

**Problem**: Hints take a long time to generate.

**Solutions**:
- Check your internet connection
- Verify OpenAI API status: https://status.openai.com/
- Try with a simpler problem first
- Check if you're hitting API rate limits
- Restart the backend server

#### 2. CORS errors

**Problem**: Browser blocks requests to backend.

**Solutions**:
- Ensure backend CORS is configured for chrome-extension://*
- Check if backend is running on correct port (8000)
- Try running Chrome with `--disable-web-security` flag (testing only)
- Verify extension has host_permissions in manifest

### Development Issues

#### 1. Hot reload not working

**Problem**: Changes to extension don't appear immediately.

**Solutions**:
- Click reload button on extension in chrome://extensions/
- Use "Reload extension" in developer tools
- For background script changes, restart Chrome
- Clear browser cache if needed

#### 2. API testing fails

**Problem**: `python test_api.py` shows failures.

**Solutions**:
- Make sure backend server is running
- Check OpenAI API key is set correctly
- Verify internet connection
- Try testing individual endpoints manually
- Check server logs for error details

### Performance Issues

#### 1. Extension slowing down LeetCode

**Problem**: LeetCode becomes slow or unresponsive.

**Solutions**:
- Disable extension temporarily to test
- Check for infinite loops in content script
- Reduce DOM observation frequency
- Clear browser cache and restart
- Update to latest Chrome version

#### 2. High memory usage

**Problem**: Chrome using too much memory with extension.

**Solutions**:
- Restart Chrome browser
- Check for memory leaks in background script
- Limit stored analytics data
- Close unused Chrome tabs
- Update extension to latest version

## Getting Help

### Check Logs

1. **Extension Console**:
   - Right-click extension → Inspect popup
   - Check Console tab for errors

2. **Content Script Console**:
   - Open DevTools on LeetCode page
   - Check Console for "Code Mentor" messages

3. **Backend Logs**:
   - Check terminal where backend is running
   - Look for error messages and stack traces

### Report Issues

When reporting issues, please include:
- Browser version and OS
- Exact error messages
- Steps to reproduce
- Screenshots if applicable
- Backend log output

### Reset Everything

If all else fails, try a complete reset:

1. **Backend Reset**:
   ```bash
   cd backend
   rm -rf venv
   rm .env
   # Follow setup instructions again
   ```

2. **Extension Reset**:
   - Remove extension from Chrome
   - Clear browser data for extension
   - Reload extension fresh

3. **Chrome Reset**:
   - Restart Chrome browser
   - Clear all browsing data
   - Disable other extensions temporarily

### Useful Commands

```bash
# Backend
cd backend
python --version              # Check Python version
pip list                     # Check installed packages
python main.py              # Start server
python test_api.py          # Test API

# Extension
chrome://extensions/        # Extension management
chrome://inspect/#extensions  # Debug extensions
```

## Still Need Help?

- Check the README.md for setup instructions
- Review DEVELOPMENT.md for technical details
- Search existing issues on GitHub
- Create a new issue with detailed information
