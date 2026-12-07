
import streamlit as st
from datetime import datetime
import json

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CallAssist AI | Agent Copilot",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #172554;
}

.subtitle {
    color: #64748b;
    font-size: 15px;
    margin-bottom: 20px;
}

.section-title {
    font-size: 20px;
    font-weight: 700;
    color: #172554;
    margin-top: 12px;
}

.status-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 18px;
    min-height: 105px;
}

.status-label {
    color: #64748b;
    font-size: 13px;
}

.status-value {
    color: #172554;
    font-size: 23px;
    font-weight: 750;
    margin-top: 8px;
}

.customer-bubble {
    background: #e0edff;
    padding: 14px;
    border-radius: 12px;
    margin: 8px 0;
    color: #172554;
}

.agent-bubble {
    background: #ffffff;
    border: 1px solid #dbe3ee;
    padding: 14px;
    border-radius: 12px;
    margin: 8px 0;
    color: #172554;
}

.small-muted {
    color: #64748b;
    font-size: 12px;
}

.alert-box {
    background: #fff1f2;
    border: 1px solid #fecdd3;
    border-radius: 10px;
    padding: 14px;
    color: #9f1239;
}

.success-box {
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-radius: 10px;
    padding: 14px;
    color: #065f46;
}

div.stButton > button {
    border-radius: 9px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_customer_intent" not in st.session_state:
    st.session_state.last_customer_intent = "General Inquiry"

if "last_emotion" not in st.session_state:
    st.session_state.last_emotion = "Calm / Neutral"

if "last_distress" not in st.session_state:
    st.session_state.last_distress = "Low"

if "call_ended" not in st.session_state:
    st.session_state.call_ended = False

if "identity_verified" not in st.session_state:
    st.session_state.identity_verified = False

if "summary_generated" not in st.session_state:
    st.session_state.summary_generated = False

# --------------------------------------------------
# INTENT DETECTION
# --------------------------------------------------

def detect_intent(message):

    text = message.lower()

    if any(word in text for word in [
        "charged twice", "double payment",
        "duplicate payment", "billed twice",
        "two charges", "extra charge",
        "charged two times"
    ]):
        return "Billing / Duplicate Payment"

    elif any(word in text for word in [
        "payment", "charged", "charge",
        "billing", "bill"
    ]):
        return "Billing / Payment Inquiry"

    elif any(word in text for word in [
        "refund", "money back", "return my money"
    ]):
        return "Refund Request"

    elif any(word in text for word in [
        "cancel subscription", "cancel my plan",
        "unsubscribe", "stop subscription"
    ]):
        return "Subscription Cancellation"

    elif any(word in text for word in [
        "not working", "error", "technical issue",
        "unable to login", "login problem"
    ]):
        return "Technical Issue"

    elif any(word in text for word in [
        "complaint", "poor service", "bad experience",
        "disappointed"
    ]):
        return "Customer Complaint"

    return "General Inquiry"


# --------------------------------------------------
# EMOTION DETECTION
# --------------------------------------------------

def detect_emotion(message):

    text = message.lower()

    angry_words = [
        "furious", "angry", "hate",
        "ridiculous", "unacceptable",
        "worst", "terrible"
    ]

    frustrated_words = [
        "frustrated", "annoyed",
        "irritated", "upset"
    ]

    urgent_words = [
        "urgent", "immediately",
        "asap", "emergency"
    ]

    if any(word in text for word in angry_words):
        return "Angry", "High"

    elif any(word in text for word in frustrated_words):
        return "Frustrated", "Medium"

    elif any(word in text for word in urgent_words):
        return "Urgent", "Medium"

    return "Calm / Neutral", "Low"


# --------------------------------------------------
# DEMO SOP DATABASE
# --------------------------------------------------

sop_database = {

    "Billing / Duplicate Payment": {
        "steps": [
            "Acknowledge the customer's duplicate payment concern.",
            "Review the transaction details using the approved internal system.",
            "Check whether both transactions were successfully processed.",
            "Follow the organization's approved duplicate-payment procedure.",
            "Escalate if the transaction status cannot be confirmed."
        ],
        "response": "I understand your concern about being charged twice. Let me help you review the transaction details.",
        "warning": "Never promise a refund or a specific processing time without verified policy information."
    },

    "Billing / Payment Inquiry": {
        "steps": [
            "Understand the customer's payment concern.",
            "Review the payment status using the approved system.",
            "Explain only the information confirmed in the account.",
            "Escalate unresolved payment discrepancies."
        ],
        "response": "I can help you check your payment concern. Let me review the available transaction information.",
        "warning": "Do not disclose account or payment information before identity verification."
    },

    "Refund Request": {
        "steps": [
            "Understand the reason for the refund request.",
            "Check the applicable refund policy.",
            "Verify transaction details.",
            "Follow the approved refund workflow.",
            "Escalate if eligibility is unclear."
        ],
        "response": "I understand that you would like to request a refund. Let me check the applicable process.",
        "warning": "Do not guarantee refund approval or timing."
    },

    "Subscription Cancellation": {
        "steps": [
            "Confirm that the customer wants to cancel.",
            "Check the applicable subscription policy.",
            "Explain any confirmed terms or consequences.",
            "Follow the approved cancellation workflow.",
            "Confirm completion only after verifying the system status."
        ],
        "response": "I can help you with your subscription cancellation request. Let me check the applicable process.",
        "warning": "Never claim cancellation is complete unless it has been verified."
    },

    "Technical Issue": {
        "steps": [
            "Ask the customer to describe the issue.",
            "Identify the affected product or service.",
            "Follow approved troubleshooting guidance.",
            "Record the error details.",
            "Escalate unresolved technical problems."
        ],
        "response": "I understand the technical issue. Let's go through the troubleshooting steps together.",
        "warning": "Do not claim that an issue is fixed until it has been confirmed."
    },

    "Customer Complaint": {
        "steps": [
            "Listen carefully without interrupting.",
            "Acknowledge the customer's experience.",
            "Identify the main concern.",
            "Follow the approved complaint-handling process.",
            "Escalate serious or unresolved complaints."
        ],
        "response": "I'm sorry to hear about your experience. I appreciate you bringing this to our attention.",
        "warning": "Remain professional and avoid making unsupported promises."
    },

    "General Inquiry": {
        "steps": [
            "Clarify what information the customer needs.",
            "Search the approved knowledge base.",
            "Provide only verified information.",
            "Escalate if no approved answer is available."
        ],
        "response": "I'd be happy to help. Could you please provide a little more detail about your question?",
        "warning": "No exact policy match is available. Do not invent policy information; escalate when necessary."
    }
}


# --------------------------------------------------
# COMPLIANCE MONITORING
# --------------------------------------------------

def check_agent_compliance(message, identity_verified):

    text = message.lower()
    violations = []

    if any(word in text for word in [
        "tell me your password",
        "share your password",
        "send me your otp",
        "tell me your otp",
        "share your otp",
        "provide your password"
    ]):
        violations.append(
            "Security Violation: Never ask customers to share passwords or OTPs."
        )

    if any(word in text for word in [
        "guaranteed refund",
        "refund is guaranteed",
        "definitely get your money back"
    ]):
        violations.append(
            "Policy Violation: Do not guarantee a refund without authorization."
        )

    if any(word in text for word in [
        "your cancellation is complete",
        "subscription has been cancelled",
        "account has been cancelled"
    ]):
        violations.append(
            "Verification Warning: Confirm cancellation in the system before claiming completion."
        )

    account_information_words = [
        "your account balance",
        "your account details",
        "your transaction history",
        "your personal information",
        "your payment details"
    ]

    if (
        any(word in text for word in account_information_words)
        and not identity_verified
    ):
        violations.append(
            "Identity Verification Warning: Verify the customer's identity before discussing account-specific information."
        )

    return violations


# --------------------------------------------------
# DISPOSITION CODE
# --------------------------------------------------

def get_disposition(intent):

    codes = {
        "Billing / Duplicate Payment": "BILLING_DUPLICATE_PAYMENT",
        "Billing / Payment Inquiry": "BILLING_INQUIRY",
        "Refund Request": "REFUND_REQUEST",
        "Subscription Cancellation": "SUBSCRIPTION_CANCELLATION",
        "Technical Issue": "TECHNICAL_SUPPORT",
        "Customer Complaint": "CUSTOMER_COMPLAINT",
        "General Inquiry": "GENERAL_INQUIRY"
    }

    return codes.get(intent, "GENERAL_INQUIRY")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

header1, header2 = st.columns([4, 1])

with header1:
    st.markdown(
        '<div class="main-title">🎧 CallAssist AI</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="subtitle">Real-Time Customer Support Copilot | Intelligent Agent Assistance</div>',
        unsafe_allow_html=True
    )

with header2:
    if st.session_state.call_ended:
        st.success("Call Ended")
    else:
        st.info("● Live Demo")

st.divider()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("🎛️ Control Center")

    st.markdown("### Call Information")

    st.write("**Call ID:** CA-2026-001")

    st.write(
        "**Status:**",
        "Ended" if st.session_state.call_ended else "Active"
    )

    st.write(
        "**Started:**",
        "Demo session"
    )

    st.divider()

    st.markdown("### 🛡️ Agent Verification")

    st.session_state.identity_verified = st.checkbox(
        "Customer identity verified",
        value=st.session_state.identity_verified,
        help="Mark this only after the agent has completed the approved verification process."
    )

    st.caption(
        "This is a manually recorded demo status, not automatic identity verification."
    )

    st.divider()

    st.markdown("### Quick Actions")

    if st.button("🔄 Start New Call", use_container_width=True):

        st.session_state.messages = []
        st.session_state.last_customer_intent = "General Inquiry"
        st.session_state.last_emotion = "Calm / Neutral"
        st.session_state.last_distress = "Low"
        st.session_state.call_ended = False
        st.session_state.identity_verified = False
        st.session_state.summary_generated = False

        st.rerun()

    st.caption("CallAssist AI | Prototype v2.0")


# --------------------------------------------------
# LIVE MONITORING DASHBOARD
# --------------------------------------------------

st.markdown("## 📊 Live Call Monitoring")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        "Conversation Turns",
        len(st.session_state.messages)
    )

with c2:
    st.metric(
        "Current Intent",
        st.session_state.last_customer_intent
    )

with c3:
    st.metric(
        "Customer Emotion",
        st.session_state.last_emotion
    )

with c4:
    st.metric(
        "Distress Level",
        st.session_state.last_distress
    )

st.divider()

# --------------------------------------------------
# MAIN DASHBOARD LAYOUT
# --------------------------------------------------

left, right = st.columns([1.55, 1])

# --------------------------------------------------
# LEFT: CONVERSATION
# --------------------------------------------------

with left:

    st.markdown("## 💬 Live Customer Conversation")

    if not st.session_state.messages:

        st.info(
            "No conversation yet. Start by entering a customer message below."
        )

    for index, item in enumerate(st.session_state.messages):

        with st.chat_message(
            "user" if item["speaker"] == "Customer" else "assistant"
        ):

            st.markdown(
                f"**{item['speaker']}**  ·  {item['timestamp']}"
            )

            st.write(item["message"])

            if item["speaker"] == "Customer":

                st.caption(
                    f"Intent: {item['intent']} | "
                    f"Emotion: {item['emotion']} | "
                    f"Distress: {item['distress']}"
                )

            if item["violations"]:

                for violation in item["violations"]:
                    st.error(violation)

    st.markdown("### ✍️ Add Conversation Turn")

    if st.session_state.call_ended:

        st.warning("This call has ended. Start a new call to add more messages.")

    else:

        with st.form("conversation_form", clear_on_submit=True):

            speaker = st.selectbox(
                "Select Speaker",
                ["Customer", "Agent"]
            )

            message = st.text_area(
                "Enter conversation message",
                placeholder="Example: I was charged twice for my monthly subscription...",
                height=100
            )

            submitted = st.form_submit_button(
                "➤ Analyze Conversation",
                use_container_width=True
            )

            if submitted:

                if not message.strip():

                    st.warning("Please enter a message first.")

                else:

                    current_intent = st.session_state.last_customer_intent
                    current_emotion = st.session_state.last_emotion
                    current_distress = st.session_state.last_distress
                    violations = []

                    if speaker == "Customer":

                        current_intent = detect_intent(message)

                        current_emotion, current_distress = detect_emotion(
                            message
                        )

                        st.session_state.last_customer_intent = current_intent
                        st.session_state.last_emotion = current_emotion
                        st.session_state.last_distress = current_distress

                    else:

                        violations = check_agent_compliance(
                            message,
                            st.session_state.identity_verified
                        )

                    record = {
                        "speaker": speaker,
                        "message": message,
                        "timestamp": datetime.now().strftime("%H:%M:%S"),
                        "intent": current_intent if speaker == "Customer" else "",
                        "emotion": current_emotion if speaker == "Customer" else "",
                        "distress": current_distress if speaker == "Customer" else "",
                        "violations": violations
                    }

                    st.session_state.messages.append(record)
                    st.session_state.summary_generated = False

                    st.rerun()

    st.divider()

    if not st.session_state.call_ended:

        if st.button(
            "📞 End Call",
            type="primary",
            use_container_width=True
        ):

            st.session_state.call_ended = True
            st.session_state.summary_generated = True
            st.rerun()


# --------------------------------------------------
# RIGHT: AI ASSISTANCE
# --------------------------------------------------

with right:

    st.markdown("## 🤖 AI Agent Assistance")

    current_intent = st.session_state.last_customer_intent

    sop = sop_database[current_intent]

    st.markdown("### 🎯 Detected Customer Intent")

    st.info(current_intent)

    st.markdown("### 🧠 Suggested Resolution Steps")

    for number, step in enumerate(sop["steps"], start=1):

        st.write(f"**{number}.** {step}")

    st.markdown("### 💡 Suggested Agent Response")

    st.success(sop["response"])

    st.markdown("### ⚠️ Compliance Reminder")

    st.warning(sop["warning"])

    st.markdown("### 🛡️ Identity Verification Status")

    if st.session_state.identity_verified:

        st.success("Identity verification manually marked as completed.")

    else:

        st.warning("Identity verification has not been marked as completed.")

    st.caption(
        "AI recommendations are based on a keyword-driven demo knowledge base."
    )

# --------------------------------------------------
# COMPLIANCE ALERT PANEL
# --------------------------------------------------

st.divider()

st.markdown("## 🚨 Compliance Monitoring Center")

all_violations = []

for item in st.session_state.messages:

    if item["speaker"] == "Agent":

        all_violations.extend(item["violations"])

if all_violations:

    st.markdown(
        f'<div class="alert-box"><b>{len(all_violations)} potential compliance alert(s) detected.</b></div>',
        unsafe_allow_html=True
    )

    for violation in all_violations:

        st.error(violation)

else:

    st.markdown(
        '<div class="success-box">No configured compliance violations detected in the recorded agent messages.</div>',
        unsafe_allow_html=True
    )

# --------------------------------------------------
# POST CALL SUMMARY
# --------------------------------------------------

st.divider()

st.markdown("## 📋 Post-Call Summary")

if st.session_state.messages:

    if st.button(
        "📊 Generate Post-Call Summary",
        use_container_width=True
    ):

        st.session_state.summary_generated = True

    if st.session_state.summary_generated:

        customer_messages = [
            item for item in st.session_state.messages
            if item["speaker"] == "Customer"
        ]

        agent_messages = [
            item for item in st.session_state.messages
            if item["speaker"] == "Agent"
        ]

        latest_customer = (
            customer_messages[-1]["message"]
            if customer_messages else "No customer message recorded."
        )

        latest_intent = st.session_state.last_customer_intent

        latest_emotion = st.session_state.last_emotion

        latest_distress = st.session_state.last_distress

        disposition = get_disposition(latest_intent)

        s1, s2, s3 = st.columns(3)

        s1.metric("Total Turns", len(st.session_state.messages))
        s2.metric("Customer Messages", len(customer_messages))
        s3.metric("Agent Messages", len(agent_messages))

        st.markdown("### 📝 Call Summary")

        st.write("**Latest Customer Concern:**")
        st.write(latest_customer)

        st.write(f"**Detected Intent:** {latest_intent}")

        st.write(f"**Latest Customer Emotion:** {latest_emotion}")

        st.write(f"**Latest Distress Level:** {latest_distress}")

        st.markdown("### 🏷️ Disposition Code")

        st.code(disposition)

        st.markdown("### 🛡️ Compliance Report")

        if all_violations:

            st.error(
                f"{len(all_violations)} potential compliance alert(s) detected."
            )

            for violation in all_violations:
                st.write(f"⚠️ {violation}")

        else:

            st.success(
                "No configured compliance violations detected."
            )

        st.markdown("### 📌 Final Call Overview")

        st.write(
            f"The customer contacted support regarding {latest_intent}. "
            f"The latest customer message indicated {latest_emotion} emotion. "
            f"The conversation contained {len(st.session_state.messages)} total turns."
        )

        st.caption(
            "This is an automatically generated, rule-based demo summary. "
            "The agent should review it before saving the final call record."
        )

        # Download transcript

        export_data = {
            "call_id": "CA-2026-001",
            "disposition_code": disposition,
            "latest_intent": latest_intent,
            "latest_emotion": latest_emotion,
            "latest_distress": latest_distress,
            "compliance_alerts": all_violations,
            "conversation": st.session_state.messages
        }

        st.download_button(
            "⬇️ Download Call Report (JSON)",
            data=json.dumps(export_data, indent=4),
            file_name="callassist_call_report.json",
            mime="application/json",
            use_container_width=True
        )

else:

    st.info("The post-call summary will appear after you add conversation messages.")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    "<center><small>🎧 CallAssist AI | Intelligent Customer Support Assistant | Demo Prototype</small></center>",
    unsafe_allow_html=True
)
