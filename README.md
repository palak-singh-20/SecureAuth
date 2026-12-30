# SecureAuth — Flask Authentication System

A simple and secure user authentication web application developed using **Python Flask** and **SQLite**. SecureAuth provides user registration, OTP-based email verification, login/logout, password reset, and a personalised dashboard.

The project demonstrates essential authentication concepts such as password hashing, session management, form validation, and time-limited OTP verification.

---

## Features

- **User Registration:** Register with name, email, and password.
- **Form Validation:** Client-side and server-side validation.
- **Duplicate Email Prevention:** Prevents registration using an already registered email.
- **Password Hashing:** Passwords are hashed using Werkzeug before database storage.
- **OTP Verification:** Six-digit OTP verification for newly registered users.
- **Secure Login:** Login using registered email and password.
- **Session Management:** Maintains authenticated user sessions.
- **Protected Dashboard:** Only logged-in users can access their personalised dashboard.
- **Forgot Password:** Allows users to request a password reset.
- **Password Reset:** Reset password using OTP verification.
- **OTP Expiry:** OTPs expire after five minutes.
- **Logout:** Clears the user session and redirects to the login page.

> **Note:** OTPs are currently printed in the VS Code terminal for demonstration purposes. Actual email delivery is not configured in this version.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| Flask-SQLAlchemy | Database integration |
| SQLite | Database |
| HTML5 | Page structure |
| CSS3 | Styling |
| JavaScript | Client-side validation |
| Bootstrap | Responsive UI components |
| Werkzeug | Password hashing |
| Python-dotenv | Environment variable management |

---

## Project Structure

```text
SecureAuth/
│
├── app.py
├── config.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── verify.html
│   ├── forgot_password.html
│   ├── reset_password.html
│   └── dashboard.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── instance/
│   └── secureauth.db
│
├── screenshots/
│   ├── architecture_diagram.png
│   ├── 01_registration.png
│   ├── 02_validation.png
│   ├── 03_registration_success.png
│   ├── 04_terminal_otp.png
│   ├── 05_email_verification.png
│   ├── 06_verification_success.png
│   ├── 07_login.png
│   ├── 08_dashboard.png
│   ├── 09_forgot_password.png
│   ├── 10_reset_password.png
│   ├── 11_password_reset_success.png
│   └── 12_logout.png
│
└── docs/
    └── SecureAuth_Project_Report.pdf
```

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SecureAuth
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
SECRET_KEY=replace_with_a_secure_random_secret
```

Do not upload the `.env` file or expose your secret key publicly.

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

Visit:

```text
http://127.0.0.1:5000
```

---

## Application Workflow

### 1. User Registration
- User enters name, email, and password.
- Input fields are validated.
- The application checks whether the email is already registered.
- Password is hashed before being stored in the database.
- An OTP is generated for verification.

### 2. OTP Verification
- A six-digit OTP is generated.
- The OTP is displayed in the terminal during development.
- User enters the OTP on the verification page.
- OTP expires after five minutes.
- Successful verification activates the user account.

### 3. User Login
- User enters registered email and password.
- Password is checked against the stored password hash.
- Only verified users can log in.
- A session is created after successful authentication.

### 4. Personalised Dashboard
- Dashboard is accessible only to authenticated users.
- Displays personalised user information.
- Unauthenticated users are redirected to the login page.

### 5. Forgot Password and Reset
- User requests a password reset.
- A reset OTP is generated and displayed in the terminal.
- User verifies the OTP.
- User can create a new password.
- The new password is hashed before database storage.
- Successfully used reset OTPs are deleted.

### 6. Logout
- User logs out.
- The active session is cleared.
- Access to protected pages requires logging in again.

---

## Database Design

The application uses SQLite with Flask-SQLAlchemy.

### User Table

Stores registered user information.

| Field | Description |
|---|---|
| id | Unique user ID |
| name | User's full name |
| email | Registered email address |
| password | Hashed password |
| is_verified | Email verification status |
| created_at | Account creation timestamp |

### OTP and Password Reset Data

OTP information is used to verify new accounts and authorise password resets.

The application checks OTP validity and expiry before accepting verification. Successfully used OTP records are removed.

---

## Security Implementations

- Passwords are stored as hashes instead of plain text.
- Server-side validation is performed before processing user input.
- Duplicate email registration is prevented.
- Login is restricted to verified users.
- Flask sessions are used for authentication.
- Dashboard routes are protected against unauthorised access.
- OTPs have a five-minute expiry period.
- Used OTP records are deleted after successful verification.
- Secret configuration is maintained through environment variables.

**Production Security Improvements:**

For production deployment, the application should additionally implement:
- HTTPS encryption.
- CSRF protection.
- Login and OTP rate limiting.
- Secure session cookie settings.
- OTP hashing before database storage.
- A real email delivery service.
- A production-ready WSGI server.
- Proper monitoring and logging.

---

## Screenshots

The `screenshots/` directory contains application screenshots demonstrating:

1. User registration.
2. Form validation.
3. Registration success.
4. OTP generation in the terminal.
5. OTP verification.
6. Successful email verification.
7. User login.
8. Personalised dashboard.
9. Forgot password.
10. Password reset.
11. Password reset success.
12. Logout.

The architecture diagram is also included in this directory.

---

## Scalability and Future Improvements

The current application uses Flask and SQLite for local development and demonstration.

For supporting approximately **10,000 concurrent users**, the following architecture is proposed:

- **Frontend:** HTML, CSS, JavaScript or a modern frontend framework.
- **Backend:** Flask deployed using Gunicorn.
- **Load Balancer:** AWS Application Load Balancer.
- **Application Servers:** Multiple Flask instances running on AWS ECS or EC2.
- **Database:** PostgreSQL using Amazon RDS.
- **Caching:** Redis for frequently accessed data and session management.
- **Email Service:** Amazon SES for OTP delivery.
- **Monitoring:** Amazon CloudWatch.
- **Security:** HTTPS, secure cookies, rate limiting, and access controls.

### Proposed Architecture

```text
              Users
                |
                v
          Load Balancer
                |
       -------------------
       |        |        |
       v        v        v
    Flask    Flask    Flask
   Instance Instance Instance
       |        |        |
       -------------------
                |
       -------------------
       |                 |
       v                 v
    Redis             PostgreSQL
    Cache              Database
                |
                v
           Email Service
```

This is a proposed production architecture. The current SQLite application has not been load-tested for 10,000 concurrent users.

---

## Future Enhancements

- Integration with a real email service for OTP delivery.
- Two-factor authentication.
- Password strength indicator.
- CAPTCHA and rate limiting.
- User profile management.
- Admin dashboard.
- Deployment on a cloud platform.
- PostgreSQL database integration.

---

## Project Report

The detailed project report, including objectives, architecture, implementation, testing, and scalability recommendations, is available at:

```text
docs/SecureAuth_Project_Report.pdf
```

---

## Author

**Name:** PALAK 
**Course:** B.Tech Computer Science and Engineering  
**Institution:** KIIT  
**Project:** SecureAuth — Flask Authentication System

---

## License

This project was developed for academic and educational purposes.