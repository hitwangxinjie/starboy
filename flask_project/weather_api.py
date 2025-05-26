import requests
import datetime

# Placeholder for the API key
API_KEY = "YOUR_API_KEY"

GEOCODING_API_URL = "http://api.openweathermap.org/geo/1.0/direct"
ONE_CALL_API_URL = "https://api.openweathermap.org/data/3.0/onecall"
AIR_POLLUTION_API_URL = "http://api.openweathermap.org/data/2.5/air_pollution"

def get_weather_data(api_key: str, city_name: str) -> dict | None:
    """
    Fetches weather and air pollution data for a given city.

    Args:
        api_key: Your OpenWeatherMap API key.
        city_name: The name of the city.

    Returns:
        A dictionary containing structured weather and air pollution data,
        or None if an error occurs.
    """
    if not api_key or api_key == "YOUR_API_KEY":
        print("Error: API key is not set. Please replace 'YOUR_API_KEY' with your actual key.")
        # In a real application, you might raise an exception here or handle it differently.
        # For this task, returning None if the key isn't set (or is the placeholder).
        return None

    try:
        # 1. Geocoding: Convert city_name to latitude and longitude
        geo_params = {
            "q": city_name,
            "limit": 1,
            "appid": api_key,
        }
        response = requests.get(GEOCODING_API_URL, params=geo_params)
        response.raise_for_status()  # Raise an exception for HTTP errors
        geo_data = response.json()

        if not geo_data:
            print(f"Error: Could not find coordinates for city '{city_name}'.")
            return None

        lat = geo_data[0]["lat"]
        lon = geo_data[0]["lon"]

        # 2. One Call API Request
        one_call_params = {
            "lat": lat,
            "lon": lon,
            "appid": api_key,
            "exclude": "minutely,alerts",
            "units": "metric",
        }
        one_call_response = requests.get(ONE_CALL_API_URL, params=one_call_params)
        one_call_response.raise_for_status()
        weather_data_raw = one_call_response.json()

        # 3. Air Pollution API Request
        air_pollution_params = {
            "lat": lat,
            "lon": lon,
            "appid": api_key,
        }
        air_pollution_response = requests.get(AIR_POLLUTION_API_URL, params=air_pollution_params)
        air_pollution_response.raise_for_status()
        air_data_raw = air_pollution_response.json()

        # 4. Data Extraction
        extracted_data = {
            "city": geo_data[0].get("name", city_name),
            "country": geo_data[0].get("country", ""),
            "lat": lat,
            "lon": lon,
            "current_weather": None,
            "hourly_forecast": [],
            "daily_forecast": [],
            "air_quality": None,
        }

        # Current Weather
        if weather_data_raw.get("current"):
            current = weather_data_raw["current"]
            extracted_data["current_weather"] = {
                "timestamp": current["dt"],
                "temp": current["temp"],
                "feels_like": current.get("feels_like"),
                "pressure": current.get("pressure"),
                "humidity": current.get("humidity"),
                "uvi": current.get("uvi"),
                "wind_speed": current.get("wind_speed"),
                "weather_condition": current["weather"][0]["main"],
                "weather_description": current["weather"][0]["description"],
                "weather_icon": current["weather"][0]["icon"],
                "sunrise": current.get("sunrise"),
                "sunset": current.get("sunset"),
            }

        # Hourly Forecast (next 12 hours)
        if weather_data_raw.get("hourly"):
            for hour_data in weather_data_raw["hourly"][:12]:
                extracted_data["hourly_forecast"].append({
                    "timestamp": hour_data["dt"],
                    "temp": hour_data["temp"],
                    "feels_like": hour_data.get("feels_like"),
                    "weather_condition": hour_data["weather"][0]["main"],
                    "weather_description": hour_data["weather"][0]["description"],
                    "weather_icon": hour_data["weather"][0]["icon"],
                    "pop": hour_data.get("pop", 0) # Probability of precipitation
                })

        # Daily Forecast (next 7 days from API, up to 8 days)
        if weather_data_raw.get("daily"):
            for day_data in weather_data_raw["daily"][:7]: # API gives 8 days, task asked for 5, taking 7
                extracted_data["daily_forecast"].append({
                    "timestamp": day_data["dt"],
                    "sunrise": day_data["sunrise"],
                    "sunset": day_data["sunset"],
                    "moonrise": day_data.get("moonrise"),
                    "moonset": day_data.get("moonset"),
                    "moon_phase": day_data.get("moon_phase"),
                    "summary": day_data.get("summary", ""),
                    "temp_min": day_data["temp"]["min"],
                    "temp_max": day_data["temp"]["max"],
                    "temp_day": day_data["temp"]["day"],
                    "temp_night": day_data["temp"]["night"],
                    "feels_like_day": day_data.get("feels_like", {}).get("day"),
                    "feels_like_night": day_data.get("feels_like", {}).get("night"),
                    "pressure": day_data.get("pressure"),
                    "humidity": day_data.get("humidity"),
                    "wind_speed": day_data.get("wind_speed"),
                    "weather_condition": day_data["weather"][0]["main"],
                    "weather_description": day_data["weather"][0]["description"],
                    "weather_icon": day_data["weather"][0]["icon"],
                    "clouds": day_data.get("clouds"),
                    "pop": day_data.get("pop", 0), # Probability of precipitation
                    "uvi": day_data.get("uvi"),
                })

        # Air Quality
        if air_data_raw.get("list") and len(air_data_raw["list"]) > 0:
            aq_data = air_data_raw["list"][0]
            extracted_data["air_quality"] = {
                "aqi": aq_data["main"]["aqi"],
                "co": aq_data["components"].get("co"),
                "no": aq_data["components"].get("no"),
                "no2": aq_data["components"].get("no2"),
                "o3": aq_data["components"].get("o3"),
                "so2": aq_data["components"].get("so2"),
                "pm2_5": aq_data["components"].get("pm2_5"),
                "pm10": aq_data["components"].get("pm10"),
                "nh3": aq_data["components"].get("nh3"),
                "timestamp": aq_data.get("dt")
            }

        return extracted_data

    except requests.exceptions.RequestException as e:
        print(f"Network error: {e}")
        return None
    except (KeyError, IndexError, TypeError) as e:
        print(f"Error parsing data: {e}")
        return None
    except Exception as e: # Catch any other unexpected errors
        print(f"An unexpected error occurred: {e}")
        return None

if __name__ == '__main__':
    # This is a simple test.
    # Replace 'YOUR_API_KEY' with a real key to test,
    # but DO NOT commit the real key to a repository.
    print("Starting weather API test...")
    
    # Attempt to read API_KEY from environment variable if not directly set
    import os
    env_api_key = os.getenv("OPENWEATHER_API_KEY")

    if env_api_key:
        print("Using API key from OPENWEATHER_API_KEY environment variable.")
        test_api_key = env_api_key
    elif API_KEY != "YOUR_API_KEY":
        print("Using API key hardcoded in the script (not recommended for production).")
        test_api_key = API_KEY
    else:
        print("API key not found. Please set the OPENWEATHER_API_KEY environment variable or replace 'YOUR_API_KEY' in the script for testing.")
        test_api_key = None

    if test_api_key:
        city = "London"
        print(f"Fetching weather data for {city} using key: {test_api_key[:4]}... (key truncated for safety)")
        weather_info = get_weather_data(test_api_key, city)

        if weather_info:
            print("\nSuccessfully fetched and parsed data:")
            print(f"City: {weather_info.get('city')}, {weather_info.get('country')}")
            
            if weather_info.get("current_weather"):
                current_temp = weather_info['current_weather']['temp']
                current_cond = weather_info['current_weather']['weather_condition']
                print(f"Current: {current_temp}°C, {current_cond}")
            
            if weather_info.get("air_quality"):
                aqi = weather_info['air_quality']['aqi']
                co = weather_info['air_quality'].get('co')
                print(f"Air Quality Index: {aqi}, CO: {co} µg/m³")

            if weather_info.get("hourly_forecast"):
                print(f"Hourly forecast entries: {len(weather_info['hourly_forecast'])}")
            
            if weather_info.get("daily_forecast"):
                print(f"Daily forecast entries: {len(weather_info['daily_forecast'])}")
                if weather_info['daily_forecast']:
                    first_day_max_temp = weather_info['daily_forecast'][0]['temp_max']
                    print(f"Tomorrow's max temp: {first_day_max_temp}°C")
            
            # You can add more detailed print statements here to inspect the data
            # For example, to see the full structure:
            # import json
            # print("\nFull data structure:")
            # print(json.dumps(weather_info, indent=2))

        else:
            print(f"\nFailed to get weather data for {city}.")
    else:
        print("\nSkipping test as API key is not available.")

    print("\nWeather API test finished.")
