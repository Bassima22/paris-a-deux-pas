import streamlit as st
from streamlit_geolocation import streamlit_geolocation

st.title("GPS Test")

location = streamlit_geolocation()

st.write(location)