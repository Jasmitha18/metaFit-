from flask import Flask, send_from_directory, jsonify, request
from flask_cors import CORS
import os, json, bcrypt, jwt
from datetime import datetime, timedelta
import google.generativeai as genai
from dotenv import load_dotenv
import random

load_dotenv()

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')

# Configure Gemini AI
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
model = genai.GenerativeModel('gemini-pro')

# Load plans data
with open(os.path.join('backend', 'plans.json'), 'r') as f:
    PLANS = json.load(f)

# Load enhanced meal and workout data
with open(os.path.join('backend', 'meals.json'), 'r') as f:
    MEALS = json.load(f)

with open(os.path.join('backend', 'workouts.json'), 'r') as f:
    WORKOUTS = json.load(f)

# In-memory storage for demo (use database in production)
users_db = {}
user_profiles = {}
user_progress = {}

# Authentication helpers
def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def generate_token(user_id):
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(days=7)
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

def verify_token(token):
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload['user_id']
    except:
        return None

# Gemini AI helper functions
def get_ai_explanation(user_profile, plan_type, meal_or_workout):
    prompt = f"""
    User Profile: Age {user_profile.get('age', 'unknown')}, {user_profile.get('gender', 'unknown')} gender, 
    Goal: {user_profile.get('goal', 'unknown')}, Diet: {user_profile.get('diet', 'unknown')}, 
    Time available: {user_profile.get('time_available', 'unknown')} minutes
    
    Plan Type: {plan_type}
    Item: {meal_or_workout}
    
    Provide a personalized, motivational explanation (2-3 sentences) for why this meal/workout was chosen for this user. 
    Be encouraging and specific to their goals and preferences.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except:
        return f"This {plan_type} is tailored to your {user_profile.get('goal', 'fitness')} goals and {user_profile.get('diet', 'dietary')} preferences."

def get_ai_substitution(user_profile, original_item, feedback_type):
    prompt = f"""
    User Profile: Goal: {user_profile.get('goal', 'unknown')}, Diet: {user_profile.get('diet', 'unknown')}, 
    Time available: {user_profile.get('time_available', 'unknown')} minutes
    
    Original item: {original_item}
    User feedback: {feedback_type}
    
    Suggest a smart alternative that addresses the user's concern while maintaining their fitness goals. 
    Provide the alternative and a brief explanation (1-2 sentences).
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except:
        return f"Here's an alternative that might work better for you: [Alternative suggestion]"

def get_motivational_tip(user_profile):
    tips = [
        "Consistency beats perfection. Even 15 minutes of exercise counts!",
        "Your body is capable of amazing things. Trust the process!",
        "Small steps lead to big changes. You've got this!",
        "Every workout is a step closer to your goals. Keep pushing!",
        "Remember why you started. Your future self will thank you!"
    ]
    return random.choice(tips)

# Routes
@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/dashboard')
def dashboard():
    return send_from_directory('../frontend', 'dashboard.html')

@app.route('/onboarding')
def onboarding():
    return send_from_directory('../frontend', 'onboarding.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('../frontend', filename)

# Authentication routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    if not all([username, email, password]):
        return jsonify({'error': 'All fields required'}), 400
    
    if username in users_db:
        return jsonify({'error': 'Username already exists'}), 400
    
    users_db[username] = {
        'email': email,
        'password': hash_password(password),
        'created_at': datetime.now().isoformat()
    }
    
    token = generate_token(username)
    return jsonify({'token': token, 'user': username})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not all([username, password]):
        return jsonify({'error': 'Username and password required'}), 400
    
    user = users_db.get(username)
    if not user or not verify_password(password, user['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    token = generate_token(username)
    return jsonify({'token': token, 'user': username})

# User profile routes
@app.route('/api/profile', methods=['POST'])
def save_profile():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    data = request.get_json()
    user_profiles[user_id] = data
    
    return jsonify({'message': 'Profile saved successfully'})

@app.route('/api/profile', methods=['GET'])
def get_profile():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    profile = user_profiles.get(user_id, {})
    return jsonify(profile)

# Plan generation routes
@app.route('/api/generate-plan', methods=['POST'])
def generate_plan():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    profile = user_profiles.get(user_id, {})
    if not profile:
        return jsonify({'error': 'Profile not found'}), 404
    
    # Generate personalized plan based on user profile
    goal = profile.get('goal', 'maintain')
    diet = profile.get('diet', 'non-veg')
    time_available = int(profile.get('time_available', 30))
    
    # Select appropriate meals and workouts
    selected_meals = []
    selected_workouts = []
    
    # Filter meals by diet preference
    diet_meals = [meal for meal in MEALS['meals'] if meal['diet_type'] == diet]
    selected_meals = random.sample(diet_meals, min(3, len(diet_meals)))
    
    # Filter workouts by time and goal
    suitable_workouts = [w for w in WORKOUTS['workouts'] 
                        if w['duration'] <= time_available and goal in w['goals']]
    selected_workouts = random.sample(suitable_workouts, min(2, len(suitable_workouts)))
    
    # Add AI explanations
    for meal in selected_meals:
        meal['ai_explanation'] = get_ai_explanation(profile, 'meal', meal['name'])
    
    for workout in selected_workouts:
        workout['ai_explanation'] = get_ai_explanation(profile, 'workout', workout['name'])
    
    plan = {
        'meals': selected_meals,
        'workouts': selected_workouts,
        'motivational_tip': get_motivational_tip(profile),
        'bmi': calculate_bmi(profile.get('weight', 70), profile.get('height', 170))
    }
    
    return jsonify(plan)

def calculate_bmi(weight, height):
    # BMI = weight(kg) / height(m)^2
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 1)

# Feedback and substitution routes
@app.route('/api/substitute', methods=['POST'])
def get_substitution():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    data = request.get_json()
    original_item = data.get('item')
    feedback_type = data.get('feedback_type')
    
    profile = user_profiles.get(user_id, {})
    substitution = get_ai_substitution(profile, original_item, feedback_type)
    
    return jsonify({'substitution': substitution})

# Progress tracking routes
@app.route('/api/progress', methods=['POST'])
def log_progress():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    data = request.get_json()
    weight = data.get('weight')
    date = data.get('date', datetime.now().isoformat())
    
    if user_id not in user_progress:
        user_progress[user_id] = []
    
    user_progress[user_id].append({
        'date': date,
        'weight': weight
    })
    
    return jsonify({'message': 'Progress logged successfully'})

@app.route('/api/progress', methods=['GET'])
def get_progress():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    progress = user_progress.get(user_id, [])
    return jsonify({'progress': progress})

# Q&A route
@app.route('/api/ask', methods=['POST'])
def ask_question():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    data = request.get_json()
    question = data.get('question')
    
    profile = user_profiles.get(user_id, {})
    
    prompt = f"""
    You are a helpful fitness and nutrition coach. Answer this question from a user:
    
    User Profile: Age {profile.get('age', 'unknown')}, Goal: {profile.get('goal', 'unknown')}, 
    Diet: {profile.get('diet', 'unknown')}, Time available: {profile.get('time_available', 'unknown')} minutes
    
    Question: {question}
    
    Provide a helpful, personalized answer (2-3 sentences) that considers their profile.
    """
    
    try:
        response = model.generate_content(prompt)
        answer = response.text
    except:
        answer = "I'm here to help with your fitness journey! Could you please rephrase your question?"
    
    return jsonify({'answer': answer})

# Legacy routes for backward compatibility
@app.route('/api/plans')
def api_plans():
    return jsonify(PLANS)

if __name__ == '__main__':
    app.run(debug=True, port=5000)