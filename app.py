from flask import Flask,render_template,request,redirect,url_for
import requests
from datetime import datetime
import json

app = Flask(__name__)

API_KEY = '741fc989a0f4d5dc8a7c16aa0ed22f17'
BASE_URL = "https://api.openweathermap.org/data/2.5/"

@app.route('/')
def index():
    return redirect(url_for('weather'))

@app.route('/weather',methods=['GET','POST'])
def weather():
    weather_data = None
    error = None

    if request.method == 'POST':
        city = request.form.get('city')
    try:
        weather_data = get_current_weather(city)
    except Exception as e:
        error = f"Error retrieving weather data:{str(e)}"
    return render_template('weather.html',weather_data=weather_data,error = error)

@app.route('/forecast',methods=['GET','POST'])
def forecast():
    forecast_data = None
    error = None

    if request.method == 'POST':
        city = request.form.get('city')

        try:
            forecast_data = get_forecast(city)
        except Exception as e:
            error = f"Error retrieving forecast data:{str(e)}"

    return render_template('forecast.html',forecast_data=forecast_data,error = error)

def get_current_weather(city):
    url = f"{BASE_URL}weather?q={city}&units=metric&appid={API_KEY}"
    response = requests.get(url,verify = False)
    if response.status_code != 200:
        error_data = response.json()
        error_message = error_data.get('message','Unknown error')
        raise Exception(f"API Error: {error_message}")
    return response.json()

def get_forecast(city):
    url = f"{BASE_URL}forecast?q={city}&units=metric&appid={API_KEY}"
    response = requests.get(url,verify = False)
    if response.status_code != 200:
        error_data = response.json()
        error_message=error_data.get('message','Unknown Error')
        raise Exception(f"API Error: {error_message}")
    
    data = response.json()
    daily_data = process_forecast_data(data)
    return daily_data

def process_forecast_data(data):
    """Process the raw forecast data to get daily forecasts"""
    daily_forecasts = {}
    
    for item in data['list']:
        date = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
        
        if date not in daily_forecasts:
            daily_forecasts[date] = {
                'date': date,
                'temps': [],
                'descriptions': [],
                'icons': []
            }
        
        daily_forecasts[date]['temps'].append(item['main']['temp'])
        daily_forecasts[date]['descriptions'].append(item['weather'][0]['description'])
        daily_forecasts[date]['icons'].append(item['weather'][0]['icon'])
    
    # Calculate min/max temperatures and pick the most common description/icon
    result = []
    for date, data in daily_forecasts.items():
        result.append({
            'date': date,
            'min_temp': min(data['temps']),
            'max_temp': max(data['temps']),
            'avg_temp': sum(data['temps']) / len(data['temps']),
            'description': max(set(data['descriptions']), key=data['descriptions'].count),
            'icon': max(set(data['icons']), key=data['icons'].count),
            'temps': data['temps']  # For the chart
        })
    
    # Limit to 5 days and sort by date
    result.sort(key=lambda x: x['date'])
    return result[:5]

@app.context_processor
def inject_now():
    return {'now': datetime.now()}

if __name__ == "__main__":
    app.run(debug=True)