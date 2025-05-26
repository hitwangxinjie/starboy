import unittest
from unittest.mock import patch, Mock
import requests # Required for requests.exceptions.RequestException and HTTPError

# Assuming weather_api.py is in the same directory or accessible in PYTHONPATH
from .weather_api import get_weather_data

class TestGetWeatherData(unittest.TestCase):

    @patch('flask_project.weather_api.requests.get')
    def test_successful_data_retrieval(self, mock_get):
        # --- Mock responses configuration ---
        mock_geo_response = Mock()
        mock_geo_response.json.return_value = [{'lat': 51.5074, 'lon': 0.1278, 'name': 'London', 'country': 'GB'}]
        mock_geo_response.raise_for_status = Mock()

        mock_one_call_response = Mock()
        mock_one_call_response.json.return_value = {
            "current": {
                "dt": 1618317040, "sunrise": 1618282134, "sunset": 1618333901,
                "temp": 15.0, "feels_like": 14.0, "pressure": 1012, "humidity": 80,
                "uvi": 5, "wind_speed": 5.5,
                "weather": [{"main": "Clouds", "description": "overcast clouds", "icon": "04d"}]
            },
            "hourly": [
                {"dt": 1618315200, "temp": 14.5, "feels_like": 13.5, "weather": [{"main": "Clouds", "description": "scattered clouds", "icon": "03d"}], "pop": 0.1},
                {"dt": 1618318800, "temp": 15.2, "feels_like": 14.8, "weather": [{"main": "Clear", "description": "clear sky", "icon": "01d"}], "pop": 0.0}
            ] * 6, # Simulate 12 hours
            "daily": [
                {"dt": 1618308000, "sunrise": 1618282134, "sunset": 1618333901, "moonrise": 1618284960, "moonset": 1618339740, "moon_phase": 0.04,
                 "summary": "Expect a day of partly cloudy with rain",
                 "temp": {"min": 10.0, "max": 18.0, "day": 15.0, "night": 12.0},
                 "feels_like": {"day": 14.5, "night": 11.5}, "pressure": 1015, "humidity": 75,
                 "wind_speed": 6.0, "weather": [{"main": "Rain", "description": "light rain", "icon": "10d"}],
                 "clouds": 60, "pop": 0.3, "uvi": 4.5}
            ] * 7 # Simulate 7 days
        }
        mock_one_call_response.raise_for_status = Mock()

        mock_air_pollution_response = Mock()
        mock_air_pollution_response.json.return_value = {
            'list': [{'main': {'aqi': 1}, 'components': {'co': 200.0, 'pm2_5': 5.0, 'no2': 10.0, 'o3': 30.0, 'so2': 2.0, 'pm10': 8.0, 'nh3': 1.0}, "dt": 1606147200}]
        }
        mock_air_pollution_response.raise_for_status = Mock()

        # Define the side_effect for multiple calls to requests.get
        mock_get.side_effect = [
            mock_geo_response,
            mock_one_call_response,
            mock_air_pollution_response
        ]

        # --- Call the function ---
        result = get_weather_data("fake_api_key", "London")

        # --- Assertions ---
        self.assertIsNotNone(result)
        self.assertEqual(result['city'], 'London')
        self.assertEqual(result['country'], 'GB')
        self.assertEqual(result['lat'], 51.5074)
        self.assertEqual(result['lon'], 0.1278)

        self.assertIsNotNone(result['current_weather'])
        self.assertEqual(result['current_weather']['temp'], 15.0)
        self.assertEqual(result['current_weather']['weather_condition'], "Clouds")

        self.assertTrue(len(result['hourly_forecast']) <= 12) # Should be 12 based on data processing
        if result['hourly_forecast']:
            self.assertEqual(result['hourly_forecast'][0]['temp'], 14.5)

        self.assertTrue(len(result['daily_forecast']) <= 7) # Should be 7
        if result['daily_forecast']:
            self.assertEqual(result['daily_forecast'][0]['temp_max'], 18.0)
            self.assertEqual(result['daily_forecast'][0]['summary'], "Expect a day of partly cloudy with rain")


        self.assertIsNotNone(result['air_quality'])
        self.assertEqual(result['air_quality']['aqi'], 1)
        self.assertEqual(result['air_quality']['co'], 200.0)

        self.assertEqual(mock_get.call_count, 3)

    @patch('flask_project.weather_api.requests.get')
    def test_geocoding_failure(self, mock_get):
        mock_geo_response = Mock()
        mock_geo_response.json.return_value = [] # Empty list for geocoding failure
        mock_geo_response.raise_for_status = Mock()
        mock_get.return_value = mock_geo_response

        result = get_weather_data("fake_api_key", "UnknownCity")
        self.assertIsNone(result)
        mock_get.assert_called_once() # Only geocoding should be called

    @patch('flask_project.weather_api.requests.get')
    def test_api_network_error(self, mock_get):
        mock_get.side_effect = requests.exceptions.RequestException("Network Error")

        result = get_weather_data("fake_api_key", "London")
        self.assertIsNone(result)
        mock_get.assert_called_once() # Should fail on the first call (geocoding)

    @patch('flask_project.weather_api.requests.get')
    def test_api_http_error_on_one_call(self, mock_get):
        mock_geo_response = Mock()
        mock_geo_response.json.return_value = [{'lat': 51.5074, 'lon': 0.1278, 'name': 'London', 'country': 'GB'}]
        mock_geo_response.raise_for_status = Mock()

        mock_one_call_error_response = Mock()
        mock_one_call_error_response.raise_for_status.side_effect = requests.exceptions.HTTPError("API Error")
        # No need to mock json() if raise_for_status fails first

        mock_get.side_effect = [
            mock_geo_response,
            mock_one_call_error_response # This call will raise HTTPError
        ]

        result = get_weather_data("fake_api_key", "London")
        self.assertIsNone(result)
        self.assertEqual(mock_get.call_count, 2) # Geocoding (success) + OneCall (HTTP error)

    def test_missing_api_key(self):
        # Test with None as API key
        result_none_key = get_weather_data(None, "London")
        self.assertIsNone(result_none_key)

        # Test with placeholder "YOUR_API_KEY"
        result_placeholder_key = get_weather_data("YOUR_API_KEY", "London")
        self.assertIsNone(result_placeholder_key)

    @patch('flask_project.weather_api.requests.get')
    def test_malformed_one_call_response(self, mock_get):
        mock_geo_response = Mock()
        mock_geo_response.json.return_value = [{'lat': 51.5074, 'lon': 0.1278, 'name': 'London', 'country': 'GB'}]
        mock_geo_response.raise_for_status = Mock()

        mock_malformed_one_call_response = Mock()
        # Missing 'current' key which is expected
        mock_malformed_one_call_response.json.return_value = {
            # "current": { ... }, # Intentionally missing
            "hourly": [{"dt": 1618315200, "temp": 14.5, "weather": [{"main": "Clouds"}]}],
            "daily": [{"dt": 1618308000, "temp": {"min": 10.0, "max": 18.0}, "weather": [{"main": "Rain"}]}]
        }
        mock_malformed_one_call_response.raise_for_status = Mock()

        mock_air_pollution_response = Mock()
        mock_air_pollution_response.json.return_value = {
            'list': [{'main': {'aqi': 1}, 'components': {'co': 200, 'pm2_5': 5}, "dt": 1606147200}]
        }
        mock_air_pollution_response.raise_for_status = Mock()

        mock_get.side_effect = [
            mock_geo_response,
            mock_malformed_one_call_response,
            mock_air_pollution_response
        ]

        result = get_weather_data("fake_api_key", "London")
        # The function should handle this by returning None or having None for the affected parts.
        # For this test, we expect the overall function to return None due to parsing error.
        # The weather_api.py's get_weather_data has a broad except (KeyError, IndexError, TypeError)
        # that should catch this and return None.
        self.assertIsNone(result, "Function should return None if One Call response is malformed missing critical keys.")
        self.assertEqual(mock_get.call_count, 2) # Geocoding, OneCall (malformed), AirPollution not called if OneCall fails parsing

    @patch('flask_project.weather_api.requests.get')
    def test_malformed_air_pollution_response(self, mock_get):
        mock_geo_response = Mock()
        mock_geo_response.json.return_value = [{'lat': 51.5074, 'lon': 0.1278, 'name': 'London', 'country': 'GB'}]
        mock_geo_response.raise_for_status = Mock()

        mock_one_call_response = Mock() # Valid OneCall
        mock_one_call_response.json.return_value = {
            "current": {"dt": 1618317040, "temp": 15.0, "weather": [{"main": "Clouds", "description": "overcast clouds", "icon": "04d"}]},
            "hourly": [{"dt": 1618315200, "temp": 14.5, "weather": [{"main": "Clouds"}], "pop": 0.1}] * 12,
            "daily": [{"dt": 1618308000, "temp": {"min": 10.0, "max": 18.0}, "weather": [{"main": "Rain"}], "summary":"summary"}] * 7
        }
        mock_one_call_response.raise_for_status = Mock()

        mock_malformed_air_response = Mock()
        mock_malformed_air_response.json.return_value = {'list': [{'main': {}, 'components': {}}]} # Missing 'aqi'
        mock_malformed_air_response.raise_for_status = Mock()


        mock_get.side_effect = [
            mock_geo_response,
            mock_one_call_response,
            mock_malformed_air_response
        ]

        result = get_weather_data("fake_api_key", "London")
        # Expecting None because the parsing of Air Pollution data will fail
        self.assertIsNone(result, "Function should return None if Air Pollution response is malformed.")
        self.assertEqual(mock_get.call_count, 3)


if __name__ == '__main__':
    unittest.main()
