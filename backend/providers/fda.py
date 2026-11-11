import requests

FDA_URL = "https://api.fda.gov/drug/label.json"

class DrugNotFoundError(Exception):
    pass

class FDADataError(Exception):
    pass

class FDAClient:
    def get_label(self, brand_name):
        params = {
            "search": f'openfda.brand_name.exact:"{brand_name}"',
            "sort": "effective_time:desc",
            "limit": 1,
        }
        try:
            response = requests.get(FDA_URL, params=params, timeout=30)
        except requests.RequestException as error:
            raise FDADataError("Could not contact openFDA") from error

        if response.status_code == 404:
            raise DrugNotFoundError("No FDA label found for " + brand_name)
        if response.status_code != 200:
            raise FDADataError("openFDA error: code " + str(response.status_code))

        results = response.json()["results"]
        return results[0]