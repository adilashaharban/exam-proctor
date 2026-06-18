import streamlit as st


def display_browser_events():

    st.subheader(
        "Browser Violations"
    )

    st.info(
        """
        Tracking:

        • Tab Switch
        • Fullscreen Exit
        • DevTools
        • Copy/Paste
        • Right Click
        """
    )