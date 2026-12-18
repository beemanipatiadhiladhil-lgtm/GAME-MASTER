import streamlit as st

import ai
import backend
import db


EXPECTED_ERRORS = (
    ai.AIConfigurationError,
    ai.AIServiceError,
    ai.KnowledgeDocumentError,
    backend.AdventureNotFoundError,
    ValueError,
    db.DatabaseOperationError,
)


st.set_page_config(
    page_title="Project Game Master",
    page_icon="🎲",
    layout="wide",
)

st.title("Project Game Master")
st.write(
    "A fictional tabletop adventure hosted by an AI Game Master."
)
st.info(
    "Privacy: Do not enter real personal information. "
    "Messages are sent to Gemini and saved locally in SQLite."
)

if "selected_adventure_id" not in st.session_state:
    st.session_state["selected_adventure_id"] = None

with st.sidebar:
    st.header("Adventure controls")
    st.caption("Start a new story or reopen one saved on this device.")
    with st.form("new_adventure_form", clear_on_submit=True):
        new_title = st.text_input(
            "New adventure title",
            max_chars=80,
            placeholder="Optional - leave blank for a generated title",
        )
        start_adventure = st.form_submit_button(
            "Start a new adventure",
            use_container_width=True,
        )

    if start_adventure:
        try:
            with st.spinner("Creating the mission and opening scene..."):
                new_adventure = backend.create_adventure(new_title or None)
        except EXPECTED_ERRORS as error:
            st.error(str(error))
        else:
            st.session_state["selected_adventure_id"] = new_adventure["adventure_id"]
            st.session_state["last_sources"] = []
            st.session_state["source_adventure_id"] = new_adventure["adventure_id"]
            st.rerun()

try:
    saved_adventures = backend.list_adventures()
except db.DatabaseOperationError:
    st.error("Could not load saved adventures because the database is unavailable.")
    st.stop()

adventure_ids = [adventure["adventure_id"] for adventure in saved_adventures]
valid_selections = [None, *adventure_ids]
if st.session_state["selected_adventure_id"] not in valid_selections:
    st.session_state["selected_adventure_id"] = (
        adventure_ids[0] if adventure_ids else None
    )

title_by_id = {
    adventure["adventure_id"]: adventure["title"]
    for adventure in saved_adventures
}
with st.sidebar:
    st.selectbox(
        "Saved adventure",
        options=valid_selections,
        key="selected_adventure_id",
        format_func=lambda adventure_id: (
            "Choose an adventure"
            if adventure_id is None
            else title_by_id[adventure_id]
        ),
        help="Select an adventure to view its state and chat history.",
    )

selected_adventure_id = st.session_state["selected_adventure_id"]
if st.session_state.get("source_adventure_id") != selected_adventure_id:
    st.session_state["last_sources"] = []
    st.session_state["source_adventure_id"] = selected_adventure_id

adventure = None
if selected_adventure_id is None:
    st.subheader("Welcome, player")
    st.markdown(
        "Use **Start a new adventure** in the sidebar to begin. "
        "You can reopen a previously saved adventure with **Saved adventure**."
    )
    st.caption("Available: start a story, select a saved story, or use the API.")
else:
    try:
        adventure = backend.load_adventure(selected_adventure_id)
    except EXPECTED_ERRORS as error:
        st.error(f"Could not open this adventure: {error}")

if adventure is not None:
    title_column, status_column = st.columns([4, 1])
    with title_column:
        st.subheader(adventure["title"])
    with status_column:
        st.metric("Status", adventure["status"].title())

    with st.expander("Current mission and state", expanded=False):
        if adventure["game_state"]:
            st.json(adventure["game_state"])
        else:
            st.caption("No mission state has been established yet.")

    st.subheader("Chat with the Game Master")
    if adventure["messages"]:
        for message in adventure["messages"]:
            role = "user" if message["role"] == "user" else "assistant"
            with st.chat_message(role):
                if message["role"] == "tool":
                    st.caption("Game tool result")
                st.markdown(message["content"])
    else:
        st.info("No chat messages yet. Send an action or question below.")

    if (
        st.session_state.get("source_adventure_id") == selected_adventure_id
        and st.session_state.get("last_sources")
    ):
        st.subheader("Sources for the latest response")
        for source in st.session_state["last_sources"]:
            st.markdown(
                f"- **{source['document']}** - {source['reference']}"
            )

with st.form("player_message_form", clear_on_submit=True):
    player_message = st.text_area(
        "Your action or question",
        max_chars=2000,
        placeholder="Available when an adventure is open",
        disabled=adventure is None,
    )
    send_message = st.form_submit_button(
        "Send",
        disabled=adventure is None,
        use_container_width=True,
    )

if send_message and adventure is not None:
    try:
        with st.spinner("Resolving your action and preparing the reply..."):
            result = backend.submit_message(
                selected_adventure_id,
                player_message,
            )
    except ai.AIRateLimitError as error:
        st.warning(str(error))
    except EXPECTED_ERRORS as error:
        st.error(str(error))
    else:
        st.session_state["last_sources"] = result["sources"]
        st.session_state["source_adventure_id"] = selected_adventure_id
        st.rerun()
