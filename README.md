# TaskMate  
Manage your tasks securely. 
## 1. Project Overview  TaskMate is a secure web-based task management application developed using Python Flask and SQLite. It allows users to manage their personal tasks while enforcing authentication, role-based access control and task ownership restrictions.  The application provides two roles: standard users and administrators, each with different access privileges.  

# 2. Technologies Used  - **Backend:** Python and Flask - **Database:** SQLite - **Frontend:** HTML and CSS - **Authentication:** Werkzeug password hashing - **CSRF Protection:** Flask-WTF - **Version Control:** Git and GitHub - **Typography:** IBM Plex Sans  

## 3. Main Features  ### Standard User - Register and log in securely. - Create, view, edit and delete personal tasks. - Access only tasks belonging to their account. - Log out securely.  ### Administrator - Access the administrator dashboard. - View tasks across registered users. - Create, edit and delete tasks.  

# 4. Security Features  TaskMate incorporates the following security controls:  - **Password Hashing:** Passwords are hashed using Werkzeug rather than stored in plain text. - **Authentication:** Login is required to access protected application functions. - **Role-Based Access Control:** Administrator-only functionality is restricted by role. - **Task Ownership Checks:** Users can access and modify only their own tasks. - **CSRF Protection:** Flask-WTF protects form submissions against cross-site request forgery. - **Input Validation:** Server-side validation checks task titles, descriptions and status values. - **Parameterized SQL Queries:** Database queries use parameters to reduce SQL injection risks. - **Session Security:** HTTP-only and SameSite session cookie settings are configured. - **Audit Logging:** Important activities, including login, logout and task operations, are recorded.  

5. Project Structure  
SecureTaskManager
-app.py 
-auth.py 
-database.py 
-requirements.txt
-.gitignore
-templates/ 
    index.html 
    login.html
    register.html
    admin.html 
    tasks.html 
    task_form.html
-static/
    style.css 
    -secure_tasks.db 
The virtual environment and database file are excluded from version control.  

Installation and Setup

Requirements - Python 3 and Git  
# Clone the repository
git clone https://github.com/adiii-18/SecureTaskManager.git 
cd SecureTaskManager 

Create and activate a virtual environment  ```bash python3 -m venv .venv source .venv/bin/activate ```  ### Install dependencies  ```bash pip install -r requirements.txt ```  ### Configure the secret key  ```bash export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')" ```  For a persistent deployment, configure a securely generated secret key through the deployment environment.  ### Run the application  ```bash python app.py ```  Open the application at:  `http://127.0.0.1:5000`  ## 7. Security Testing  The application was tested for the following security and functional requirements:  - Successful and unsuccessful login attempts. - Password hashing and password verification. - Standard-user restrictions on administrator routes. - Task ownership and unauthorized task access. - Task creation, editing and deletion. - Server-side input validation. - CSRF protection using a test client. - Audit log recording.  Testing confirmed that standard users cannot access administrator-only functionality or modify tasks belonging to other users.  ## 8. Development Notes  This project was developed as part of a Secure Web Development academic assignment. Security principles, access control, input validation and secure data handling were prioritised throughout implementation.  **Note:** The application is intended for educational and local development use. Production deployment would require additional security configuration, including disabling Flask debug mode and enabling secure cookies over HTTPS.