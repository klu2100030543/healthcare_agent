# Agentic Volunteer Coordinator - Backend

FastAPI + GraphQL + MongoDB backend for coordinating volunteers at medical camps.

## Tech Stack

- **Python 3.11+**
- **FastAPI** - Web framework
- **Strawberry GraphQL** - GraphQL implementation
- **MongoDB** - Database (accessed via Motor async driver)
- **Celery** - Distributed task queue for background processing
- **Redis** - Message broker and result backend for Celery
- **OR-Tools** - Integer Linear Programming for assignment optimization
- **NumPy + SciPy** - Poisson-based demand forecasting
- **Pydantic** - Data validation and models

## Endpoint Checklist

### REST Endpoints

- [x] `GET /health` - Health check endpoint
- [x] `POST /auth/login` - User login (email + password)
- [x] `GET /auth/me` - Get current authenticated user info
- [x] `POST /twilio/webhook` - Twilio SMS/WhatsApp webhook handler (inbound)
- [x] `POST /notify/whatsapp` - Send outbound WhatsApp message

### GraphQL Queries

- [x] `camps` - Get all camps
- [x] `camp(id: String!)` - Get camp by ID
- [x] `volunteers` - Get all volunteers
- [x] `assignments(campId: String!)` - Get assignments for a camp
- [x] `campActivity(campId: String!)` - Get activity logs for a camp

### GraphQL Mutations

- [x] `createVolunteer(input: VolunteerInput!)` - Create a volunteer
- [x] `createCamp(input: CampInput!)` - Create a camp
- [x] `runForecast(campId: String!)` - Run demand forecast
- [x] `runPlan(campId: String!)` - Plan assignments
- [x] `markAssignmentStatus(assignmentId: String!, status: String!)` - Update assignment status
- [x] `replanCamp(campId: String!)` - Replan assignments
- [x] `sendWhatsApp(to: String!, message: String!)` - Send outbound WhatsApp message

## Setup

### Prerequisites

- Python 3.11 or higher
- MongoDB running locally (default: `mongodb://localhost:27017`)
- Redis running locally (default: `redis://localhost:6379/0`)

### Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

3. Set environment variables (optional):
```bash
# Create .env file or export
export MONGO_URI="mongodb://localhost:27017/agentic_volunteer"
export JWT_SECRET_KEY="your-secret-key-change-in-production"
export ACCESS_TOKEN_EXPIRE_MINUTES=60
export REDIS_URL="redis://localhost:6379/0"

# Twilio SMS (optional - only needed for SMS notifications)
export TWILIO_ACCOUNT_SID="your-account-sid"
export TWILIO_AUTH_TOKEN="your-auth-token"
export TWILIO_PHONE_NUMBER="+1234567890"
```

### CSV Data Seeding

The system can be seeded with historical data from CSV files.

#### CSV Files Location

Place your CSV files in the `backend/data/` directory:

- `volunteers.csv` - Volunteer information
- `camps.csv` - Camp details
- `camp_requirements.csv` - Camp requirements (role, slot, count)
- `role_demand_history.csv` - Historical demand data (used for forecasting)
- `assignments_history.csv` - Historical assignment records
- `patient_history.csv` - Historical patient counts

#### Running the Seed Script

```bash
cd backend
python seed_from_csv.py
```

This will:
1. Connect to MongoDB using the same connection settings as the app
2. Read all CSV files from `backend/data/`
3. Clear existing collections (dev mode) and insert new data
4. Map CSV columns to MongoDB document structure

#### Collections Seeded

- **volunteers**: Volunteer profiles with skills and availability
- **camps**: Camp information with requirements
- **role_demand_history**: Historical demand data (used by forecasting)
- **assignments_history**: Past assignment records
- **patient_history**: Historical patient counts

**Note**: The seed script clears collections before inserting (dev mode). For production, modify the script to use upsert operations instead.

### Authentication Setup

The backend uses JWT-based authentication. Before using the API, you need to create an admin user in MongoDB.

#### Option 1: Using Python script (recommended)

Create a file `seed_admin.py` in the `backend` directory:

```python
import asyncio
from app.database import connect_to_mongo, close_mongo_connection
from app.auth import hash_password
from app.database import get_collection

async def create_admin():
    await connect_to_mongo()
    users_collection = get_collection("users")
    
    email = "admin@example.com"
    password = "admin123"  # Change this!
    
    # Check if user already exists
    existing = await users_collection.find_one({"email": email})
    if existing:
        print(f"User {email} already exists")
        await close_mongo_connection()
        return
    
    # Create admin user
    user_doc = {
        "email": email,
        "password_hash": hash_password(password),
        "role": "admin"
    }
    result = await users_collection.insert_one(user_doc)
    print(f"Created admin user: {email} (ID: {result.inserted_id})")
    
    await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(create_admin())
```

Run it:
```bash
cd backend
python seed_admin.py
```

#### Option 2: Using MongoDB Compass or mongosh

1. Connect to your MongoDB database
2. Navigate to the `agentic_volunteer` database
3. Create a new collection called `users` (if it doesn't exist)
4. Insert a document:
```javascript
{
  "email": "admin@example.com",
  "password_hash": "<hashed_password>",  // Use Python to hash: from app.auth import hash_password; hash_password("your_password")
  "role": "admin"
}
```

**Note:** To generate a password hash, you can use Python:
```python
from app.auth import hash_password
print(hash_password("your_password"))
```

### Running the Server

**🧠 Agentic Loop Automation Enabled**

The system runs autonomously with scheduled tasks:
- **Forecast → Plan → Notify → Confirm/Cancel → Auto-Replan → Remind → Final Roster**

#### Step 1: Start Redis

```bash
# On Windows (if installed via installer, Redis should start automatically)
# Or download Redis for Windows and run:
redis-server

# On Linux/Mac:
redis-server
```

#### Step 2: Start Celery Worker

```bash
cd backend
celery -A app.celery_worker.celery_app worker --loglevel=info
```

#### Step 3: Start Celery Beat (Scheduler)

In a **separate terminal**:

```bash
cd backend
celery -A app.celery_worker.celery_app beat --loglevel=info
```

#### Step 4: Start FastAPI Server

In a **third terminal**:

```bash
cd backend
uvicorn app.main:app --reload
```

The API will be available at:
- **GraphQL Playground**: http://localhost:8000/graphql
- **Health Check**: http://localhost:8000/health
- **API Docs**: http://localhost:8000/docs

#### Running the Demo

To see the complete automation loop in action:

```bash
cd backend
python demo_agent_run.py
```

This will:
1. Create dummy volunteers and a camp
2. Run forecast via Celery
3. Run planning via Celery
4. Simulate cancellation → auto-replan
5. Demonstrate scheduled automation
6. Show final state

## Project Structure

```
backend/
  app/
    __init__.py
    main.py                # FastAPI entrypoint
    config.py              # Configuration settings
    database.py            # MongoDB connection
    models.py              # Pydantic models
    forecast.py            # Poisson forecast logic
    planner.py             # OR-Tools ILP planner
    replan.py              # Replanning helpers
    graphql_schema.py      # Strawberry GraphQL schema
    activity.py            # Activity log helpers
    auth.py                # Authentication utilities (JWT, password hashing)
    auth_router.py         # Authentication REST endpoints
    notifications.py       # Twilio SMS notification helpers
    twilio_webhook.py      # Twilio webhook handler
    utils.py               # Shared utility functions
  requirements.txt
  README_BACKEND.md
```

## Data Model

### Collections

- **volunteers**: Volunteer information with skills and availability
- **camps**: Camp details with requirements
- **assignments**: Volunteer-to-role/slot assignments
- **activity_logs**: Agent activity tracking

## GraphQL API

### Queries

- `camps` - Get all camps
- `camp(id: String!)` - Get camp by ID
- `volunteers` - Get all volunteers
- `assignments(campId: String!)` - Get assignments for a camp
- `campActivity(campId: String!)` - Get activity logs for a camp

### Mutations

- `createVolunteer(input: VolunteerInput!)` - Create a volunteer
- `createCamp(input: CampInput!)` - Create a camp
- `runForecast(campId: String!)` - Run demand forecast
- `runPlan(campId: String!)` - Plan assignments
- `markAssignmentStatus(assignmentId: String!, status: String!)` - Update assignment status
- `replanCamp(campId: String!)` - Replan assignments

## Example GraphQL Query

```graphql
query {
  camps {
    id
    name
    location
    requirements {
      role
      count
      slot
    }
  }
}
```

## Example GraphQL Mutation

```graphql
mutation {
  createCamp(input: {
    name: "Health Camp 2024"
    location: "City Center"
    start: "2024-06-01T09:00:00Z"
    end: "2024-06-01T17:00:00Z"
    requirements: [
      { role: "doctor", count: 2, slot: "morning" }
      { role: "nurse", count: 4, slot: "morning" }
    ]
  }) {
    id
    name
  }
}
```

## Endpoint Logic Summary

### REST Endpoints

- **`GET /health`**:
  - Simple health check that returns `{"status": "ok"}`
  - No database access, used for monitoring

- **`POST /auth/login`**:
  - Accepts email and password in request body
  - Looks up user in `users` collection by email
  - Verifies password using bcrypt
  - Returns JWT access token on success
  - Returns 401 with clear error message on failure

- **`GET /auth/me`**:
  - Protected endpoint requiring valid JWT token in Authorization header
  - Extracts user email from token, fetches user from `users` collection
  - Returns user info (id, email, role)

- **`POST /twilio/webhook`**:
  - Handles incoming SMS/WhatsApp from Twilio (form-encoded data)
  - Normalizes phone number and finds volunteer in `volunteers` collection
  - Finds volunteer's latest active assignment
  - Updates assignment status to "confirmed" or "cancelled" based on message content
  - On cancellation, triggers replanning for the camp (async, non-blocking)
  - Always returns valid TwiML XML response to Twilio

- **`POST /notify/whatsapp`**:
  - Sends outbound WhatsApp message via Twilio
  - Accepts JSON body with `phone` and `message` fields
  - Auto-formats phone number with "whatsapp:" prefix
  - Validates Twilio configuration (throws clear error if missing)
  - Returns message SID, status, delivery status, and timestamp
  - Logs message SID for tracking

### GraphQL Queries

- **`camps`**:
  - Reads all documents from `camps` collection
  - Returns list of all camps with their requirements

- **`camp(id)`**:
  - Validates ObjectId format
  - Reads camp from `camps` collection by ID
  - Returns camp or None if not found

- **`volunteers`**:
  - Reads all documents from `volunteers` collection
  - Returns list of all volunteers with skills and availability

- **`assignments(campId)`**:
  - Validates campId ObjectId format
  - Reads assignments from `assignments` collection filtered by camp_id
  - Returns list of assignments for the specified camp

- **`campActivity(campId)`**:
  - Validates campId ObjectId format
  - Reads activity logs from `activity_logs` collection filtered by camp_id
  - Returns logs ordered by timestamp descending

### GraphQL Mutations

- **`createVolunteer(input)`**:
  - Validates required fields (name, phone)
  - Validates no_show_rate is between 0 and 1
  - Inserts new document into `volunteers` collection
  - Returns created volunteer

- **`createCamp(input)`**:
  - Validates required fields (name, location, start, end)
  - Validates requirements (role, count, slot)
  - Inserts new document into `camps` collection
  - Logs activity to `activity_logs` collection
  - Returns created camp

- **`runForecast(campId)`**:
  - Validates campId and fetches camp from `camps` collection
  - Validates camp has requirements
  - Runs Poisson-based forecast using real historical data when available
  - **Data Source Priority**:
    1. Queries `role_demand_history` collection for matching role/slot combinations
    2. Falls back to simulated historical counts if no real data found
  - Computes lambda (mean) from historical counts and calculates percentiles
  - Logs activity to `activity_logs` collection
  - Returns forecast results (role, slot, mean, upper90, lower10)

- **`runPlan(campId)`**:
  - Validates campId and fetches camp from `camps` collection
  - Validates camp has requirements
  - Fetches volunteers and existing assignments
  - Runs OR-Tools ILP solver (with greedy fallback) to create optimal assignments
  - Persists new assignments to `assignments` collection
  - Fetches volunteer details for response
  - Logs activity to `activity_logs` collection
  - Returns list of created assignments with nested volunteer info

- **`markAssignmentStatus(assignmentId, status)`**:
  - Validates assignmentId ObjectId format
  - Validates status is one of: "assigned", "confirmed", "cancelled", "backup"
  - Updates assignment status in `assignments` collection
  - Fetches volunteer details for response
  - Logs activity to `activity_logs` collection
  - Returns updated assignment

- **`replanCamp(campId)`**:
  - Validates campId and fetches camp from `camps` collection
  - Validates camp has requirements
  - Fetches existing assignments and classifies by status
  - Preserves confirmed assignments, excludes cancelled volunteers
  - Deletes old non-confirmed assignments
  - Runs planner to fill remaining gaps with eligible volunteers
  - Persists new assignments to `assignments` collection
  - Fetches volunteer details for response
  - Logs activity to `activity_logs` collection
  - Returns list of NEW assignments created (not including confirmed ones)

- **`sendWhatsApp(to, message)`**:
  - Sends outbound WhatsApp message via Twilio
  - Auto-formats phone number with "whatsapp:" prefix if not present
  - Validates Twilio configuration before sending
  - Returns WhatsAppMessageResponse with sid, status, to, timestamp, delivered
  - Logs message SID for delivery tracking

## Automated Tasks & Scheduling

### Celery Beat Schedule

The system runs the following automated tasks:

1. **Daily Forecast** (Midnight UTC)
   - Runs forecast for all active camps
   - Task: `app.tasks.forecast_tasks.run_daily_forecast_all_camps`

2. **Auto-Replan Check** (Every 30 minutes)
   - Checks for camps with cancelled assignments
   - Triggers replanning automatically
   - Task: `app.tasks.planner_tasks.replan_if_needed`

3. **Upcoming Reminders** (Every hour)
   - Sends SMS reminders at T-24h, T-6h, T-1h before camp start
   - Task: `app.tasks.notification_tasks.send_upcoming_reminder_batch`

4. **Auto-Plan New Camps** (Every 15 minutes)
   - Automatically plans assignments for newly created camps
   - Task: `app.tasks.planner_tasks.auto_plan_new_camps`

### Event-Triggered Tasks

- **Camp Created** → Automatically schedules forecast + planning
- **Assignment Cancelled** (via SMS/webhook) → Triggers auto-replan
- **Planning Completed** → Sends SMS notifications to volunteers

### Task Monitoring

Monitor Celery tasks:
```bash
# View active tasks
celery -A app.celery_worker.celery_app inspect active

# View scheduled tasks
celery -A app.celery_worker.celery_app inspect scheduled

# View task statistics
celery -A app.celery_worker.celery_app inspect stats
```

## TODO

- [ ] Add unit tests
- [ ] Consider adding GraphQL authentication middleware
- [ ] Enhance phone number normalization with phonenumbers library

## Notes

- Currently local-only, no Docker
- Twilio integration is optional (configure via environment variables)
- Redis and Celery are required for automated tasks
- MongoDB collections use plain documents (no ODM)
- All database operations are async using Motor
- Activity logs are automatically created for forecast/plan/replan operations
- Celery tasks handle MongoDB connections automatically (connect/disconnect per task)
- Forecasting uses real historical data from `role_demand_history` when available, with simulation fallback

