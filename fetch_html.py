import ssl
from urllib.request import urlopen
from urllib.error import HTTPError

def fetch_html(self, url):
    try:
        context = ssl._create_unverified_context()
        with urlopen(url, context=context) as response:
            return response.read().decode("utf-8")
    except HTTPError:
        return None
    except Exception as e:
        print("Error fetching URL:", e)
        return None
