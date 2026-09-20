import requests
import streamlit as st
from datetime import date

API_BASE_URL = "http://192.168.1.138:8000"

st.set_page_config(page_title="Habit Tracker", page_icon="✅", layout="centered")
st.title("✅ Habit Tracker")

# --- Form to create a new habit ---
with st.form("new_habit_form", clear_on_submit=True):
    name = st.text_input("Habit name")
    description = st.text_area("Description (optional)")
    submitted = st.form_submit_button("Add habit")

    if submitted and name:
        response = requests.post(
            f"{API_BASE_URL}/habits",
            json={"name": name, "description": description or None},
        )
        if response.status_code == 201:
            st.success(f"Added '{name}'")
        else:
            st.error(f"Failed to add habit: {response.text}")

st.divider()

# --- List existing habits ---
st.subheader("Your habits")

response = requests.get(f"{API_BASE_URL}/habits")
habits = response.json()

if not habits:
    st.info("No habits yet — add one above.")

for habit in habits:
    col1, col2, col3, col4 = st.columns([3, 1, 1.2, 1.2])

    with col1:
        st.markdown(f"**{habit['name']}**")
        if habit["description"]:
            st.caption(habit["description"])

    with col2:
        st.metric("Streak", habit["current_streak"])

    with col3:
        if st.button("✅ Log today", key=f"log_{habit['id']}"):
            response = requests.post(
                f"{API_BASE_URL}/habits/{habit['id']}/logs",
                json={"completed_on": str(date.today())},
            )
            if response.status_code == 201:
                st.rerun()
            elif response.status_code == 409:
                st.warning("Already logged today")
            else:
                st.error(f"Error: {response.text}")

    with col4:
        if st.button("🔄 Reset", key=f"reset_{habit['id']}"):
            response = requests.delete(f"{API_BASE_URL}/habits/{habit['id']}/logs")
            if response.status_code == 204:
                st.rerun()
            else:
                st.error(f"Error: {response.text}")