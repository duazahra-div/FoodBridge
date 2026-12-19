# 🍲 FoodBridge
### Connecting Surplus Food with People Who Need It.

FoodBridge is a web-based food donation platform built with Python and Streamlit that connects food donors with NGOs and recipient organizations.

The platform helps reduce food waste by allowing food providers and individuals to share surplus food with organizations that can distribute it to people in need.

Our goal is simple: **Reduce Food Waste. Share Food. Make a Difference.**

---

## 🌟 Project Overview

FoodBridge provides a centralized platform where donors can publish surplus food donations and NGOs can discover, request, and collect available food.

The application provides role-based dashboards, donation management, request tracking, and secure communication between donors and NGOs after a donation request is accepted.

---

## ✨ Key Features

- 🔐 **Authentication:** Secure email and password registration and login.
- 👥 **Role-Based Access:** Separate dashboards for Food Providers, Individual Donors, NGOs, and Admin.
- 🍱 **Donation Management:** Create, edit, and manage food donation listings.
- 🔎 **Donation Discovery:** Browse, search, and filter available donations.
- 📩 **Request Management:** NGOs can request available food donations.
- 🔄 **Donation Tracking:** Track donation status from availability to completion.
- 📞 **Secure Communication:** Contact details become accessible to the relevant donor and NGO only after acceptance.
- 🗄️ **Database Integration:** Supabase authentication and PostgreSQL database.
- 🛡️ **Data Security:** Row Level Security (RLS) policies for database access control.

---

## 🖥️ Application Screenshots

Screenshots below demonstrate the FoodBridge user interface.

### 1. Login Page
"C:\Users\User\Pictures\Screenshots\Screenshot 2026-12-19 232823.png"
### 2. Registration Page
<!-- Add your registration screenshot here -->
![Registration Page](screenshots/register.png)

### 3. Donor Dashboard
<!-- Add your donor dashboard screenshot here -->
![Donor Dashboard](screenshots/donor-dashboard.png)

### 4. Donation Listings
<!-- Add your donation listings screenshot here -->
![Donation Listings](screenshots/donations.png)

### 5. NGO Dashboard
<!-- Add your NGO dashboard screenshot here -->
![NGO Dashboard](screenshots/ngo-dashboard.png)

### 6. Donation Request Management
<!-- Add your request management screenshot here -->
![Request Management](screenshots/requests.png)

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Web application interface |
| Supabase Auth | User authentication |
| PostgreSQL | Database management |
| Supabase RLS | Database access security |
| Git & GitHub | Version control |

---

## 👥 User Roles

| Role | Responsibilities |
|---|---|
| Food Provider | Publish and manage food donations. |
| Individual Donor | Share personal surplus food donations. |
| NGO | Browse donations and request available food. |
| Admin | Admin role exists in the data model; management interface is outside the current scope. |

---

## 🔄 Donation Workflow

FoodBridge follows a structured donation lifecycle:

```text
Available
    ↓
Requested
    ↓
Accepted
    ↓
Completed
```

**Additional actions:**
- Donors can reject requests, returning the donation to Available.
- Eligible donations can be cancelled.
- Donors can edit available donation listings.
- Contact details are accessible only after acceptance.

---

## 📁 Project Structure

```text
FoodBridge/
│
├── app.py
│
├── authentication/
│   ├── auth.py
│   └── user_management.py
│
├── database/
│   ├── connection.py
│   └── schema.sql
│
├── donations/
│   ├── service.py
│   └── views.py
│
├── utils/
│   └── validators.py
│
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation & Setup

Follow these steps to run FoodBridge locally.

### Prerequisites

- Python 3.10 or later
- Git
- Supabase account
- Internet connection

### Step 1: Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

```bash
cd FoodBridge
```

### Step 2: Create a Virtual Environment

**Windows:**

```bash
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure Supabase

Create a `.streamlit/secrets.toml` file and add your Supabase credentials:

```toml
SUPABASE_URL = "your-supabase-project-url"
SUPABASE_KEY = "your-supabase-key"
```

Use the appropriate Supabase key expected by your application.

### Step 5: Configure Database

Open your Supabase SQL Editor and execute:

```text
database/schema.sql
```

Apply any additional migrations or database functions required by the current application version.

### Step 6: Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

Usually:

```text
http://localhost:8501
```

---

## ☁️ Deployment

FoodBridge can be deployed using Streamlit Community Cloud.

1. Push your project to GitHub.
2. Open Streamlit Community Cloud.
3. Connect your GitHub account.
4. Select the FoodBridge repository.
5. Choose `app.py` as the main application file.
6. Add your Supabase credentials under App Settings → Secrets.
7. Deploy the application.

Once deployment is successful, Streamlit provides a public application URL.

---

## 🔒 Security

FoodBridge follows important security practices:

- Password-based authentication through Supabase Auth.
- Role-based access control.
- PostgreSQL Row Level Security (RLS).
- Ownership checks for donation operations.
- Accepted-only access to donor and NGO contact details.
- API credentials stored in Streamlit secrets.

**Important:** Never upload `.env`, `.streamlit/secrets.toml`, or private API credentials to GitHub.

---

## 🚀 Future Improvements

Potential future enhancements include:

- AI-powered food donation recommendations.
- Automated NGO and donor matching.
- Email notifications for donation requests.
- Donation analytics and reporting.
- Location-based donation discovery.
- Food donation impact statistics.

These are proposed improvements, not necessarily implemented features.

---

## 🎯 Project Objective

FoodBridge aims to create a meaningful connection between food donors and organizations working to support people in need.

By making surplus food easier to discover and distribute, the platform promotes food sustainability and community support.

**Together, we can reduce food waste and make surplus food count.**

---

## 👩‍💻 Development

Built with Python, Streamlit, and Supabase.

**Project:** FoodBridge  
**Category:** Web Application / Social Impact  
**Repository:** https://github.com/duazahra-div/FoodBridge
---
