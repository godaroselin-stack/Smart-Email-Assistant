import streamlit as st
import requests

from database import (
    create_database,
    save_email,
    get_history,
    clear_history
)

# Page configuration
st.set_page_config(
    page_title="Smart Email Assistant",
    page_icon="✉️",
    layout="wide"
)

# Create database
create_database()

# Professional UI styling
st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #faf8ff,
        #f1edff,
        #ffffff
    );
}

.main .block-container {
    max-width: 1100px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
}

h1 {
    color: #51358c !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #60449b !important;
}

p, label {
    color: #514767;
}

.stTextArea textarea {
    border: 1.5px solid #ded3f5;
    border-radius: 14px;
    background-color: white;
}

.stSelectbox div[data-baseweb="select"] {
    border-radius: 12px;
}

.stButton button {
    background: linear-gradient(
        90deg,
        #7652bd,
        #9b79d5
    );
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: 600;
    min-height: 42px;
}

.stButton button:hover {
    background: #56368f;
    color: white;
    border: none;
}

.stDownloadButton button {
    border-radius: 10px;
    border: 1px solid #9b79d5;
    color: #65469c;
}

div[data-testid="stExpander"] {
    background: white;
    border: 1px solid #e5dcf5;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# Header
st.title("✉️ Smart Email Assistant")

st.markdown(
    "Your personal AI-powered email writing companion."
)

st.divider()


# Workspace
left, right = st.columns(2, gap="large")


with left:

    st.subheader("📩 Email Workspace")

    email = st.text_area(
        "Enter your email",
        height=250,
        placeholder="Paste or type your email here..."
    )

    task = st.selectbox(
        "Choose AI Task",
        [
            "Summarize Email",
            "Generate Reply",
            "Correct Grammar"
        ]
    )

    tone = st.selectbox(
        "Select Tone",
        [
            "Professional",
            "Friendly",
            "Formal",
            "Polite"
        ]
    )

    generate = st.button(
        "✨ Generate with AI",
        use_container_width=True
    )


with right:

    st.subheader("🤖 AI Result")

    if generate:

        if not email.strip():

            st.warning("Please enter an email first.")

        else:

            if task == "Summarize Email":

                prompt = (
                    "Summarize this email clearly "
                    "and briefly:\n\n" + email
                )

            elif task == "Generate Reply":

                prompt = (
                    "Write a suitable email reply in "
                    + tone
                    + " tone to this email:\n\n"
                    + email
                )

            else:

                prompt = (
                    "Correct grammar and spelling "
                    "without changing the original meaning:\n\n"
                    + email
                )

            try:

                with st.spinner("AI is working..."):

                    response = requests.post(
                        "http://localhost:11434/api/generate",
                        json={
                            "model": "qwen2.5:3b",
                            "prompt": prompt,
                            "stream": False
                        },
                        timeout=180
                    )

                    response.raise_for_status()

                    result = response.json()["response"]

                    st.session_state["result"] = result

                    save_email(
                        task,
                        tone,
                        email,
                        result
                    )

                st.success("AI result generated successfully!")

            except requests.exceptions.ConnectionError:

                st.error(
                    "Ollama is not running. Please start Ollama."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "AI response took too long. Please try again."
                )

            except Exception as e:

                st.error(f"Something went wrong: {e}")


    # Display result
    if "result" in st.session_state:

        st.markdown("### Generated Content")

        st.write(st.session_state["result"])

        st.download_button(
            label="⬇️ Download Result",
            data=st.session_state["result"],
            file_name="email_result.txt",
            mime="text/plain"
        )


# Email History
st.divider()

st.subheader("🕘 Email History")

history = get_history()

if history:

    for item in history:

        with st.expander(
            f"{item[1]} | {item[5]}"
        ):

            st.write("**Tone:**", item[2])

            st.write(
                "**Original Email:**",
                item[3]
            )

            st.write(
                "**AI Result:**",
                item[4]
            )

    if st.button("🗑️ Clear History"):

        clear_history()

        st.session_state.pop("result", None)

        st.rerun()

else:

    st.info("No previous email history yet.")


# Footer
st.divider()

st.caption(
    "Made with ❤️ using Python, Streamlit and Ollama"
)