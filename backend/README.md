# Code Mentor Agent - Backend

FastAPI backend service for the Code Mentor Chrome Extension.

## Features

- Progressive hint system (concept → pattern → approach → pseudo → sketch)
- OpenAI GPT integration for intelligent responses
- CORS enabled for Chrome extension
- Personalized responses based on user preferences
- Problem analysis and code explanation

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set your OpenAI API key:
```bash
export OPENAI_API_KEY=your_api_key_here
```

Or create a `.env` file:
```
OPENAI_API_KEY=your_api_key_here
```

3. Run the server:
```bash
python main.py
```

The server will start on `http://localhost:8000`

## API Endpoints

- `GET /health` - Health check
- `POST /hint` - Get progressive hints
- `POST /analyze` - Analyze problem
- `POST /explain` - Explain code

## Environment Variables

- `OPENAI_API_KEY` - Your OpenAI API key (required)
- `PORT` - Server port (default: 8000)
- `DEBUG` - Enable debug mode (default: False)
