## ✨ Class Moments

**Every Little Moment Deserves to Be Remembered.**

<p align="center">
<strong>A Smarter Way to Capture, Track & Celebrate Every Classroom Moment.</strong>
</p>

<p align="center">
<img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
<img src="https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite">
<img src="https://img.shields.io/badge/Claude-AI%20Integration-D97757?style=for-the-badge" alt="Claude AI">
<img src="https://img.shields.io/badge/License-Educational-lightgrey?style=for-the-badge" alt="License">
</p>

## 📖 Overview

Class Moments is an interactive classroom activity tracking and insights platform designed specifically for preschools and early-learning institutions.

It transforms everyday classroom experiences into meaningful digital records through simple natural-language activity logging, intelligent search, automated categorization, and visual analytics.

Teachers can record children's achievements in seconds, while school administrators can explore classroom activities, monitor participation, and discover meaningful insights through an intuitive dashboard.

Whether it is a child's first drawing, a new learning milestone, or a small act of kindness, Class Moments ensures that every little achievement gets remembered.

**Because every little moment matters. ❤️**

## 📑 Table of Contents

- Features
- Technology Stack
- Application Architecture
- Project Structure
- Getting Started
- Demo Accounts
- Claude AI Integration
- Activity Categories
- API Reference
- Security and Privacy
- Future Enhancements
- Developer
- License

---

## 🌟 Features

**📝 1. Smart Activity Logging**

Make classroom documentation effortless.

- Record activities using simple, natural-language sentences.

- Automatically identify children mentioned in activity notes.

- Fuzzy name matching to handle minor spelling mistakes.

- Automatically categorize activities based on their content.

- Attach photographs to preserve memorable experiences.

- Record activities for individual children or the entire class.

- Instant feedback when activities are successfully saved.
  
**🔍 2. Intelligent Search & Discovery**

Find classroom memories without navigating through endless records.

- Search activities using everyday language.

- Filter by standard, division, child, category, and date range.

- Optional Claude AI integration for natural-language query interpretation.

- Built-in Python-based rule parser as an AI fallback.

- View individual children's activity timelines.

- Understand which filters have been applied through search summaries.

**📊 3. Interactive Insights & Analytics**

Turn classroom activity records into meaningful insights.

- Total activities matching selected filters.

- Identify the most active children.

- Analyze activity distribution by category.

- Explore monthly activity trends.

- Compare activity records across classes.

- Identify children without recorded activities in the last seven days.

**🔐 4. Role-Based Access Control**

Designed around the responsibilities of different school users.

**Principal Access**

- Access school-wide classroom records.

- Explore activities across standards and divisions.

- View school-level analytics.

**Teacher Access**

- Access only the teacher's assigned class.

- Record classroom activities.

- Explore activity records belonging to their class.

**🎨 5. Modern & Interactive Interface**

A visually engaging experience designed to make everyday classroom documentation enjoyable.

- Glassmorphism-inspired interface.

- Beautiful animated day and night themes.

- Automatic system theme detection.

- Interactive celestial backgrounds with stars, clouds, and lighting effects.

- Smooth transitions and animated statistics.

- Responsive layouts for different screen sizes.

- Reduced-motion accessibility support.

---

## 🛠️ Technology Stack

| Technology |	Purpose |
|----------- | --------- |
| HTML5	| Application structure |
| CSS3 |	Styling, animations and responsive design |
| JavaScript |	Frontend interactions and API communication |
| Python |	Backend development |
| FastAPI |	REST API framework |
| SQLite |	Relational database |
| Anthropic Claude API |	Optional AI-powered search interpretation |
| Uvicorn |	ASGI application server |
| PBKDF2-HMAC-SHA256 |	Password hashing |

---

## 🏗️ Application Architecture

Class Moments follows a lightweight client-server architecture.

```
                    ✨ CLASS MOMENTS
                           |
             +-------------+-------------+
             |                           |
          FRONTEND                    BACKEND
         (index.html)                (FastAPI)
             |                           |
             |                    Authentication
             |                           |
             +-------- REST API ---------+
                                         |
                              +----------+----------+
                              |                     |
                          SQLite DB            File Storage
                         (school.db)             (uploads/)
                              |
                       Activity Records
                              |
                       Search & Analytics
                              |
                    +---------+---------+
                    |                   |
                Rule-Based           Claude AI
                Query Parser         (Optional)
```

**How It Works**

- Teachers or principals sign in using their assigned credentials.

- Teachers record classroom activities using natural-language notes.

- The backend identifies the relevant students and categorizes the activities.

- Activity records and optional photographs are stored.

- Users search and filter records through the interactive dashboard.

- Claude can optionally interpret natural-language search queries.

- The application displays matching records and analytical insights.

---

## 📁 Project Structure

```
class-moments/
│
├── main.py                  # FastAPI backend and API endpoints
├── index.html               # Frontend application
│
├── school.db                # SQLite database (auto-generated)
│
├── uploads/                 # Uploaded activity photographs
│
├── requirements.txt         # Python dependencies
├── .env                     # Environment configuration
├── .gitignore               # Git exclusion rules
│
└── README.md                # Project documentation
```

---

## 🚀 Getting Started

Follow these instructions to run Class Moments on your local machine.

**Prerequisites**

Make sure you have the following installed:

  - Python 3.10 or later

  - pip (Python package manager)

  - Git
    
### Clone the Repository
```bash
git clone https://github.com/hemant467/Class-Moments-Prototype.git
```

Navigate into the project directory:
```bash
cd class-moments
```

### Create a Virtual Environment
```bash
python -m venv venv
```

Activate the environment.

**Windows:**
```bash
venv\Scripts\activate
```

macOS / Linux:
```bash
source venv/bin/activate
```

## Install Dependencies

Install the required packages:
```bash
pip install fastapi uvicorn python-multipart
```

For optional Claude AI integration, install:
```bash
pip install anthropic
```

## Configure Environment Variables

Claude integration is optional.

If you want to enable it, configure the following environment variables:

| Variable |	Description |
|----------|--------------|
| DEMO_PASSWORD |	Password used when generating initial demo accounts |
| ANTHROPIC_API_KEY |	Anthropic API key |
| ANTHROPIC_MODEL |	Claude model identifier |

**Windows PowerShell :**

```powershell
$env:DEMO_PASSWORD="your_secure_password"
$env:ANTHROPIC_API_KEY="your_anthropic_api_key"
$env:ANTHROPIC_MODEL="claude-sonnet-4-6"
```

**macOS / Linux :**
```bash
export DEMO_PASSWORD="your_secure_password"
export ANTHROPIC_API_KEY="your_anthropic_api_key"
export ANTHROPIC_MODEL="claude-sonnet-4-6"
```

  **Note:** The current backend reads environment variables directly. It does not automatically load .env files. The commands above configure the variables for the current terminal session.

If Claude is not configured, the application automatically falls back to its built-in Python-based search parser.

## Start the Application

Run the following command:
```bash
python -m uvicorn main:app --reload
```

Once the server starts successfully, you should see the application running locally.

## Open Class Moments

Visit the following address in your browser:
```bash
http://127.0.0.1:8000
```

🎉 Your Class Moments application is ready!

---

## 🔑 Demo Accounts

Class Moments automatically generates demonstration accounts during the initial database setup.

**Default demonstration password :**
```bash
school123
```

**Available Accounts**

| Username |	Role |	Access |
|---------|-------|--------|
| principal	| Principal |	School-wide access |
| anita	| Teacher |	Assigned class only |
| divya	| Teacher	| Assigned class only |

Additional teacher accounts are automatically generated based on the class tutor records.

**Important:** All automatically generated demonstration accounts initially share the same password. The default is intended for testing and must not be used in production.

The initial database seed runs only when the relevant tables are empty. Changing DEMO_PASSWORD later does not automatically update existing account passwords.

---

## 🤖 Claude AI Integration

Class Moments supports optional integration with **Anthropic's Claude API** to improve natural-language search interpretation.

Instead of manually selecting multiple filters, users can simply describe what they want to find.

**Example**

**Search Query:**

  Show me the activities of Nursery B children last January.

Claude interprets the request and generates structured search filters.

**Expected Interpretation:**

| Filter |	Value |
|-------|-------|
| Standard | Nursery |
| Division |	B |
| Date Range |	January |
| Year |	Relevant year |

The backend uses the interpreted filters to retrieve matching activity records from SQLite.

**Intelligent Fallback Mechanism**

Claude integration is optional.

When the API key is unavailable or the AI request fails, Class Moments automatically switches to its built-in rule-based Python parser.

This ensures that essential search functionality remains available without an external AI dependency.

---

## 📊 Activity Categories

Class Moments automatically classifies classroom activities into predefined categories using keyword-based categorization.

| Category |	Examples |
|----------|-----------|
| 🎨 Art |	Drawing, painting, crafts and clay activities |
| 🌱 Nature |	Gardening, plants and animal interactions |
| ⚽ Outdoor |	Running, playground activities and games |
| 🎵 Music & Dance |	Singing, dancing and musical activities |
| 📚 Language | Reading, storytelling and alphabet learning |
| 🔢 Numbers & Logic |	Counting, puzzles and shape recognition |
| 🧱 Building |	Blocks, stacking and construction activities |
| 💗 Social |	Sharing, teamwork and helping others |
| 📝 General |	Activities without a matching category|

---

## 🔌 API Reference

Class Moments uses FastAPI to expose REST API endpoints for authentication, classroom management, activity logging, and search.

| Method |	Endpoint |	Description |
|--------|-----------|--------------|
| GET |	/ |	Serve the frontend application |
| POST |	/api/login |	Authenticate a user |
| POST |	/api/logout |	Sign out the current user |
| GET |	/api/me |	Retrieve authenticated user details |
| GET |	/api/classes |	Retrieve accessible classes |
| GET |	/api/students |	Retrieve accessible students |
|POST |	/api/log |	Record a classroom activity |
|GET |	/api/explore |	Search activities and retrieve analytics |

**Interactive API Documentation**

FastAPI automatically generates API documentation.

After starting the application, visit:
```bash
http://127.0.0.1:8000/docs
```

---

## 🔒 Security & Privacy

Class Moments incorporates foundational security mechanisms:

- Password hashing using PBKDF2-HMAC-SHA256 with individual salts.

- HTTP-only session cookies.

- Server-side authentication checks.

- Role-based class access restrictions.

- Parameterized SQL queries to reduce SQL injection risks.

- Server-side enforcement of teacher class restrictions.

**Production Deployment Considerations**

Before deploying Class Moments in a real educational institution, additional security and privacy measures should be implemented:

- Persistent and securely managed session storage.
- CSRF protection and login rate limiting.
- HTTPS and secure cookie configuration.
- File-size limits and robust image validation.
- Stronger authorization checks for every requested resource.
- Database backups and recovery procedures.
- Student data retention and deletion policies.
- Appropriate parental consent and access controls for children's photographs and personal information.

Never commit API keys, passwords, private student information, database files containing real student records, or private photographs to a public repository.

---

## 🛣️ Future Enhancements

Class Moments is designed with room for further development.

Potential future improvements include:

- PDF activity report generation.

- Parent portal with controlled access.

- Automated email notifications and weekly summaries.

- Advanced AI-powered classroom insights.

- Activity calendar and event tracking.

- Cloud database integration.

- Enhanced student profile management.

- Data export and automated backups.

- Progressive Web App (PWA) support.

- Advanced reporting and participation trends.

---

## 💡 Project Philosophy

Children create countless little memories every day.

A drawing, a new word, a shared toy, a small act of kindness — every moment represents growth.

Class Moments was built around a simple idea: make capturing, organizing, and celebrating these moments effortless for teachers and meaningful for schools.

**Because every little moment matters. ❤️**

---

## Light ☀️  Mode

<img width="1321" height="613" alt="Light ☀️  Mode" src="https://github.com/user-attachments/assets/72e6b04d-e069-432d-bde2-be0ef03817d0" />


---

## Dark 🌑 Mode

<img width="1323" height="614" alt="Dark 🌑 Mode" src="https://github.com/user-attachments/assets/66594cd4-3bfb-486e-abb1-8db5c9bfd6ca" />


---

## 👨‍💻 Developer

Designed & Developed by <a href="https://hemantkatta.blogspot.com/"> 💖 Hemant Katta 💝 </a>

---

## 📄 License

This project is currently intended for educational and demonstration purposes.

This project is licensed under the <a href="https://github.com/hemant467/Class-Moments-Prototype?tab=Apache-2.0-1-ov-file"> Apache License 2.0 (Apache-2.0) </a> .

You are free to use, modify, distribute, and contribute to this project in accordance with the terms and conditions of the license.

The <a href="https://github.com/hemant467/Class-Moments-Prototype?tab=Apache-2.0-1-ov-file"> Apache License 2.0 </a> also provides an express grant of patent rights and requires preservation of applicable copyright and license notices.

For full details, please refer to the <a href="https://github.com/hemant467/Class-Moments-Prototype?tab=Apache-2.0-1-ov-file"> LICENSE </a> file included in this repository or visit the Apache License 2.0 official documentation.

Copyright © [2026] <a href="https://github.com/hemant467/Class-Moments-Prototype">hemant467</a> .

<p align="center">
<strong>✨ Class Moments — Small Moments. Beautiful Memories. Meaningful Growth. ✨</strong>
<br><br>
If you like this project, consider giving the repository a ⭐
</p>

<img src="https://readme-typing-svg.herokuapp.com/?lines=✨+Class+Moments+📸;Capture+%7C+Share+%7C+Celebrate;Every+Class+Has+a+Story+💫;Memories+That+Last+Forever+❤️;Built+with+FastAPI+%26+HTML&font=Fira%20Code&color=%23FFD700&center=true&width=900&height=130&size=26&pause=1000">

<p align="center"><a href="https://github.com/hemant467/Class-Moments-Prototype">✨ Class Moments 📸</a></p>
