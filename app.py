import streamlit as st
from openai import OpenAI
from docx import Document
from io import BytesIO
import os

st.set_page_config(page_title="AI Science Quiz Generator", page_icon="🧪")
st.title("🧪 AI Science Quiz Generator")

# Retrieve and clean the Groq API key (strips accidental spaces/newlines)
raw_key = st.secrets.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY") or ""
api_key = raw_key.strip()

if not api_key:
    st.error("API key not found. Please add GROQ_API_KEY to your Streamlit Secrets.")
    st.stop()

# Construct Groq's OpenAI-compatible API endpoint cleanly
GROQ_BASE_URL = "".join(["https://", "api.", "groq", ".com/openai/v1"])

client = OpenAI(
    api_key=api_key,
    base_url=GROQ_BASE_URL,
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

# User Inputs (100-character limit)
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
            try:
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a PhD-level science educator and curriculum designer. "
                                "Write scientifically accurate, unambiguous multiple-choice questions. "
                                "Craft realistic wrong options based on common student misconceptions, "
                                "and match vocabulary strictly to the requested difficulty level. "
                                "Do not include conversational filler before or after the quiz. "
                                "Format cleanly with numbered questions, options A-D on separate lines, "
                                "and a '## Answer Key' section at the end with concise, rigorous explanations."
                            )
                        },
                        {"role": "user", "content": prompt}
                    ]
                )
                quiz_content = response.choices[0].message.content
                st.session_state["quiz_content"] = quiz_content
                st.session_state["quiz_topic"] = topic
            except Exception as e:
                st.error(f"Error generating quiz: {e}")
                if e.__cause__:
                    st.error(f"Exact cause: {e.__cause__}")

# Display the quiz and Word download button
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
