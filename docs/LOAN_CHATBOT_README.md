# 🏦 Bank Loan Agent - Streamlit Chatbot

A modern, AI-powered loan application chatbot built with Streamlit and Claude AI. Users can apply for loans through a conversational interface or structured form, with real-time status updates and AI-driven assessment.

## Features

### 🤖 Conversational AI Chat
- **Natural Language Processing**: Chat with an AI agent about your loan needs
- **Automatic Data Extraction**: The agent automatically extracts loan information from conversations
- **Smart Responses**: Claude provides personalized guidance and next steps

### 📝 Flexible Application Methods
- **Chat Mode**: Apply for a loan through natural conversation
- **Form Mode**: Fill out a structured form with all required fields
- **Hybrid Approach**: Use both methods seamlessly

### ✅ Automated Decision Engine
- **Real-Time Status**: Application status updates automatically based on provided data
- **Smart Assessment**: Decision logic based on:
  - **Credit Score**: 750+ for approval consideration
  - **Debt-to-Income Ratio**: < 40% preferred
  - **Age Verification**: Minimum 21 years required
  - **Employment Status**: Type is recorded for assessment

### 📊 Application Dashboard
- **Status Display**: Visual indicators for application status (Approved, Rejected, Pending)
- **Application Summary**: Comprehensive view of all submitted details
- **Application History**: Track multiple applications
- **Financial Metrics**: Estimated monthly payments and financial ratios

### 💾 Data Persistence
- Application history stored in session state
- Easy review of previous applications
- Export-ready data structure

## Input Parameters

The application collects the following information from users:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| Applicant ID | String | Yes | Unique identifier for the applicant |
| Age | Integer | Yes | Age in years (18-100) |
| Income | Integer | Yes | Annual income in USD |
| Employment Type | String | Yes | employed, self-employed, student, unemployed |
| Credit Score | Integer | Yes | FICO score (300-850) |
| Loan Amount | Integer | Yes | Requested loan amount in USD |
| Tenure | Integer | Yes | Loan duration in months (6-360) |
| Existing Liabilities | Integer | No | Current outstanding debts in USD |
| Location | String | Yes | City and State (e.g., "San Francisco, CA") |
| Application Timestamp | DateTime | Auto | Automatically captured submission time |

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Anthropic API key

### Setup Steps

1. **Clone or download the project**
   ```bash
   cd /home/ubuntu/Desktop/demo
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file in the project directory:
   ```
   ANTHROPIC_API_KEY=your_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run loan_chatbot.py
   ```

5. **Access the application**
   Open your browser and navigate to `http://localhost:8501`

## Usage Guide

### Method 1: Chat with AI Agent

1. Navigate to the **💬 Chat** tab
2. Start the conversation with something like:
   - "I'd like to apply for a loan"
   - "I need $50,000 for a home improvement"
   - "Tell me about loan options"

3. The agent will guide you through providing required information
4. Provide details naturally: "I'm 35 years old, earn $75,000 annually..."
5. The AI extracts and validates information automatically
6. Your application status updates as information is collected

### Method 2: Structured Form

1. Navigate to the **📝 Application Form** tab
2. Fill in all required fields:
   - Personal Information (Age, Income, Employment)
   - Loan Details (Amount, Tenure, Credit Score)
   - Financial Information (Existing Liabilities)
   - Location
3. Click **Submit Application**
4. View results in the **✅ Status** tab

### Checking Application Status

1. Navigate to the **✅ Status** tab
2. View:
   - **Application Status**: Approved, Rejected, or Pending
   - **Application Number**: Unique reference for tracking
   - **Submission Timestamp**: When the application was submitted
   - **Assessment Details**: Credit score, debt ratio, estimated payments

### Application Decision Criteria

**✅ Approved When:**
- Credit Score ≥ 750
- Debt-to-Income Ratio < 40%
- Age ≥ 21

**⏳ Pending When:**
- Some information is still being collected
- Criteria fall in the moderate range

**❌ Rejected When:**
- Credit Score < 600
- Debt-to-Income Ratio > 60%
- Age < 21

## Application Sections

### 1. Chat Tab (💬)
- Real-time conversation with AI agent
- Automatic data extraction
- Chat history display
- Natural language interaction

### 2. Application Form Tab (📝)
**Personal Information Section:**
- Applicant ID
- Age
- Annual Income
- Employment Type

**Loan Details Section:**
- Credit Score (slider: 300-850)
- Loan Amount
- Tenure in Months
- Location

**Financial Information Section:**
- Existing Liabilities (current debts)

### 3. Status Tab (✅)
**Application Status Card:**
- Status indicator (Approved/Rejected/Pending)
- Application number
- Submission timestamp

**Application Details:**
- All submitted information in table format
- Easy-to-read summary

**Assessment Metrics:**
- Credit Score assessment
- Debt-to-Income Ratio calculation
- Estimated Monthly Payment

## Sidebar Features

- **Application ID**: Current application reference
- **View Summary**: Quick access to application details
- **New Application**: Start fresh with a new loan application
- **Previous Applications**: History of past applications with quick status view

## Technical Details

### Architecture
- **Frontend**: Streamlit for responsive UI
- **AI Backend**: Anthropic Claude API for natural language processing
- **Data Management**: Session state for in-memory storage
- **Decision Engine**: Rule-based assessment logic

### Key Components

**chat_with_agent()**: Sends user messages to Claude with application context
**extract_data_from_response()**: Parses user input to extract structured data
**get_loan_status()**: Evaluates eligibility based on decision criteria
**display_application_status()**: Renders status with visual indicators
**initialize_session_state()**: Sets up session variables

## Styling

The application features:
- Modern gradient header with purple theme
- Color-coded status indicators (Green=Approved, Red=Rejected, Yellow=Pending)
- Responsive two-column form layout
- Styled chat messages with visual distinction
- Clean data tables with pandas integration

## Example Conversation

```
User: "Hi, I want to apply for a loan"
Agent: "Welcome to our loan application service! I'm here to help you apply for a loan.
To get started, could you please provide me with the following information:
1. Your Applicant ID or reference number
2. Your age
3. Your annual income
Let's begin with your Applicant ID?"

User: "My ID is APPL123456, I'm 32 years old, and I make $85,000 per year"
Agent: "Thank you! I've noted that you're 32 years old with an annual income of $85,000.
Now, what is your current employment type? (employed, self-employed, student, or unemployed)"

User: "I'm employed"
Agent: "Great! Now, what's your credit score? (This typically ranges from 300 to 850)"

User: "My credit score is 750"
Agent: "Excellent credit score! How much would you like to borrow, and for how long?
For example: '$50,000 for 60 months'"
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'streamlit'"
**Solution**: Install dependencies with `pip install -r requirements.txt`

### "API key error" or "Authentication failed"
**Solution**: Ensure your `.env` file contains a valid `ANTHROPIC_API_KEY`

### Chat not responding
**Solution**: Check your API key and internet connection

### Application status not updating
**Solution**: Fill out all required fields in the form for automatic status calculation

## Customization

### Modify Decision Criteria
Edit the `get_loan_status()` function in `loan_chatbot.py`:
```python
def get_loan_status(loan_data):
    # Adjust credit score, income, and age thresholds here
    if credit_score >= 750:  # Modify this value
        return "approved"
```

### Change Application Fields
Add new fields in `initialize_session_state()`:
```python
st.session_state.loan_data["new_field"] = ""
```

### Customize AI Behavior
Modify the `system_prompt` in `chat_with_agent()`:
```python
system_prompt = """You are a helpful Bank Loan Agent. 
[Add your custom instructions here]
"""
```

## Future Enhancements

- [ ] Document upload for income verification
- [ ] Real-time credit check integration
- [ ] Email notifications for status updates
- [ ] PDF report generation
- [ ] Database backend for persistent storage
- [ ] Admin dashboard for loan officers
- [ ] Multi-language support
- [ ] SMS notifications

## API Limits

- Claude API rate limits apply (check your plan)
- Session data resets on page refresh
- Maximum chat history retained in session

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review application logs in the terminal
3. Verify API key configuration
4. Test with sample data first

## License

This project is provided as-is for loan application purposes.

## Version

**v1.0.0** - Initial release with chat and form-based application methods
