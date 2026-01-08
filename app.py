import json
import streamlit as st
from ui import (
    setup_page_config,
    render_header,
    get_user_inputs,
    get_sidebar_preferences,
    display_flights,
    display_hotels_restaurants,
    display_itinerary,
    display_success_message,
)
from config import get_serpapi_key, get_google_api_key, DEFAULT_CURRENCY
from flights import fetch_flights, extract_cheapest_flights, build_search_params
from agents import researcher, planner, hotel_restaurant_finder, run_agent


def main():
    """Main Streamlit app orchestration."""
    # Page configuration and styling
    setup_page_config()

    # Render header
    render_header()

    # Collect user inputs
    user_inputs = get_user_inputs()
    sidebar_prefs = get_sidebar_preferences()

    # Generate Travel Plan button
    if st.button("🚀 Generate Travel Plan"):
        # Extract inputs for clarity
        source = user_inputs["source"]
        destination = user_inputs["destination"]
        num_days = user_inputs["num_days"]
        travel_theme = user_inputs["travel_theme"]
        total_persons = user_inputs["total_persons"]
        activity_preferences = user_inputs["activity_preferences"]
        departure_date = user_inputs["departure_date"]
        return_date = user_inputs["return_date"]

        budget = sidebar_prefs["budget"]
        flight_class = sidebar_prefs["flight_class"]
        hotel_rating = sidebar_prefs["hotel_rating"]
        visa_required = sidebar_prefs["visa_required"]
        travel_insurance = sidebar_prefs["travel_insurance"]

        # Fetch flights
        with st.spinner("✈️ Fetching best flight options..."):
            base_search_params = build_search_params(
                source, destination, departure_date, return_date, currency=DEFAULT_CURRENCY
            )
            flight_data = fetch_flights(source, destination, departure_date, return_date)
            cheapest_flights = extract_cheapest_flights(flight_data)

        # Research attractions & activities
        with st.spinner("🔍 Researching best attractions & activities..."):
            research_prompt = (
                f"Research the best attractions and activities in {destination} for a {num_days}-day {travel_theme.lower()} trip for {total_persons} person(s). "
                f"The traveler enjoys: {activity_preferences}. Budget: {budget}. Flight Class: {flight_class}. "
                f"Hotel Rating: {hotel_rating}. Visa Requirement: {visa_required}. Travel Insurance: {travel_insurance}."
            )
            research_results = run_agent(researcher, research_prompt, stream=False)

        # Search for hotels & restaurants
        with st.spinner("🏨 Searching for hotels & restaurants..."):
            hotel_restaurant_prompt = (
                f"Find the best hotels and restaurants near popular attractions in {destination} for a {travel_theme.lower()} trip for {total_persons} person(s). "
                f"Budget: {budget}. Hotel Rating: {hotel_rating}. Preferred activities: {activity_preferences}."
            )
            hotel_restaurant_results = run_agent(hotel_restaurant_finder, hotel_restaurant_prompt, stream=False)

        # Create personalized itinerary
        with st.spinner("🗺️ Creating your personalized itinerary..."):
            planning_prompt = (
                f"Based on the following data, create a {num_days}-day itinerary for a {travel_theme.lower()} trip to {destination} for {total_persons} person(s). "
                f"The traveler enjoys: {activity_preferences}. Budget: {budget}. Flight Class: {flight_class}. Hotel Rating: {hotel_rating}. "
                f"Visa Requirement: {visa_required}. Travel Insurance: {travel_insurance}. Research: {research_results.content}. "
                f"Flights: {json.dumps(cheapest_flights)}. Hotels & Restaurants: {hotel_restaurant_results.content}."
            )
            itinerary = run_agent(planner, planning_prompt, stream=False)

        # Display results
        display_flights(cheapest_flights, base_search_params)
        display_hotels_restaurants(hotel_restaurant_results)
        display_itinerary(itinerary)
        display_success_message()


if __name__ == "__main__":
    main()
