# ============ REAL API INTEGRATION EXAMPLES ============

# 1. WEATHER API (weatherapi.com)
def get_real_weather(city):
    """Get real weather data"""
    import requests
    api_key = "your_api_key_from_weatherapi.com"
    url = "https://api.weatherapi.com/v1/current.json"
    
    params = {
        'key': api_key,
        'q': city,
        'aqi': 'yes'  # Air Quality Index
    }
    
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        return {
            'city': data['location']['name'],
            'temp_c': data['current']['temp_c'],
            'condition': data['current']['condition']['text'],
            'humidity': data['current']['humidity'],
            'wind_kph': data['current']['wind_kph']
        }
    return None


# 2. COVID-19 API (no key required)
def get_covid_data():
    """Get COVID-19 statistics"""
    import requests
    url = "https://api.covid19api.com/summary"
    
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        return {
            'global': data['Global'],
            'countries': data['Countries'][:5]  # Top 5 countries
        }
    return None


# 3. DOCTOR/HOSPITAL API (REST Countries as example)
def get_hospitals_by_country(country):
    """Example: Get healthcare info by country"""
    import requests
    url = f"https://restcountries.com/v3.1/name/{country}"
    
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()[0]
        return {
            'country': data['name']['common'],
            'population': data['population'],
            'region': data['region']
        }
    return None


# 4. TWILIO SMS API (for notifications)
def send_sms_twilio(phone, message):
    """Send SMS via Twilio"""
    from twilio.rest import Client
    
    account_sid = "your_account_sid"
    auth_token = "your_auth_token"
    from_number = "+1234567890"
    
    client = Client(account_sid, auth_token)
    message = client.messages.create(
        body=message,
        from_=from_number,
        to=phone
    )
    return message.sid


# 5. SENDGRID EMAIL API
def send_email_sendgrid(to_email, subject, body):
    """Send email via SendGrid"""
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail
    
    api_key = "your_sendgrid_api_key"
    
    message = Mail(
        from_email='noreply@healthcare.com',
        to_emails=to_email,
        subject=subject,
        plain_text_content=body
    )
    
    sg = SendGridAPIClient(api_key)
    response = sg.send(message)
    return response


# 6. GOOGLE MAPS API (for clinic locations)
def find_nearby_clinics(latitude, longitude, radius=5000):
    """Find nearby clinics using Google Maps API"""
    import requests
    
    api_key = "your_google_maps_api_key"
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    
    params = {
        'location': f"{latitude},{longitude}",
        'radius': radius,
        'type': 'hospital|doctor|clinic',
        'key': api_key
    }
    
    response = requests.get(url, params=params)
    if response.status_code == 200:
        return response.json()['results']
    return None


# 7. STRIPE PAYMENT API (for billing)
def process_payment(amount, card_token, customer_email):
    """Process payment via Stripe"""
    import stripe
    
    stripe.api_key = "your_stripe_secret_key"
    
    try:
        charge = stripe.Charge.create(
            amount=int(amount * 100),  # Amount in cents
            currency='usd',
            source=card_token,
            description=f"Healthcare Payment for {customer_email}"
        )
        return charge
    except stripe.error.CardError as e:
        return {'error': str(e)}


# 8. OPENWEATHERMAP API (Alternative weather)
def get_air_quality(city):
    """Get air quality data"""
    import requests
    
    api_key = "your_openweathermap_api_key"
    url = "http://api.openweathermap.org/data/2.5/air_pollution"
    
    params = {
        'q': city,
        'appid': api_key
    }
    
    response = requests.get(url, params=params)
    if response.status_code == 200:
        return response.json()
    return None


# 9. DISEASE.SH API (Disease tracking - no key)
def get_disease_statistics():
    """Get disease statistics"""
    import requests
    
    url = "https://disease.sh/v3/covid-19/all"
    response = requests.get(url)
    
    if response.status_code == 200:
        return response.json()
    return None


# 10. NUTRITIONIX API (Nutrition info - no key)
def get_nutrition_info(food_item):
    """Get nutrition information for food"""
    import requests
    
    url = "https://www.nutritionix.com/api/v2/search/instant"
    
    params = {
        'query': food_item,
        'detailed': 'true'
    }
    
    headers = {
        'x-app-id': 'your_app_id',
        'x-app-key': 'your_app_key'
    }
    
    response = requests.get(url, params=params, headers=headers)
    if response.status_code == 200:
        return response.json()
    return None


# Usage Examples:
if __name__ == "__main__":
    # Test COVID-19 data
    covid = get_covid_data()
    print("COVID-19 Data:", covid)
    
    # Test weather
    weather = get_real_weather("New York")
    print("Weather:", weather)
