// Authentication and main functionality
let currentUser = null;

// Initialize page
document.addEventListener('DOMContentLoaded', function() {
    checkAuthStatus();
    loadPlans();
    setupEventListeners();
});

// Check authentication status
function checkAuthStatus() {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    
    if (token && user) {
        currentUser = user;
        updateAuthUI(true);
    } else {
        updateAuthUI(false);
    }
}

// Update authentication UI
function updateAuthUI(isLoggedIn) {
    const authSection = document.getElementById('authSection');
    const dashboardLink = document.getElementById('dashboardLink');
    const onboardingLink = document.getElementById('onboardingLink');
    
    if (isLoggedIn) {
        authSection.innerHTML = `Welcome, ${currentUser}! | <button class="btn btn-small" onclick="logout()">Logout</button>`;
        dashboardLink.style.display = 'inline';
        onboardingLink.style.display = 'none';
    } else {
        authSection.innerHTML = '';
        dashboardLink.style.display = 'none';
        onboardingLink.style.display = 'inline';
    }
}

// Setup event listeners
function setupEventListeners() {
    // Get started button
    document.getElementById('getStartedBtn').addEventListener('click', function() {
        const token = localStorage.getItem('token');
        if (token) {
            window.location.href = '/onboarding';
        } else {
            showModal('registerModal');
        }
    });
    
    // Login button
    document.getElementById('loginBtn').addEventListener('click', function() {
        showModal('loginModal');
    });
    
    // Modal controls
    document.getElementById('showRegister').addEventListener('click', function(e) {
        e.preventDefault();
        hideModal('loginModal');
        showModal('registerModal');
    });
    
    document.getElementById('showLogin').addEventListener('click', function(e) {
        e.preventDefault();
        hideModal('registerModal');
        showModal('loginModal');
    });
    
    // Close modals
    document.querySelectorAll('.close').forEach(closeBtn => {
        closeBtn.addEventListener('click', function() {
            hideModal(this.closest('.modal').id);
        });
    });
    
    // Form submissions
    document.getElementById('loginForm').addEventListener('submit', handleLogin);
    document.getElementById('registerForm').addEventListener('submit', handleRegister);
    
    // Close modal when clicking outside
    window.addEventListener('click', function(e) {
        if (e.target.classList.contains('modal')) {
            hideModal(e.target.id);
        }
    });
}

// Show modal
function showModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

// Hide modal
function hideModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Handle login
async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            localStorage.setItem('token', data.token);
            localStorage.setItem('user', data.user);
            currentUser = data.user;
            updateAuthUI(true);
            hideModal('loginModal');
            document.getElementById('loginForm').reset();
            alert('Login successful!');
        } else {
            alert(data.error || 'Login failed');
        }
    } catch (error) {
        console.error('Login error:', error);
        alert('Login failed. Please try again.');
    }
}

// Handle register
async function handleRegister(e) {
    e.preventDefault();
    
    const username = document.getElementById('registerUsername').value;
    const email = document.getElementById('registerEmail').value;
    const password = document.getElementById('registerPassword').value;
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            localStorage.setItem('token', data.token);
            localStorage.setItem('user', data.user);
            currentUser = data.user;
            updateAuthUI(true);
            hideModal('registerModal');
            document.getElementById('registerForm').reset();
            alert('Registration successful! Please complete your profile.');
            window.location.href = '/onboarding';
        } else {
            alert(data.error || 'Registration failed');
        }
    } catch (error) {
        console.error('Registration error:', error);
        alert('Registration failed. Please try again.');
    }
}

// Logout
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    currentUser = null;
    updateAuthUI(false);
    alert('Logged out successfully!');
}

// Load plans
async function loadPlans() {
    const el = document.getElementById('plans');
    try {
        const res = await fetch('/api/plans');
        const data = await res.json();
        el.innerHTML = '';
        data.plans.forEach(p => {
            const card = document.createElement('div');
            card.className = 'card plan-card';
            card.innerHTML = `
                <h3 class="plan-name">${p.name}</h3>
                <p>${p.description}</p>
                <div class="plan-details">
                    <p><strong>Duration:</strong> ${p.duration_weeks} weeks</p>
                    <p><strong>Workouts/week:</strong> ${p.workouts_per_week}</p>
                    <p><strong>Meals/day:</strong> ${p.meals_per_day}</p>
                </div>
                <div class="plan-highlights">
                    <h4>Highlights:</h4>
                    <ul>
                        ${p.highlights.map(highlight => `<li>${highlight}</li>`).join('')}
                    </ul>
                </div>
                <p class="price">${p.price === 0 ? 'Free' : '$' + p.price}</p>
                <div class="plan-actions">
                    <button class="btn btn-primary" onclick="selectPlan(${p.id})">Select Plan</button>
                    <button class="btn btn-secondary" onclick="openDashboard(${p.id})">View Details</button>
                </div>
            `;
            el.appendChild(card);
        });
    } catch (err) {
        el.innerHTML = '<div class="card">Could not load plans. Make sure the backend is running (python backend/app.py).</div>';
    }
}

// Select plan
function selectPlan(id) {
    const token = localStorage.getItem('token');
    if (!token) {
        alert('Please login or register to select a plan.');
        showModal('loginModal');
        return;
    }
    
    localStorage.setItem('selectedPlan', id);
    alert('Plan selected! Complete your profile to get started.');
    window.location.href = '/onboarding';
}

// Open dashboard
function openDashboard(id) {
    const token = localStorage.getItem('token');
    if (!token) {
        alert('Please login or register to view the dashboard.');
        showModal('loginModal');
        return;
    }
    
    window.location.href = '/dashboard?plan=' + id;
}
