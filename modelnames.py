from google import genai

# Replace the fake key below with your REAL key! 👇
client = genai.Client(api_key="AIzaSyD73R-2KlKRTCOQB2fo8smrTv8n-Dw7eh4")

print("Available models:")

for model in client.models.list():
    print(model.name)