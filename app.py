import os
from flask import Flask, render_template, request, jsonify
from google import genai # <--- NEW IMPORT

app = Flask(__name__)

# --- CONFIGURATION ---
# 1. Setup the Client (The new way)
# It automatically looks for "GEMINI_API_KEY" or "GOOGLE_API_KEY" in env vars,
# or you can pass api_key="..." directly.
api_key = os.environ.get("GEMINI_API_KEY", "YOUR_API_KEY_HERE")
client = genai.Client(api_key=api_key)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate_ui():
    user_prompt = request.form.get("prompt")
    
    system_prompt = f"""
    You are an expert Frontend Developer. 
    The user will describe a UI component or a mini-app.
    You must generate a SINGLE HTML file containing the HTML, CSS (in <style>), and JavaScript (in <script>).
    
    RULES:
    1. Use modern, beautiful CSS (Flexbox, Grid, nice shadows, fonts).
    2. Make it fully functional (if it's a calculator, make it calculate).
    3. RETURN ONLY THE RAW HTML CODE. Do not use markdown (```html).
    4. RESPONSIVE DESIGN IS CRITICAL:
       - The app MUST fit within a mobile screen (350px width).
       - NEVER use fixed widths (like width: 800px). Use percentages (width: 100%) or max-width.
       - If using HTML Canvas, set the canvas width dynamically in JavaScript based on window.innerWidth.
    5. The user request is: {user_prompt}
    """


    try:
        # --- NEW GENERATION SYNTAX ---
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=system_prompt
        )
        
        generated_code = response.text
        
        # Clean up markdown if Gemini adds it
        generated_code = generated_code.replace("```html", "").replace("```", "")
        
        return jsonify({"success": True, "code": generated_code})
        
    except Exception as e:
        print(f"Error: {e}") # Print error to terminal for debugging
        return jsonify({"success": False, "error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)