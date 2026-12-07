import streamlit as st
from google import genai
import os

st.set_page_config(page_title="AI Science Quiz Generator", page_icon="🧪")
st.title("🧪 AI Science Quiz Generator")

# Retrieve the API key securely from Streamlit secrets or environment variables
api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")

if not api_key:
    st.error("API key not found. Please add GEMINI_API_KEY to your secrets.")
    st.stop()

# Initialize the Gemini client
client = genai.Client(api_key=api_key)

# User Inputs
topic = st.text_input(
    "Enter a science topic:",
    max_chars=100,
    placeholder="e.g., Photosynthesis, Newton's Laws, Periodic Table"
)
difficulty = st.selectbox("Select difficulty:", ["Easy", "Medium", "Hard"])
num_questions = st.slider("Number of questions:", 3, 10, 5)

if st.button("Generate Quiz"):
    if not topic.strip():
        st.warning("Please enter a science topic first!")
    else:
        with st.spinner("Generating your quiz..."):
            prompt = (
                f"Create a {difficulty} level multiple-choice science quiz about '{topic}' "
                f"with {num_questions} questions. Include 4 options (A, B, C, D) per question, "
                f"and provide a clear Answer Key with brief explanations at the very bottom."
            )
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt,
            )
            st.markdown(response.text)
