# Scam Shield AI – Frontend Architecture

## 1. Introduction

The frontend of Scam Shield AI provides an interactive interface that helps users identify potentially fraudulent job offers and internship opportunities.

The application is designed to provide a simple, user-friendly and accessible experience.

## 2. Technologies Used

- HTML5 – Webpage structure.
- CSS3 – Styling and responsive layouts.
- JavaScript – Client-side functionality.
- REST API – Communication with the backend.

## 3. Frontend Project Structure

```text
frontend/
│
├── index.html
│
├── css/
│   ├── style.css
│   ├── auth.css
│   ├── dashboard.css
│   ├── analyze.css
│   ├── history.css
│   ├── settings.css
│   └── verify-company.css
│
├── js/
│   ├── auth.js
│   ├── dashboard.js
│   ├── analyze.js
│   ├── history.js
│   ├── settings.js
│   └── verify-company.js
│
└── pages/
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── analyze.html
    ├── history.html
    ├── settings.html
    └── verify-company.html
```

## 4. Main Frontend Modules

### Homepage
Introduces Scam Shield AI and explains its purpose and major features.

### Authentication
Provides login and registration interfaces for users.

### Dashboard
Displays the user's application overview and analysis statistics.

### Job Analysis
Provides an interface to submit job information or upload documents for scam risk analysis.

### Company Verification
Provides an interface to assess potential company-related risks.

### Analysis History
Displays previously performed job scam analyses.

### Settings
Provides user profile and account management options.

## 5. Frontend Responsibilities

- Designing user interfaces.
- Creating reusable page layouts.
- Implementing responsive CSS.
- Handling user interactions with JavaScript.
- Connecting frontend pages with backend APIs.
- Displaying analysis results clearly.
- Improving navigation and usability.

## 6. API Communication

The frontend communicates with the Flask backend through HTTP requests.

The backend processes user requests, communicates with MongoDB and returns responses to the frontend.

## 7. Responsive Design

CSS media queries are used to adapt the interface to different screen sizes, including desktop, tablet and mobile devices.

## 8. Conclusion

The frontend acts as the user interaction layer of Scam Shield AI. It connects users with the application's authentication, job analysis, company verification, history and account management features.