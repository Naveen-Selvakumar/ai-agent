// popup.js - Main popup functionality
class CodeMentorPopup {
  constructor() {
    this.backendUrl = 'http://localhost:8000';
    this.currentProblem = null;
    this.currentCode = null;
    this.init();
  }

  async init() {
    await this.loadSettings();
    this.bindEventListeners();
    await this.getCurrentProblemData();
  }

  bindEventListeners() {
    // Settings
    document.getElementById('saveSettings').addEventListener('click', () => this.saveSettings());
    
    // Hint buttons
    document.getElementById('conceptHint').addEventListener('click', () => this.getHint('concept'));
    document.getElementById('patternHint').addEventListener('click', () => this.getHint('pattern'));
    document.getElementById('approachHint').addEventListener('click', () => this.getHint('approach'));
    document.getElementById('pseudoHint').addEventListener('click', () => this.getHint('pseudo'));
    document.getElementById('sketchHint').addEventListener('click', () => this.getHint('sketch'));
    
    // Analysis buttons
    document.getElementById('analyzeProblem').addEventListener('click', () => this.analyzeProblem());
    document.getElementById('explainCode').addEventListener('click', () => this.explainCode());
  }

  async loadSettings() {
    try {
      const settings = await chrome.storage.sync.get([
        'language', 'tone', 'spoilerLevel', 'weakTopics'
      ]);
      
      if (settings.language) document.getElementById('language').value = settings.language;
      if (settings.tone) document.getElementById('tone').value = settings.tone;
      if (settings.spoilerLevel) document.getElementById('spoilerLevel').value = settings.spoilerLevel;
      if (settings.weakTopics) document.getElementById('weakTopics').value = settings.weakTopics;
    } catch (error) {
      console.error('Error loading settings:', error);
    }
  }

  async saveSettings() {
    try {
      const settings = {
        language: document.getElementById('language').value,
        tone: document.getElementById('tone').value,
        spoilerLevel: document.getElementById('spoilerLevel').value,
        weakTopics: document.getElementById('weakTopics').value
      };
      
      await chrome.storage.sync.set(settings);
      this.showStatus('Settings saved successfully!', 'success');
    } catch (error) {
      console.error('Error saving settings:', error);
      this.showStatus('Error saving settings', 'error');
    }
  }

  async getCurrentProblemData() {
    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      
      if (!tab.url.includes('leetcode.com/problems/')) {
        this.showStatus('Please navigate to a LeetCode problem page', 'warning');
        return;
      }

      const results = await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        function: this.extractProblemData
      });

      if (results && results[0] && results[0].result) {
        this.currentProblem = results[0].result.problem;
        this.currentCode = results[0].result.code;
        this.showStatus('Problem data loaded successfully', 'success');
      } else {
        this.showStatus('Could not extract problem data', 'error');
      }
    } catch (error) {
      console.error('Error getting problem data:', error);
      this.showStatus('Error loading problem data', 'error');
    }
  }

  // This function runs in the content script context
  extractProblemData() {
    try {
      // Extract problem title
      const titleElement = document.querySelector('[data-cy="question-title"]') || 
                           document.querySelector('.css-v3d350') ||
                           document.querySelector('h1');
      const title = titleElement?.textContent?.trim() || '';

      // Extract problem description
      const descriptionElement = document.querySelector('[data-track-load="description_content"]') ||
                                document.querySelector('.content__u3I1') ||
                                document.querySelector('.question-content');
      const description = descriptionElement?.textContent?.trim() || '';

      // Extract difficulty
      const difficultyElement = document.querySelector('[diff]') ||
                               document.querySelector('.css-10o4wqw') ||
                               document.querySelector('[data-difficulty]');
      const difficulty = difficultyElement?.textContent?.trim() || '';

      // Extract tags
      const tagElements = document.querySelectorAll('[data-cy="topic-tag"]') ||
                         document.querySelectorAll('.topic-tag') ||
                         document.querySelectorAll('.tag');
      const tags = Array.from(tagElements).map(el => el.textContent.trim());

      // Extract current code from editor
      let code = '';
      const codeEditor = document.querySelector('.monaco-editor .view-lines') ||
                        document.querySelector('[data-mode-id="python"]') ||
                        document.querySelector('.CodeMirror-code');
      
      if (codeEditor) {
        // Try to get code from Monaco editor
        const lines = codeEditor.querySelectorAll('.view-line');
        code = Array.from(lines).map(line => line.textContent).join('\n');
      }

      return {
        problem: {
          title,
          description,
          difficulty,
          tags,
          url: window.location.href
        },
        code
      };
    } catch (error) {
      console.error('Error extracting problem data:', error);
      return null;
    }
  }

  async getHint(hintType) {
    if (!this.currentProblem) {
      this.showStatus('Please load a LeetCode problem first', 'warning');
      return;
    }

    this.showLoading(true);
    
    try {
      const settings = await chrome.storage.sync.get([
        'language', 'tone', 'spoilerLevel', 'weakTopics'
      ]);

      const requestData = {
        problem: this.currentProblem,
        code: this.currentCode,
        hint_type: hintType,
        preferences: {
          language: settings.language || 'python',
          tone: settings.tone || 'encouraging',
          spoiler_level: settings.spoilerLevel || 'minimal',
          weak_topics: settings.weakTopics?.split(',').map(t => t.trim()).filter(t => t) || []
        }
      };

      const response = await fetch(`${this.backendUrl}/hint`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      this.showHintResponse(data.hint, hintType);
      
    } catch (error) {
      console.error('Error getting hint:', error);
      this.showStatus('Error getting hint. Make sure the backend is running.', 'error');
    } finally {
      this.showLoading(false);
    }
  }

  async analyzeProblem() {
    if (!this.currentProblem) {
      this.showStatus('Please load a LeetCode problem first', 'warning');
      return;
    }

    this.showLoading(true);
    
    try {
      const settings = await chrome.storage.sync.get([
        'language', 'tone', 'spoilerLevel', 'weakTopics'
      ]);

      const requestData = {
        problem: this.currentProblem,
        preferences: {
          language: settings.language || 'python',
          tone: settings.tone || 'encouraging',
          spoiler_level: settings.spoilerLevel || 'minimal',
          weak_topics: settings.weakTopics?.split(',').map(t => t.trim()).filter(t => t) || []
        }
      };

      const response = await fetch(`${this.backendUrl}/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      this.showHintResponse(data.analysis, 'analysis');
      
    } catch (error) {
      console.error('Error analyzing problem:', error);
      this.showStatus('Error analyzing problem. Make sure the backend is running.', 'error');
    } finally {
      this.showLoading(false);
    }
  }

  async explainCode() {
    if (!this.currentCode || this.currentCode.trim() === '') {
      this.showStatus('No code found to explain', 'warning');
      return;
    }

    this.showLoading(true);
    
    try {
      const settings = await chrome.storage.sync.get([
        'language', 'tone', 'spoilerLevel', 'weakTopics'
      ]);

      const requestData = {
        problem: this.currentProblem,
        code: this.currentCode,
        preferences: {
          language: settings.language || 'python',
          tone: settings.tone || 'encouraging',
          spoiler_level: settings.spoilerLevel || 'minimal',
          weak_topics: settings.weakTopics?.split(',').map(t => t.trim()).filter(t => t) || []
        }
      };

      const response = await fetch(`${this.backendUrl}/explain`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      this.showHintResponse(data.explanation, 'explanation');
      
    } catch (error) {
      console.error('Error explaining code:', error);
      this.showStatus('Error explaining code. Make sure the backend is running.', 'error');
    } finally {
      this.showLoading(false);
    }
  }

  showHintResponse(content, type) {
    const responseDiv = document.getElementById('hintResponse');
    responseDiv.innerHTML = `
      <strong>${this.formatHintType(type)}:</strong><br><br>
      ${content.replace(/\n/g, '<br>')}
    `;
    responseDiv.classList.remove('hidden');
    
    // Scroll to response
    responseDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  formatHintType(type) {
    const types = {
      'concept': '🧠 Concept Hint',
      'pattern': '🔍 Pattern Hint',
      'approach': '🎯 Approach Hint',
      'pseudo': '📝 Pseudo Code',
      'sketch': '✏️ Code Sketch',
      'analysis': '📊 Problem Analysis',
      'explanation': '💬 Code Explanation'
    };
    return types[type] || type;
  }

  showStatus(message, type) {
    const statusDiv = document.getElementById('status');
    statusDiv.textContent = message;
    statusDiv.className = `status ${type}`;
    statusDiv.classList.remove('hidden');
    
    // Auto hide after 3 seconds for success messages
    if (type === 'success') {
      setTimeout(() => {
        statusDiv.classList.add('hidden');
      }, 3000);
    }
  }

  showLoading(show) {
    const loadingDiv = document.getElementById('loading');
    const responseDiv = document.getElementById('hintResponse');
    
    if (show) {
      loadingDiv.classList.remove('hidden');
      responseDiv.classList.add('hidden');
    } else {
      loadingDiv.classList.add('hidden');
    }
  }
}

// Initialize when popup loads
document.addEventListener('DOMContentLoaded', () => {
  new CodeMentorPopup();
});
