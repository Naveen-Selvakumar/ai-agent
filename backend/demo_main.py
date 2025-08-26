from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
from dotenv import load_dotenv
import uvicorn
from datetime import datetime
import random

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Code Mentor Agent API - Demo Mode",
    description="AI-powered coding assistant for LeetCode problems (Demo Mode)",
    version="1.0.0"
)

# Configure CORS for Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["chrome-extension://*", "http://localhost:*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Pydantic models (same as before)
class Problem(BaseModel):
    title: str
    description: str
    difficulty: str
    tags: List[str]
    examples: Optional[List[Dict[str, Any]]] = []
    constraints: Optional[str] = ""
    url: str

class Preferences(BaseModel):
    language: str = "python"
    tone: str = "encouraging"
    spoiler_level: str = "minimal"
    weak_topics: List[str] = []

class HintRequest(BaseModel):
    problem: Problem
    code: Optional[str] = ""
    hint_type: str
    preferences: Preferences

class AnalyzeRequest(BaseModel):
    problem: Problem
    preferences: Preferences

class ExplainRequest(BaseModel):
    problem: Problem
    code: str
    preferences: Preferences

class MockCodeMentorAgent:
    """Mock version for testing when OpenAI quota is exceeded"""
    
    def __init__(self):
        self.demo_responses = {
            "concept": [
                "This problem involves understanding the core concept of hash tables for efficient lookups. Think about how you can store information to quickly find what you need later.",
                "The key concept here is using two pointers or sliding window technique. Consider how you might track positions or ranges efficiently.",
                "This relates to graph traversal concepts. Think about how you might explore connected nodes systematically."
            ],
            "pattern": [
                "This follows the 'Hash Map' pattern. You'll want to store values as you iterate and check for complements.",
                "This is a classic 'Two Pointers' pattern. Position one pointer at the start and another based on your strategy.",
                "This uses the 'Sliding Window' pattern. Think about expanding and contracting a window over your data."
            ],
            "approach": [
                "High-level approach: 1) Iterate through the array 2) For each element, check if its complement exists 3) Use a hash map to store seen elements for O(1) lookup",
                "Strategy: 1) Use two pointers 2) Move them based on the current sum compared to target 3) Adjust positions to find the solution",
                "Approach: 1) Use a sliding window 2) Expand when conditions aren't met 3) Contract when they are 4) Track the optimal result"
            ],
            "pseudo": [
                """Pseudocode:
1. Create empty hash map
2. For each number in array:
   - Calculate complement = target - current number
   - If complement exists in hash map:
     - Return [hash_map[complement], current_index]
   - Store current number and index in hash map
3. Return empty result if no solution""",
                """Pseudocode:
1. Initialize left = 0, right = array.length - 1
2. While left < right:
   - Calculate sum = array[left] + array[right]
   - If sum equals target: return [left, right]
   - If sum < target: increment left
   - If sum > target: decrement right
3. Return no solution found"""
            ],
            "sketch": [
                f"""Code skeleton in Python:
```python
def solution(nums, target):
    seen = {{}}  # hash map to store num -> index
    
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return [seen[complement], i]
        seen[num] = i
    
    return []  # no solution found
```""",
                f"""Code structure in Python:
```python
def solution(nums, target):
    left, right = 0, len(nums) - 1
    
    while left < right:
        current_sum = nums[left] + nums[right]
        if current_sum == target:
            return [left, right]
        elif current_sum < target:
            left += 1
        else:
            right -= 1
    
    return []
```"""
            ]
        }
    
    def generate_hint(self, request: HintRequest) -> str:
        """Generate mock hints for testing"""
        hint_type = request.hint_type
        problem_title = request.problem.title
        language = request.preferences.language
        tone = request.preferences.tone
        
        # Get base response
        responses = self.demo_responses.get(hint_type, ["Think about the problem step by step."])
        base_response = random.choice(responses)
        
        # Customize based on preferences
        if tone == "encouraging":
            prefix = "Great question! "
        elif tone == "professional":
            prefix = "To approach this systematically: "
        elif tone == "casual":
            prefix = "Hey! So for this one: "
        else:
            prefix = "Let me break this down: "
        
        # Add language-specific notes for code sketches
        if hint_type == "sketch" and language != "python":
            base_response = base_response.replace("Python", language.title())
            if language == "javascript":
                base_response = base_response.replace("def ", "function ").replace(":", " {")
            elif language == "java":
                base_response = base_response.replace("def ", "public int[] ").replace(":", " {")
        
        return f"{prefix}{base_response}\n\n💡 This is a demo response. Connect your OpenAI API key for full AI-powered hints!"
    
    def analyze_problem(self, request: AnalyzeRequest) -> str:
        """Generate mock problem analysis"""
        problem = request.problem
        
        analysis = f"""📊 **Problem Analysis for "{problem.title}"**

🎯 **Problem Type**: {problem.difficulty} - {', '.join(problem.tags[:2]) if problem.tags else 'Algorithm Problem'}

🔍 **Key Insights**:
- This problem tests your understanding of efficient data structures
- Time complexity optimization is crucial here
- Consider the trade-offs between space and time complexity

⚡ **Common Approaches**:
1. Brute force: O(n²) time, O(1) space
2. Optimized: O(n) time, O(n) space using hash map
3. Alternative: Two pointers if array is sorted

⚠️ **Common Pitfalls**:
- Not handling edge cases (empty array, single element)
- Index out of bounds errors
- Not considering duplicate values

📚 **Prerequisites**:
- Hash tables/dictionaries
- Array iteration patterns
- Time/space complexity analysis

💡 This is a demo analysis. Connect your OpenAI API key for personalized AI insights!"""
        
        return analysis
    
    def explain_code(self, request: ExplainRequest) -> str:
        """Generate mock code explanation"""
        code_lines = len(request.code.split('\n'))
        
        explanation = f"""💬 **Code Explanation**

📝 **What your code does**:
Your solution ({code_lines} lines) appears to be working on the "{request.problem.title}" problem.

✅ **Approach Analysis**:
- The logic flow looks reasonable for this type of problem
- You're using appropriate data structures for the task

🔍 **Complexity Analysis**:
- Time Complexity: Likely O(n) or O(n²) depending on the approach
- Space Complexity: Depends on auxiliary data structures used

💡 **Suggestions**:
- Consider edge cases (empty inputs, single elements)
- Think about code readability and variable naming
- Test with different input sizes

🚀 **Alternative Approaches**:
- Hash map approach for O(n) time complexity
- Two pointers technique if applicable
- Consider space-time trade-offs

💡 This is a demo explanation. Connect your OpenAI API key for detailed AI-powered code analysis!"""
        
        return explanation

# Initialize the mock agent
mentor_agent = MockCodeMentorAgent()

# API Routes (same as before)
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy (demo mode)",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "mode": "demo"
    }

@app.post("/hint")
async def get_hint(request: HintRequest):
    """Get progressive hints for a problem"""
    try:
        hint = mentor_agent.generate_hint(request)
        return {
            "hint": hint,
            "hint_type": request.hint_type,
            "timestamp": datetime.now().isoformat(),
            "mode": "demo"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze")
async def analyze_problem(request: AnalyzeRequest):
    """Analyze a problem and provide insights"""
    try:
        analysis = mentor_agent.analyze_problem(request)
        return {
            "analysis": analysis,
            "timestamp": datetime.now().isoformat(),
            "mode": "demo"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/explain")
async def explain_code(request: ExplainRequest):
    """Explain user's code and provide feedback"""
    try:
        explanation = mentor_agent.explain_code(request)
        return {
            "explanation": explanation,
            "timestamp": datetime.now().isoformat(),
            "mode": "demo"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Code Mentor Agent API - Demo Mode",
        "version": "1.0.0",
        "mode": "demo",
        "note": "Connect OpenAI API key for full functionality",
        "endpoints": {
            "health": "/health",
            "hint": "/hint",
            "analyze": "/analyze", 
            "explain": "/explain"
        }
    }

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "False").lower() == "true"
    
    print("🧠 Code Mentor Agent - Demo Mode")
    print("⚠️  Using mock responses for testing")
    print("💡 Add OpenAI API credits to enable full AI functionality")
    print(f"🚀 Starting server on port {port}")
    
    uvicorn.run(
        "demo_main:app",
        host="0.0.0.0",
        port=port,
        reload=debug,
        log_level="info" if not debug else "debug"
    )
