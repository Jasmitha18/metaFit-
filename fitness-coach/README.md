# 🤖 AI-Powered Fitness & Diet Coach

A comprehensive AI-powered fitness and diet coaching web application featuring personalized meal plans, workout routines, progress tracking, and intelligent AI assistance powered by Google's Gemini AI.

## ✨ Features

### 🔐 User Authentication
- **Registration & Login**: Secure user accounts with JWT authentication
- **User Profiles**: Comprehensive onboarding with fitness goals and preferences

### 🎯 Personalized Planning
- **AI + Rule-based Hybrid System**: Combines structured data with AI intelligence
- **Smart Meal Plans**: Tailored to diet preferences (Veg/Non-Veg/Vegan)
- **Custom Workouts**: Adapted to time availability (15/30/60 minutes) and fitness goals
- **BMI Calculation**: Automatic BMI tracking and categorization

### 🧠 AI-Powered Features
- **Gemini AI Integration**: Natural language explanations for meal and workout choices
- **Smart Substitutions**: AI suggests alternatives when users provide feedback
- **Daily Motivational Tips**: Personalized encouragement and insights
- **Interactive Q&A**: Chat with your AI fitness coach for instant advice

### 📊 Progress Tracking
- **Weight Logging**: Track daily weight with visual charts
- **Chart.js Visualization**: Beautiful progress graphs showing trends over time
- **AI Insights**: Get trend analysis and motivational feedback on your progress

### 🎨 Modern UI/UX
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Dark Theme**: Modern, eye-friendly interface
- **Interactive Elements**: Smooth animations and hover effects
- **Accessibility**: Clean, intuitive navigation

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Google Gemini API key (for AI features)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd fitness-coach
```

2. **Create a virtual environment (recommended)**
```bash
python -m venv venv
source venv/bin/activate   # macOS / Linux
venv\Scripts\activate     # Windows PowerShell / CMD
```

3. **Install Python dependencies**
```bash
pip install -r backend/requirements.txt
```

4. **Set up environment variables**
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Gemini API key
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key_here
```

5. **Run the application**
```bash
python backend/app.py
```

6. **Access the application**
Open your browser and go to `http://localhost:5000`

## 🔧 Configuration

### Getting a Gemini API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file

### Environment Variables
```env
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key_here
FLASK_ENV=development
```

## 📁 Project Structure

```
fitness-coach/
├── backend/
│   ├── app.py              # Main Flask application
│   ├── requirements.txt    # Python dependencies
│   ├── plans.json         # Fitness plans data
│   ├── meals.json         # Meal database
│   └── workouts.json      # Workout database
├── frontend/
│   ├── index.html         # Landing page with authentication
│   ├── onboarding.html    # User profile setup
│   ├── dashboard.html     # Main dashboard
│   ├── script.js          # Main JavaScript functionality
│   ├── dashboard.js       # Dashboard-specific functionality
│   └── style.css          # Comprehensive styling
├── .env.example           # Environment variables template
└── README.md             # This file
```

## 🎯 User Journey

1. **Landing Page**: Users see the hero section and available plans
2. **Registration/Login**: Secure authentication with JWT tokens
3. **Onboarding**: Complete profile with fitness goals and preferences
4. **Dashboard**: View personalized meal plans, workouts, and progress
5. **AI Interaction**: Get explanations, substitutions, and chat support
6. **Progress Tracking**: Log weight and view visual progress charts

## 🤖 AI Features Explained

### Personalized Explanations
- Every meal and workout comes with AI-generated explanations
- Context-aware reasoning based on user profile
- Motivational and educational content

### Smart Substitutions
- Users can provide feedback ("too hard", "don't like this meal")
- AI suggests appropriate alternatives
- Maintains fitness goals while addressing user concerns

### Interactive Chat
- Ask questions about fitness, nutrition, or workouts
- Get personalized advice based on your profile
- Natural language processing for better understanding

## 🛠️ Technical Stack

### Backend
- **Flask**: Python web framework
- **Google Gemini AI**: Natural language processing and generation
- **JWT**: Secure authentication
- **bcrypt**: Password hashing
- **Flask-CORS**: Cross-origin resource sharing

### Frontend
- **Vanilla JavaScript**: No framework dependencies
- **Chart.js**: Data visualization
- **CSS Grid & Flexbox**: Modern layout
- **Responsive Design**: Mobile-first approach

### Data Storage
- **JSON Files**: Structured data for meals, workouts, and plans
- **In-memory Storage**: User profiles and progress (demo purposes)
- **Local Storage**: Client-side session management

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: bcrypt for secure password storage
- **CORS Protection**: Controlled cross-origin requests
- **Input Validation**: Server-side validation for all inputs

## 📱 Responsive Design

The application is fully responsive and works on:
- **Desktop**: Full-featured experience
- **Tablet**: Optimized layout and touch interactions
- **Mobile**: Streamlined interface for small screens

## 🚀 Deployment

### Local Development
```bash
python backend/app.py
```

### Production Deployment
1. Set `FLASK_ENV=production` in your environment
2. Use a production WSGI server like Gunicorn
3. Set up a reverse proxy with Nginx
4. Use a proper database (PostgreSQL, MySQL) instead of in-memory storage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For support or questions:
- Check the documentation
- Review the code comments
- Open an issue on GitHub

## 🎉 Acknowledgments

- **Google Gemini AI** for powerful natural language processing
- **Chart.js** for beautiful data visualizations
- **Flask** for the robust web framework
- **Modern CSS** for the stunning user interface

---

**Made with ❤️ and AI** - Your personal fitness journey starts here!