from scrape_weather import WeatherScraper

url = "https://climate.weather.gc.ca/climate_data/daily_data_e.html?StationID=27174&timeframe=2&StartYear=1840&EndYear=2030&Day=1&Year=2025&Month=11"

scraper = WeatherScraper(url)
data = scraper.scrape()

print("Scraped Weather Data:")
for date, temps in data.items():
    print(date, temps)
