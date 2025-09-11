from flask import Flask, request, render_template, redirect, url_for, jsonify
import requests
import json
from chat_util import chat_with_functions
from tools.arduino_functions import red_button, green_button, blue_button, yellow_button

app = Flask(__name__)

@app.route("/")
def landing():
    return render_template('landing.html')

@app.route("/create-session", methods=["GET", "POST"])
def create_session_form():
    if request.method == "POST":
        session_name = request.form.get('session_name')
        if not session_name:
            return render_template('create_session.html', error="Session name is required")
        
        try:
            response = requests.post('http://localhost:8675/api/sessions/', json={'name': session_name})
            if response.ok:
                data = response.json()
                return redirect(f'/chat/{data["session_id"]}')
            else:
                return render_template('create_session.html', error="Failed to create session")
        except Exception as e:
            return render_template('create_session.html', error=f"Error: {str(e)}")
    
    return render_template('create_session.html')

@app.route("/chat/<session_id>")
def chat_page(session_id):
    return render_template('chat.html', session_id=session_id)

@app.route("/chat", methods=["POST"])
def chat_endpoint():
    data = request.json
    message = data.get('message')
    session_id = data.get('session_id')
    
    # Save user message to Django
    try:
        requests.post('http://localhost:8675/api/messages/', json={
            'session_id': session_id,
            'message': message
        })
    except:
        pass  # Continue even if Django is down
    
    # Process with chat_with_functions
    messages = [{'role': 'user', 'content': message}]
    response_content = ''
    
    for result in chat_with_functions(messages):
        if result.get('role') == 'assistant' and result.get('content'):
            response_content = result['content']
            break
    
    # Save assistant response to Django
    try:
        requests.post('http://localhost:8675/api/messages/', json={
            'session_id': session_id,
            'message': response_content
        })
    except:
        pass  # Continue even if Django is down
    
    return jsonify({'response': response_content})

@app.route("/api/test", methods=["POST"])
def handle_button_press():
    data = request.json
    button_num = data.get('button')
    
    if button_num == 1:
        result = yellow_button()
    elif button_num == 2:
        result = blue_button()
    elif button_num == 3:
        result = green_button()
    elif button_num == 4:
        result = red_button()
    else:
        result = "unknown button"
    
    return jsonify({'status': 'success', 'message': result})

@app.route("/screen", methods=["GET"])
def get_screen_message():
    name = request.args.get('name')
    
    if name == "2":
        return jsonify({'message': 'blue button pressed'})
    elif name == "3":
        return jsonify({'message': 'green button pressed'})
    elif name == "4":
        return jsonify({'message': 'red button pressed'})
    else:
        return jsonify({'message': 'button pressed'})

if __name__ == "__main__":
    app.run(debug=True, port=5001)