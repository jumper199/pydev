import requests
from bs4 import BeautifulSoup
import schedule
import time

# Define the Skyscanner URL for searching flights
BASE_URL = 'https://www.skyscanner.net/transport/flights/'

# Function to fetch flight data from Skyscanner
def fetch_flight_data():
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    }

    # Define the search parameters
    origin = 'SFO'  # Origin code (San Francisco)
    destination = 'LAX'  # Destination code (Los Angeles)
    outbound_date = '2024-12-01'  # Example outbound date

    # Construct the search URL
    url = f'{BASE_URL}{origin}/{destination}/{outbound_date}/'
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Check for request errors

        # Parse the response with BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')

        # Find flight information
        # Note: Skyscanner's website structure can change, so this part might need adjustments
        flights = soup.find_all('div', class_='result')  # Update class name based on actual website structure

        print('Flight data fetched successfully:')
        for flight in flights:
            # Extract and print flight details (update according to actual HTML structure)
            price = flight.find('span', class_='price').text.strip() if flight.find('span', class_='price') else 'N/A'
            details = flight.find('div', class_='details').text.strip() if flight.find('div', class_='details') else 'N/A'
            print(f'Price: {price}, Details: {details}')

    except requests.RequestException as e:
        print(f'Error fetching flight data: {e}')

# Schedule the task to run every 5 minutes
schedule.every(5).minutes.do(fetch_flight_data)

# Run the scheduled tasks
while True:
    schedule.run_pending()
    time.sleep(1)

