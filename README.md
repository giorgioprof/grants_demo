# Grants Dashboard

Multi-tenant grants management system with GraphQL API and React frontend. Organizations can discover grants they're eligible for based on tag matching, submit feedback, and track application status.

## Features

- **Multi-tenant Architecture** - Organizations have isolated data access
- **Tag-based Eligibility** - Organizations only see grants with matching tags
- **GraphQL API** - Modern, efficient API with interactive playground
- **JWT Authentication** - Secure token-based authentication with timing attack protection
- **React Frontend** - Modern UI with Tailwind CSS
- **Grant Search** - Search grants by name with tag-based filtering
- **Comprehensive Testing** - 47 tests with 85% coverage (unit + E2E)

## Tag-Based Grant Eligibility

This system uses a tag-based matching algorithm to show relevant grants to organizations based on their areas of interest.

### How It Works

- **Grant Tags**: Each grant is tagged with areas of interest (e.g., "Education", "Healthcare", "Environment", "Technology")
- **Organization Tags**: Each organization has tags representing their focus areas and mission
- **Eligibility Rule**: Organizations can only see and interact with grants that share **at least one common tag**

### Example

- **Organization A** has tags: `["Education", "Technology"]`
- **Grant 1** has tags: `["Education", "Research"]` → ✅ **Visible** (matches on "Education")
- **Grant 2** has tags: `["Healthcare", "Environment"]` → ❌ **Not visible** (no matching tags)
- **Grant 3** has tags: `["Technology", "Innovation"]` → ✅ **Visible** (matches on "Technology")

This ensures organizations only see grant opportunities relevant to their mission and interests, reducing noise and improving the user experience.

### Search Functionality

The search feature respects tag matching rules. When you search for grants by name, you'll only see results from grants you're eligible for based on your organization's tags. This means:

- Search queries are automatically filtered by your organization's areas of interest
- You cannot find or access grants outside your eligibility scope
- Search results maintain data isolation and multi-tenancy security

## Quick Start

### Backend (GraphQL API)

#### Prerequisites
- Docker and Docker Compose
- (Optional) Python 3.12+ for local development

#### Start Services

1. Navigate to backend directory:
   ```bash
   cd backend
   ```

2. Create `.env` file (if not exists):
   ```bash
   ENV=local
   DATABASE_HOST=database
   DATABASE_USER=grants_user
   DATABASE_PASSWORD=grants_password
   DATABASE_DB=grants_db
   DEBUG=1
   JWT_SECRET_KEY=your-secret-key-here
   JWT_ALGORITHM=HS256
   JWT_EXPIRATION_MINUTES=30
   ```

3. Start services with Docker Compose:
   ```bash
   docker-compose -f docker/docker-compose.yml up --build
   ```

   The application will:
   - Wait for PostgreSQL to be healthy
   - Run database migrations
   - Initialize database with test data
   - Start the GraphQL API server

4. Access points:
   - **GraphQL Playground**: http://localhost:8081/graphql
   - **Health Check**: http://localhost:8081/health
   - **Admin Panel**: http://localhost:8081/admin

#### Test Users

All test users have the password: `pass`

| Username | Organization | Description |
|----------|--------------|-------------|
| org1_admin | Random Org 1 | First test organization |
| org2_admin | Random Org 2 | Second test organization |
| org3_admin | Random Org 3 | Third test organization |
| org4_admin | Random Org 4 | Fourth test organization |

### GraphQL API Usage

#### 1. Login to Get JWT Token

Open GraphQL Playground at http://localhost:8081/graphql and run:

```graphql
mutation Login {
  login(username: "org1_admin", password: "pass") {
    token
    organization {
      id
      name
      description
      adminUsername
    }
  }
}
```

Response:
```json
{
  "data": {
    "login": {
      "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "organization": {
        "id": 1,
        "name": "Tech Innovations Inc",
        "description": "Leading technology company",
        "adminUsername": "org1_admin"
      }
    }
  }
}
```

#### 2. Set Authorization Header

In GraphQL Playground, click "HTTP HEADERS" at the bottom and add:

```json
{
  "Authorization": "Bearer YOUR_TOKEN_HERE"
}
```

Replace `YOUR_TOKEN_HERE` with the token from the login response.

#### 3. Query Grant Opportunities

Get grants your organization is eligible for (based on matching tags):

```graphql
query GetGrantOpportunities {
  grantOpportunities(limit: 10) {
    grant {
      id
      name
      description
      tags {
        name
        color
      }
    }
  }
}
```

#### 4. Search Grant Opportunities

Search for grants by name (respects tag matching):

```graphql
query SearchGrants {
  searchGrantOpportunities(searchTerm: "education", limit: 10) {
    grant {
      id
      name
      description
      tags {
        name
        color
      }
    }
  }
}
```

**Note**: Search only returns grants that match your organization's tags.

#### 5. Submit Feedback on a Grant

Approve a grant (thumbs up):

```graphql
mutation SubmitFeedback {
  submitGrantFeedback(
    grantId: 1, 
    decision: "THUMB_UP", 
    comment: "Great opportunity for our organization!"
  ) {
    id
    decision
    comment
    status
  }
}
```

Reject a grant (thumbs down):

```graphql
mutation RejectGrant {
  submitGrantFeedback(
    grantId: 2, 
    decision: "THUMB_DOWN"
  ) {
    id
    decision
  }
}
```

#### 6. View Your Approved Grants

```graphql
query GetApprovedGrants {
  allGrantOpportunities(limit: 50) {
    grant {
      id
      name
      description
      tags {
        name
        color
      }
    }
    comment {
      decision
      comment
      status
      createdAt
    }
  }
}
```

#### 7. Update Grant Application Status

```graphql
mutation UpdateStatus {
  updateGrantStatus(commentId: 1, status: "REVIEWING") {
    id
    status
  }
}
```

Available statuses: `APPLIED`, `REVIEWING`, `ACCEPTED`, `REJECTED`

### Frontend (React App)

#### Prerequisites
- Node.js 18+ and npm

#### Setup and Start

1. Navigate to frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create `.env` file (if needed):
   ```bash
   VITE_GRAPHQL_API_URL=http://localhost:8081/graphql
   ```

4. Start development server:
   ```bash
   npm run dev
   ```

5. Access the UI: http://localhost:5173

#### Using the Frontend

1. **Login Page**:
   - Enter username (e.g., `org1_admin`) and password (`pass`)
   - Click "Login"

2. **Dashboard**:
   - View grant opportunities (cards) - grants you're eligible for
   - Click "Approve" to accept a grant (add optional comment)
   - Click "Reject" to decline a grant
   - View approved grants table with status tracking
   - Update application status via dropdown

3. **Logout**:
   - Click "Logout" button in the header

### Testing

#### Run All Tests

```bash
cd backend
docker-compose -f docker/docker-compose.test.yml up --abort-on-container-exit test
```

**Results**: 47 tests, 84.93% coverage

#### Run Only Unit Tests

```bash
docker-compose -f docker/docker-compose.test.yml up test-unit
```

**Results**: 28 unit tests (mocked, fast)

#### Run Only E2E Tests

```bash
docker-compose -f docker/docker-compose.test.yml up test-e2e
```

**Results**: 19 E2E tests (full integration with SQLite)

#### View Coverage Reports

After running tests, coverage reports are generated in:
- HTML: `backend/app/htmlcov/index.html`
- XML: `backend/app/coverage.xml`
- Terminal: Displayed after test run

## Architecture

### Backend Stack
- **FastAPI** - Modern Python web framework
- **Strawberry GraphQL** - GraphQL library for Python
- **PostgreSQL** - Production database
- **SQLModel** - SQL database interaction with Pydantic models
- **JWT** - Secure authentication
- **Argon2** - Password hashing
- **Gunicorn + Uvicorn** - ASGI server

### Frontend Stack
- **React 18** - UI library
- **TypeScript** - Type-safe JavaScript
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **GraphQL Request** - GraphQL client
- **React Router** - Client-side routing

### Design Patterns
- **Service/Repository Pattern** - Clean separation of concerns
- **Dependency Injection** - FastAPI's DI for services
- **Multi-tenancy** - Organization-scoped data access
- **Timing Attack Protection** - Constant-time password verification

## Project Structure

```
vee/
├── backend/
│   ├── app/
│   │   ├── admin/           # SQLAdmin interface
│   │   ├── core/            # Core utilities (auth, config)
│   │   ├── database/        # Models, migrations, fixtures
│   │   ├── dependencies.py  # FastAPI dependencies
│   │   ├── gql/             # GraphQL schema, types, resolvers
│   │   ├── repositories/    # Database access layer
│   │   ├── services/        # Business logic layer
│   │   ├── tests/           # Unit and E2E tests
│   │   └── main.py          # Application entry point
│   ├── docker/
│   │   ├── docker-compose.yml      # Production services
│   │   └── docker-compose.test.yml # Test services
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/             # GraphQL client
│   │   ├── components/      # React components
│   │   ├── context/         # React context (auth)
│   │   ├── pages/           # Page components
│   │   └── types/           # TypeScript types
│   ├── package.json
│   └── vite.config.ts
└── README.md (this file)
```

## Development

### Backend Local Development

1. Create virtual environment:
   ```bash
   cd backend/app
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run database with Docker:
   ```bash
   cd backend
   docker-compose -f docker/docker-compose.yml up database
   ```

4. Run migrations:
   ```bash
   cd backend/app
   alembic upgrade head
   ```

5. Initialize fixtures:
   ```bash
   python manage.py initialize
   ```

6. Start development server:
   ```bash
   uvicorn main:app --reload --port 8081
   ```

### Frontend Local Development

```bash
cd frontend
npm install
npm run dev
```

The dev server will automatically reload on file changes.

## Database Management

### Run Migrations

```bash
cd backend/app
alembic upgrade head
```

### Create New Migration

```bash
cd backend/app
alembic revision --autogenerate -m "Description of changes"
```

### Reset Database

```bash
cd backend
docker-compose -f docker/docker-compose.yml down -v
docker-compose -f docker/docker-compose.yml up --build
```

### Reinitialize Fixtures

```bash
cd backend/app
python manage.py initialize
```

## API Documentation

### GraphQL Schema

The complete GraphQL schema is available in the playground at http://localhost:8081/graphql

### Key Types

- **Organization** - Multi-tenant organization entity
- **Grant** - Grant opportunity
- **Tag** - Categorization for organizations and grants
- **GrantComment** - Feedback/decision on a grant
- **GrantStatus** - Application status (APPLIED, REVIEWING, ACCEPTED, REJECTED)

### Authentication

All queries and mutations (except `login`) require a valid JWT token in the `Authorization` header:

```
Authorization: Bearer <your_jwt_token>
```

The JWT token contains the organization GUID and automatically scopes all data access to that organization.

### Tag Matching Logic

Organizations can only submit feedback on grants that have **at least one matching tag** with their organization's tags. This ensures relevant grant suggestions.

## Security Features

- ✅ **JWT Authentication** - Secure token-based auth
- ✅ **Timing Attack Protection** - Constant-time password verification
- ✅ **Password Hashing** - Argon2 (industry standard)
- ✅ **Multi-tenancy Isolation** - Organizations can't access other org data
- ✅ **Input Validation** - Server-side validation for all mutations
- ✅ **Tag Matching Enforcement** - Server-side eligibility checks

## Troubleshooting

### Backend won't start

```bash
# Check logs
docker-compose -f backend/docker/docker-compose.yml logs grants_service

# Verify database is healthy
docker-compose -f backend/docker/docker-compose.yml ps
```

### Database connection errors

```bash
# Check database logs
docker-compose -f backend/docker/docker-compose.yml logs database

# Verify environment variables
cat backend/.env
```

### Tests failing

```bash
# Run tests with verbose output
cd backend
docker-compose -f docker/docker-compose.test.yml run --rm test-unit sh -c "cd /app/app && pytest -vv"
```

### Frontend can't connect to backend

- Verify backend is running: http://localhost:8081/health
- Check CORS settings in `backend/app/main.py`
- Verify API URL in frontend `.env` file

## License

MIT

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `docker-compose -f backend/docker/docker-compose.test.yml up test`
5. Submit a pull request

## Support

For issues and questions, please use the GitHub issue tracker.
