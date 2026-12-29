# Medicine-Identifier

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
├── Photos/
├── README.md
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

