<!-- components/login.php -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SUPER AI Polaris - Login</title>
    <link rel="icon" href="../img/favicon.ico">
    <link href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">

    <style>
        body {
            font-family: 'Heebo', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            margin: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }
        .login-card {
            background: white;
            padding: 50px 40px;
            border-radius: 20px;
            box-shadow: 0 20px 50px rgba(0,0,0,0.4);
            width: 100%;
            max-width: 420px;
            text-align: center;
            animation: slideUp 0.8s ease-out;
        }
        .login-card h2 {
            color: #333;
            font-weight: 700;
            margin-bottom: 10px;
        }
        .login-card p {
            color: #666;
            margin-bottom: 30px;
        }
        .form-control {
            height: 52px;
            border-radius: 12px;
            border: 2px solid #e0e0e0;
            padding: 0 20px;
            font-size: 16px;
            transition: all 0.3s;
        }
        .form-control:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 0.25rem rgba(102, 126, 234, 0.25);
        }
        .btn-login {
            height: 52px;
            border-radius: 12px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            border: none;
            font-weight: 600;
            font-size: 17px;
            transition: all 0.3s;
        }
        .btn-login:hover {
            transform: translateY(-4px);
            box-shadow: 0 15px 30px rgba(102, 126, 234, 0.4);
        }
        .btn-login:disabled {
            opacity: 0.7;
            transform: none;
        }
        .demo-cred {
            margin-top: 25px;
            padding: 12px;
            background: #f0f2ff;
            border-radius: 10px;
            font-size: 14px;
            color: #555;
        }
        .alert {
            border-radius: 12px;
            padding: 12px 16px;
        }
        .spinner-border {
            width: 18px;
            height: 18px;
        }
        @keyframes slideUp {
            from { opacity: 0; transform: translateY(60px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
</head>
<body>

    <div class="login-card">
        <h2>SUPER AI Polaris</h2>
        <p class="text-muted mb-4">Sign in to access your dashboard</p>

        <!-- Error Message -->
        <div id="errorMessage" class="alert alert-danger d-none" role="alert"></div>

        <!-- Success Message -->
        <div id="successMessage" class="alert alert-success d-none" role="alert"></div>

        <form id="loginForm">
            <div class="mb-3">
                <input type="text" name="username" id="username" class="form-control" placeholder="Enter username" required autocomplete="username">
            </div>
            <div class="mb-4">
                <input type="password" name="password" id="password" class="form-control" placeholder="Enter password" required autocomplete="current-password">
            </div>
            <button type="submit" class="btn btn-primary btn-login w-100" id="loginBtn">
                <span id="loginText"><i class="fas fa-sign-in-alt me-2"></i> Login</span>
                <span id="loginSpinner" class="spinner-border spinner-border-sm d-none" role="status"></span>
            </button>
        </form>

        <div class="demo-cred">
            Demo Account: <strong>admin</strong> / <strong>123456</strong>
        </div>
    </div>

    <script>
        document.getElementById('loginForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            const loginBtn = document.getElementById('loginBtn');
            const loginText = document.getElementById('loginText');
            const loginSpinner = document.getElementById('loginSpinner');
            const errorMessage = document.getElementById('errorMessage');
            const successMessage = document.getElementById('successMessage');
            
            // Hide previous messages
            errorMessage.classList.add('d-none');
            successMessage.classList.add('d-none');
            
            // Show loading state
            loginBtn.disabled = true;
            loginText.textContent = 'Logging in...';
            loginSpinner.classList.remove('d-none');
            
            try {
                const response = await fetch('http://localhost:5000/api/login', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        username: username,
                        password: password
                    })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    // Login successful
                    successMessage.textContent = data.message;
                    successMessage.classList.remove('d-none');
                    
                    // Store token and user data in localStorage
                    localStorage.setItem('authToken', data.token);
                    localStorage.setItem('user', JSON.stringify(data.user));
                    
                    // Redirect to dashboard after 1 second
                    setTimeout(() => {
                        window.location.href = '../index.php';
                    }, 1000);
                    
                } else {
                    // Login failed
                    errorMessage.textContent = data.message;
                    errorMessage.classList.remove('d-none');
                    
                    // Reset button
                    loginBtn.disabled = false;
                    loginText.innerHTML = '<i class="fas fa-sign-in-alt me-2"></i> Login';
                    loginSpinner.classList.add('d-none');
                }
                
            } catch (error) {
                console.error('Login error:', error);
                errorMessage.textContent = 'Network error: Could not connect to server. Make sure Flask server is running on port 5000.';
                errorMessage.classList.remove('d-none');
                
                // Reset button
                loginBtn.disabled = false;
                loginText.innerHTML = '<i class="fas fa-sign-in-alt me-2"></i> Login';
                loginSpinner.classList.add('d-none');
            }
        });

        // Check if already logged in
        document.addEventListener('DOMContentLoaded', function() {
            const token = localStorage.getItem('authToken');
            if (token) {
                // If already logged in, redirect to dashboard
                window.location.href = '../index.php';
            }
        });

        // Enter key support
        document.getElementById('password').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                document.getElementById('loginForm').dispatchEvent(new Event('submit'));
            }
        });
    </script>

</body>
</html>