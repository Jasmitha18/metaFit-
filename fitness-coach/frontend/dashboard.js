// Dashboard functionality
let progressChart = null;
let userProfile = null;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', async function() {
    const token = localStorage.getItem('token');
    if (!token) {
        window.location.href = '/';
        return;
    }

    await loadUserProfile();
    await loadDailyPlan();
    await loadProgressData();
    await loadUserPoints();
    setupEventListeners();
});

// Load user profile
async function loadUserProfile() {
    try {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/profile', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            userProfile = await response.json();
            displayUserInfo();
        } else {
            // Redirect to onboarding if no profile
            window.location.href = '/onboarding';
        }
    } catch (error) {
        console.error('Error loading profile:', error);
    }
}

// Display user information
function displayUserInfo() {
    if (!userProfile) return;
    
    // Display BMI
    const bmi = calculateBMI(userProfile.weight, userProfile.height);
    document.getElementById('bmiValue').textContent = bmi;
    document.getElementById('bmiCategory').textContent = getBMICategory(bmi);
    
    // Display goal
    document.getElementById('goalInfo').textContent = 
        `${userProfile.goal.charAt(0).toUpperCase() + userProfile.goal.slice(1)} • ${userProfile.diet} • ${userProfile.time_available} min/day`;
    
    // Display user info in header
    document.getElementById('userInfo').textContent = `Welcome, ${localStorage.getItem('user') || 'User'}!`;
}

// Calculate BMI
function calculateBMI(weight, height) {
    const heightM = height / 100;
    return (weight / (heightM * heightM)).toFixed(1);
}

// Get BMI category
function getBMICategory(bmi) {
    if (bmi < 18.5) return 'Underweight';
    if (bmi < 25) return 'Normal';
    if (bmi < 30) return 'Overweight';
    return 'Obese';
}

// Load daily plan
async function loadDailyPlan() {
    try {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/generate-plan', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            const plan = await response.json();
            displayPlan(plan);
        }
    } catch (error) {
        console.error('Error loading plan:', error);
    }
}

// Display daily plan
function displayPlan(plan) {
    // Display motivational tip
    document.getElementById('tipText').textContent = plan.motivational_tip;
    
    // Display meals
    const mealsList = document.getElementById('mealsList');
    mealsList.innerHTML = '';
    plan.meals.forEach(meal => {
        const mealDiv = document.createElement('div');
        mealDiv.className = 'meal-item';
        mealDiv.innerHTML = `
            <div class="meal-header">
                <h4>${meal.name}</h4>
                <div class="meal-actions">
                    <button class="btn btn-small" onclick="getSubstitution('${meal.name}', 'dont like this meal')">Don't Like</button>
                </div>
            </div>
            <div class="meal-info">
                <span class="calories">${meal.calories} cal</span>
                <span class="protein">${meal.protein}g protein</span>
                <span class="time">${meal.time_to_prepare} min</span>
            </div>
            <div class="meal-explanation">
                <p>${meal.ai_explanation}</p>
            </div>
            <div class="meal-details">
                <p><strong>Ingredients:</strong> ${meal.ingredients.join(', ')}</p>
                <p><strong>Instructions:</strong> ${meal.instructions}</p>
            </div>
        `;
        mealsList.appendChild(mealDiv);
    });
    
    // Display workouts
    const workoutsList = document.getElementById('workoutsList');
    workoutsList.innerHTML = '';
    plan.workouts.forEach(workout => {
        const workoutDiv = document.createElement('div');
        workoutDiv.className = 'workout-item';
        workoutDiv.innerHTML = `
            <div class="workout-header">
                <h4>${workout.name}</h4>
                <div class="workout-actions">
                    <button class="btn btn-small" onclick="getSubstitution('${workout.name}', 'too hard')">Too Hard</button>
                </div>
            </div>
            <div class="workout-info">
                <span class="duration">${workout.duration} min</span>
                <span class="difficulty">${workout.difficulty}</span>
            </div>
            <div class="workout-explanation">
                <p>${workout.ai_explanation}</p>
            </div>
            <div class="workout-exercises">
                <h5>Exercises:</h5>
                <ul>
                    ${workout.exercises.map(ex => `<li><strong>${ex.name}</strong> - ${ex.reps}</li>`).join('')}
                </ul>
            </div>
        `;
        workoutsList.appendChild(workoutDiv);
    });
}

// Get substitution for meal/workout
async function getSubstitution(item, feedbackType) {
    try {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/substitute', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                item: item,
                feedback_type: feedbackType
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            
            if (data.type === 'meal') {
                // Show meal substitution with details
                const meal = data.substitution;
                const message = `
🍽️ Here's a great alternative meal:

${meal.name}
• ${meal.calories} calories
• ${meal.protein}g protein
• ${meal.time_to_prepare} min prep time
• ${meal.diet_type} diet

Ingredients: ${meal.ingredients.join(', ')}

${meal.ai_explanation}

Would you like to replace the current meal with this one?
                `;
                
                if (confirm(message)) {
                    replaceMeal(item, meal);
                }
            } else if (data.type === 'workout') {
                // Show workout substitution with details
                const workout = data.substitution;
                const exercises = workout.exercises.map(ex => `• ${ex.name} - ${ex.reps}`).join('\n');
                const message = `
💪 Here's a better workout alternative:

${workout.name}
• ${workout.duration} minutes
• ${workout.difficulty} difficulty
• Perfect for your ${feedbackType} feedback

Exercises:
${exercises}

${workout.ai_explanation}

Would you like to replace the current workout with this one?
                `;
                
                if (confirm(message)) {
                    replaceWorkout(item, workout);
                }
            } else {
                // Fallback to simple message
                alert(`AI Suggestion: ${data.substitution}`);
            }
        }
    } catch (error) {
        console.error('Error getting substitution:', error);
        alert('Here\'s an alternative suggestion for you!');
    }
}

// Replace meal in the current plan
function replaceMeal(originalMealName, newMeal) {
    const mealsList = document.getElementById('mealsList');
    const mealItems = mealsList.querySelectorAll('.meal-item');
    
    mealItems.forEach(mealItem => {
        const mealName = mealItem.querySelector('h4').textContent;
        if (mealName === originalMealName) {
            // Replace the meal content
            mealItem.innerHTML = `
                <div class="meal-header">
                    <h4>${newMeal.name} <span style="color: #10b981; font-size: 0.8em;">(Replaced)</span></h4>
                    <div class="meal-actions">
                        <button class="btn btn-small" onclick="getSubstitution('${newMeal.name}', 'dont like this meal')">Don't Like</button>
                    </div>
                </div>
                <div class="meal-info">
                    <span class="calories">${newMeal.calories} cal</span>
                    <span class="protein">${newMeal.protein}g protein</span>
                    <span class="time">${newMeal.time_to_prepare} min</span>
                </div>
                <div class="meal-explanation">
                    <p>${newMeal.ai_explanation}</p>
                </div>
                <div class="meal-details">
                    <p><strong>Ingredients:</strong> ${newMeal.ingredients.join(', ')}</p>
                    <p><strong>Instructions:</strong> ${newMeal.instructions}</p>
                </div>
            `;
        }
    });
}

// Replace workout in the current plan
function replaceWorkout(originalWorkoutName, newWorkout) {
    const workoutsList = document.getElementById('workoutsList');
    const workoutItems = workoutsList.querySelectorAll('.workout-item');
    
    workoutItems.forEach(workoutItem => {
        const workoutName = workoutItem.querySelector('h4').textContent;
        if (workoutName === originalWorkoutName) {
            // Replace the workout content
            workoutItem.innerHTML = `
                <div class="workout-header">
                    <h4>${newWorkout.name} <span style="color: #10b981; font-size: 0.8em;">(Replaced)</span></h4>
                    <div class="workout-actions">
                        <button class="btn btn-small" onclick="getSubstitution('${newWorkout.name}', 'too hard')">Too Hard</button>
                    </div>
                </div>
                <div class="workout-info">
                    <span class="duration">${newWorkout.duration} min</span>
                    <span class="difficulty">${newWorkout.difficulty}</span>
                </div>
                <div class="workout-explanation">
                    <p>${newWorkout.ai_explanation}</p>
                </div>
                <div class="workout-exercises">
                    <h5>Exercises:</h5>
                    <ul>
                        ${newWorkout.exercises.map(ex => `<li><strong>${ex.name}</strong> - ${ex.reps}</li>`).join('')}
                    </ul>
                </div>
            `;
        }
    });
}

// Load progress data
async function loadProgressData() {
    try {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/progress', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            updateProgressChart(data.progress);
        }
    } catch (error) {
        console.error('Error loading progress:', error);
    }
}

// Update progress chart
function updateProgressChart(progressData) {
    const ctx = document.getElementById('progressChart').getContext('2d');
    
    if (progressChart) {
        progressChart.destroy();
    }
    
    const labels = progressData.map(entry => new Date(entry.date).toLocaleDateString());
    const weights = progressData.map(entry => entry.weight);
    
    progressChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Weight (kg)',
                data: weights,
                borderColor: '#38bdf8',
                backgroundColor: 'rgba(56, 189, 248, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: false,
                    title: {
                        display: true,
                        text: 'Weight (kg)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Date'
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

// Load user points
async function loadUserPoints() {
    try {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/user-stats', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const stats = await response.json();
            document.getElementById('userPoints').textContent = stats.total_points;
        }
    } catch (error) {
        console.error('Error loading user points:', error);
    }
}

// Complete task and award points
async function completeTask(taskType) {
    try {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/complete-task', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                task_type: taskType
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            document.getElementById('userPoints').textContent = data.total_points;
            
            // Show success message
            showPointsNotification(data.points_earned, data.message);
        }
    } catch (error) {
        console.error('Error completing task:', error);
    }
}

// Show points notification
function showPointsNotification(points, message) {
    const notification = document.createElement('div');
    notification.className = 'points-notification';
    notification.innerHTML = `
        <div class="notification-content">
            <h4>🎉 +${points} Points!</h4>
            <p>${message}</p>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Remove notification after 3 seconds
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Setup event listeners
function setupEventListeners() {
    // Log weight button
    document.getElementById('logWeightBtn').addEventListener('click', logWeight);
    
    // Task completion buttons
    document.getElementById('completeAllMealsBtn').addEventListener('click', () => {
        completeTask('daily_plan_completed');
    });
    
    document.getElementById('completeAllWorkoutsBtn').addEventListener('click', () => {
        completeTask('daily_plan_completed');
    });
    
    // Chat functionality
    document.getElementById('sendChatBtn').addEventListener('click', sendChatMessage);
    document.getElementById('chatInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendChatMessage();
        }
    });
    
    // Logout button
    document.getElementById('logoutBtn').addEventListener('click', logout);
}

// Log weight
async function logWeight() {
    const weight = document.getElementById('weightInput').value;
    if (!weight) {
        alert('Please enter your weight');
        return;
    }
    
    try {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/progress', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                weight: parseFloat(weight),
                date: new Date().toISOString()
            })
        });
        
        if (response.ok) {
            document.getElementById('weightInput').value = '';
            await loadProgressData();
            alert('Weight logged successfully!');
        }
    } catch (error) {
        console.error('Error logging weight:', error);
        alert('Error logging weight. Please try again.');
    }
}

// Send chat message
async function sendChatMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addChatMessage(message, 'user');
    input.value = '';
    
    try {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/ask', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question: message
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            addChatMessage(data.answer, 'ai');
        } else {
            addChatMessage('Sorry, I couldn\'t process your question right now. Please try again.', 'ai');
        }
    } catch (error) {
        console.error('Error sending chat message:', error);
        addChatMessage('Sorry, I\'m having trouble connecting. Please try again.', 'ai');
    }
}

// Add message to chat
function addChatMessage(message, sender) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    messageDiv.innerHTML = `<p>${message}</p>`;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Logout
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/';
}
