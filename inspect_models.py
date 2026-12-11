import joblib

try:
    pipelines = joblib.load('models/all_9_pipelines.joblib')
    print(f"Type of pipelines: {type(pipelines)}")
    if isinstance(pipelines, dict):
        print(f"Keys: {list(pipelines.keys())}")
        for key, value in pipelines.items():
            print(f"Key: {key}, Value type: {type(value)}")
    elif isinstance(pipelines, list):
        print(f"Length of pipelines list: {len(pipelines)}")
        for i, value in enumerate(pipelines):
            print(f"Index {i}, Value type: {type(value)}")
    else:
        print("Pipelines is neither dict nor list")
except Exception as e:
    print(f"Error loading joblib file: {e}")
