import json 


def load_json_as_dict(file_path):
    with open(file_path, 'r') as file:
        data = json.load(file)
    return data

