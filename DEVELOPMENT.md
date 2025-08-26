# Code Mentor Agent - Chrome Extension Development

## Architecture Overview

### Extension Components

#### 1. Manifest (manifest.json)
- Chrome Extension Manifest V3
- Permissions for storage, activeTab, scripting
- Content script injection for LeetCode pages
- Background service worker registration

#### 2. Popup Interface (popup.html/js)
- Main user interface
- Settings configuration
- Hint request controls
- Response display

#### 3. Content Script (content.js)
- Runs on LeetCode problem pages
- Extracts problem data and user code
- Handles different LeetCode UI versions
- Observes DOM changes

#### 4. Background Service Worker (background.js)
- Handles extension lifecycle
- Manages communication between components
- Provides utility functions

### Backend Architecture

#### FastAPI Application
- RESTful API endpoints
- CORS middleware for extension access
- OpenAI integration
- Request/response validation with Pydantic

#### Core Classes

##### CodeMentorAgent
Main service class that handles:
- System prompt generation based on preferences
- Progressive hint generation
- Problem analysis
- Code explanation

#### API Endpoints

1. **GET /health** - Health check
2. **POST /hint** - Progressive hint generation
3. **POST /analyze** - Problem analysis
4. **POST /explain** - Code explanation

### Data Flow

1. User navigates to LeetCode problem
2. Content script extracts problem data
3. User clicks extension popup
4. Popup requests current data from content script
5. User requests hint/analysis
6. Popup sends request to backend API
7. Backend processes with OpenAI
8. Response displayed in popup

### Storage Strategy

#### Chrome Storage (chrome.storage.sync)
- User preferences
- Settings synchronization across devices
- Small data footprint

#### Local Analytics (chrome.storage.local)
- Usage tracking
- Performance metrics
- Error logging

### Security Considerations

#### Extension Security
- Content Security Policy in manifest
- Minimal permissions required
- No eval() or inline scripts
- Secure communication with backend

#### API Security
- CORS properly configured
- Input validation with Pydantic
- No sensitive data logging
- Rate limiting considerations

### Performance Optimizations

#### Extension
- Lazy loading of components
- Efficient DOM queries
- Minimal background processing
- Optimized popup size

#### Backend
- Async request handling
- Connection pooling for OpenAI
- Response caching strategies
- Error handling and retries

### Error Handling

#### Extension Errors
- Network connectivity issues
- LeetCode page changes
- Backend unavailability
- User data validation

#### Backend Errors
- OpenAI API failures
- Invalid request data
- Server errors
- Rate limiting

### Testing Strategy

#### Extension Testing
- Manual testing on different LeetCode pages
- Cross-browser compatibility
- Settings persistence testing
- Error scenario testing

#### Backend Testing
- Unit tests for core functionality
- API endpoint testing
- OpenAI integration testing
- Load testing

### Deployment Considerations

#### Extension Distribution
- Chrome Web Store submission
- Privacy policy requirements
- Icon and screenshot assets
- Store listing optimization

#### Backend Deployment
- Cloud platform deployment (Heroku, Railway, etc.)
- Environment variable management
- SSL/HTTPS configuration
- Monitoring and logging

### Development Workflow

1. **Local Development**
   - Backend runs on localhost:8000
   - Extension loaded as unpacked
   - Hot reload for backend changes

2. **Testing**
   - Run backend test suite
   - Manual extension testing
   - Integration testing

3. **Deployment**
   - Deploy backend to production
   - Update extension backend URL
   - Package extension for store

### Code Organization

```
extension/
├── manifest.json          # Extension configuration
├── popup.html            # Main UI
├── popup.js              # Popup logic
├── content.js            # LeetCode integration
├── background.js         # Service worker
└── icons/               # Extension icons

backend/
├── main.py              # FastAPI application
├── requirements.txt     # Dependencies
├── .env.example        # Environment template
├── test_api.py         # API tests
└── start.*             # Startup scripts
```

### Future Enhancements

#### Extension Features
- Multiple platform support (HackerRank, Codewars)
- Code quality analysis
- Progress tracking
- Social features

#### Backend Features
- Multiple AI provider support
- Advanced analytics
- User accounts and sync
- Collaborative features

### Debugging Tips

#### Extension Debugging
- Use Chrome DevTools for popup
- Check background page console
- Monitor network requests
- Verify content script injection

#### Backend Debugging
- Enable debug mode in .env
- Check server logs
- Test API endpoints directly
- Monitor OpenAI usage
