
import streamlit as st

from app import (
    get_ai_response,
    generate_conversation_title,
    extract_and_save_memories,
    get_last_tool_activity,
)

from database import (
    initialize_database,
    create_conversation,
    save_message,
    get_conversation_messages,
    get_all_conversations,
    update_conversation_title,
)


# ---------------------------------
# DATABASE INITIALIZATION
# ---------------------------------

initialize_database()


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="NEXORA AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------------------------
# CUSTOM STYLING
# ---------------------------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #080d1b, #11152b);
    color: #f1f5ff;
}

[data-testid="stSidebar"] {
    background: #0b1020;
    border-right: 1px solid #242b45;
}

[data-testid="stHeader"] {
    background: transparent;
}

h1, h2, h3, p, label {
    color: #f1f5ff;
}

.hero {
    background: linear-gradient(120deg, #17264c, #292052);
    padding: 35px;
    border: 1px solid #394879;
    border-radius: 22px;
    margin: 15px 0 25px 0;
}

.hero h1 {
    font-size: 42px;
    margin-bottom: 8px;
}

.hero p {
    color: #c5d0ef;
    font-size: 16px;
}

.tag {
    color: #9ebaff;
    letter-spacing: 3px;
    font-size: 12px;
    font-weight: bold;
}

.stButton button {
    background: linear-gradient(90deg, #526cff, #925bff);
    color: white;
    border: none;
    border-radius: 10px;
    min-height: 42px;
}

[data-testid="stChatInput"] {
    border: 1px solid #48547b;
    border-radius: 15px;
}

[data-testid="stChatMessage"] {
    background: #151c32;
    border: 1px solid #252f50;
    border-radius: 15px;
    padding: 12px;
    margin-bottom: 12px;
}

hr {
    border-color: #29324d;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------
# SESSION STATE
# ---------------------------------

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------------------------
# CONVERSATION FUNCTIONS
# ---------------------------------

def load_conversation(conversation_id):

    st.session_state.conversation_id = conversation_id

    st.session_state.messages = get_conversation_messages(
        conversation_id
    )


def start_new_conversation():

    new_id = create_conversation()

    st.session_state.conversation_id = new_id
    st.session_state.messages = []


# ---------------------------------
# SIDEBAR
# ---------------------------------

with st.sidebar:

    st.markdown("## 🤖 NEXORA AI")
    st.caption("INTELLIGENCE WORKSPACE")

    st.divider()

    if st.button(
        "＋ New Conversation",
        use_container_width=True
    ):

        start_new_conversation()
        st.rerun()

    st.divider()

    st.markdown("### Conversation History")

    conversations = get_all_conversations()

    if conversations:

        for conversation in conversations:

            conversation_id = conversation["id"]
            title = conversation["title"]

            if st.button(
                title,
                key=f"conversation_{conversation_id}",
                use_container_width=True
            ):

                load_conversation(conversation_id)
                st.rerun()

    else:
        st.caption("No previous conversations yet.")

    st.divider()

    st.markdown("### Features")

    st.markdown("""
    - 💬 Intelligent Chat
    - 🧠 Long-Term AI Memory
    - ⚡ AI Agent
    - 🧮 Smart Calculator
    - 🌐 Web Search
    - 🕒 Date & Time
    """)

    st.divider()

    st.caption("Powered by Python & Groq Cloud AI")


# ---------------------------------
# CREATE FIRST CONVERSATION
# ---------------------------------

if st.session_state.conversation_id is None:
    start_new_conversation()


# ---------------------------------
# MAIN WELCOME SECTION
# ---------------------------------

st.markdown("""
<div class="hero">
    <div class="tag">YOUR PERSONAL AI WORKSPACE</div>
    <h1>Meet NEXORA AI</h1>
    <p>Your ideas. Its intelligence. Smarter actions.</p>
    <p>Ask questions, explore ideas and get help with your tasks.</p>
</div>
""", unsafe_allow_html=True)


# ---------------------------------
# WELCOME SUGGESTIONS
# ---------------------------------

if not st.session_state.messages:

    st.markdown("### ✨ What would you like to explore?")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info(
            "💡 **Learn Something**\n\n"
            "Understand difficult topics."
        )

    with col2:
        st.info(
            "⚡ **Get Things Done**\n\n"
            "Plan and solve everyday tasks."
        )

    with col3:
        st.info(
            "🧠 **Explore Ideas**\n\n"
            "Brainstorm and create something new."
        )


# ---------------------------------
# DISPLAY CHAT HISTORY
# ---------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------------------------
# CHAT INPUT
# ---------------------------------

prompt = st.chat_input("Message NEXORA AI...")


if prompt:

    is_first_message = not any(
        message["role"] == "user"
        for message in st.session_state.messages
    )

    # Save user message
    save_message(
        st.session_state.conversation_id,
        "user",
        prompt
    )

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # Generate title for first message
    if is_first_message:

        with st.spinner("Creating conversation title..."):

            title = generate_conversation_title(prompt)

            update_conversation_title(
                st.session_state.conversation_id,
                title
            )

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate agent response
    with st.chat_message("assistant"):

        with st.spinner("NEXORA AI Agent is thinking..."):

            try:

                answer = get_ai_response(
                    st.session_state.messages
                )

                st.markdown(answer)

                # Show agent tool activity
                used_tools = get_last_tool_activity()

                if used_tools:

                    tool_names = {
                        "calculate": "Calculator",
                        "web_search": "Web Search",
                        "get_current_datetime": "Date & Time",
                    }

                    with st.expander(
                        "🛠️ NEXORA AI Agent Activity"
                    ):

                        for tool in used_tools:

                            st.write(
                                f"✅ Used: "
                                f"{tool_names.get(tool, tool)}"
                            )

                # Save assistant response
                save_message(
                    st.session_state.conversation_id,
                    "assistant",
                    answer
                )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                # Extract long-term memories
                with st.spinner("Updating NEXORA memory..."):

                    extract_and_save_memories(
                        st.session_state.messages
                    )

            except Exception as error:

                st.error(f"AI Error: {error}")
