import requests

FDA_URL = "https://api.fda.gov/drug/label.json"

class FDAClient:
    def get_label(self, brand_name):
        params = {
            "search": f'openfda.brand_name.exact:"{brand_name}"',
            "sort": "effective_time:desc",
            "limit": 1,
        }
        response = requests.get(FDA_URL, params=params, timeout=30)

        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()["results"][0]