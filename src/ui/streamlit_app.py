import streamlit as st
import requests

BACKEND_URL = "http://localhost:8000"

st.title("Mortgage Risk Early Warning Chat")

if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# Show chat history
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

user_input = st.chat_input("Ask about mortgage risk (NL → SQL → results)...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    payload = {
        "session_id": st.session_state.session_id,
        "message": user_input
    }
    resp = requests.post(f"{BACKEND_URL}/chat", json=payload)
    resp.raise_for_status()
    data = resp.json()

    st.session_state.session_id = data["session_id"]
    answer = data["answer"]

    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)
