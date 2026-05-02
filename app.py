import streamlit as st
from backend import stream_ai

st.set_page_config(page_title="AI Assistant", page_icon="🤖")
st.title("🤖 AI Assistant (Streaming)")

# ------------------ SIDEBAR ------------------
st.sidebar.header("⚙️ Settings")

temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.7)

system_prompt = st.sidebar.text_area(
    "System Prompt",
    "You are a helpful assistant."
)

# ------------------ MEMORY ------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": system_prompt}
    ]

# ------------------ CLEAR CHAT ------------------
if st.sidebar.button("🧹 Clear Chat"):
    st.session_state.messages = [
        {"role": "system", "content": system_prompt}
    ]
    st.rerun()

# ------------------ DISPLAY CHAT ------------------
for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

# ------------------ INPUT ------------------
user_input = st.chat_input("Ask anything...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    # ------------------ STREAM RESPONSE ------------------
    with st.chat_message("assistant"):
        response_container = st.empty()
        full_response = ""

        for chunk in stream_ai(st.session_state.messages, temperature):
            full_response += chunk
            response_container.markdown(full_response + "▌")

        response_container.markdown(full_response)

    # Save response
    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response
    })