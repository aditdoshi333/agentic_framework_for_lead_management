# 🚀 Setup Guide - Nettsplore Lead Management System

## 📋 Prerequisites

- **Python 3.8+** 
- **`uv` package manager** (recommended) or `pip`
- **Gemini API Key** from Google AI Studio

## ⚡ Quick Setup

### 1. Clone and Navigate
```bash
git clone <your-repo-url>
cd nettsplore-lead-management
```

### 2. Install Dependencies
```bash
# Using uv (recommended)
uv sync

# OR using pip
pip install -r requirements.txt
```

### 3. Configure Environment
Create a `.env` file in the root directory:

```bash
# Create .env file
touch .env
```

Add the following content to your `.env` file:
```env
# Google Gemini API Key (Required)
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### 4. Get Your Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key and replace `your_actual_gemini_api_key_here` in `.env`

### 5. Test the System
```bash
uv run python main_lead_management.py
```

## 🧪 Testing Different Scenarios

The system includes 9 pre-built test scenarios based on Nettsplore's SOP:

1. **Stage 1**: Initial Hello
2. **Stage 2**: Investment Interest
3. **Stage 3**: Ready for Documents  
4. **Stage 4**: Document Follow-up
5. **Stage 5**: IIN Process
6. **Stage 6**: E-Mandate Setup
7. **Stage 7**: Scheme Recommendation
8. **Stage 8**: Transaction Issues
9. **Stage 9**: NRI Client

## 📂 Project Structure Overview

```
nettsplore-lead-management/
├── main_lead_management.py    # 🎯 Main entry point
├── config/
│   ├── agent_config.yaml     # 🤖 Agent configurations
│   └── mcp_server_config.yaml # 🔗 Server configurations
├── prompts/
│   ├── conversation_agent_prompt.txt # 💬 SOP-based responses
│   └── planning_agent_prompt.txt     # 🧠 Routing logic
├── test_data/                # 📋 Test conversation scenarios
│   ├── stage1_initial_hello.json
│   ├── stage2_investment_interest.json
│   └── ... (9 total scenarios)
├── agentLoop/               # 🔄 Core orchestration engine
└── sample_SOP.csv          # 📋 Nettsplore's Standard Operating Procedures
```

## 🔧 Configuration Files

### Agent Configuration (`config/agent_config.yaml`)
Defines which agents are active and their settings:
```yaml
agents:
  PlannerAgent:
    prompt_file: "prompts/planning_agent_prompt.txt"
    model: "gemini"
    mcp_servers: []
  
  ConversationAgent:
    prompt_file: "prompts/conversation_agent_prompt.txt"
    model: "gemini" 
    mcp_servers: []
```

### Environment Variables (`.env`)
```env
# Required
GEMINI_API_KEY=your_api_key_here

# Optional (for future features)
# OPENAI_API_KEY=your_openai_key
# DATABASE_URL=sqlite:///leads.db
# LOG_LEVEL=INFO
```

## 🐛 Troubleshooting

### Common Issues

**1. Missing API Key Error**
```
ValueError: Missing key inputs argument! To use the Google AI API, provide (api_key) arguments.
```
**Solution**: Make sure your `.env` file contains a valid `GEMINI_API_KEY`

**2. Module Not Found Error**
```
ModuleNotFoundError: No module named 'mcp'
```
**Solution**: Run `uv sync` to install all dependencies

**3. Permission Errors**
**Solution**: Make sure you have write permissions in the project directory

### Verification Steps

1. **Check Python Version**: `python --version` (should be 3.8+)
2. **Check uv Installation**: `uv --version`
3. **Verify Dependencies**: `uv run python -c "import google.generativeai; print('✅ Gemini OK')"`
4. **Test API Key**: Run the system and try Stage 1 scenario

## 📞 Support

If you encounter issues:
1. Check this troubleshooting guide
2. Verify all prerequisites are met
3. Contact: nettsplore@gmail.com

## 🎉 You're Ready!

Once setup is complete, run:
```bash
uv run python main_lead_management.py
```

Choose a test scenario and watch the AI agents handle lead conversations according to Nettsplore's SOP! 🚀 