import os
from datetime import datetime
from flask import Flask, render_template, request
from .weather_api import get_weather_data # Assuming weather_api.py is in the same directory

app = Flask(__name__)

# Retrieve the API key from environment variables, defaulting to the placeholder
g_api_key = os.getenv('OPENWEATHER_API_KEY', 'YOUR_API_KEY')

@app.template_filter('format_timestamp')
def format_timestamp(unix_timestamp, format_string='%Y-%m-%d %H:%M:%S'):
    """
    Converts a UNIX timestamp to a formatted datetime string.
    """
    if unix_timestamp is None:
        return 'N/A'
    try:
        # Ensure it's a number before converting
        timestamp = int(unix_timestamp)
        return datetime.utcfromtimestamp(timestamp).strftime(format_string)
    except (ValueError, TypeError, OSError) as e:
        # Handle cases where timestamp might be invalid or out of range
        print(f"Error formatting timestamp {unix_timestamp}: {e}")
        return 'Invalid Date' # Or return the original value, or 'N/A'

@app.route('/', methods=['GET', 'POST'])
def index():
    weather_data = None
    error_message = None

    if not g_api_key or g_api_key == 'YOUR_API_KEY':
        error_message = "API Key not configured. Please set the OPENWEATHER_API_KEY environment variable."
    
    if request.method == 'POST' and not error_message: # Only proceed if API key is configured
        city_name = request.form.get('city_name')
        if city_name:
            weather_data = get_weather_data(g_api_key, city_name)
            if weather_data is None:
                # The get_weather_data function now prints its own errors.
                # We can set a generic message or rely on the console output from weather_api.py
                error_message = "Could not retrieve weather data. Please check the city name or API key, and see console for more details."
        else:
            error_message = "Please enter a city name."

    return render_template('index.html', weather_data=weather_data, error_message=error_message)

if __name__ == '__main__':
    app.run(debug=True)
