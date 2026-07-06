# 🚀 Quick Start Guide - Bank Loan Agent

Get your AI-powered loan chatbot running in 3 minutes!

## Step 1: Install Dependencies

```bash
cd /home/ubuntu/Desktop/demo
pip install -r requirements.txt
```

## Step 2: Verify API Key

Ensure your `.env` file has your Anthropic API key:

```bash
cat .env
# Should show: ANTHROPIC_API_KEY='sk-ant-...'
```

## Step 3: Run the Application

```bash
streamlit run loan_chatbot.py
```

Your browser should automatically open to `http://localhost:8501`

## 🎯 Quick Test

### Option A: Chat Mode (Most Natural)
1. Click the **💬 Chat** tab
2. Type: "Hi, I'd like to apply for a $50,000 loan"
3. Follow the agent's guidance
4. Provide: Age (30), Income ($60,000), Employment (employed), Credit Score (720)
5. Check status in the **✅ Status** tab

### Option B: Form Mode (Direct Input)
1. Click the **📝 Application Form** tab
2. Fill in sample values:
   - **Applicant ID**: SAMPLE001
   - **Age**: 35
   - **Income**: $80,000
   - **Employment**: employed
   - **Credit Score**: 750
   - **Loan Amount**: $50,000
   - **Tenure**: 60 months
   - **Location**: New York, NY
3. Click **Submit Application**
4. View status immediately

## 📊 What to Expect

### Approval Indicators
- ✅ **Credit Score**: 750+ (Excellent)
- ✅ **Debt-to-Income**: < 40% (Good)
- ✅ **Age**: 21+ (Qualified)
- → **Status**: APPROVED ✅

### Rejection Indicators
- ❌ **Credit Score**: < 600
- ❌ **Debt-to-Income**: > 60%
- ❌ **Age**: < 21
- → **Status**: REJECTED ❌

### Pending Status
- Information still being collected
- Borderline decision criteria
- → **Status**: PENDING ⏳

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Port 8501 already in use" | Kill previous: `pkill -f streamlit` |
| "API Key error" | Check `.env` file for valid key |
| "No module" error | Run: `pip install -r requirements.txt` |
| Chat not responding | Check internet connection & API key |

## 📝 Sample Test Cases

### Test 1: Strong Application (Should Approve)
```
Applicant ID: APP001
Age: 35
Income: $100,000
Employment: employed
Credit Score: 780
Loan Amount: $50,000
Tenure: 60 months
Location: New York, NY
Expected Result: ✅ APPROVED
```

### Test 2: Weak Credit (Should Reject)
```
Applicant ID: APP002
Age: 28
Income: $45,000
Employment: employed
Credit Score: 550
Loan Amount: $80,000
Tenure: 84 months
Location: Los Angeles, CA
Expected Result: ❌ REJECTED
```

### Test 3: Borderline (Should Be Pending)
```
Applicant ID: APP003
Age: 31
Income: $70,000
Employment: employed
Credit Score: 700
Loan Amount: $45,000
Tenure: 60 months
Location: San Francisco, CA
Expected Result: ⏳ PENDING
```

## 💡 Tips

1. **Natural Conversation**: In chat mode, you can say things like:
   - "I'm 30, earn $80k, credit score is 750, want $50k"
   - "I'd like a $100,000 loan for home improvement"
   - "Can you help me understand my eligibility?"

2. **Quick Form Filling**: In form mode:
   - Use the credit score slider for precise values
   - Location can be any city/state format
   - Tenure options: 6, 12, 24, 36, 48, 60, 84, 120 months

3. **Check Application History**: In the sidebar, expand "Previous Applications" to see all submitted loans

4. **New Applications**: Click "🔄 New Application" to reset and start fresh

## 🧪 Run Tests

Test the decision logic and data extraction:

```bash
python test_loan_chatbot.py
```

This will verify:
- ✅ Loan decision engine
- ✅ Data extraction from conversations
- ✅ Chat response generation
- ✅ Payment calculations
- ✅ Sample application data

## 📱 UI Overview

```
┌─────────────────────────────────────────┐
│  🏦 BANK LOAN AGENT                     │
│  Your AI-powered loan application       │
└─────────────────────────────────────────┘

│ Sidebar          │ Main Content                      │
│ ──────────       │ ────────────────────────────────  │
│ Application ID   │ 💬 Chat | 📝 Form | ✅ Status   │
│ View Summary     │                                   │
│ New Application  │ Chat/Form/Status Content        │
│ Previous Apps    │ Based on selected tab           │
└─────────────────┴─────────────────────────────────┘
```

## 🎓 Features Overview

| Feature | Description |
|---------|-------------|
| **Chat Tab** | Natural language conversation with AI |
| **Form Tab** | Structured form with validation |
| **Status Tab** | Real-time application status display |
| **Dashboard** | Track multiple applications |
| **Auto-Decision** | Instant approval/rejection based on criteria |
| **Payment Calculator** | Estimate monthly loan payments |

## 🔐 Security Notes

- API key stored in `.env` (not in code)
- Session data stored locally only
- No data sent to external services except Anthropic API
- Credentials never logged or displayed

## ⏱️ Performance

- Chat responses: 2-5 seconds
- Form submission: Instant
- Status updates: Real-time
- Payment calculations: < 1 second

## 🚪 Exit & Cleanup

To stop the application:

```bash
# Ctrl+C in terminal, or
pkill -f streamlit
```

## 📞 Support

- Check logs in the terminal for errors
- Verify `.env` configuration
- Test with provided sample data
- Run `test_loan_chatbot.py` for validation

## 🎉 You're Ready!

Your Bank Loan Agent is now ready to accept loan applications. Start with the Chat tab for the best experience!

**Happy lending! 🏦**
