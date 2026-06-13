# WeCareForYou Healthcare Application — Project Plan

**Project:** WeCareForYou — Patient management, appointment booking, consultations, and role-based dashboards  
**Source:** Case study PDF requirements  
**Start date:** June 12, 2026  
**Estimated duration:** 14 days (solo) · 7 days (team of 2–3)

---

## 1. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Angular, Bootstrap, TypeScript |
| Backend | Python 3.12, Flask REST API |
| Database | MySQL 8.x |
| Authentication | JWT (Flask-JWT-Extended) |
| Version control | Git + GitHub / GitLab |
| Deployment (target) | Flask + Gunicorn + Nginx · Angular static build · MySQL server |

---

## 2. Project Goals (from PDF)

1. **Efficient appointment booking** — patients schedule online, reduce wait times  
2. **Electronic medical records** — consultations, prescriptions, and tests stored centrally  
3. **Role-based workflows** — patient, doctor, and admin each get a dedicated dashboard  
4. **Administrative automation** — admin manages doctors, patients, and appointments  
5. **Responsive UI** — Bootstrap layout for desktop, tablet, and mobile  

---

## 3. Repository Structure

```
WeCareForYou Health Care MEAN/
├── PROJECT_PLAN.md          ← this document
├── database/
│   ├── schema.sql           ← MySQL DDL (7 tables)
│   └── seed.sql             ← optional reference data
├── backend/
│   ├── app/
│   │   ├── __init__.py      ← app factory
│   │   ├── config.py
│   │   ├── extensions.py
│   │   ├── models/          ← SQLAlchemy models
│   │   ├── routes/          ← auth, dashboards, (future CRUD)
│   │   └── utils/           ← JWT role decorators
│   ├── logs/                ← (planned) application logs
│   ├── requirements.txt
│   ├── .env.example
│   ├── run.py
│   └── seed.py              ← default admin account
├── frontend/                ← (planned) Angular app
│   ├── src/app/
│   │   ├── components/      ← login, register, patient, doctor, admin
│   │   ├── services/        ← auth, appointments, doctors
│   │   ├── guards/          ← AdminGuard, DoctorGuard, PatientGuard
│   │   ├── models/
│   │   └── shared/
│   └── assets/
└── docs/                    ← (planned) API docs, ER diagram, setup guide
```

---

## 4. Phase Plan & Status

### Phase 1 — Requirement Analysis & Planning (Day 1)

| Module | Features |
|---|---|
| **Patient** | Register, login/logout, book/reschedule appointments, view doctors, upcoming appointments, completed consultations, prescriptions |
| **Doctor** | Login, view schedule, accept/reject appointments, record consultation, add prescriptions, recommend tests, view completed visits |
| **Admin** | Login, CRUD doctors, CRUD patients, manage/reschedule appointments |
| **System** | JWT role auth, appointment lifecycle, medical records, error logging, responsive UI |

**Deliverables:** Requirements checklist, project plan, folder structure  
**Status:** ✅ Complete

---

### Phase 2 — Database Design (Day 2)

#### Entity Relationship Overview

```mermaid
erDiagram
    users ||--o| patients : "has profile"
    users ||--o| doctors : "has profile"
    patients ||--o{ appointments : "books"
    doctors ||--o{ appointments : "handles"
    appointments ||--o| consultations : "completes into"
    consultations ||--o{ prescriptions : "includes"
    consultations ||--o{ medical_tests : "includes"
```

#### Tables

| Table | Key columns | Notes |
|---|---|---|
| `users` | id, email, password_hash, role (admin/doctor/patient) | Central auth |
| `patients` | user_id (FK), full_name, dob, gender, mobile, medical_history | 1:1 with user |
| `doctors` | user_id (FK), full_name, specialty, experience, qualification, designation | 1:1 with user |
| `appointments` | patient_id, doctor_id, date, time, symptoms, visit_nature, status | pending → confirmed → completed / cancelled / rejected |
| `consultations` | appointment_id (unique), symptoms, examination, treatment_plan, diagnosis | One per completed appointment |
| `prescriptions` | consultation_id, medicine_name, dosage (0-0-1), timing (AF/BF) | Multiple per consultation |
| `medical_tests` | consultation_id, test_name, status, result | Multiple per consultation |

**Deliverables:** `database/schema.sql`, SQLAlchemy models  
**Status:** ✅ Complete

---

### Phase 3 — Backend Development (Days 3–5)

#### 3a. Foundation (Days 3–4) — **IN PROGRESS**

| Task | Endpoint / artifact | Status |
|---|---|---|
| App factory + config | `backend/app/__init__.py` | ✅ Done |
| JWT register / login / logout / me | `POST/GET /api/auth/*` | ✅ Done |
| Role decorator | `@role_required("admin")` etc. | ✅ Done |
| Dashboard stubs with real counts | `/api/admin|doctor|patient/dashboard` | ✅ Done |
| Admin seed script | `python seed.py` | ✅ Done |
| Logging to `logs/` | Rotating file handler | ⬜ Pending |
| Error middleware | User-readable JSON errors | ✅ Partial |

#### 3b. Patient APIs (Day 4)

| Method | Route | Description | Status |
|---|---|---|---|
| GET | `/api/doctors` | List/search doctors by specialty | ⬜ Pending |
| GET | `/api/doctors/:id` | Doctor profile | ⬜ Pending |
| POST | `/api/appointments` | Book appointment | ⬜ Pending |
| GET | `/api/appointments/upcoming` | Patient upcoming list | ⬜ Pending |
| PUT | `/api/appointments/:id/reschedule` | Reschedule | ⬜ Pending |
| GET | `/api/consultations/completed` | Completed visits + prescriptions | ⬜ Pending |

#### 3c. Doctor APIs (Day 5)

| Method | Route | Description | Status |
|---|---|---|---|
| GET | `/api/doctor/appointments` | Full schedule (upcoming + completed) | ⬜ Pending |
| PUT | `/api/appointments/:id/approve` | Confirm appointment | ⬜ Pending |
| PUT | `/api/appointments/:id/reject` | Reject appointment | ⬜ Pending |
| POST | `/api/consultations` | Record consultation for appointment | ⬜ Pending |
| POST | `/api/prescriptions` | Add medicine to consultation | ⬜ Pending |
| POST | `/api/medical-tests` | Recommend test | ⬜ Pending |

#### 3d. Admin APIs (Day 5)

| Method | Route | Description | Status |
|---|---|---|---|
| POST | `/api/admin/doctors` | Add doctor (+ user account) | ⬜ Pending |
| PUT | `/api/admin/doctors/:id` | Update doctor | ⬜ Pending |
| DELETE | `/api/admin/doctors/:id` | Delete doctor | ⬜ Pending |
| POST | `/api/admin/patients` | Add patient | ⬜ Pending |
| PUT | `/api/admin/patients/:id` | Update patient | ⬜ Pending |
| DELETE | `/api/admin/patients/:id` | Delete patient | ⬜ Pending |
| GET | `/api/admin/appointments` | All appointments | ⬜ Pending |
| PUT | `/api/admin/appointments/:id` | Reschedule / cancel | ⬜ Pending |

**Deliverables:** Full REST API, Postman collection, `requirements.txt`  
**Status:** 🟡 ~35% complete (auth + schema + dashboard stubs)

---

### Phase 4 — Angular Frontend (Days 6–10)

#### App structure

| Area | Components | Status |
|---|---|---|
| Auth | Login, Register (validation, password strength) | ⬜ Pending |
| Guards | AdminGuard, DoctorGuard, PatientGuard | ⬜ Pending |
| Services | AuthService, DoctorService, AppointmentService | ⬜ Pending |
| Patient | Book appointment, upcoming table, completed consultations | ⬜ Pending |
| Doctor | Upcoming (green highlight), accept/reject, consultation form | ⬜ Pending |
| Admin | Doctor CRUD, patient CRUD, appointment management | ⬜ Pending |
| Shared | Navbar, error toast, loading spinner, Bootstrap theme | ⬜ Pending |

#### Page requirements (PDF)

**Login:** email, password, validation, user-readable errors  
**Register:** name, email, password, confirm password, strength indicator → redirect to login  
**Patient dashboard:** book form (name, DOB, gender, mobile, symptoms, visit nature, date/time), doctor search by specialty, upcoming table with reschedule, completed table with diagnosis/prescription  
**Doctor dashboard:** upcoming table (patient, contact, symptoms — green row), accept/reject, consultation form (symptoms, exam, treatment, tests, prescription), completed table  
**Admin dashboard:** doctor CRUD form (name, specialty, experience, qualification, designation), patient CRUD, appointment list with reschedule/cancel  

**Deliverables:** Angular app wired to Flask API, responsive Bootstrap UI  
**Status:** ⬜ Not started

---

### Phase 5 — Security & Authentication (Day 11)

| Item | Approach | Status |
|---|---|---|
| JWT roles | admin, doctor, patient in token claims | ✅ Done |
| Route guards | Angular guards per role | ⬜ Pending |
| Password hashing | Werkzeug bcrypt/scrypt | ✅ Done |
| Password policy | Min 8 chars + strength UI | ✅ Backend · ⬜ Frontend |
| CORS | Restrict to Angular dev origin | ✅ Done |
| HTTPS | Production only | ⬜ Deployment phase |

**Status:** 🟡 Backend done · Frontend guards pending

---

### Phase 6 — Testing (Days 12–13)

| Type | Scope | Status |
|---|---|---|
| Backend API | Postman / pytest for auth, CRUD, roles | ⬜ Pending |
| Database | FK integrity, cascade deletes | ⬜ Pending |
| Frontend | Form validation, routing, responsiveness | ⬜ Pending |
| Integration | Angular → Flask → MySQL end-to-end flows | ⬜ Pending |

**Test scenarios (priority):**
1. Patient registers → books appointment → doctor accepts → consultation + prescription saved  
2. Admin adds doctor → doctor logs in → sees appointment  
3. Unauthorized role receives 403 on protected routes  
4. Invalid login shows readable error (not stack trace)

---

### Phase 7 — Deployment (Day 14)

| Component | Target | Status |
|---|---|---|
| Backend | Gunicorn + Nginx reverse proxy | ⬜ Pending |
| Frontend | `ng build` → Netlify / Vercel / AWS S3 | ⬜ Pending |
| Database | Managed MySQL or Docker MySQL | ⬜ Pending |
| Environment | `.env` secrets, CORS production origins | ⬜ Pending |

---

## 5. Suggested Timeline

| Week | Focus | Outcome |
|---|---|---|
| **Week 1** | Database + Flask APIs + JWT auth | Backend fully functional |
| **Week 2** | Angular UI + testing + deployment | Demo-ready application |

| Day | Milestone |
|---|---|
| 1 | Requirements + project plan |
| 2 | MySQL schema + models |
| 3–4 | Auth + patient APIs |
| 5 | Doctor + admin APIs |
| 6–7 | Angular auth pages + guards |
| 8–9 | Patient + doctor dashboards |
| 10 | Admin dashboard |
| 11 | Security hardening |
| 12–13 | Testing |
| 14 | Deployment + documentation |

---

## 6. Deliverables Checklist

### Frontend
- [ ] Angular application
- [ ] Bootstrap responsive UI
- [ ] Role-based dashboards (patient, doctor, admin)

### Backend
- [x] Flask REST API skeleton
- [x] JWT authentication (register / login / logout)
- [ ] Full CRUD APIs for all modules
- [ ] Logging system

### Database
- [x] MySQL schema (7 tables)
- [x] Foreign-key relationships

### Documentation
- [x] Project plan (this file)
- [ ] API documentation (Postman / Swagger)
- [ ] ER diagram (export from schema)
- [ ] Setup guide (local dev)
- [ ] User manual (role workflows)

---

## 7. Immediate Next Steps (Build Order)

Work proceeds in this order so each layer has real data to connect to:

```
1. ✅ MySQL schema + SQLAlchemy models
2. ✅ Flask auth (register / login / logout / JWT / role checks)
3. 🔄 Remaining Flask APIs (patient → doctor → admin)
4. ⬜ Angular scaffold + auth pages
5. ⬜ Role dashboards (patient → doctor → admin)
6. ⬜ Testing + deployment
```

### Step 3 detail — next backend tasks (recommended order)

1. `GET /api/doctors` — enables patient doctor search  
2. `POST /api/appointments` — core booking flow  
3. Doctor approve/reject + consultation/prescription/test endpoints  
4. Admin CRUD for doctors, patients, appointments  

---

## 8. Local Setup (Quick Reference)

```powershell
# 1. Database
mysql -u root -p < database/schema.sql

# 2. Backend
cd backend
copy .env.example .env
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
.\venv\Scripts\python seed.py
.\venv\Scripts\python run.py

# 3. Frontend (when ready)
cd frontend
npm install
ng serve
```

**Default admin:** `admin@wecareforyou.com` / `Admin@123`  
**API base:** `http://localhost:5000/api`  
**Angular dev:** `http://localhost:4200`

---

## 9. Risk & Assumptions

| Risk | Mitigation |
|---|---|
| MySQL not installed locally | Use Docker MySQL or XAMPP; document connection string |
| Medicine/test master lists in PDF Excel | Seed reference tables or hardcode dropdowns in Phase 4 |
| JWT logout is stateless | Client removes token; optional token blocklist later |
| Single developer timeline slip | Prioritize patient booking + doctor consultation path first |

---

*Last updated: June 12, 2026 — Phase 2 complete, Phase 3 auth foundation complete.*
