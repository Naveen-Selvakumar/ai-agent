// background.js - Service worker for the extension
class BackgroundService {
  constructor() {
    this.init();
  }

  init() {
    // Handle extension installation
    chrome.runtime.onInstalled.addListener((details) => {
      if (details.reason === 'install') {
        this.onFirstInstall();
      } else if (details.reason === 'update') {
        this.onUpdate();
      }
    });

    // Handle messages from content script and popup
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
      this.handleMessage(request, sender, sendResponse);
      return true; // Keep message channel open for async responses
    });

    // Handle tab updates to detect LeetCode navigation
    chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
      if (changeInfo.status === 'complete' && tab.url && tab.url.includes('leetcode.com/problems/')) {
        this.onLeetCodePageLoad(tab);
      }
    });
  }

  onFirstInstall() {
    console.log('Code Mentor: Extension installed');
    
    // Set default settings
    const defaultSettings = {
      language: 'python',
      tone: 'encouraging',
      spoilerLevel: 'minimal',
      weakTopics: ''
    };

    chrome.storage.sync.set(defaultSettings);

    // Open welcome page or show notification
    chrome.notifications.create({
      type: 'basic',
      iconUrl: 'icons/icon48.png',
      title: 'Code Mentor Installed!',
      message: 'Navigate to LeetCode and click the extension icon to get started.'
    });
  }

  onUpdate() {
    console.log('Code Mentor: Extension updated');
  }

  onLeetCodePageLoad(tab) {
    console.log('Code Mentor: LeetCode problem page detected');
    
    // Inject content script if not already present
    chrome.scripting.executeScript({
      target: { tabId: tab.id },
      files: ['content.js']
    }).catch(error => {
      // Script might already be injected, ignore error
      console.log('Content script already present or injection failed:', error);
    });
  }

  async handleMessage(request, sender, sendResponse) {
    try {
      switch (request.action) {
        case 'getProblemData':
          const data = await this.getProblemDataFromTab(sender.tab.id);
          sendResponse({ success: true, data });
          break;

        case 'checkBackendStatus':
          const status = await this.checkBackendConnection();
          sendResponse({ success: true, status });
          break;

        case 'saveAnalytics':
          await this.saveAnalyticsData(request.data);
          sendResponse({ success: true });
          break;

        default:
          sendResponse({ success: false, error: 'Unknown action' });
      }
    } catch (error) {
      console.error('Background script error:', error);
      sendResponse({ success: false, error: error.message });
    }
  }

  async getProblemDataFromTab(tabId) {
    try {
      const results = await chrome.scripting.executeScript({
        target: { tabId },
        function: () => {
          if (window.leetcodeScript) {
            return window.leetcodeScript.getCurrentData();
          }
          return null;
        }
      });

      return results[0]?.result || null;
    } catch (error) {
      console.error('Error getting problem data from tab:', error);
      return null;
    }
  }

  async checkBackendConnection() {
    try {
      const response = await fetch('http://localhost:8000/health', {
        method: 'GET',
        signal: AbortSignal.timeout(5000) // 5 second timeout
      });
      
      return {
        connected: response.ok,
        status: response.status
      };
    } catch (error) {
      return {
        connected: false,
        error: error.message
      };
    }
  }

  async saveAnalyticsData(data) {
    try {
      // Save usage analytics to local storage
      const analytics = await chrome.storage.local.get(['analytics']) || { analytics: [] };
      
      analytics.analytics = analytics.analytics || [];
      analytics.analytics.push({
        ...data,
        timestamp: Date.now()
      });

      // Keep only last 100 entries
      if (analytics.analytics.length > 100) {
        analytics.analytics = analytics.analytics.slice(-100);
      }

      await chrome.storage.local.set({ analytics: analytics.analytics });
    } catch (error) {
      console.error('Error saving analytics:', error);
    }
  }

  // Context menu functionality (optional)
  setupContextMenus() {
    chrome.contextMenus.create({
      id: 'explainCode',
      title: 'Explain this code with Code Mentor',
      contexts: ['selection'],
      documentUrlPatterns: ['https://leetcode.com/*']
    });

    chrome.contextMenus.onClicked.addListener((info, tab) => {
      if (info.menuItemId === 'explainCode' && info.selectionText) {
        // Send selected text to popup for explanation
        chrome.tabs.sendMessage(tab.id, {
          action: 'explainSelection',
          text: info.selectionText
        });
      }
    });
  }
}

// Initialize the background service
new BackgroundService();

// Keep service worker alive
chrome.runtime.onSuspend.addListener(() => {
  console.log('Code Mentor: Service worker suspending');
});

// Handle alarm for periodic tasks (if needed)
chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name === 'cleanup') {
    // Perform cleanup tasks
    console.log('Code Mentor: Performing cleanup');
  }
});

// Set up periodic cleanup (optional)
chrome.alarms.create('cleanup', { 
  delayInMinutes: 60, 
  periodInMinutes: 60 
});
