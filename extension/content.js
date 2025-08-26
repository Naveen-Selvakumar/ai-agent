// content.js - Content script for LeetCode pages
class LeetCodeContentScript {
  constructor() {
    this.problemData = null;
    this.codeData = null;
    this.init();
  }

  init() {
    // Wait for page to load
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', () => this.onPageLoad());
    } else {
      this.onPageLoad();
    }
  }

  onPageLoad() {
    console.log('Code Mentor: Content script loaded on LeetCode');
    
    // Extract initial problem data
    this.extractProblemData();
    
    // Set up observers for dynamic content
    this.setupObservers();
    
    // Listen for messages from popup
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
      if (request.action === 'getProblemData') {
        sendResponse({
          problem: this.problemData,
          code: this.extractCurrentCode()
        });
      }
    });
  }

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
                                document.querySelector('.question-content') ||
                                document.querySelector('[data-cy="question-content"]');
      
      let description = '';
      if (descriptionElement) {
        // Get text content but preserve some structure
        description = this.cleanDescription(descriptionElement.textContent);
      }

      // Extract difficulty
      const difficultyElement = document.querySelector('[diff]') ||
                               document.querySelector('.css-10o4wqw') ||
                               document.querySelector('[data-difficulty]') ||
                               document.querySelector('[data-cy="question-difficulty"]');
      const difficulty = difficultyElement?.textContent?.trim() || '';

      // Extract tags/topics
      const tagElements = document.querySelectorAll('[data-cy="topic-tag"]') ||
                         document.querySelectorAll('.topic-tag') ||
                         document.querySelectorAll('.tag') ||
                         document.querySelectorAll('[data-cy="topic"]');
      const tags = Array.from(tagElements).map(el => el.textContent.trim()).filter(tag => tag);

      // Extract examples
      const examples = this.extractExamples();

      // Extract constraints
      const constraints = this.extractConstraints();

      this.problemData = {
        title,
        description,
        difficulty,
        tags,
        examples,
        constraints,
        url: window.location.href
      };

      console.log('Code Mentor: Problem data extracted:', this.problemData);
      
    } catch (error) {
      console.error('Code Mentor: Error extracting problem data:', error);
    }
  }

  cleanDescription(text) {
    if (!text) return '';
    
    // Clean up the description text
    return text
      .replace(/\s+/g, ' ') // Replace multiple spaces with single space
      .replace(/\n+/g, '\n') // Replace multiple newlines with single newline
      .trim();
  }

  extractExamples() {
    const examples = [];
    
    try {
      // Look for example sections
      const exampleElements = document.querySelectorAll('[data-cy*="example"]') ||
                             document.querySelectorAll('.example') ||
                             document.querySelectorAll('pre');
      
      exampleElements.forEach((element, index) => {
        const text = element.textContent.trim();
        if (text.includes('Input:') || text.includes('Output:')) {
          examples.push({
            number: index + 1,
            content: text
          });
        }
      });
    } catch (error) {
      console.error('Error extracting examples:', error);
    }
    
    return examples;
  }

  extractConstraints() {
    try {
      // Look for constraints section
      const constraintsElement = document.querySelector('[data-cy="constraints"]') ||
                                document.querySelector('.constraints') ||
                                Array.from(document.querySelectorAll('p, div')).find(el => 
                                  el.textContent.toLowerCase().includes('constraints:'));
      
      if (constraintsElement) {
        return constraintsElement.textContent.trim();
      }
    } catch (error) {
      console.error('Error extracting constraints:', error);
    }
    
    return '';
  }

  extractCurrentCode() {
    try {
      let code = '';
      
      // Try different selectors for the code editor
      const editors = [
        // Monaco Editor (new LeetCode interface)
        '.monaco-editor .view-lines',
        // CodeMirror (older interface)
        '.CodeMirror-code',
        // Alternative selectors
        '[data-mode-id] .view-lines',
        '.code-editor .view-lines',
        'textarea[data-cy="code-area"]'
      ];

      for (const selector of editors) {
        const editorElement = document.querySelector(selector);
        
        if (editorElement) {
          if (editorElement.tagName === 'TEXTAREA') {
            code = editorElement.value;
          } else {
            // For Monaco/CodeMirror editors
            const lines = editorElement.querySelectorAll('.view-line, .CodeMirror-line');
            code = Array.from(lines).map(line => {
              // Get text content, removing line numbers and other artifacts
              return line.textContent || line.innerText || '';
            }).join('\n');
          }
          
          if (code && code.trim()) {
            break;
          }
        }
      }

      // Clean up the extracted code
      code = this.cleanCode(code);
      
      console.log('Code Mentor: Extracted code:', code);
      return code;
      
    } catch (error) {
      console.error('Code Mentor: Error extracting code:', error);
      return '';
    }
  }

  cleanCode(code) {
    if (!code) return '';
    
    return code
      .replace(/^\d+\s*/gm, '') // Remove line numbers
      .replace(/\u00A0/g, ' ') // Replace non-breaking spaces
      .replace(/\s+$/gm, '') // Remove trailing spaces
      .trim();
  }

  setupObservers() {
    // Observe changes to the code editor
    const codeObserver = new MutationObserver(() => {
      this.codeData = this.extractCurrentCode();
    });

    // Observe the main content area for changes
    const contentObserver = new MutationObserver(() => {
      // Re-extract problem data if the page content changes significantly
      const currentTitle = document.querySelector('[data-cy="question-title"]')?.textContent;
      if (currentTitle && currentTitle !== this.problemData?.title) {
        this.extractProblemData();
      }
    });

    // Start observing
    const editorContainer = document.querySelector('.monaco-editor') || 
                           document.querySelector('.CodeMirror') ||
                           document.body;
    
    if (editorContainer) {
      codeObserver.observe(editorContainer, {
        childList: true,
        subtree: true,
        characterData: true
      });
    }

    const contentContainer = document.querySelector('[data-cy="question-detail"]') ||
                            document.querySelector('.question-content') ||
                            document.querySelector('main') ||
                            document.body;

    if (contentContainer) {
      contentObserver.observe(contentContainer, {
        childList: true,
        subtree: true
      });
    }
  }

  // Method to get current data (called by popup)
  getCurrentData() {
    return {
      problem: this.problemData,
      code: this.extractCurrentCode()
    };
  }
}

// Initialize the content script
const leetcodeScript = new LeetCodeContentScript();

// Export for popup access
window.leetcodeScript = leetcodeScript;
