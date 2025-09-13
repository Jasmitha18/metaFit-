from flask import Flask, send_from_directory, jsonify, request
from flask_cors import CORS
import os, json, bcrypt, jwt
from datetime import datetime, timedelta
import google.generativeai as genai
from dotenv import load_dotenv
import random

try:
    load_dotenv()
except:
    pass  # Continue without .env file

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

# Persistent storage using JSON files
import json
import os

# File paths for persistent storage
USERS_FILE = 'backend/users.json'
PROFILES_FILE = 'backend/profiles.json'
PROGRESS_FILE = 'backend/progress.json'
POINTS_FILE = 'backend/points.json'
ACTIVITIES_FILE = 'backend/activities.json'

def load_data(file_path, default={}):
    """Load data from JSON file"""
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                return json.load(f)
    except:
        pass
    return default

def save_data(file_path, data):
    """Save data to JSON file"""
    try:
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
    except:
        pass

# Load persistent data
users_db = load_data(USERS_FILE)
user_profiles = load_data(PROFILES_FILE)
user_progress = load_data(PROGRESS_FILE)
user_points = load_data(POINTS_FILE)
user_activities = load_data(ACTIVITIES_FILE)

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

@app.route('/leaderboard')
def leaderboard():
    return send_from_directory('../frontend', 'leaderboard.html')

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
    
    # Save user data persistently
    save_data(USERS_FILE, users_db)
    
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
    
    # Save profile data persistently
    save_data(PROFILES_FILE, user_profiles)
    
    # Award points for completing profile
    award_points(user_id, 'profile_completed', 20)
    
    return jsonify({
        'message': 'Profile saved successfully! You earned 20 points!',
        'points_earned': 20,
        'total_points': user_points.get(user_id, 0)
    })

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
    
    # Find the original item in our database
    original_meal = None
    original_workout = None
    
    # Check if it's a meal
    for meal in MEALS['meals']:
        if meal['name'].lower() == original_item.lower():
            original_meal = meal
            break
    
    # Check if it's a workout
    if not original_meal:
        for workout in WORKOUTS['workouts']:
            if workout['name'].lower() == original_item.lower():
                original_workout = workout
                break
    
    if original_meal:
        # Find a meal substitution with similar nutritional values
        diet_type = profile.get('diet', 'non-veg')
        suitable_meals = [meal for meal in MEALS['meals'] 
                         if meal['diet_type'] == diet_type and meal['name'] != original_meal['name']]
        
        if suitable_meals:
            # Find meal with similar calorie range (±50 calories)
            target_calories = original_meal['calories']
            similar_meals = [meal for meal in suitable_meals 
                           if abs(meal['calories'] - target_calories) <= 50]
            
            if similar_meals:
                substitution_meal = random.choice(similar_meals)
            else:
                substitution_meal = random.choice(suitable_meals)
            
            # Add AI explanation
            substitution_meal['ai_explanation'] = get_ai_explanation(profile, 'meal', substitution_meal['name'])
            
            return jsonify({
                'type': 'meal',
                'substitution': substitution_meal,
                'message': f"Here's a great alternative: {substitution_meal['name']} with similar nutritional value!"
            })
    
    elif original_workout:
        # Find a workout substitution with similar duration and difficulty
        goal = profile.get('goal', 'maintain')
        time_available = int(profile.get('time_available', 30))
        
        suitable_workouts = [workout for workout in WORKOUTS['workouts'] 
                           if workout['name'] != original_workout['name'] and 
                           goal in workout['goals'] and 
                           workout['duration'] <= time_available]
        
        if suitable_workouts:
            # Find workout with similar duration (±10 minutes)
            target_duration = original_workout['duration']
            similar_workouts = [workout for workout in suitable_workouts 
                              if abs(workout['duration'] - target_duration) <= 10]
            
            if similar_workouts:
                substitution_workout = random.choice(similar_workouts)
            else:
                substitution_workout = random.choice(suitable_workouts)
            
            # Add AI explanation
            substitution_workout['ai_explanation'] = get_ai_explanation(profile, 'workout', substitution_workout['name'])
            
            return jsonify({
                'type': 'workout',
                'substitution': substitution_workout,
                'message': f"Here's a better alternative: {substitution_workout['name']} that fits your time and goals!"
            })
    
    # Fallback to AI message if no suitable substitution found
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
    
    # Save progress data persistently
    save_data(PROGRESS_FILE, user_progress)
    
    # Award points for logging weight
    award_points(user_id, 'weight_logged', 5)
    
    return jsonify({
        'message': 'Progress logged successfully! You earned 5 points!',
        'points_earned': 5,
        'total_points': user_points.get(user_id, 0)
    })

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

# Points and leaderboard system
def award_points(user_id, activity_type, points):
    """Award points to user for completing activities"""
    if user_id not in user_points:
        user_points[user_id] = 0
    
    user_points[user_id] += points
    
    # Track the activity
    if user_id not in user_activities:
        user_activities[user_id] = []
    
    user_activities[user_id].append({
        'activity': activity_type,
        'points': points,
        'date': datetime.now().isoformat()
    })
    
    # Save points and activities persistently
    save_data(POINTS_FILE, user_points)
    save_data(ACTIVITIES_FILE, user_activities)

def get_leaderboard():
    """Get sorted leaderboard of users by points"""
    leaderboard = []
    for user_id, points in user_points.items():
        if user_id in users_db:
            user_info = users_db[user_id]
            leaderboard.append({
                'username': user_id,
                'points': points,
                'email': user_info.get('email', ''),
                'join_date': user_info.get('created_at', '')
            })
    
    # Sort by points (descending)
    leaderboard.sort(key=lambda x: x['points'], reverse=True)
    return leaderboard

# Points and leaderboard routes
@app.route('/api/complete-task', methods=['POST'])
def complete_task():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    data = request.get_json()
    task_type = data.get('task_type')
    
    # Points system
    points_map = {
        'meal_completed': 10,
        'workout_completed': 15,
        'weight_logged': 5,
        'daily_plan_completed': 25,
        'streak_day': 5,
        'profile_completed': 20,
        'first_workout': 50,
        'first_meal': 30,
        'week_completed': 100
    }
    
    points = points_map.get(task_type, 5)
    award_points(user_id, task_type, points)
    
    return jsonify({
        'message': f'Task completed! You earned {points} points!',
        'points_earned': points,
        'total_points': user_points.get(user_id, 0)
    })

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard_api():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    leaderboard = get_leaderboard()
    
    # Find user's rank
    user_rank = None
    for i, user in enumerate(leaderboard):
        if user['username'] == user_id:
            user_rank = i + 1
            break
    
    return jsonify({
        'leaderboard': leaderboard[:10],  # Top 10
        'user_rank': user_rank,
        'user_points': user_points.get(user_id, 0)
    })

@app.route('/api/user-stats', methods=['GET'])
def get_user_stats():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'error': 'Invalid token'}), 401
    
    # Calculate user statistics
    total_points = user_points.get(user_id, 0)
    activities = user_activities.get(user_id, [])
    
    # Count activities by type
    activity_counts = {}
    for activity in activities:
        activity_type = activity['activity']
        activity_counts[activity_type] = activity_counts.get(activity_type, 0) + 1
    
    # Calculate streak (consecutive days with activities)
    streak = 0
    if activities:
        # Sort activities by date
        sorted_activities = sorted(activities, key=lambda x: x['date'], reverse=True)
        current_date = datetime.now().date()
        
        for activity in sorted_activities:
            activity_date = datetime.fromisoformat(activity['date']).date()
            if activity_date == current_date or activity_date == current_date - timedelta(days=1):
                streak += 1
                current_date = activity_date - timedelta(days=1)
            else:
                break
    
    return jsonify({
        'total_points': total_points,
        'activity_counts': activity_counts,
        'streak': streak,
        'total_activities': len(activities)
    })

# Legacy routes for backward compatibility
@app.route('/api/plans')
def api_plans():
    return jsonify(PLANS)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)