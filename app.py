import streamlit as st
import requests
import main
import os
import json 


CACHE_FILE = "cache.json"

# Initialize session state
if "history" not in st.session_state:
    st.session_state.history = []

if "page" not in st.session_state:
    st.session_state.page = "input"  # pages: "input", "result"

if "current_itinerary" not in st.session_state: 
    st.session_state.current_itinerary = {}

if "cache" not in st.session_state:
    st.session_state.cache = {}


# Keep only last 10 entries in cache.json
if len(st.session_state.cache) > 10:
    st.session_state.cache = dict(list(st.session_state.cache.items())[-10:])

# --- 1️⃣ Load cache from file ---
if os.path.exists(CACHE_FILE):
    with open(CACHE_FILE, "r") as f:
        st.session_state.cache = json.load(f)

    #     cache = json.load(f)
    # st.session_state.cache = dict(list(cache.items())[-11:])

# --- Generate history from cache (last 10 entries) ---
history_list = []
for key, itinerary in list(st.session_state.cache.items())[-10:]:
    parts = key.split("_")
    if len(parts) >= 3:
        country, interests, duration = parts[0], parts[1], parts[2]
        history_list.append({
            "key": key,
            "country": country,
            "interests": interests,
            "duration": duration
        })
st.session_state.history = history_list


############################INPUT PAGE############################
if st.session_state.page == "input":

    st.title("Travel Itinerary Planner")

    # Sidebar: history buttons
    st.sidebar.header("History")
    
    for item in reversed(st.session_state.history):
        label = f"{item['country']} ({item['interests']}, {item['duration']} days)"
        if st.sidebar.button(label, key=item["key"]):
            st.session_state.current_itinerary = st.session_state.cache[item["key"]]
            st.session_state.page = "result"
            st.rerun()


    # Inputs
    country = st.text_input("Enter the country you want to visit:")
    interests = st.text_input("Enter your interests (e.g., beach, adventure, history):")
    duration = st.text_input("Enter the duration of your trip in days:")    
    use_proxy = st.checkbox("Use Proxy Server")

    if st.button("Generate Itinerary") and country and interests and duration:

        if not country.strip() or not interests.strip() or not duration.strip().isdigit():
            st.error("Please provide valid inputs.")
            st.stop()
            
        key = f"{country}_{interests}_{duration}_{use_proxy}"

        # if key in cache:
        #     itinerary = cache[key]
        #     st.success("✅ Loaded from cache")
        if key in st.session_state.cache:
            itinerary = st.session_state.cache[key]
            st.success("✅ Loaded from cache")
        else:
            st.info("⏳ Generating your travel itinerary...")
            if use_proxy:
                payload = {
                    "country": country,
                    "interests": interests,
                    "duration": duration
                }
                try:
                    response = requests.post("http://127.0.0.1:5000/proxy", json=payload)
                    if response.status_code == 200:
                        itinerary = response.json()
                    else:
                        st.error("❌ Error calling proxy server")
                        itinerary = {}
                except Exception as e:
                    st.error(f"❌ Could not reach proxy server: {e}")
                    itinerary = {}
                
            else:
                itinerary = main.Travel_Itinerary_Planner(country, interests, duration)

            if itinerary:
                st.session_state.cache[key] = itinerary
                with open(CACHE_FILE, "w") as f:
                    json.dump(st.session_state.cache, f, indent=2)
            # if itinerary:
            #     cache[key] = itinerary
            #     with open(CACHE_FILE, "w") as f:
            #         json.dump(cache, f, indent=2)
            #     st.session_state.cache[key] = itinerary

         # Add to history if not duplicate
        if key not in [h["key"] for h in st.session_state.history]:
            st.session_state.history.append({
                "key": key,
                "country": country,
                "interests": interests,
                "duration": duration
            })
            st.session_state.history = st.session_state.history[-10:]

        if itinerary:
            st.session_state.current_itinerary = itinerary
            st.session_state.page = "result"
            st.rerun()



if st.session_state.page == "result":

    itinerary = st.session_state.current_itinerary

    # Sidebar: show input fields
    st.sidebar.header("Trip Info")
    input_fields = ["country", "interests", "duration", "destination"] 
    st.sidebar.write(f"**Country:** {itinerary.get('country', '')}")
    st.sidebar.write(f"**Duration:** {itinerary.get('duration', '')} days")
    st.sidebar.write(f"**Interests:** {itinerary.get('interests', '')}")
    st.sidebar.markdown("---")
    st.sidebar.header("Options")

    if st.sidebar.button("🔙 Go Back"):
        st.session_state.page = "input"
        st.rerun()

    st.header("Your Personalized Travel Plan")
    st.subheader(itinerary["destination"])


    # Main page: all other keys
    main_keys = [k for k in itinerary.keys() if k.lower() not in input_fields]

    # Tabs for main content
    tabs = st.tabs(main_keys)
    for tab, key in zip(tabs, main_keys):
        with tab:
            st.subheader(key.title())
            value = itinerary[key]
            if isinstance(value, list):
                with st.expander("See Details"):
                    for item in value:
                        st.write(f"- {item}")
            else:
                st.write(value)