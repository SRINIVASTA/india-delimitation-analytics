import streamlit as st


def render_enterprise_chrome() -> None:
    """Hides Streamlit Cloud toolbar/badges (Share, Star, Edit, 3-dots) and renders the custom footer."""
    st.markdown(
        """
        <style>
        /* Hide Share, Star, Edit, GitHub icon, and 3-dots menu in top-right toolbar */
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"],
        #MainMenu,
        header [data-testid="baseButton-header"],
        .stAppDeployButton,
        footer {
            display: none !important;
            visibility: hidden !important;
        }

        /* Keep transparent header bar only for the left sidebar expand/collapse arrow */
        header[data-testid="stHeader"] {
            background: transparent !important;
            pointer-events: none;
        }
        header[data-testid="stHeader"] [data-testid="stSidebarCollapsedControl"],
        header[data-testid="stHeader"] button[kind="headerNoPadding"] {
            pointer-events: auto !important;
            visibility: visible !important;
            display: flex !important;
        }

        /* Hide Streamlit Community Cloud bottom-right floating badge */
        [class^="viewerBadge_container"],
        [data-testid="manage-app-button"] {
            display: none !important;
        }

        /* Enterprise Fixed Bottom Footer */
        .footer {
            position: fixed;
            left: 0;
            bottom: 0;
            width: 100%;
            background-color: #262730;
            color: #FAFAFA;
            text-align: center;
            font-size: 13px;
            padding: 12px 0;
            z-index: 9999999 !important;
            border-top: 1px solid #FF4B4B;
        }
        .footer a {
            color: #FF4B4B;
            text-decoration: none;
            margin: 0 6px;
            font-weight: bold;
        }
        .footer a:hover {
            text-decoration: underline;
            color: #FAFAFA;
        }
        .footer-separator {
            color: #888;
            margin: 0 6px;
        }
        [data-testid="stMainBlockContainer"] {
            padding-bottom: 120px !important;
        }
        .main .block-container {
            padding-bottom: 120px !important;
        }
        </style>
        <div class="footer">
            <span>🏛️ <strong>India Delimitation &amp; Women's Reservation Analytics</strong> &bull; Built by <strong>T A Srinivas (Srinivasta)</strong> &bull; <strong>Tanakala AI Solutions</strong></span>
            <span class="footer-separator">|</span>
            <a href="https://linkedin.com" target="_blank">LinkedIn</a>
            <span>&bull;</span>
            <a href="https://github.io" target="_blank">Website</a>
            <span>&bull;</span>
            <a href="mailto:tasrinivass@gmail.com">Email</a>
        </div>
        """,
        unsafe_allow_html=True,
    )
