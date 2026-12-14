import os
from pathlib import Path
from html import escape

import requests
import streamlit as st
from streamlit_geolocation import streamlit_geolocation


API_URL = os.getenv(
    "PARIS_API_URL",
    "http://localhost:8000"
).rstrip("/")


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Paris à deux pas",
    page_icon="🗼",
    layout="wide",
    initial_sidebar_state="collapsed"
)

css_path = Path(__file__).with_name("styles.css")

st.html(
    f"<style>{css_path.read_text(encoding='utf-8')}</style>"
)


# ==========================================
# TRANSLATIONS
# ==========================================

COPY = {
    "FR": {
        "explore": "Explorer",
        "assistant": "Assistant",
        "guide": "LE GUIDE DES CURIEUX",
        "headline": "Paris se raconte\nà chaque coin de rue.",
        "intro": "Des histoires invisibles, à quelques pas de vous.",
        "coverage": "PARIS · 4e ARRONDISSEMENT",
        "where": "Votre point de départ",
        "manual": "Adresse",
        "gps": "Ma position",
        "placeholder": "Une rue, une place, un monument…",
        "go": "Explorer",
        "nearby": "À deux pas de vous",
        "empty": (
            "Aucune plaque à moins de 2 km. "
            "Notre guide couvre actuellement "
            "le 4e arrondissement de Paris."
        ),
        "hint": (
            "Choisissez un point de départ pour découvrir "
            "les histoires qui vous entourent."
        ),
        "source": "Lire la source",
        "distance": "Distance à vol d’oiseau",
        "noaddress": "Adresse indisponible",
        "error": "Impossible de récupérer les lieux. Réessayez.",
        "current": "Votre position",
        "chat_title": "Les secrets de Paris",
        "chat_intro": (
            "Une question sur un lieu, une époque "
            "ou une personnalité ?"
        ),
        "ask": "Posez votre question…",
        "reset": "Nouvelle conversation",
        "sources": "Sources historiques",
        "loading": "Je consulte les archives…",
        "ai_error": "L’assistant est momentanément indisponible.",
        "welcome": (
            "Bonjour ! Quelle histoire de Paris "
            "aimeriez-vous découvrir ?"
        ),
        "original": "Inscription originale",
        "suggestions": "Quelques idées pour commencer",
        "prompts": [
            "Que raconte la Libération de Paris ?",
            "Quels artistes ont vécu dans ce quartier ?",
            "Quels lieux évoquent la Résistance ?"
        ],
        "location_help": (
            "Autorisez la localisation dans votre navigateur."
        ),
        "count": "lieux à découvrir",
        "empty_address": "Veuillez saisir une adresse."
    },

    "EN": {
        "explore": "Explore",
        "assistant": "Assistant",
        "guide": "THE CURIOUS TRAVELLER’S GUIDE",
        "headline": "Every Paris street\nhas a story.",
        "intro": "Discover hidden histories, just a few steps away.",
        "coverage": "PARIS · 4TH ARRONDISSEMENT",
        "where": "Your starting point",
        "manual": "Address",
        "gps": "My location",
        "placeholder": "A street, square or landmark…",
        "go": "Explore",
        "nearby": "Just around the corner",
        "empty": (
            "No plaques within 2 km. Our guide currently "
            "covers the 4th arrondissement of Paris."
        ),
        "hint": (
            "Choose a starting point to discover "
            "the stories around you."
        ),
        "source": "Read the source",
        "distance": "Straight-line distance",
        "noaddress": "Address unavailable",
        "error": "Unable to retrieve places. Please try again.",
        "current": "Your location",
        "chat_title": "The secrets of Paris",
        "chat_intro": (
            "Curious about a place, a period or a person?"
        ),
        "ask": "Ask a historical question…",
        "reset": "New conversation",
        "sources": "Historical sources",
        "loading": "Searching the archives…",
        "ai_error": "The assistant is temporarily unavailable.",
        "welcome": (
            "Hello! What story about Paris "
            "would you like to discover?"
        ),
        "original": "Original inscription",
        "suggestions": "A few ideas to get started",
        "prompts": [
            "What happened during the Liberation of Paris?",
            "Which artists lived in this district?",
            "Which places commemorate the Resistance?"
        ],
        "location_help": (
            "Allow location access in your browser."
        ),
        "count": "places to discover",
        "empty_address": "Please enter an address."
    }
}


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "places": [],
    "location": None,
    "messages": [],
    "gps_key": None,
    "method_last": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# TOP NAVIGATION
# ==========================================

brand, nav, lang = st.columns(
    [3, 4, 2],
    vertical_alignment="center"
)

with lang:

    language = st.radio(
        "Language",
        ["FR", "EN"],
        horizontal=True,
        label_visibility="collapsed",
        key="language"
    )

t = COPY[language]

with brand:

    st.html("""
        <div class="brand">
            <span class="brand-icon">✳</span>
            Paris <em>à deux pas</em>
        </div>
    """)

with nav:

    page = st.radio(
        "Navigation",
        ["explore", "assistant"],
        format_func=lambda x: t[x],
        horizontal=True,
        label_visibility="collapsed",
        key="page"
    )


# ==========================================
# API FUNCTIONS
# ==========================================

def api_get(path, params):

    response = requests.get(
        f"{API_URL}/{path}",
        params=params,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


def discover(location):

    places = api_get(
        "places/nearby",
        {
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "limit": 5
        }
    )

    st.session_state.places = [
        p for p in places
        if p["distance_km"] <= 2
    ]

    st.session_state.location = location


def render_sources(sources):

    if sources:

        with st.expander(t["sources"]):

            for source in sources:

                st.markdown(
                    f"[{source['id']}] "
                    f"[{source['title']}]({source['url']})"
                )


# ==========================================
# EXPLORE PAGE
# ==========================================

if page == "explore":

    # HERO SECTION

    headline = escape(t["headline"]).replace(
        "\n", "<br>"
    )

    st.html(
        f"""
        <section class="hero">

            <div class="hero-copy">

                <div class="eyebrow">
                    {t["guide"]}
                </div>

                <h1>{headline}</h1>

                <p>{t["intro"]}</p>

                <span class="coverage">
                    ● &nbsp; {t["coverage"]}
                </span>

            </div>

            <div class="hero-art" aria-hidden="true">

                <div class="orbit orbit-a"></div>
                <div class="orbit orbit-b"></div>

                <div class="stamp">
                    PARIS<br>
                    <b>IV</b><br>
                    48°51′ N
                </div>

                <span class="art-star">✦</span>

            </div>

        </section>
        """
    )


    # ======================================
    # LOCATION SEARCH
    # ======================================

    with st.container(border=True):

        st.html(
            f"""
            <div class="section-kicker">
                01 / {t["explore"]}
            </div>
            <h3>{t["where"]}</h3>
            """
        )

        method = st.radio(
            "Location",
            ["manual", "gps"],
            format_func=lambda x: t[x],
            horizontal=True,
            label_visibility="collapsed",
            key="method"
        )

        # Clear results when switching methods

        if st.session_state.method_last != method:

            st.session_state.location = None
            st.session_state.places = []
            st.session_state.gps_key = None
            st.session_state.method_last = method

        try:

            # MANUAL ADDRESS

            if method == "manual":

                with st.form(
                    "address_search",
                    border=False
                ):

                    left, right = st.columns(
                        [5, 1],
                        vertical_alignment="bottom"
                    )

                    with left:

                        address = st.text_input(
                            t["where"],
                            placeholder=t["placeholder"],
                            label_visibility="collapsed"
                        )

                    with right:

                        submitted = st.form_submit_button(
                            t["go"] + " →",
                            type="primary",
                            use_container_width=True
                        )

                if submitted:

                    if not address.strip():

                        st.warning(t["empty_address"])

                    else:

                        st.session_state.location = None
                        st.session_state.places = []

                        discover(
                            api_get(
                                "geocode",
                                {"address": address}
                            )
                        )

            # GPS LOCATION

            else:

                st.caption(t["location_help"])

                gps = streamlit_geolocation()

                if (
                    gps
                    and gps.get("latitude") is not None
                    and gps.get("longitude") is not None
                ):

                    coords = (
                        gps["latitude"],
                        gps["longitude"]
                    )

                    if coords != st.session_state.gps_key:

                        discover({
                            "latitude": coords[0],
                            "longitude": coords[1],
                            "address": t["current"]
                        })

                        st.session_state.gps_key = coords

        except requests.RequestException:

            st.error(t["error"])


    # ======================================
    # DISCOVERY RESULTS
    # ======================================

    location = st.session_state.location
    places = st.session_state.places

    if location is None:

        st.html(
            f"""
            <div class="empty">
                ✳ &nbsp; {t["hint"]}
            </div>
            """
        )

    elif not places:

        st.info(t["empty"])

    else:

        st.html(
            f"""
            <div class="section-kicker">
                02 / {escape(t["coverage"])}
            </div>

            <h2 class="section-title">
                {t["nearby"]}
            </h2>
            """
        )

        location_label = (
            t["current"]
            if method == "gps"
            else location["address"]
        )

        st.caption(
            f"{location_label} · "
            f"{len(places)} {t['count']}"
        )

        map_col, list_col = st.columns(
            [5, 6],
            gap="large"
        )

        # INTERACTIVE MAP

        with map_col:

            st.map(
                [
                    {
                        "latitude": p["latitude"],
                        "longitude": p["longitude"]
                    }
                    for p in places
                ],
                height=460,
                zoom=14
            )

            st.caption(t["distance"])


        # HISTORICAL PLACE CARDS

        with list_col:

            for i, p in enumerate(places, 1):

                title = escape(str(p["nom"]))

                addr = escape(
                    str(
                        p.get("adresse")
                        or t["noaddress"]
                    )
                )

                category = escape(
                    str(p.get("categorie") or "")
                )

                text = str(p.get("contenu") or "")

                preview = escape(
                    text[:170]
                    + ("…" if len(text) > 170 else "")
                )

                with st.container(border=True):

                    st.html(
                        f"""
                        <div class="card-top">

                            <span class="number">
                                {i:02d}
                            </span>

                            <span class="distance">
                                {p["distance_km"] * 1000:.0f} m
                            </span>

                        </div>

                        <div class="card-title">
                            {title}
                        </div>

                        <div class="card-address">
                            {addr}
                        </div>

                        <div class="card-category">
                            {category}
                        </div>

                        <p class="preview">
                            {preview}
                        </p>
                        """
                    )

                    with st.expander(t["original"]):

                        st.write(text)

                        st.markdown(
                            f"[{t['source']} ↗]"
                            f"({p['source_url']})"
                        )


# ==========================================
# HISTORICAL ASSISTANT PAGE
# ==========================================

else:

    st.html(
        f"""
        <section class="chat-hero">

            <div class="eyebrow">
                {t["guide"]}
            </div>

            <h1>{t["chat_title"]}</h1>

            <p>{t["chat_intro"]}</p>

        </section>
        """
    )

    left, right = st.columns(
        [4, 1],
        vertical_alignment="center"
    )

    with right:

        if st.button(
            t["reset"],
            use_container_width=True
        ):

            st.session_state.messages = []
            st.rerun()

    question = None


    # WELCOME MESSAGE

    if not st.session_state.messages:

        with st.chat_message("assistant"):

            st.write(t["welcome"])

        st.caption(t["suggestions"])

        for col, prompt in zip(
            st.columns(3),
            t["prompts"]
        ):

            with col:

                if st.button(
                    prompt,
                    use_container_width=True
                ):

                    question = prompt


    # DISPLAY CHAT HISTORY

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            render_sources(
                message.get("sources", [])
            )


    # CHAT INPUT

    typed = st.chat_input(t["ask"])

    question = typed or question

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):

            st.write(question)

        with st.chat_message("assistant"):

            try:

                with st.spinner(t["loading"]):

                    response = requests.post(
                        f"{API_URL}/ask",
                        json={"question": question},
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                st.markdown(result["answer"])

                render_sources(
                    result.get("sources", [])
                )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result.get("sources", [])
                })

            except requests.RequestException:

                st.error(t["ai_error"])