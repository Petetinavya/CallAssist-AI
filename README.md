
# CallAssist AI – Real-Time Customer Support Copilot

## Project Overview

CallAssist AI is a real-time customer support copilot designed to assist customer service agents during conversations.

The application analyzes simulated customer and agent messages, detects customer intent and emotional signals, recommends relevant support procedures, and identifies potential compliance violations.

It also generates an automated post-call summary with a disposition code.

## Key Features

- Real-time simulated conversation processing
- Customer intent detection
- Customer emotion and distress detection
- SOP-based resolution recommendations
- Suggested agent responses
- Agent compliance monitoring
- Identity verification status tracking
- Conversation history
- Post-call summary generation
- Disposition code generation
- JSON call report download

## Technology Stack

- Python
- Streamlit
- JSON
- Python datetime module
- Rule-based text analysis

## System Architecture

1. Conversation Input:
   Customer and agent messages are entered through the Streamlit interface.

2. Intent Detection:
   Customer messages are analyzed using keyword-based rules.

3. Emotion Detection:
   The system identifies basic emotional signals and distress levels.

4. SOP Recommendation:
   A demonstration knowledge base provides relevant resolution steps and suggested responses.

5. Compliance Monitoring:
   Agent messages are checked for configured potential violations.

6. Post-Call Processing:
   The application generates a summary, disposition code, and downloadable JSON report.

## Project Structure

CallAssist_AI/
|
|-- app.py
|-- README.md
|-- requirements.txt

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Visual Studio Code

### Step 1: Clone the Repository

git clone YOUR_GITHUB_REPOSITORY_URL

cd CallAssist_AI

### Step 2: Install Dependencies

python -m pip install -r requirements.txt

### Step 3: Run the Application

python -m streamlit run app.py

### Step 4: Open the Application

Open the local URL displayed in the terminal:

http://localhost:8501

## Testing

The application was tested with the following scenarios:

1. Duplicate Payment:
   Detects a customer complaint about being charged twice.

2. Refund Request:
   Identifies refund-related customer intent.

3. Emotion Detection:
   Detects basic angry and frustrated language.

4. Security Compliance:
   Flags agent messages requesting customer passwords or OTPs.

5. Identity Verification:
   Flags configured account-information statements when identity verification is not marked complete.

6. Post-Call Summary:
   Generates conversation statistics, the latest customer concern, disposition code, and compliance report.

## Safe Failure Handling

When the system cannot identify a specific customer intent, it uses the General Inquiry fallback.

It advises the agent to search the approved knowledge base and escalate the issue if no verified answer is available.

The system does not claim that an unknown policy has been verified.

## Limitations

- Intent detection is keyword-based.
- Emotion detection is rule-based and does not use a trained emotion recognition model.
- Compliance monitoring checks configured phrases and cannot guarantee detection of every violation.
- SOP content is demonstration data and is not an actual organization's approved policy.
- Conversations are simulated through text input; there is no live telephone or speech recognition integration.
- Identity verification is manually recorded by the agent in the prototype.

## Future Enhancements

- Streaming speech-to-text integration
- WebSocket-based live transcript processing
- Retrieval-Augmented Generation (RAG)
- Vector database integration
- Advanced language-model-based intent detection
- Improved compliance monitoring
- Integration with customer support platforms

## Author

Developed as a prototype project for the Ziroverse Technologies assignment.

## Disclaimer

This application is an educational demonstration prototype. All recommendations and alerts should be reviewed by a human agent before being used in real customer-support operations.
