import google.generativeai as genai

genai.configure(api_key="AIzaSyBk6UeC3uQ01TFg1KV1Am6fU2vrImtdix0")

for model in genai.list_models():
    print(model.name)