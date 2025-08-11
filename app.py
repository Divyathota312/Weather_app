import requests
from flask import Flask, render_template, request

app = Flask(__name__)

def get_weather_data(city):
    """Fetches current weather and a short-term forecast."""
    API_KEY = '0fb5d5dfe92289347fb637fecf00e66b' 
    
    # Using the free '/forecast' endpoint to get a 5-day/3-hour forecast
    forecast_url = f'http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric'
    
    response = requests.get(forecast_url)
    
    if response.status_code == 401:
        return (None, "Invalid API Key. Please check your key in app.py.")
    
    if response.status_code != 200:
        return (None, f"Could not find weather data for '{city}'. Please check the spelling.")

    # --- Process the data ---
    forecast_data = response.json()
    
    # The first item in the list is the most current 3-hour block
    current_weather = forecast_data['list'][0]
    
    # --- Check for rain in the next ~6 hours ---
    rain_forecast = "No rain expected in the next few hours."
    # Check the next two 3-hour intervals for rain
    for period in forecast_data['list'][1:3]: 
        # Weather codes for rain are in the 5xx range
        if 500 <= period['weather'][0]['id'] <= 599:
            rain_forecast = "Heads up! Rain is possible in the next few hours."
            break # Exit loop once rain is found

    # --- Package the data for the template ---
    display_data = {
        'city': forecast_data['city']['name'],
        'country': forecast_data['city']['country'],
        'current': current_weather, # Pass the whole current weather block
        'rain_forecast': rain_forecast
    }
    
    return (display_data, None)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        city = request.form['city']
        weather_info, error_msg = get_weather_data(city)
        
        if error_msg:
            return render_template('index.html', error=error_msg)
        
        return render_template('weather.html', weather=weather_info)
        
    return render_template('index.html', error=None)

if __name__ == '__main__':
    app.run(debug=True)
