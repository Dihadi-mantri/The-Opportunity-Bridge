# The Opportunity Bridge

**The Opportunity Bridge** is a full-stack crowdfunding platform designed to connect individuals seeking financial assistance (Seekers) with compassionate contributors (Donors). Unlike generic fundraising sites, this platform emphasizes **trust and verification**, incorporating a strict admin-approval workflow to ensure campaign legitimacy.

## 🚀 About the Project
Built as a robust web application, this project demonstrates a complete user lifecycle—from secure authentication to complex role-based data management. It solves the problem of "trust" in online donations by introducing an Admin intermediary who acts as a validator, creating a safe ecosystem for altruism.

## ✨ Key Features
- **Role-Based Access Control (RBAC)**: Distinct workflows for three user types:
  - **Seekers**: Draft campaigns with financial goals and categories.
  - **Admins**: Review a private "Verification Queue" to approve or reject campaigns.
  - **Donors**: Browse only *verified* active campaigns and contribute funds in real-time.
- **Secure Authentication**: password hashing implementation using `werkzeug.security`.
- **State Management**: Campaigns transition through a defined lifecycle (`Pending` → `Active` → `Funded`).
- **Modern UI/UX**: Designed with **Tailwind CSS**, featuring a glassmorphism aesthetic, responsive layouts, and interactive feedback (flash messages).

## 🛠️ Tech Stack
- **Backend**: Python, Flask (Microframework)
- **Database**: SQLite with SQLAlchemy ORM (Relational Data Models)
- **Frontend**: HTML5, Jinja2 Templating, Tailwind CSS (via CDN)
- **Testing**: `unittest` with in-memory database isolation

## ⚙️ Setup & Installation
1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/opportunity-bridge.git
   cd opportunity-bridge
   ```
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the application**:
   ```bash
   python app.py
   ```
4. **Access the App**:
   Open `http://localhost:5000` in your browser.

## 🔑 Admin Access (Demo)
Upon the first run, the system automatically initializes a default admin account:
- **Email**: `admin@opportunitybridge.com`
- **Password**: `admin123`

*Log in with these credentials to access the Admin verification queue.*
