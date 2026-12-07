import streamlit as st
from openai import OpenAI
import os

st.set_page_config(page_title="AI Science Quiz Generator", page_icon="🧪")
st.title("🧪 AI Science Quiz Generator")

# Retrieve the Groq API key securely from Streamlit secrets or environment variables
api_key = st.secrets.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY")

if not api_key:
    st.error("API key not found. Please add GROQ_API_KEY to your secrets.")
    st.stop()

# Initialize the Groq client
# Initialize the Groq client with the correct API endpoint
client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1",
)


# User Inputs (with 100-character limit)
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
        with st.spinner("Generating your quiz with Groq..."):
            prompt = (
                f"Create a {difficulty} level multiple-choice science quiz about '{topic}' "
                f"with {num_questions} questions. Include 4 options (A, B, C, D) per question, "
                f"and provide a clear Answer Key with brief explanations at the very bottom."
            )
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": "You are a helpful science teacher creating clear, accurate quizzes."},
                    {"role": "user", "content": prompt}
                ]
            )

            st.markdown(response.choices[0].message.content)
