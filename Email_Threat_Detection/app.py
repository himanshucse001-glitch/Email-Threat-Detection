
import streamlit as st
import joblib
import os
from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="AI Email Threat Detector",
    page_icon="🛡️",
    layout="wide"
)

# ---------------------------------
# LOAD TRAINED MODEL
# ---------------------------------

MODEL_PATH = "models/logistic_regression_model.pkl"

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)

model = load_model()


# ---------------------------------
# EMAIL FILE EXTRACTION
# ---------------------------------

class HTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []

    def handle_data(self, data):
        self.text.append(data)

    def get_text(self):
        return " ".join(self.text)


def extract_email(file):

    raw_data = file.getvalue()

    if file.name.lower().endswith(".eml"):

        msg = BytesParser(policy=policy.default).parsebytes(raw_data)

        sender = str(msg.get("From", ""))
        subject = str(msg.get("Subject", ""))

        body = ""

        if msg.is_multipart():

            part = msg.get_body(preferencelist=("plain",))

            if part:
                body = part.get_content()

        else:
            body = msg.get_content()

        # Fallback for HTML-only emails
        if not body and msg.is_multipart():
            part = msg.get_body(preferencelist=("html",))
            if part:
                html = part.get_content()
                parser = HTMLTextExtractor()
                parser.feed(html)
                body = parser.get_text()

        elif not body and msg.get_content_type() == "text/html":
            parser = HTMLTextExtractor()
            parser.feed(body)
            body = parser.get_text()

        return sender, subject, body

    else:

        content = raw_data.decode(
            "utf-8",
            errors="ignore"
        )

        return "", "", content


# ---------------------------------
# EMAIL ANALYSIS FUNCTION
# ---------------------------------

def analyze_email(email_text):

    if not email_text.strip():
        st.warning("Please provide email content.")
        return

    prediction = model.predict([email_text])[0]

    probabilities = model.predict_proba([email_text])[0]

    classes = model.classes_

    confidence = max(probabilities) * 100

    st.markdown("---")

    st.header("📊 Analysis Results")

    if prediction == "phishing":

        st.error("🚨 PHISHING EMAIL DETECTED")

    elif prediction == "spam":

        st.warning("⚠️ SPAM EMAIL DETECTED")

    else:

        st.success("✅ LEGITIMATE EMAIL")

    st.metric(
        "Prediction Confidence",
        f"{confidence:.2f}%"
    )

    st.subheader("Class Probabilities")

    for label, probability in zip(classes, probabilities):

        st.write(
            f"{label.title()}: {probability * 100:.2f}%"
        )

        st.progress(float(probability))


# ---------------------------------
# APPLICATION HEADER
# ---------------------------------

st.title("🛡️ AI-Powered Email Threat Detection")

st.subheader(
    "Email Threat Classification and Triage Engine"
)

st.markdown("---")

st.write(
    "Analyze suspicious emails using Machine Learning "
    "and identify potential email threats."
)


# =================================
# FEATURE 1: UPLOAD EMAIL
# =================================

st.header("📤 Upload Email")

uploaded_file = st.file_uploader(
    "Upload an email file",
    type=["eml", "txt"],
    help="Supported formats: EML and TXT"
)

if uploaded_file is not None:

    try:

        sender_upload, subject_upload, body_upload = (
            extract_email(uploaded_file)
        )

        st.success(
            f"Email uploaded successfully: {uploaded_file.name}"
        )

        st.text_input(
            "Uploaded Sender",
            value=sender_upload,
            disabled=True
        )

        st.text_input(
            "Uploaded Subject",
            value=subject_upload,
            disabled=True
        )

        st.text_area(
            "Uploaded Email Content",
            value=body_upload,
            height=200,
            disabled=True
        )

        uploaded_email_text = (
            subject_upload + " " + body_upload
        ).strip()

        if st.button(
            "🔍 Analyze Uploaded Email",
            use_container_width=True
        ):

            analyze_email(uploaded_email_text)

    except Exception as e:

        st.error(f"Unable to read email file: {e}")


# =================================
# FEATURE 2: MANUAL EMAIL SCANNER
# =================================

st.markdown("---")

st.header("📩 Manual Email Scanner")

sender = st.text_input(
    "Sender Email Address"
)

subject = st.text_input(
    "Email Subject"
)

body = st.text_area(
    "Email Content",
    height=200,
    placeholder="Paste your email content here..."
)

if st.button(
    "🔍 Analyze Email",
    use_container_width=True
):

    if not subject.strip() and not body.strip():

        st.warning("Please enter email content.")

    else:

        email_text = subject + " " + body

        analyze_email(email_text)


# ---------------------------------
# FOOTER
# ---------------------------------

st.markdown("---")

st.caption(
    "🛡️ AI Email Threat Detection System"
)
