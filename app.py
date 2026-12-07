import streamlit as st
from openai import OpenAI
from docx import Document
from io import BytesIO
import os

st.set_page_config(page_title="AI Science Quiz Generator", page_icon="🧪")
st.title("🧪 AI Science Quiz Generator")

# Retrieve the Groq API key securely from Streamlit secrets or environment variables
api_key = st.secrets.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY")

if not api_key:
    st.error("API key not found. Please add GROQ_API_KEY to your secrets.")
    st.stop()

# Initialize the Groq client
client = OpenAI(
    api_key=api_key,
    base_url="https://groq.com",
)

def create_word_file(topic_title: str, quiz_text: str) -> BytesIO:
    doc = Document()
    doc.add_heading(f"Science Quiz: {topic_title}", level=1)
    
    for line in quiz_text.split("\n"):
        cleaned = line.strip()
        if not cleaned:
            continue
        if cleaned.startswith("### "):
            doc.add_heading(cleaned.replace("### ", ""), level=2)
        elif cleaned.startswith("## "):
            doc.add_heading(cleaned.replace("## ", ""), level=2)
        elif cleaned.startswith("# "):
            doc.add_heading(cleaned.replace("# ", ""), level=1)
        else:
            doc.add_paragraph(cleaned.replace("**", ""))
            
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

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
            quiz_content = response.choices[0].message.content
            st.session_state["quiz_content"] = quiz_content
            st.session_state["quiz_topic"] = topic

# Display the quiz and Word download button if generated
if "quiz_content" in st.session_state:
    st.markdown(st.session_state["quiz_content"])
    
    word_buffer = create_word_file(
        st.session_state["quiz_topic"],
        st.session_state["quiz_content"]
    )
    
    st.download_button(
        label="📄 Download Quiz as Word (.docx)",
        data=word_buffer,
        file_name="science_quiz.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
