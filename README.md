<h1>
  <img src="Source_Code/static/favicon.svg" width="35" height="35" alt="Logo" align="absmiddle">
  Medicine Identifier
</h1>

Medicine Identifier is a web-based application developed using Python Flask, MySQL, HTML, CSS, and JavaScript. It helps users search and identify medicines, access medicine details, and get AI-powered assistance.

## 🎯 Problem Statement
Users often face difficulties in identifying medicines and accessing their relevant information. Understanding medicine names, active ingredient, uses, side effects, and manufacturer details can be challenging, especially when information is not easily accessible.

## 📝 Project Description
Medicine Identifier provides a simple platform to access medicine-related information in one place. Users can search medicines by name or active ingredient, upload medicine images for identification, and explore details such as manufacturer, price, side effects, and drug interactions.

The application also integrates AI-powered assistance, multilingual support, user authentication, and search history to improve the overall user experience.

## 🛠️ Technologies & Tools Used
| Category | Technologies / Tools |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Frontend Technologies | HTML5, CSS3, JavaScript |
| Database | MySQL, SQLite |
| Medicine Dataset | Indian Medicine Dataset |
| AI Integration | Google Gemini API |
| Image Text Recognition | Gemini Vision |
| Development IDE | PyCharm |
| Version Control | Git |
| Code Hosting | GitHub |

## ✨ Key Features
- Medicine Search by Name and Active Ingredients
- Detailed Medicine Information
- Image-Based Medicine Identification
- AI-Powered Medicine Details
- AI Health Assistant
- English, Hindi and Marathi Language Support
- User Authentication and Email Verification
- Medicine Search History
- User Profile Management

## 📁 Project Structure
```text
Medicine-Identifier/
│
├── .gitignore
├── LICENSE
├── README.md
├── Photos/
│   ├── Laptop_1.jpeg
│   ├── Laptop_2.jpeg
│   ├── Mobile_1.jpeg
│   └── Mobile_2.jpeg
│
└── Source_Code/
    ├── app.py
    ├── build_db.py
    ├── database.py
    ├── requirements.txt
    ├── setup_history.py
    │
    ├── services/
    │   ├── ai_assistant.py
    │   ├── email_service.py
    │   ├── gemini_helper.py
    │   ├── medicine_ai.py
    │   ├── medicine_api.py
    │   ├── photo_reader.py
    │   └── translator.py
    │
    ├── static/
    │   ├── css/
    │   │   └── style.css
    │   │
    │   ├── forms/
    │   │   ├── Drops.png
    │   │   ├── capsule.png
    │   │   ├── cream.png
    │   │   ├── default.png
    │   │   ├── injection.png
    │   │   ├── syrup.png
    │   │   └── tablet.png
    │   │
    │   ├── js/
    │   │   ├── back.js
    │   │   └── script.js
    │   │
    │   ├── uploads/
    │   │   ├── Medicine_image.png
    │   │   └── banner.png
    │   │
    │   └── favicon.svg
    │
    └── templates/
        ├── about.html
        ├── forget_password.html
        ├── history.html
        ├── index.html
        ├── login.html
        ├── profile.html
        ├── reset_password.html
        ├── signup.html
        └── verify_otp.html
```
## ⚙️ Installation & Setup

Follow these steps to set up the project on your local system.

**1. Clone the Repository**
```bash
git clone https://github.com/Arpit-Sawarkar/Medicine-Identifier.git
```
**2. Navigate to the Source Code Directory**
```bash
cd Medicine-Identifier/Source_Code
```
**3. Create a Virtual Environment**
```bash
python -m venv .venv
```
**4. Activate the Virtual Environment**
For Windows:
```bash
.venv\Scripts\activate
```
**5. Install Required Dependencies**
```bash
pip install -r requirements.txt
```
**6. Configure Environment Variables**
Create a `.env` file in the `Source_Code` directory and add the required application configuration and API credentials.

**7. Run the Application**
```bash
python app.py
```
Open the following URL in your browser:
```text
http://127.0.0.1:5000/
```

## 🗄️ Database Setup

Medicine Identifier uses two databases:

- **MySQL:** Stores user accounts, medicine search history and AI assistant history.
- **SQLite:** Stores the Indian Medicine Dataset containing 195,605 medicine records.

**MySQL Database Creation:**

```sql
CREATE DATABASE medicine_identifier;
```

**Note:** The SQLite database file is not included in the GitHub repository due to its large size. Database credentials should be configured securely using the `.env` file.

## 🔐 Security & Privacy
- Passwords are stored securely using password hashing.
- Email verification through OTP.
- Sensitive credentials are managed using environment variables (`.env`).
- `.env` and database files are excluded from GitHub using `.gitignore`.
- User authentication and session management.

## 🌐 Live Website
The live version of Medicine Identifier will be available here:

<img src="Source_Code/static/favicon.svg" 
  width="24" height="24" alt="Logo" align="absmiddle">
<a href="#" style="font-size: 24px;">Visit Medicine Identifier</a>

## 📸 Application Screenshots

![1](Photos/Laptop_1.jpeg)

![2](Photos/Laptop_2.jpeg)

![3](Photos/Mobile_1.jpeg)

![4](Photos/Mobile_2.jpeg)


