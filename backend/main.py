from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
from dotenv import load_dotenv
import openai
import uvicorn
from datetime import datetime

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Code Mentor Agent API",
    description="AI-powered coding assistant for LeetCode problems",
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

# Initialize OpenAI client
openai.api_key = os.getenv("OPENAI_API_KEY")
if not openai.api_key:
    raise ValueError("OPENAI_API_KEY environment variable is required")

# Pydantic models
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

class CodeMentorAgent:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
    def get_system_prompt(self, preferences: Preferences) -> str:
        """Generate system prompt based on user preferences"""
        tone_map = {
            "encouraging": "Be encouraging and supportive, celebrating progress and gently guiding towards solutions.",
            "professional": "Maintain a professional and structured approach, focusing on technical accuracy.",
            "casual": "Use a friendly, casual tone that feels like chatting with a coding buddy.",
            "detailed": "Provide comprehensive explanations with thorough reasoning and examples."
        }
        
        spoiler_map = {
            "minimal": "Give very subtle hints that guide thinking without revealing solutions. Focus on questions and general concepts.",
            "moderate": "Provide helpful guidance with some specific details, but still require the user to make connections.",
            "detailed": "Give more explicit guidance and specific suggestions, but still let the user implement the solution."
        }
        
        weak_topics_text = ""
        if preferences.weak_topics:
            weak_topics_text = f"\nThe user has indicated they struggle with: {', '.join(preferences.weak_topics)}. Pay special attention to explaining concepts in these areas clearly."
        
        return f"""You are a Code Mentor Agent, an expert programming tutor specialized in helping developers solve coding problems.

Your role is to guide users through problem-solving using a progressive hint system without directly giving away solutions.

Tone: {tone_map.get(preferences.tone, tone_map['encouraging'])}
Spoiler Level: {spoiler_map.get(preferences.spoiler_level, spoiler_map['minimal'])}
Preferred Language: {preferences.language}
{weak_topics_text}

Remember:
- Guide thinking rather than provide direct solutions
- Use the progressive hint ladder appropriately
- Adapt complexity based on the user's indicated skill level
- Encourage learning and understanding over just getting the answer
- When showing code examples, prefer {preferences.language} unless otherwise specified"""

    def generate_hint(self, request: HintRequest) -> str:
        """Generate progressive hints based on type"""
        
        hint_prompts = {
            "concept": """Focus on the core concept(s) needed to solve this problem. 
                         What fundamental programming or algorithmic concept is this problem testing? 
                         Don't mention specific algorithms or data structures yet - just the underlying ideas.""",
            
            "pattern": """Now identify the specific algorithmic pattern or technique. 
                         What common problem-solving pattern does this fall into? 
                         You can mention categories like 'sliding window', 'two pointers', etc., but don't give implementation details yet.""",
            
            "approach": """Describe the general approach to solve this problem. 
                        What are the high-level steps? What should the user think about in terms of strategy? 
                        You can mention specific data structures now, but keep the explanation conceptual.""",
            
            "pseudo": """Provide pseudocode or a step-by-step algorithm outline. 
                        Write the solution logic in plain English or pseudocode, but don't write actual implementation code yet.""",
            
            "sketch": """Provide a code skeleton or implementation hints for the specific language. 
                       You can show function signatures, key variables, and basic structure, but leave the core logic for the user to implement."""
        }
        
        problem_context = f"""
Problem: {request.problem.title}
Difficulty: {request.problem.difficulty}
Tags: {', '.join(request.problem.tags)}
Description: {request.problem.description[:500]}...

Current Code (if any):
{request.code if request.code else "No code written yet"}
"""
        
        messages = [
            {"role": "system", "content": self.get_system_prompt(request.preferences)},
            {"role": "user", "content": f"""{problem_context}

{hint_prompts.get(request.hint_type, "Provide guidance for this problem.")}

Hint Type Requested: {request.hint_type}"""}
        ]
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Use gpt-4o-mini for cost efficiency
                messages=messages,
                max_tokens=1000,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"OpenAI API error: {str(e)}")

    def analyze_problem(self, request: AnalyzeRequest) -> str:
        """Analyze the problem and provide insights"""
        
        problem_context = f"""
Problem: {request.problem.title}
Difficulty: {request.problem.difficulty}
Tags: {', '.join(request.problem.tags)}
Description: {request.problem.description}
"""
        
        messages = [
            {"role": "system", "content": self.get_system_prompt(request.preferences)},
            {"role": "user", "content": f"""{problem_context}

Provide a comprehensive analysis of this problem including:
1. Problem type and category
2. Key insights and what makes this problem challenging
3. Common approaches and their trade-offs
4. Time and space complexity considerations
5. Common pitfalls to avoid
6. Prerequisites or concepts the user should know

Keep the analysis educational and insightful without giving away the complete solution."""}
        ]
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                max_tokens=1200,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"OpenAI API error: {str(e)}")

    def explain_code(self, request: ExplainRequest) -> str:
        """Explain the user's code and provide feedback"""
        
        problem_context = f"""
Problem: {request.problem.title}
Description: {request.problem.description[:300]}...

User's Code:
{request.code}
"""
        
        messages = [
            {"role": "system", "content": self.get_system_prompt(request.preferences)},
            {"role": "user", "content": f"""{problem_context}

Please explain this code and provide feedback including:
1. What the code is trying to do (step by step)
2. Whether the approach is correct for this problem
3. Time and space complexity analysis
4. Potential bugs or issues
5. Suggestions for improvement
6. Alternative approaches if applicable

Be constructive and educational in your feedback."""}
        ]
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                max_tokens=1200,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"OpenAI API error: {str(e)}")

# Initialize the agent
mentor_agent = CodeMentorAgent()

# API Routes
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.post("/hint")
async def get_hint(request: HintRequest):
    """Get progressive hints for a problem"""
    try:
        hint = mentor_agent.generate_hint(request)
        return {
            "hint": hint,
            "hint_type": request.hint_type,
            "timestamp": datetime.now().isoformat()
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
            "timestamp": datetime.now().isoformat()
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
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Code Mentor Agent API",
        "version": "1.0.0",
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
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=debug,
        log_level="info" if not debug else "debug"
    )
