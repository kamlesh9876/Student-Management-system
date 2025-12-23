# Student Login System with MySQL Database

A secure student login system with authentication built using Flask (Python), MySQL database, and HTML/CSS/JavaScript.

## Features

- **Secure Authentication**: SHA-256 password hashing with MySQL storage
- **Session Management**: Flask sessions with database-backed user data
- **Responsive Design**: Modern CSS with gradients and animations
- **Form Validation**: Both client-side and server-side validation
- **Database Integration**: MySQL with proper connection management
- **Security Features**: Login attempt logging, IP tracking
- **Student Dashboard**: Personalized dashboard with real-time data
- **User Management**: Create and manage student accounts

## Installation

### Prerequisites
- Python 3.7+
- MySQL Server 5.7+ or 8.0+
- MySQL user with database creation privileges

### 1. Clone/Setup the Project
```bash
cd "D:\Nelumbus Technologies\Student Login"
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. MySQL Database Setup

#### Option A: Using the Setup Script (Recommended)
1. Open MySQL command line or MySQL Workbench
2. Run the setup script:
```sql
source "D:\Nelumbus Technologies\Student Login\database_setup.sql"
```

#### Option B: Manual Setup
1. Create the database:
```sql
CREATE DATABASE student_login_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. Create the students table:
```sql
USE student_login_db;
CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);
```

3. Insert default students:
```sql
INSERT INTO students (student_id, password_hash, name, email) VALUES
('STU001', SHA2('password123', 256), 'John Doe', 'john.doe@school.edu'),
('STU002', SHA2('student456', 256), 'Jane Smith', 'jane.smith@school.edu'),
('STU003', SHA2('demo789', 256), 'Mike Johnson', 'mike.johnson@school.edu');
```

### 4. Configure Database Connection

#### Option A: Environment Variables (Recommended)
1. Copy the example environment file:
```bash
copy .env.example .env
```

2. Edit `.env` file with your MySQL credentials:
```
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=student_login_db
```

#### Option B: Modify config.py
Edit `config.py` directly with your MySQL credentials.

### 5. Run the Application
```bash
python app.py
```

6. Open your browser and navigate to:
```
http://localhost:5000
```

## Default Student Accounts

| Student ID | Password | Name | Email |
|------------|----------|------|-------|
| STU001 | password123 | John Doe | john.doe@school.edu |
| STU002 | student456 | Jane Smith | jane.smith@school.edu |
| STU003 | demo789 | Mike Johnson | mike.johnson@school.edu |

## Project Structure

```
Student Login/
├── app.py                 # Flask application main file
├── config.py              # Database and app configuration
├── database.py            # Database operations class
├── requirements.txt        # Python dependencies
├── database_setup.sql     # MySQL database setup script
├── .env.example          # Environment variables template
├── README.md             # This file
└── static/
    └── css/
        └── style.css     # CSS styling
    └── templates/
        ├── login.html     # Login page
        └── dashboard.html # Student dashboard
```

## Database Schema

### Students Table
- `id`: Primary key (auto-increment)
- `student_id`: Unique student identifier
- `password_hash`: SHA-256 hashed password
- `name`: Student full name
- `email`: Student email address
- `created_at`: Account creation timestamp
- `updated_at`: Last update timestamp
- `is_active`: Account status (active/inactive)

### Login Attempts Table (Optional)
- Tracks all login attempts for security monitoring
- Records IP addresses and success/failure status

## Security Features

- **Password Hashing**: SHA-256 with salt
- **SQL Injection Protection**: Parameterized queries
- **Session Security**: Secure Flask sessions
- **Input Validation**: Client and server-side validation
- **Login Logging**: Tracks login attempts and IP addresses
- **Connection Management**: Proper database connection handling

## Configuration Options

### Database Configuration
Edit `config.py` or use environment variables:
- `MYSQL_HOST`: MySQL server hostname
- `MYSQL_PORT`: MySQL server port (default: 3306)
- `MYSQL_USER`: MySQL username
- `MYSQL_PASSWORD`: MySQL password
- `MYSQL_DATABASE`: Database name

### Flask Configuration
- `SECRET_KEY`: Flask secret key for sessions
- Debug mode settings for development/production

## API Endpoints

- `GET /`: Redirects to login page
- `GET/POST /login`: Student login
- `GET /dashboard`: Student dashboard (requires login)
- `POST /logout`: Student logout
- `GET/POST /create_user`: Create new student (requires login)

## Development Notes

### Adding New Students
1. Through the web interface: `/create_user` (requires login)
2. Direct database insertion:
```sql
INSERT INTO students (student_id, password_hash, name, email) 
VALUES ('STU004', SHA2('newpassword', 256), 'New Student', 'new.student@school.edu');
```

### Database Backup
```bash
mysqldump -u username -p student_login_db > backup.sql
```

### Database Restore
```bash
mysql -u username -p student_login_db < backup.sql
```

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check MySQL server is running
   - Verify credentials in config.py or .env file
   - Ensure database exists and user has privileges

2. **Import Error for mysql-connector-python**
   - Install with: `pip install mysql-connector-python==8.2.0`
   - For Windows, ensure Visual C++ Redistributable is installed

3. **Permission Denied**
   - Check MySQL user privileges
   - Ensure user can access the specified database

4. **Port Already in Use**
   - Change port in app.py: `app.run(port=5001)`
   - Or stop other services using port 5000

## Production Deployment

For production use, consider:
- Using a production WSGI server (Gunicorn, uWSGI)
- Setting up proper SSL/TLS certificates
- Configuring a reverse proxy (Nginx, Apache)
- Implementing rate limiting and CSRF protection
- Using environment variables for all sensitive data
- Setting up regular database backups
- Monitoring and logging systems

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Database**: MySQL 8.0+ with mysql-connector-python
- **Frontend**: HTML5, CSS3, JavaScript
- **Authentication**: Session-based with SHA-256 password hashing
- **Security**: Parameterized queries, input validation, login logging
- **Styling**: Modern CSS with gradients and animations
