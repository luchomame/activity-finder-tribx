from flask import Flask, request, jsonify
from flasgger import Swagger, swag_from
from my_service import MyService
import json

app = Flask(__name__)
swagger = Swagger(app)
service = MyService()

@app.route('/run-dbscan', methods=['POST'])
@swag_from({
    'tags': ['DBSCAN'],
    'description': 'Runs DBSCAN on events within a specified boundary and datetime.',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'boundary': {
                        'type': 'array',
                        'items': {
                            'type': 'object',
                            'properties': {
                                'lat': {'type': 'number'},
                                'lon': {'type': 'number'}
                            },
                            'example': {'lat': 33.9, 'lon': -118.4}
                        },
                        'description': 'Four boundary coordinates defining a bounding box.'
                    },
                    'user_location': {
                        'type': 'object',
                        'properties': {
                            'lat': {'type': 'number'},
                            'lon': {'type': 'number'}
                        },
                        'example': {'lat': 34.05, 'lon': -118.25},
                        'description': 'Coordinates of the user location.'
                    },
                    'datetime': {
                        'type': 'string',
                        'format': 'date-time',
                        'example': '2024-11-05T12:00:00',
                        'description': 'Datetime to filter events.'
                    }
                },
                'required': ['boundary', 'user_location', 'datetime']
            }
        }
    ],
    'responses': {
        '200': {
            'description': 'Events with cluster IDs indicating clustered or noise points.',
            'schema': {
                'type': 'object',
                'properties': {
                    'user_location': {
                        'type': 'object',
                        'properties': {
                            'lat': {'type': 'number'},
                            'lon': {'type': 'number'}
                        }
                    },
                    'events': {
                        'type': 'array',
                        'items': {
                            'type': 'object',
                            'properties': {
                                'event_name': {'type': 'string'},
                                'description': {'type': 'string'},
                                'event_type': {'type': 'string'},
                                'coordinates': {
                                    'type': 'object',
                                    'properties': {
                                        'lat': {'type': 'number'},
                                        'lon': {'type': 'number'}
                                    }
                                },
                                'start_time': {'type': 'string', 'format': 'date-time'},
                                'end_time': {'type': 'string', 'format': 'date-time'},
                                'cluster_id': {'type': 'integer', 'description': 'Cluster ID, -1 for noise'}
                            }
                        }
                    },
                    'datetime': {'type': 'string', 'format': 'date-time'}
                }
            }
        },
        '400': {
            'description': 'Invalid input data provided.'
        }
    }
})
def run_dbscan():
    """
    Run DBSCAN clustering on events within the specified boundary and datetime.
    ---
    """
    data = request.get_json()

    boundary = data.get("boundary")
    user_location = data.get("user_location")
    datetime = data.get("datetime")

    if not boundary or not user_location or not datetime:
        return jsonify({"error": "boundary, user_location, and datetime are required"}), 400

    result = service.run_dbscan(boundary, user_location, datetime)

    return jsonify(result), 200

@app.route('/get-events', methods=['GET'])
@swag_from({
    'tags': ['Events'],
    'description': 'Fetches events based on a boundary and datetime filter without clustering.',
    'parameters': [
        {
            'name': 'boundary',
            'in': 'query',
            'required': True,
            'description': 'Four boundary coordinates defining a bounding box as a JSON array of latitude and longitude.',
            'type': 'string',
            'example': '[{"lat": 33.9, "lon": -118.4}, {"lat": 34.2, "lon": -118.4}, {"lat": 34.2, "lon": -118.1}, {"lat": 33.9, "lon": -118.1}]'
        },
        {
            'name': 'user_location',
            'in': 'query',
            'required': True,
            'description': 'Coordinates of the user location as a JSON object with lat and lon.',
            'type': 'string',
            'example': '{"lat": 34.05, "lon": -118.25}'
        },
        {
            'name': 'datetime',
            'in': 'query',
            'required': True,
            'description': 'Datetime to filter events in ISO 8601 format.',
            'type': 'string',
            'format': 'date-time',
            'example': '2024-11-05T12:00:00'
        }
    ],
    'responses': {
        '200': {
            'description': 'Filtered events without clustering information.',
            'schema': {
                'type': 'object',
                'properties': {
                    'user_location': {
                        'type': 'object',
                        'properties': {
                            'lat': {'type': 'number'},
                            'lon': {'type': 'number'}
                        }
                    },
                    'events': {
                        'type': 'array',
                        'items': {
                            'type': 'object',
                            'properties': {
                                'event_name': {'type': 'string'},
                                'description': {'type': 'string'},
                                'event_type': {'type': 'string'},
                                'coordinates': {
                                    'type': 'object',
                                    'properties': {
                                        'lat': {'type': 'number'},
                                        'lon': {'type': 'number'}
                                    }
                                },
                                'start_time': {'type': 'string', 'format': 'date-time'},
                                'end_time': {'type': 'string', 'format': 'date-time'}
                            }
                        }
                    },
                    'datetime': {'type': 'string', 'format': 'date-time'}
                }
            }
        },
        '400': {
            'description': 'Invalid input data provided.'
        }
    }
})
def get_events():
    """
    Get events based on boundary and datetime without clustering.
    ---
    """
    boundary = request.args.get("boundary")
    user_location = request.args.get("user_location")
    datetime = request.args.get("datetime")

    if not boundary or not user_location or not datetime:
        return jsonify({"error": "boundary, user_location, and datetime are required"}), 400

    try:
        boundary = json.loads(boundary)
        user_location = json.loads(user_location)
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid boundary or user_location format"}), 400

    result = service.get_data_from_coords(boundary, user_location, datetime)

    return jsonify(result), 200
@app.route('/')
def home():
    return "Welcome to the Flask API!"
if __name__ == '__main__':
    app.run(debug=True)