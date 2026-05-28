import json


def parse_output(data):
    """
    Parses a Pydantic model response to a native Python dictionary.
    Handles Pydantic v1 (.json()) and Pydantic v2 (.model_dump_json()).
    """
    if hasattr(data, "model_dump_json"):
        return json.loads(data.model_dump_json())
    elif hasattr(data, "json"):
        return json.loads(data.json())
    else:
        return data
