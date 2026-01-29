from flask import Flask, request, jsonify, render_template
import cohere
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Read API key
COHERE_API_KEY = os.getenv("COHERE_API_KEY")

if not COHERE_API_KEY:
    raise RuntimeError("❌ COHERE_API_KEY not found. Check your .env file")

# Initialize Cohere client
cohere_client = cohere.Client(COHERE_API_KEY)

app = Flask(__name__)

def generate_sql_query(natural_language_input):
    examples = """
You are an SQL expert. Convert natural language to SQL. Be precise.

Examples:
1. Natural: List all employees who earn more than 5000.
   SQL: SELECT * FROM employees WHERE salary > 5000;

2. Natural: Get the names of customers who have made purchases in the last 30 days.
   SQL: SELECT name FROM customers WHERE purchase_date >= NOW() - INTERVAL '30 days';

3. Natural: Find the total revenue for this month.
   SQL: SELECT SUM(revenue) AS total_revenue FROM sales WHERE MONTH(sale_date) = MONTH(CURRENT_DATE);
"""

    prompt = f"{examples}\n\nNatural: {natural_language_input}\nSQL:"

    response = cohere_client.chat(
        message=prompt,
        temperature=0.3
    )

    return response.text.strip()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    data = request.json
    user_query = data.get("query", "").strip()

    if not user_query:
        return jsonify({"error": "Query is empty"}), 400

    try:
        sql_query = generate_sql_query(user_query)
        return jsonify({"sql": sql_query})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
