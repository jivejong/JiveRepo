from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

TEST_PNG_URI = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)

_spike_component = components.declare_component(
    "spike_component",
    path=str(Path(__file__).parent / "spike_component"),
)


def main() -> None:
    if "batch_id" not in st.session_state:
        st.session_state.batch_id = 1

    st.title("Code_Matrix SP-001 Spike")
    event = _spike_component(
        batch_id=st.session_state.batch_id,
        test_png_uri=TEST_PNG_URI,
        key="sp001_canvas",
    )

    if isinstance(event, dict) and event.get("event") == "need_batch":
        next_batch_id = int(event.get("batch_id", 0))
        if next_batch_id > st.session_state.batch_id:
            st.session_state.batch_id = next_batch_id
            st.rerun()

    st.write({"batch_id": st.session_state.batch_id, "last_event": event})


if __name__ == "__main__":
    main()
