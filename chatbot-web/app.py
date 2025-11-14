from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

# Ajusta esta URL a donde esté corriendo tu modelo localmente
LLAMA_API_URL = "http://localhost:11434/api/generate"

def get_llama_response(prompt):
    try:
        response = requests.post(
            LLAMA_API_URL,
            json={
                "model": "llama2",
                "prompt": prompt,
                "stream": False
            }
        )
        if response.status_code == 200:
            return response.json().get("response", "No response from model.")
        else:
            return f"Error: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Exception occurred: {str(e)}"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message")
    bot_response = get_llama_response(user_input)
    return jsonify({"response": bot_response})

if __name__ == "__main__":
    app.run(debug=True)