# VendorBridge - Procurement & Vendor Management ERP

**Odoo Hackathon 2026 Submission** | Built for VendorBridge Challenge

> Clean Architecture • Role-Based Workflows • Intuitive Odoo-style UI/UX

---

## 📌 Project Structure (For GitHub & VS Code)

```
VendorBridge/
├── backend/                    # ← Backend + Database + API
│   └── app.py                  # Main Flask application (all routes, logic, DB)
├── frontend/                   # ← Frontend (UI)
│   ├── templates/              # Jinja2 HTML templates
│   └── static/                 # CSS + JavaScript
├── database/                   # ← Database
│   └── schema.sql              # Database schema (for reference)
├── docs/
│   └── SUBMISSION_NOTES.md
├── .gitignore
├── requirements.txt
└── README.md
```

> **Note**: For simplicity and easy running, the full backend (Flask + SQLite + all APIs) is in `app.py`. This is standard and recommended for hackathon submissions.

---

## 🚀 Vision & Problem Statement Coverage
VendorBridge is a complete Procurement & Vendor Management ERP that covers **all requirements** from the problem statement:

- Register & manage vendors
- Create RFQs
- Receive & compare vendor quotations
- Approval workflow
- Generate Purchase Orders & Invoices
- Print + Email invoices
- Full activity tracking & analytics

**Complete Basic Workflow supported end-to-end.**

---

## 🛠 Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| **Backend** | Python Flask                        |
| **Database**| SQLite (auto-created)               |
| **Frontend**| Jinja2 + Tailwind CSS (CDN) + JS    |
| **API**     | REST-style routes inside `app.py`   |

---

## ▶️ How to Run in VS Code (Recommended)

1. **Open the folder** in VS Code:
   ```bash
   code /home/workdir/artifacts/vendorbridge
   ```

2. **Create virtual environment** (in terminal):
   ```bash
   python -m venv venv
   source venv/bin/activate          # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   python app.py
   ```

5. Open browser: **http://127.0.0.1:5000**

---

## 👥 Demo Login Credentials

| Role                    | Email                          | Password    |
|-------------------------|--------------------------------|-------------|
| Admin                   | admin@vendorbridge.com         | admin123    |
| Procurement Officer     | officer@vendorbridge.com       | officer123  |
| Manager / Approver      | manager@vendorbridge.com       | manager123  |
| Vendor                  | vendor1@acme.com               | vendor123   |

---

## 📁 Code Organization

### Backend + API + Database
- **File**: `app.py`
- Contains:
  - All Flask routes (API endpoints)
  - SQLite database initialization & seeding
  - Role-based access control
  - Business logic for RFQ, Quotation, Approval, PO, Invoice flow

### Frontend
- Location: `templates/` and `static/`
- Built with Tailwind CSS + responsive Odoo-style design
- Includes modals, notifications, search, filters

### Database
- Auto-created when first run (`instance/vendorbridge.db`)
- Tables: `users`, `vendors`, `rfqs`, `quotations`, `purchase_orders`, `invoices`, `approvals`, `activity_logs`

---

## ✅ Features Implemented (As per PDF)

All features from Login to Reports + complete Basic Workflow are implemented.

(Refer to previous conversation for detailed checklist)

---

## 📤 GitHub Submission Tips (Odoo Hackathon)

1. Push this folder as a new repository.
2. Add a good `README.md` (already done).
3. Record a **2-3 minute demo video** showing the full workflow.
4. In your submission form, mention:
   - Tech Stack: Flask + SQLite + Tailwind
   - All 10 features + Basic Workflow covered
   - Clean role-based architecture

---

## 📞 Need Help?

- Want me to generate a **submission summary PDF**?
- Want a **demo script** for judges?
- Want to add any last feature?

Just ask! Good luck with the Odoo Hackathon! 🎉
```

I have updated the README. Now, let's add a `.gitignore` file.

## ✨ Key Features Implemented
- **Authentication & Role-based Access**: Login/Signup for Procurement Officer, Vendor, Manager/Approver, Admin
- **Dashboard**: Real-time stats, pending approvals, active RFQs, quick actions
- **Vendor Management**: Full CRUD, search/filter, status tracking, GST details
- **RFQ Management**: Create RFQs with deadlines, quantities, assign vendors
- **Quotation System**: Vendors submit/edit quotations; side-by-side comparison with highlighting
- **Approval Workflow**: Managers approve/reject with remarks; status tracking
- **Purchase Orders & Invoices**: Auto PO generation, Invoice creation with tax calc, Print (browser), Email simulation + Activity logging
- **Activity Logs & Notifications**: Full audit trail
- **Reports & Analytics**: Vendor performance, spending trends, exportable tables (CSV/Print)
- **Clean Odoo-like UI/UX**: Purple accents, responsive sidebar nav, modals, tables, cards, intuitive workflows

## 🛠 Tech Stack
- **Backend**: Python Flask + SQLite (built-in, no extra DB server needed)
- **Frontend**: Jinja2 Templates + Tailwind CSS (CDN) + Vanilla JS (modals, fetch API, dynamic updates)
- **Database**: SQLite (persistent across runs, auto-seeded with demo data)
- **PDF/Print**: Browser native print-to-PDF (no extra deps for core demo)
- **Email**: Simulated (with activity log) - easy to integrate real SMTP/Flask-Mail later

## 📦 Quick Start (Local Development)

1. **Clone / Download** this folder

2. **Create virtual environment & install**:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Run the app**:
   ```bash
   python app.py
   ```
   Open http://127.0.0.1:5000

4. **Demo Login Credentials** (auto-created on first run):
   - **Admin**: admin@vendorbridge.com / admin123 (full access)
   - **Procurement Officer**: officer@vendorbridge.com / officer123
   - **Manager/Approver**: manager@vendorbridge.com / manager123
   - **Vendor (Acme Corp)**: vendor1@acme.com / vendor123
   - **Vendor (TechSupply)**: vendor2@techsupply.com / vendor123

## 🔄 Core Workflow Demo
1. Login as **Procurement Officer** → Create new RFQ
2. Login as **Vendor** → Submit quotation for the RFQ
3. Login as **Procurement Officer** → Compare quotations
4. Login as **Manager** → Approve the best quotation
5. Login as **Procurement Officer** → Generate PO → Generate Invoice → Print / "Email"
6. Check **Dashboard** & **Activity Logs** for updates
7. Explore **Reports**

## 📁 Project Structure
```
vendorbridge/
├── app.py                 # Main Flask application (all routes, DB logic, auth)
├── requirements.txt
├── README.md
├── static/
│   ├── css/style.css      # Custom styles (Odoo-inspired)
│   └── js/main.js         # Reusable JS (modals, notifications, filters)
└── templates/
    ├── base.html          # Master layout (sidebar + navbar + flash messages)
    ├── login.html
    ├── dashboard.html
    ├── vendors.html
    ├── rfqs.html
    ├── quotations.html
    ├── approvals.html
    ├── purchase_orders.html
    └── reports.html
```

## 🔐 Security Notes (for Hackathon)
- Passwords stored in plain text for demo simplicity (use `werkzeug.security` in production)
- Session-based auth with Flask sessions
- Role checks on every protected route
- In real deployment: Add CSRF, password hashing, rate limiting, HTTPS

## 🚀 Hackathon Tips & Possible Extensions
- **Real-time**: Add Flask-SocketIO for live notifications
- **Advanced PDF**: Integrate ReportLab or WeasyPrint for branded invoice PDFs
- **Email**: Integrate Flask-Mail or SendGrid
- **File Uploads**: Add for RFQ attachments (Flask-Uploads or cloud storage)
- **Search**: Add full-text search with SQLite FTS or Elasticsearch
- **Mobile**: PWA support or separate React Native frontend
- **Deployment**: Easy on Render.com / Railway / Vercel (with gunicorn)
- **Testing**: Add pytest for routes

## 📸 Screenshots / Demo
Run locally to see the beautiful Odoo-inspired interface with purple theme, clean tables, and smooth interactions.

## 👥 Team & Credits
Built for VendorBridge Hackathon Challenge. Clean architecture, reusable modules, secure workflows, intuitive UI/UX.

**Ready to impress judges with a working end-to-end procurement ERP!**

Happy Hacking! 🎉
