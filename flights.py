import time
import json
from serpapi import GoogleSearch
from config import get_serpapi_key, DEFAULT_CURRENCY


def build_search_params(source, destination, departure_date, return_date, currency=DEFAULT_CURRENCY, hl="en"):
    return {
        "engine": "google_flights",
        "departure_id": source,
        "arrival_id": destination,
        "outbound_date": str(departure_date),
        "return_date": str(return_date),
        "currency": currency,
        "hl": hl,
        "api_key": get_serpapi_key(),
    }


def safe_search_get(params, retries=2, delay=1):
    last_exc = None
    for attempt in range(retries + 1):
        try:
            search = GoogleSearch(params)
            return search.get_dict()
        except Exception as e:
            last_exc = e
            time.sleep(delay)
            delay *= 2
    raise last_exc


def fetch_flights(source, destination, departure_date, return_date):
    params = build_search_params(source, destination, departure_date, return_date)
    results = safe_search_get(params)
    return results


def extract_cheapest_flights(flight_data):
    best_flights = flight_data.get("best_flights", [])
    sorted_flights = sorted(best_flights, key=lambda x: x.get("price", float("inf")))[:3]
    return sorted_flights


def get_booking_link(params_with_token, idx=0):
    try:
        results_with_booking = safe_search_get(params_with_token)
        booking_options = results_with_booking.get('best_flights', [])[idx].get('booking_token')
        if booking_options:
            return f"https://www.google.com/travel/flights?tfs={booking_options}"
    except Exception:
        return "#"
    return "#"
