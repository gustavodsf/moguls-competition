# moguls-competition

A Django web application for managing and displaying rankings for freestyle moguls competitions. This system allows tracking of participant scores across different events with sophisticated tie-breaking logic.

## Features

- **Event Management**: Create and manage multiple moguls competition events
- **Participant Tracking**: Register competitors with their names and nation codes
- **Score Recording**: Track three scoring components:
  - Turns Score (technique on moguls)
  - Air Score (aerial maneuvers)
  - Time Score (speed-based scoring)
- **Intelligent Rankings**: Automatic ranking with comprehensive tie-breaking rules
- **Admin Interface**: Easy-to-use Django admin for data entry
- **Responsive UI**: Clean, modern interface using Tailwind CSS
- **Comprehensive Tests**: Full test coverage for models, views, and ranking logic

## Technology Stack

- **Backend**: Django 5.2.8
- **Database**: PostgreSQL 15
- **Frontend**: Tailwind CSS (via CDN)
- **Python**: 3.11
- **Container**: Docker & Docker Compose

## Project Structure

```
moguls_scoring/
├── config/                 # Django project configuration
│   ├── settings.py        # Main settings file with PostgreSQL config
│   ├── urls.py            # Root URL configuration
│   └── wsgi.py            # WSGI configuration
├── scoring/               # Main Django app
│   ├── models.py          # Event, Participant, and Score models
│   ├── views.py           # Ranking view with tie-breaking logic
│   ├── admin.py           # Admin interface configuration
│   ├── urls.py            # App URL patterns
│   ├── tests.py           # Comprehensive test suite
│   └── templates/         # HTML templates
│       └── scoring/
│           └── event_ranking.html  # Ranking display template
├── Dockerfile             # Docker configuration for Django app
├── docker-compose.yml     # Docker Compose orchestration
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── .gitignore            # Git ignore rules
└── manage.py             # Django management script
```

## Ranking & Tie-Breaking Logic

Participants are ranked by their total score (sum of turns, air, and time scores). When participants have identical total scores, ties are broken using the following rules **in order**:

1. **Higher Air Score wins** - Aerial maneuvers take priority
2. **Higher Turns Score wins** - If air scores are equal, technique matters
3. **Lower Time Score wins** - Faster run time breaks further ties (lower is better)
4. **Alphabetical by Last Name** - Final tie-breaker ensures consistent ordering

### Example:

```
Participant A: Turns=20, Air=30, Time=15 → Total=65
Participant B: Turns=25, Air=25, Time=15 → Total=65
```

Both have total score of 65, but **Participant A ranks higher** due to superior air score (30 > 25).

## Running Locally (Development)

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- pip and virtualenv

### Setup Steps

1. **Clone the repository** (or extract the project files):
   ```bash
   cd /path/to/moguls_scoring
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` file with your database credentials:
   ```
   SECRET_KEY=your-unique-secret-key
   DEBUG=True
   DB_NAME=moguls_scoring
   DB_USER=your_postgres_user
   DB_PASSWORD=your_postgres_password
   DB_HOST=localhost
   DB_PORT=5432
   ```

5. **Create PostgreSQL database**:
   ```bash
   # Using psql
   psql -U postgres
   CREATE DATABASE moguls_scoring;
   \q
   ```

6. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

7. **Create a superuser** (for admin access):
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to set username, email, and password.

8. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

9. **Access the application**:
   - Admin interface: http://localhost:8000/admin/
   - Event rankings: http://localhost:8000/event/<event_id>/ranking/

### Adding Test Data

1. Log in to the admin interface at http://localhost:8000/admin/
2. Create Events (e.g., "World Cup Finals 2025")
3. Add Participants (competitors with their names and nation codes)
4. Record Scores for each participant in each event

## Running with Docker

Docker provides the easiest way to run the application with all dependencies pre-configured.

### Prerequisites

- Docker
- Docker Compose

### Setup Steps

1. **Navigate to project directory**:
   ```bash
   cd /path/to/moguls_scoring
   ```

2. **Build and start containers**:
   ```bash
   docker-compose up --build
   ```
   
   This command will:
   - Build the Django application container
   - Start PostgreSQL database container
   - Run database migrations automatically
   - Start the Django development server

3. **Create a superuser** (in a new terminal):
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

4. **Access the application**:
   - Admin interface: http://localhost:8000/admin/
   - Event rankings: http://localhost:8000/event/<event_id>/ranking/

### Docker Commands

- **Start containers** (after initial build):
  ```bash
  docker-compose up
  ```

- **Run in background**:
  ```bash
  docker-compose up -d
  ```

- **Stop containers**:
  ```bash
  docker-compose down
  ```

- **View logs**:
  ```bash
  docker-compose logs -f
  ```

- **Run Django commands**:
  ```bash
  docker-compose exec web python manage.py <command>
  ```

- **Access Django shell**:
  ```bash
  docker-compose exec web python manage.py shell
  ```

## Running Tests

The project includes comprehensive automated tests covering models, views, and ranking logic.

### Local Testing

```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests
python manage.py test

# Run with verbose output
python manage.py test --verbosity=2

# Run specific test class
python manage.py test scoring.tests.RankingViewTest

# Run specific test method
python manage.py test scoring.tests.RankingViewTest.test_tie_breaking_by_air_score
```

### Docker Testing

```bash
# Run tests in Docker container
docker-compose exec web python manage.py test

# With verbose output
docker-compose exec web python manage.py test --verbosity=2
```

### Test Coverage

The test suite includes:
- **Model Tests**: Creation, relationships, and constraints
- **Score Calculation Tests**: Total score property validation
- **View Tests**: Template rendering and context data
- **Ranking Tests**: Correct ordering by total score
- **Tie-Breaking Tests**: All four levels of tie-breaking logic
- **Edge Cases**: No scores, non-existent events, complex scenarios

## Database Models

### Event
- `name` (CharField): Event name
- `date` (DateField): Event date

### Participant
- `first_name` (CharField): Competitor's first name
- `last_name` (CharField): Competitor's last name
- `nation` (CharField, optional): 3-letter country code (e.g., USA, CAN, FRA)

### Score
- `participant` (ForeignKey): Link to Participant
- `event` (ForeignKey): Link to Event
- `turns_score` (FloatField): Score for turns technique
- `air_score` (FloatField): Score for aerial maneuvers
- `time_score` (FloatField): Score based on run time
- `total_score` (Property): Calculated as turns + air + time

**Constraint**: Each participant can only have one score per event (unique together).

## API Endpoints

- `GET /event/<event_id>/ranking/` - Display rankings for a specific event
- `GET /admin/` - Django admin interface

## Development Notes

- The project uses environment variables for configuration (see `.env.example`)
- PostgreSQL is configured as the database engine
- Debug mode is enabled by default for development
- Static files are served via Django's development server
- Tailwind CSS is loaded via CDN (no build process required)

## License

This project is created as a technical assessment demonstration.

## Support

For questions or issues, please refer to the Django documentation at https://docs.djangoproject.com/
