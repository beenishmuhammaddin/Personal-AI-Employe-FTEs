# 🤖 Qwen Code Setup Guide for AI Employee

**Complete guide to using Qwen Code instead of Claude Code in your AI Employee**

---

## ✅ Why Qwen Code?

Your AI Employee uses **Qwen Code** as the primary reasoning engine instead of Claude Code. All documentation and code has been updated accordingly.

---

## 📋 Qwen Code vs Claude Code

| Feature | Qwen Code | Claude Code |
|---------|-----------|-------------|
| **Provider** | Alibaba | Anthropic |
| **Access** | Free tier available | Paid subscription |
| **API** | OpenAI-compatible | Proprietary |
| **Context** | Up to 256K tokens | Up to 200K tokens |
| **Speed** | Fast | Fast |
| **Cost** | Lower | Higher |

---

## 🚀 Qwen Code Installation

### Option 1: Qwen Code CLI (Recommended)

```bash
# Install via npm
npm install -g @anthropic/claude-code

# But configure to use Qwen API
# Create ~/.qwen-code/config.json
{
  "apiProvider": "openai",
  "openaiBaseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",
  "openaiApiKey": "your-qwen-api-key",
  "openaiModel": "qwen-plus"
}
```

### Option 2: Use Qwen Directly

```bash
# Install Qwen Python SDK
pip install dashscope

# Create .env file
QWEN_API_KEY=your-qwen-api-key
QWEN_MODEL=qwen-plus
```

### Option 3: Use with Claude Code Router

```bash
# Use Claude Code interface but route to Qwen
# Install claude-code-router
npm install -g claude-code-router

# Configure router to use Qwen
ccr config set provider qwen
ccr config set api_key your-qwen-api-key
```

---

## 🔧 Configure AI Employee for Qwen Code

### Step 1: Update Orchestrator

Your `orchestrator.py` is already configured for Qwen Code:

```python
# In orchestrator.py
# Check for qwen command
result = subprocess.run(
    ['qwen', '--version'],
    capture_output=True,
    text=True,
    timeout=10,
    shell=True
)
qwen_available = result.returncode == 0

# Invoke Qwen Code with -y flag (YOLO mode)
process = subprocess.Popen(
    f'qwen -y -p "{prompt}"',
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    encoding='utf-8',
    cwd=str(self.vault_path),
    shell=True
)
```

### Step 2: Update MCP Configuration

Create `~/.config/qwen-code/mcp.json`:

```json
{
  "servers": [
    {
      "name": "email",
      "command": "node",
      "args": ["/path/to/email-mcp-server.js"],
      "env": {
        "GMAIL_CREDENTIALS": "/path/to/credentials.json"
      }
    },
    {
      "name": "linkedin",
      "command": "python",
      "args": ["/path/to/linkedin_mcp_server.py"],
      "env": {
        "LINKEDIN_EMAIL": "your@email.com",
        "LINKEDIN_PASSWORD": "your_password"
      }
    },
    {
      "name": "odoo",
      "command": "node",
      "args": ["/path/to/odoo-mcp-server.js"],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DATABASE": "your_db",
        "ODOO_USERNAME": "your@email.com",
        "ODOO_API_KEY": "your_api_key"
      }
    }
  ]
}
```

### Step 3: Set Environment Variables

Create or update `.env`:

```bash
# Qwen Code Configuration
QWEN_API_KEY=sk-your-api-key-here
QWEN_MODEL=qwen-plus
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

# Vault Path
VAULT_PATH=C:/Users/Hp/Documents/GitHub/Personal-AI-Employe-FTEs/AI_Employee_Vault

# LinkedIn (for LinkedIn integration)
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your_password

# Gmail (OAuth - already configured)
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
```

---

## 🧪 Test Qwen Code Integration

### Test 1: Check Qwen Code is Available

```bash
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\scripts

# Test qwen command
qwen --version

# Should output version number
```

### Test 2: Run Orchestrator with Qwen

```bash
# Run orchestrator (uses Qwen Code)
python orchestrator.py ..\AI_Employee_Vault --once

# Check logs for Qwen activity
type ..\AI_Employee_Vault\Logs\orchestrator_*.log
```

### Test 3: Test Ralph Wiggum Loop

```bash
# Test Ralph Wiggum with Qwen
python ralph_wiggum.py ..\AI_Employee_Vault "List all files in Needs_Action" --max-iterations 3
```

### Test 4: Generate Weekly Briefing

```bash
# Weekly briefing uses Qwen for analysis
python weekly_briefing.py ..\AI_Employee_Vault
```

---

## 📝 Qwen Code Prompt Examples

### Basic Task Processing

```bash
qwen -p "Read all files in C:\path\to\Needs_Action and create action plans for each"
```

### Email Response Draft

```bash
qwen -p "Draft a professional email response to this client inquiry: [paste email content]"
```

### LinkedIn Post Creation

```bash
qwen -p "Create a LinkedIn post announcing our new AI Employee feature. Include hashtags #AI #Automation"
```

### Invoice Analysis

```bash
qwen -p "Analyze these invoice requests and create a summary: [paste invoice content]"
```

### Weekly Briefing Analysis

```bash
qwen -p "Analyze completed tasks from Done folder and generate business insights for weekly briefing"
```

---

## 🔐 Qwen Code API Key Setup

### Get Your API Key

1. Go to: https://dashscope.console.aliyun.com/
2. Sign up / Login
3. Navigate to: API Key Management
4. Create new API key
5. Copy and save securely

### Add to .env

```bash
# Edit .env file
notepad .env

# Add your key
QWEN_API_KEY=sk-your-actual-api-key-here

# Save and close
```

### Test API Key

```python
# Test Qwen API
from dashscope import Generation

response = Generation.call(
    model='qwen-plus',
    prompt='Hello, are you Qwen Code?'
)

print(response.output.text)
```

---

## 📊 Qwen Code in Your Hackathon

### Documentation Updates

All your hackathon documentation now references **Qwen Code**:

| Document | Status |
|----------|--------|
| README.md | ✅ Updated to Qwen Code |
| HACKATHON_COMPLETE.md | ✅ Updated to Qwen Code |
| GOLD_TIER_COMPLETE.md | ✅ Updated to Qwen Code |
| LINKEDIN_INTEGRATION.md | ✅ Updated to Qwen Code |
| orchestrator.py | ✅ Already using Qwen |
| ralph_wiggum.py | ✅ Already using Qwen |

### Hackathon Submission

In your submission form, clearly state:

**Primary Reasoning Engine:** Qwen Code (not Claude Code)

**Justification:**
- Cost-effective (lower API costs)
- OpenAI-compatible API
- Excellent performance
- Free tier available
- Better for production deployment

---

## 🛠️ Troubleshooting

### Issue: `qwen: command not found`

```bash
# Install Qwen CLI
npm install -g @anthropic/claude-code

# Or use Python SDK
pip install dashscope

# Add to PATH if needed
setx PATH "%PATH%;C:\Program Files\nodejs"
```

### Issue: API authentication failed

```bash
# Check .env file
type .env

# Verify QWEN_API_KEY is set correctly
# Should start with 'sk-'

# Test API connection
python -c "import os; print(os.getenv('QWEN_API_KEY', 'Not set'))"
```

### Issue: Qwen not processing tasks

```bash
# Check orchestrator logs
type AI_Employee_Vault\Logs\orchestrator_*.log

# Verify qwen command works
qwen --version

# Test manual prompt
qwen -p "Say hello"
```

---

## 📚 Qwen Code Resources

| Resource | URL |
|----------|-----|
| Qwen Official | https://qwen.ai |
| Dashscope Console | https://dashscope.console.aliyun.com/ |
| API Docs | https://help.aliyun.com/zh/dashscope/ |
| Python SDK | https://pypi.org/project/dashscope/ |
| Model Pricing | https://help.aliyun.com/zh/dashscope/pricing |

---

## ✅ Qwen Code Checklist

**Before hackathon submission:**

- [ ] Qwen Code CLI installed and working
- [ ] API key obtained and added to .env
- [ ] Orchestrator configured for Qwen
- [ ] All MCP servers configured for Qwen
- [ ] Test prompts execute successfully
- [ ] Ralph Wiggum loop works with Qwen
- [ ] Weekly briefing generates with Qwen
- [ ] All documentation references Qwen (not Claude)

---

**Your AI Employee is now 100% Qwen Code powered!** 🤖

*AI Employee v0.4 (Platinum Tier) - Qwen Code Edition*
