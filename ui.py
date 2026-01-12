import streamlit as st
from utils import format_datetime, packing_list


def setup_page_config():
    """Configure Streamlit page settings and styling."""
    st.set_page_config(page_title="🌍 AI Travel Planner", layout="wide")
    st.markdown(
        """
        <style>
            .title {
                text-align: center;
                font-size: 36px;
                font-weight: bold;
                color: #ff5733;
            }
            .subtitle {
                text-align: center;
                font-size: 20px;
                color: #555;
            }
            .stSlider > div {
                background-color: #f9f9f9;
                padding: 10px;
                border-radius: 10px;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header():
    """Render header title and subtitle."""
    st.markdown('<h1 class="title">✈️ AI-Powered Travel Planner</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="subtitle">Plan your dream trip with AI! Get personalized recommendations for flights, hotels, and activities.</p>',
        unsafe_allow_html=True,
    )


def get_user_inputs():
    """Collect main user travel inputs and return as dict."""
    st.markdown("### 🌍 Where are you headed?")
    source = st.text_input("🛫 Departure City (IATA Code):", "BOM")
    destination = st.text_input("🛬 Destination (IATA Code):", "DEL")

    st.markdown("### 📅 Trip Dates")
    col1, col2 = st.columns(2)
    with col1:
        departure_date = st.date_input("🛫 Departure Date")
    with col2:
        return_date = st.date_input("🛬 Return Date")
    
    num_days = max(1, (return_date - departure_date).days)
    st.info(f"📅 Trip Duration: {num_days} days")

    st.markdown("### 📝 Plan Your Adventure")
    travel_theme = st.selectbox(
        "🎭 Select Your Travel Theme:",
        ["💑 Couple Getaway", "👨‍👩‍👧‍👦 Family Vacation", "👥 Group Trip", "🧳 Solo Exploration"]
    )

    # Determine total persons based on travel theme
    if "Solo" in travel_theme:
        total_persons = 1
        age_group = ["Adult"]
        st.info("👤 Total Persons: 1")
    elif "Couple" in travel_theme:
        total_persons = 2
        age_group = ["Adults"]
        st.info("👥 Total Persons: 2")
    else:  # Family or Group Trip
        col1a, col2a = st.columns(2)
        with col1a:
            total_persons = st.slider("👥 Total Number of Persons:", min_value=2, max_value=20, value=4)
        with col2a:
            age_group = st.multiselect("Age Group", ["Kids", "Adults", "Seniors"])
        st.info(f"👥 Total Persons: {total_persons}")

    col_left, col_right = st.columns(2)
    with col_left:
        st.header("Travel Style")
        pace = st.radio(
            "**Choose Your Travel Pace:**",
            [
                "🌅 Relaxed - Take it slow, sleep in, enjoy leisurely activities",
                "⚖️ Balanced - Mix of sightseeing and downtime, moderate daily activities",
                "🏃 Packed - Action-packed days, see and do as much as possible",
            ],
            index=1,
        )

    with col_right:
        st.header("Dietary Preferences")
        diet = st.radio(
            "**Do you have any dietary preferences?**",
            ["❓ No Preferences", "🥗 Vegetarian", "🍖 Non-Vegetarian", "🥚 Eggitarian"],
        )
    
    st.markdown("---")
    st.markdown(
        f"""
        <div style="
            text-align: center; 
            padding: 15px; 
            background-color: #ffecd1; 
            border-radius: 10px; 
            margin-top: 20px;
        ">
            <h3>🌟 Your {travel_theme} to {destination} is about to begin! 🌟</h3>
            <p>Let's find the best flights, stays, and experiences for your unforgettable journey.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    activity_preferences = st.text_area(
        "🌍 What activities do you enjoy? (e.g., relaxing on the beach, exploring historical sites, nightlife, adventure)",
        "Relaxing on the beach, exploring historical sites"
    )

    return {
        "source": source,
        "destination": destination,
        "num_days": num_days,
        "pace": pace,
        "travel_theme": travel_theme,
        "total_persons": total_persons,
        "activity_preferences": activity_preferences,
        "departure_date": departure_date,
        "return_date": return_date,
        "age_group": age_group,
    }


def get_sidebar_preferences():
    """Collect sidebar preferences and return as dict."""
    st.sidebar.title("🌎 Travel Assistant")
    st.sidebar.subheader("Personalize Your Trip")

    budget = st.sidebar.radio("💰 Budget Preference:", ["Economy", "Standard", "Luxury"])
    budget_priority = st.sidebar.multiselect("Budget Priority", ["Stay", "Food", "Experiences", "Shopping"], default=["Stay", "Experiences"])
    flight_class = st.sidebar.radio("✈️ Flight Class:", ["Economy", "Business", "First Class"])
    hotel_rating = st.sidebar.selectbox("🏨 Preferred Hotel Rating:", ["Any", "3⭐", "4⭐", "5⭐"])

    st.sidebar.subheader("Constraints & Preferences")
    early_morning = st.sidebar.checkbox("Avoid early mornings")
    hot_midday = st.sidebar.checkbox("Avoid hot middays")
    avoid_crowds = st.sidebar.checkbox("Avoid crowds")
    no_long_travel = st.sidebar.checkbox("No long travel days")
    dietary_restrictions = "None"
    
    st.sidebar.subheader("🎒 Packing Checklist")
    packing_checklist = {}
    for item, checked in packing_list.items():
        packing_checklist[item] = st.sidebar.checkbox(item, value=checked)

    st.sidebar.subheader("🛂 Travel Essentials")
    visa_required = st.sidebar.checkbox("🛃 Check Visa Requirements")
    travel_insurance = st.sidebar.checkbox("🛡️ Get Travel Insurance")
    currency_converter = st.sidebar.checkbox("💱 Currency Exchange Rates")
    

    return {
        "budget": budget,
        "budget_priority": budget_priority,
        "flight_class": flight_class,
        "hotel_rating": hotel_rating,
        "early_morning": early_morning,
        "hot_midday": hot_midday,
        "avoid_crowds": avoid_crowds,
        "no_long_travel": no_long_travel,
        "dietary_restrictions": dietary_restrictions,
        "visa_required": visa_required,
        "travel_insurance": travel_insurance,
        "currency_converter": currency_converter,
        "packing_checklist": packing_checklist,
    }


def render_flight_card(flight, booking_link, idx):
    """Render a single flight option card."""
    airline_logo = flight.get("airline_logo", "")
    airline_name = flight.get("airline", "Unknown Airline")
    price = flight.get("price", "Not Available")
    total_duration = flight.get("total_duration", "N/A")

    flights_info = flight.get("flights", [{}])
    departure = flights_info[0].get("departure_airport", {})
    arrival = flights_info[-1].get("arrival_airport", {})
    airline_name = flights_info[0].get("airline", "Unknown Airline")

    departure_time = format_datetime(departure.get("time", "N/A"))
    arrival_time = format_datetime(arrival.get("time", "N/A"))

    st.markdown(
        f"""
        <div style="
            border: 2px solid #ddd; 
            border-radius: 10px; 
            padding: 15px; 
            text-align: center;
            box-shadow: 2px 2px 10px rgba(0, 0, 0, 0.1);
            background-color: #f9f9f9;
            margin-bottom: 20px;
        ">
            <img src="{airline_logo}" width="100" alt="Flight Logo" />
            <h3 style="margin: 10px 0;">{airline_name}</h3>
            <p><strong>Departure:</strong> {departure_time}</p>
            <p><strong>Arrival:</strong> {arrival_time}</p>
            <p><strong>Duration:</strong> {total_duration} min</p>
            <h2 style="color: #008000;">💰 {price}</h2>
            <a href="{booking_link}" target="_blank" style="
                display: inline-block;
                padding: 10px 20px;
                font-size: 16px;
                font-weight: bold;
                color: #fff;
                background-color: #007bff;
                text-decoration: none;
                border-radius: 5px;
                margin-top: 10px;
            ">🔗 Book Now</a>
        </div>
        """,
        unsafe_allow_html=True
    )


def display_flights(cheapest_flights, base_search_params):
    """Display flight options in a grid layout."""
    st.subheader("✈️ Cheapest Flight Options")
    if cheapest_flights:
        cols = st.columns(len(cheapest_flights))
        for idx, flight in enumerate(cheapest_flights):
            with cols[idx]:
                from flights import get_booking_link
                departure_token = flight.get("departure_token", "")
                booking_link = "#"
                if departure_token:
                    params_with_token = {**base_search_params, "departure_token": departure_token}
                    booking_link = get_booking_link(params_with_token, idx)
                render_flight_card(flight, booking_link, idx)
    else:
        st.warning("⚠️ No flight data available.")


def display_hotels_restaurants(hotel_restaurant_results):
    """Display hotels and restaurants section."""
    st.subheader("🏨 Hotels & Restaurants")
    st.write(hotel_restaurant_results.content)


def display_itinerary(itinerary):
    """Display the personalized itinerary."""
    st.subheader("🗺️ Your Personalized Itinerary")
    st.write(itinerary.content)


def display_success_message():
    """Display success confirmation."""
    st.success("✅ Travel plan generated successfully!")
