# scrape_weather.py

from html.parser import HTMLParser
from urllib.request import urlopen
from urllib.error import HTTPError
import ssl
import re

class WeatherHTMLParser(HTMLParser):
    """Custom parser for Winnipeg daily weather data."""

    def __init__(self):
        super().__init__()
        self.in_tbody = False
        self.capture = False
        self.current_row = []
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == "tbody":
            self.in_tbody = True
        if self.in_tbody and tag == "td":
            self.capture = True

    def handle_endtag(self, tag):
        if tag == "tbody":
            self.in_tbody = False
        if tag == "td":
            self.capture = False
        if tag == "tr" and self.in_tbody:
            if self.current_row:
                self.rows.append(self.current_row)
            self.current_row = []

    def handle_data(self, data):
        if self.capture:
            cleaned = data.strip()
            if cleaned:
                self.current_row.append(cleaned)


class WeatherScraper:
    """Scrapes Winnipeg weather data (min, max, mean) month by month."""

    def __init__(self, start_url):
        self.start_url = start_url

    def fetch_html(self, url):
        """Download HTML with SSL ignored."""
        try:
            context = ssl._create_unverified_context()
            with urlopen(url, context=context) as response:
                return response.read().decode("utf-8")
        except HTTPError:
            return None
        except Exception as e:
            print("Error fetching URL:", e)
            return None

    def parse_month(self, html):
        """Extract daily temperatures for one month."""
        parser = WeatherHTMLParser()
        parser.feed(html)
        result = {}
        for row in parser.rows:
            try:
                day = int(row[0])
                max_t = row[1]
                min_t = row[2]
                mean_t = row[3]

                if "M" in (max_t, min_t, mean_t):  # Skip missing data
                    continue

                result[day] = {
                    "Max": float(max_t),
                    "Min": float(min_t),
                    "Mean": float(mean_t)
                }
            except (IndexError, ValueError):
                continue
        return result

    def extract_date(self, url):
        """Extract year and month from URL."""
        year = int(re.search(r"Year=(\d+)", url).group(1))
        month = int(re.search(r"Month=(\d+)", url).group(1))
        return year, month

    def build_url(self, year, month):
        """Return URL for a specific year/month."""
        return (
            "https://climate.weather.gc.ca/climate_data/daily_data_e.html?"
            "StationID=27174&timeframe=2&StartYear=1840&EndYear=2030"
            f"&Day=1&Year={year}&Month={month}"
        )

    def prev_month(self, year, month):
        """Go to previous month."""
        month -= 1
        if month == 0:
            month = 12
            year -= 1
        return year, month

    def scrape(self):
        """Scrape data month by month backwards until no data available."""
        weather = {}
        year, month = self.extract_date(self.start_url)

        while True:
            url = self.build_url(year, month)
            html = self.fetch_html(url)

            if html is None:
                break  # no more data available

            month_data = self.parse_month(html)

            if not month_data:
                break  # no data for this month

            for day, temps in month_data.items():
                key = f"{year:04d}-{month:02d}-{day:02d}"
                weather[key] = temps

            year, month = self.prev_month(year, month)

        return weather
