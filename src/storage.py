import json


def load_issues(path):
    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list) or not all(isinstance(i, dict) for i in data):
        raise ValueError("File must contain a list of issues")
    return data