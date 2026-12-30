import streamlit as st
import requests

from database import (
    create_database,
    save_email,
    get_history,
    clear_history
)

st.set_page_config(
    page_title="Smart Email Assistant",
    page_icon="✉️",
    layout="wide"
)

create_database()

# UI Styling
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #faf8ff, #f1edff, #ffffff);
}
.main .block-container {
    max-width: 1100px;
    padding-top: 2.5rem;
}
h1 {
    color: #51358c !important;
    font-weight: 800 !important;
}
h2, h3 {
    color: #60449b !important;
}
.stTextArea textarea {
    border: 1.5px solid #ded3f5;
    border-radius: 14px;
    background: white;
}
.stButton button {
    background: linear-gradient(90deg, #7652bd, #9b79d5);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: 600;
    min-height: 42px;
}
.stButton button:hover {
    background: #56368f;
    color: white;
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
st.caption("Your personal AI-powered email writing companion")

st.divider()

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
        ["Professional", "Friendly", "Formal", "Polite"]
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
                    "Summarize this email clearly and briefly:\n\n"
                    + email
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
                    "Correct grammar and spelling without changing "
                    "the original meaning:\n\n"
                    + email
                )

            try:

                api_key = st.secrets["GROQ_API_KEY"]

                with st.spinner("AI is generating your result..."):

                    response = requests.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {api_key}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": "openai/gpt-oss-20b",
                            "messages": [
                                {
                                    "role": "user",
                                    "content": prompt
                                }
                            ],
                            "temperature": 0.5,
                            "max_completion_tokens": 1024
                        },
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()["choices"][0]["message"]["content"]

                    if not result:
                        raise ValueError("AI returned an empty response.")

                    st.session_state["result"] = result

                    save_email(task, tone, email, result)

                st.success("AI result generated successfully!")

            except KeyError:
                st.error("GROQ_API_KEY is missing in Streamlit Secrets.")

            except requests.exceptions.Timeout:
                st.error("Request timed out. Please try again.")

            except requests.exceptions.HTTPError:
                st.error(
                    f"Groq API error: {response.status_code} - "
                    f"{response.text[:500]}"
                )

            except requests.exceptions.RequestException as e:
                st.error(f"Connection error: {e}")

            except Exception as e:
                st.error(f"Something went wrong: {e}")

    if "result" in st.session_state:

        st.markdown("### Generated Content")

        st.write(st.session_state["result"])

        st.download_button(
            "⬇️ Download Result",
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

        with st.expander(f"{item[1]} | {item[5]}"):

            st.write("**Tone:**", item[2])
            st.write("**Original Email:**", item[3])
            st.write("**AI Result:**", item[4])

    if st.button("🗑️ Clear History"):

        clear_history()
        st.session_state.pop("result", None)
        st.rerun()

else:
    st.info("No previous email history yet.")


st.divider()

st.caption("Made with ❤️ using Python, Streamlit, Groq AI and SQLite")
