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
        budget_priority = sidebar_prefs.get("budget_priority", [])
        early_morning = sidebar_prefs.get("early_morning", False)
        hot_midday = sidebar_prefs.get("hot_midday", False)
        avoid_crowds = sidebar_prefs.get("avoid_crowds", False)
        no_long_travel = sidebar_prefs.get("no_long_travel", False)
        dietary_restrictions = sidebar_prefs.get("dietary_restrictions", "None")
        currency_converter = sidebar_prefs.get("currency_converter", False)
        packing_checklist = sidebar_prefs.get("packing_checklist", {})
        pace = user_inputs.get("pace", "Balanced")
        age_group = user_inputs.get("age_group", [])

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
                f"Research the best attractions and activities in {destination} for a {num_days}-day {travel_theme.lower()} trip for {total_persons} person(s) "
                f"with age groups: {', '.join(age_group) if age_group else 'not specified'}. "
                f"The traveler enjoys: {activity_preferences}. Budget: {budget}. Flight Class: {flight_class}. "
                f"Hotel Rating: {hotel_rating}. Visa Requirement: {visa_required}. Travel Insurance: {travel_insurance}. "
                f"Pace: {pace}. Budget priority: {budget_priority}. Dietary restrictions: {dietary_restrictions}. "
                f"Constraints: avoid_early_morning={early_morning}, avoid_hot_midday={hot_midday}, avoid_crowds={avoid_crowds}, no_long_travel={no_long_travel}. "
                f"Currency converter enabled: {currency_converter}.")
            research_results = run_agent(researcher, research_prompt, stream=False)
            research_content = getattr(research_results, "content", str(research_results))

        # Search for hotels & restaurants
        with st.spinner("🏨 Searching for hotels & restaurants..."):
            hotel_restaurant_prompt = (
                f"Find the best hotels and restaurants near popular attractions in {destination} for a {travel_theme.lower()} trip for {total_persons} person(s) "
                f"with age groups: {', '.join(age_group) if age_group else 'not specified'}. "
                f"Budget: {budget}. Hotel Rating: {hotel_rating}. Preferred activities: {activity_preferences}. "
                f"Pace: {pace}. Dietary restrictions: {dietary_restrictions}. Constraints: avoid_early_morning={early_morning}, avoid_hot_midday={hot_midday}, avoid_crowds={avoid_crowds}."
            )
            hotel_restaurant_results = run_agent(hotel_restaurant_finder, hotel_restaurant_prompt, stream=False)
            hotel_restaurant_content = getattr(hotel_restaurant_results, "content", str(hotel_restaurant_results))

        # Create personalized itinerary
        with st.spinner("🗺️ Creating your personalized itinerary..."):
            packing_items_str = ", ".join([item for item, checked in packing_checklist.items() if checked])
            planning_prompt = (
                f"Based on the following data, create a {num_days}-day itinerary for a {travel_theme.lower()} trip to {destination} for {total_persons} person(s) "
                f"with age groups: {', '.join(age_group) if age_group else 'not specified'}. "
                f"The traveler enjoys: {activity_preferences}. Budget: {budget}. Budget priority: {budget_priority}. Flight Class: {flight_class}. Hotel Rating: {hotel_rating}. "
                f"Pace: {pace}. Visa Requirement: {visa_required}. Travel Insurance: {travel_insurance}. Dietary restrictions: {dietary_restrictions}. "
                f"Packing items to consider: {packing_items_str}. "
                f"Constraints: avoid_early_morning={early_morning}, avoid_hot_midday={hot_midday}, avoid_crowds={avoid_crowds}, no_long_travel={no_long_travel}. "
                f"Research: {research_content}. Flights: {json.dumps(cheapest_flights)}. Hotels & Restaurants: {hotel_restaurant_content}."
            )
            itinerary = run_agent(planner, planning_prompt, stream=False)
            itinerary_content = getattr(itinerary, "content", str(itinerary))

        # Display results
        display_flights(cheapest_flights, base_search_params)
        display_hotels_restaurants(hotel_restaurant_results)
        display_itinerary(itinerary)
        display_success_message()


if __name__ == "__main__":
    main()
