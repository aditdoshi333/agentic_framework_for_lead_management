# 🏢 Nettsplore Lead Management System

A sophisticated multi-agent AI system designed for investment companies to handle lead conversations, document processing, and meeting scheduling. Built specifically for **Nettsplore Marketers Private Limited** to streamline mutual fund investment workflows.

## 🌟 Features

### Core Capabilities
- **🤖 Multi-Agent Architecture**: Intelligent routing between specialized agents
- **💬 Conversation Processing**: Handles lead conversations based on company SOP
- **📋 Document Management**: Processes KYC documents for residents and NRIs  
- **📅 Meeting Scheduling**: Integrates with Google Calendar for advisor consultations
- **🎯 Lead Classification**: Automatically categorizes leads (cold/warm/hot)
- **📊 Clean Logging**: Super clear logs showing agent decisions and routing

### Agent Types
- **🧠 Planning Agent**: Orchestrates workflow and routes to appropriate agents
- **💭 Conversation Agent**: Generates SOP-compliant responses for leads
- **📄 Document Agent**: Validates and stores identification documents *(Coming Soon)*
- **📅 Scheduler Agent**: Manages meeting bookings with advisors *(Coming Soon)*

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Conversation   │───▶│  Planning Agent  │───▶│ Conversation    │
│     JSON        │    │                  │    │    Agent        │
│                 │    │  • Analyzes      │    │                 │
│ • conversation  │    │  • Routes        │    │ • SOP-compliant │
│ • messages      │    │  • Orchestrates  │    │ • Context-aware │
│ • timestamps    │    │                  │    │ • Professional  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- `uv` package manager
- Gemini API key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd nettsplore-lead-management
   ```

2. **Install dependencies**
   ```bash
   uv sync
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Add your GEMINI_API_KEY to .env
   ```

4. **Run the system**
   ```bash
   uv run python main_lead_management.py
   ```

## 📋 Usage

### Running Test Scenarios

The system includes 9 SOP-based test scenarios:

```bash
uv run python main_lead_management.py
```

**Available Test Scenarios:**
1. **Stage 1**: Initial Hello
2. **Stage 2**: Investment Interest  
3. **Stage 3**: Ready for Documents
4. **Stage 4**: Document Follow-up
5. **Stage 5**: IIN Process
6. **Stage 6**: E-Mandate Setup
7. **Stage 7**: Scheme Recommendation & Consultation
8. **Stage 8**: Transaction Issue (Insufficient Balance)
9. **Stage 9**: NRI Client

### Input Format

The system accepts conversation JSON in this format:

```json
{
  "conversation_id": "conv_12345",
  "messages": [
    {
      "timestamp": "2025-01-15T10:30:00Z",
      "sender": "client",
      "message": "Hi, I want to start investing in mutual funds"
    },
    {
      "timestamp": "2025-01-15T10:35:00Z", 
      "sender": "system",
      "message": "Dear Sir/Ma'am, Greetings from Nettsplore..."
    }
  ]
}
```

### Sample Output

```
🧠 PLANNER ANALYSIS:
   This is a new lead conversation. I need to generate a welcome response.
   👉 Routing to: ConversationAgent

💭 CONVERSATION ANALYSIS:
   The client has sent a simple 'Hello'. This is the initial contact stage...

🎯 NETTSPLORE RESPONSE:
==================================================
💬 Dear Sir/Ma'am, Greetings from Nettsplore Marketers Private Limited!
==================================================
📝 Type: welcome_and_qualification
🏷️  Classification: cold
⚡ Priority: medium
```

## 📁 Project Structure

```
code/
├── agentLoop/              # Core agent orchestration
│   ├── agents.py          # Individual agent execution
│   ├── flow.py            # Main workflow orchestration  
│   ├── contextManager.py  # Execution context management
│   └── ...
├── config/                # Configuration files
│   ├── agent_config.yaml  # Agent definitions and settings
│   └── mcp_server_config.yaml # MCP server configurations
├── prompts/               # Agent prompts
│   ├── conversation_agent_prompt.txt # Conversation agent SOP
│   └── planning_agent_prompt.txt     # Planning agent logic
├── test_data/             # Test conversation scenarios
│   ├── stage1_initial_hello.json
│   ├── stage2_investment_interest.json
│   └── ...
├── mcp_servers/           # MCP server implementations
├── browserMCP/            # Browser automation (future)
└── main_lead_management.py # Main entry point
```

## 🎯 SOP Compliance

The system follows **Nettsplore Marketers Private Limited** Standard Operating Procedures:

### Document Requirements

**Resident Indians:**
- Latest Aadhaar Card
- PAN Card  
- Cancelled Cheque
- Mobile & Email verification
- Occupation details
- Income range
- Nominee details

**Non-Resident Indians (NRI):**
- Latest Aadhaar Card
- PAN Card
- Cancelled Cheque
- Passport
- Tax Identity Card for respective country
- Mobile & Email verification
- Occupation & Income details
- Nominee details

### Investment Process Flow
1. **Initial Contact** → Welcome & Qualification
2. **Investment Discussion** → Amount & Risk Assessment  
3. **Document Collection** → KYC Requirements
4. **IIN Process** → NSE Registration
5. **E-Mandate Setup** → Bank Authorization
6. **Scheme Selection** → Fund Recommendations
7. **Investment Execution** → SIP/Lumpsum Setup
8. **Ongoing Support** → Transaction Management

## ⚙️ Configuration

### Agent Configuration (`config/agent_config.yaml`)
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

### Environment Variables
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

## 🧪 Testing

Run different conversation scenarios:

```bash
# Test initial contact
uv run python main_lead_management.py
# Choose option 1 (test file) → Select scenario 1

# Test investment interest  
# Choose option 1 (test file) → Select scenario 2

# Test document collection
# Choose option 1 (test file) → Select scenario 3
```

## 🔮 Future Enhancements

### Phase 2 - Document Processing
- **Document Agent**: Automated KYC validation
- **Database Integration**: Secure document storage
- **OCR Processing**: Extract data from uploaded documents

### Phase 3 - Meeting Scheduling  
- **Scheduler Agent**: Google Calendar integration
- **Availability Management**: Advisor calendar sync
- **Automated Booking**: Meeting confirmation workflows

### Phase 4 - Advanced Features
- **Lead Scoring**: ML-based lead qualification
- **Portfolio Analysis**: Investment recommendation engine
- **Multi-channel Support**: WhatsApp, Email, SMS integration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is proprietary software developed for **Nettsplore Marketers Private Limited**.

## 🆘 Support

For support and questions:
- **Email**: nettsplore@gmail.com
- **Company**: Nettsplore Marketers Private Limited

---

**Built with ❤️ for Nettsplore Marketers Private Limited** 


