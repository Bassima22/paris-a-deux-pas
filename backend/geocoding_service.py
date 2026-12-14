import requests

URL = "https://data.geopf.fr/geocodage/search"


def geocode_address(address):
    response = requests.get(
        URL,
        params={
            "q": address,
            "limit": 1
        },
        timeout=10
    )

    response.raise_for_status()
    features = response.json()["features"]

    if not features:
        return None

    result = features[0]

    longitude, latitude = result["geometry"]["coordinates"]

    return {
        "address": result["properties"]["label"],
        "latitude": latitude,
        "longitude": longitude
    }


if __name__ == "__main__":
    print(geocode_address("Place des Vosges, Paris"))