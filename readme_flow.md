# Media Review System

A CLI-based application for managing movies, web shows, and songs,
allowing users to submit and retrieve reviews. The project is designed
to demonstrate Python application architecture, SQLite persistence,
Redis caching, concurrent bulk processing, design patterns, and
automated testing.

> **Project status:** Update the implementation-status notes and command
> examples below to match the current code before publishing the
> repository. The architecture described here reflects the project
> structure discussed during development, including a bulk-review worker
> pool configured with **5 worker threads**.

## Table of Contents

-   [Project Goals](#project-goals)
-   [Technology Stack](#technology-stack)
-   [Features](#features)
-   [Functional Requirements](#functional-requirements)
-   [Non-Functional Requirements](#non-functional-requirements)
-   [Architecture](#architecture)
-   [Project Structure](#project-structure)
-   [Database Design](#database-design)
-   [Concurrency and Bulk Reviews](#concurrency-and-bulk-reviews)
-   [Caching Strategy](#caching-strategy)
-   [Design Patterns](#design-patterns)
-   [Installation and Setup](#installation-and-setup)
-   [Running the Application](#running-the-application)
-   [Testing](#testing)
-   [Git Workflow](#git-workflow)
-   [Future Enhancements](#future-enhancements)

## Project Goals

The main goals are to:

1.  Provide a command-line interface for managing media and reviews.
2.  Store users, media, reviews, subscriptions, and notifications in
    SQLite.
3.  Support concurrent review processing, including bulk submissions
    from a CSV file.
4.  Use Redis to cache frequently requested review data.
5.  Apply the Factory Pattern to create different media types.
6.  Apply the Observer Pattern to generate notifications for users who
    subscribe to media.
7.  Validate behaviour through automated tests.

## Technology Stack

  -----------------------------------------------------------------------------
  Technology                                Purpose
  ----------------------------------------- -----------------------------------
  Python                                    Application and business logic

  SQLite                                    Persistent relational data storage

  Redis                                     Cache for frequently accessed data

  `concurrent.futures.ThreadPoolExecutor`   Concurrent bulk-review processing

  Factory Pattern                           Creation of movie, web-show, and
                                            song objects

  Observer Pattern                          Review-event notifications

  Pytest                                    Automated testing

  Git                                       Version control
  -----------------------------------------------------------------------------

## Features

-   User registration and authentication (if implemented).
-   Media support for movies, web shows, and songs.
-   Review submission and retrieval.
-   Rating validation on a 1--5 scale.
-   One review per user per media item, with an update operation if
    supported.
-   Favourite-media subscriptions.
-   CLI notifications when subscribed media receives a new review.
-   Bulk review import from CSV.
-   Five worker threads for bulk-review task processing.
-   Redis caching with cache invalidation after review changes.
-   Automated tests for core components.

## Functional Requirements

Functional requirements describe **what the system must do**.

### FR-01: User Management

-   The system shall allow a user to register with a username, email,
    and password.
-   Usernames and email addresses shall be unique.
-   The system shall store password hashes rather than plaintext
    passwords.
-   The system shall allow users to authenticate and log out if
    authentication is implemented.
-   The system shall associate each review and subscription with a user.

### FR-02: Media Management

-   The system shall support the following media types: `movie`,
    `web_show`, and `song`.
-   Each media item shall have a unique ID, title, media type, and
    optional release year.
-   The system shall allow media to be listed, searched, and retrieved
    by ID.
-   The system shall reject unsupported media types.

### FR-03: Review Management

-   An authenticated user shall be able to submit a review for an
    existing media item.
-   A review shall contain a user ID, media ID, rating, comment, and
    creation timestamp.
-   Ratings shall be validated to be between 1 and 5.
-   The system shall reject reviews for users or media items that do not
    exist.
-   The system shall prevent duplicate reviews for the same user and
    media item if the one-review-per-user-per-media policy is enabled.
-   The system should allow a user to retrieve reviews for a media item
    and reviews submitted by that user.
-   Review update and deletion shall be restricted to the review owner
    if those operations are implemented.

### FR-04: Favourite Media and Subscriptions

-   A user shall be able to subscribe to or favourite a media item.
-   A user shall not have duplicate subscriptions to the same media
    item.
-   The system shall be able to retrieve the users subscribed to a media
    item.

### FR-05: Notifications

-   When a new review is successfully committed, the application shall
    generate a review-created event.
-   The Observer Pattern shall notify the notification component about
    the event.
-   The system shall create a notification for users subscribed to the
    reviewed media, subject to the application's policy for excluding
    the reviewer.
-   Notifications shall be stored in SQLite so they remain available
    across CLI invocations.
-   Users shall be able to view unread notifications and mark them as
    read if those commands are implemented.
-   Redis Pub/Sub and WebSockets are not required for this CLI
    notification design.

### FR-06: Bulk Review Submission

-   The system shall read review records from a CSV file.
-   The system shall validate each record before or during processing.
-   The system shall submit valid records through the review service.
-   The bulk processor shall use a `ThreadPoolExecutor` configured with
    **5 worker threads**.
-   A failure in one record shall not prevent unrelated valid records
    from being processed.
-   The system shall collect task results and report successful and
    failed records.
-   The system shall provide useful error details for invalid or failed
    records.

Example CSV format:

``` csv
user_id,media_id,rating,comment
1,101,5,Excellent movie
2,101,4,Great storyline
3,102,3,Good but could be better
```

The actual column names must match the parser implemented in
`concurrency/bulk.py`.

### FR-07: Redis Caching

-   The system shall check Redis before querying SQLite for cacheable
    review data.
-   On a cache hit, the system shall return the cached result.
-   On a cache miss, the system shall retrieve the data from SQLite and
    populate the cache.
-   The system shall invalidate or refresh affected cache entries after
    a review is created, updated, or deleted.
-   SQLite shall remain the authoritative source of persistent data.
-   If Redis is unavailable, the application should continue using
    SQLite where practical.

### FR-08: CLI

-   The system shall expose supported operations through a command-line
    interface.
-   The CLI shall validate required arguments and display helpful usage
    information.
-   The CLI shall report success and failure clearly.
-   The CLI shall support the bulk-review operation and accept a CSV
    file path.

> Add the exact command examples after confirming the argument names in
> `media_review.py`. Do not document a command that the CLI does not yet
> implement.

## Non-Functional Requirements

Non-functional requirements describe **how well the system must
operate**.

### NFR-01: Performance

-   Normal CLI operations should return within a reasonable time for the
    expected project dataset.
-   Frequently requested cached data should be faster to retrieve than
    data fetched from SQLite.
-   The bulk processor shall use a bounded worker pool of five threads
    rather than creating an unbounded number of threads.
-   Performance targets should be measured under a documented test
    dataset before being treated as guarantees.

### NFR-02: Concurrency and Data Integrity

-   Multiple CLI processes shall be able to access the same SQLite
    database file.
-   SQLite shall coordinate database writes; the application shall not
    assume that multiple SQLite writes occur simultaneously.
-   Each thread or process shall use its own SQLite connection.
-   Transactions shall commit only after successful operations and roll
    back after failures.
-   Database lock errors shall be handled with a configured timeout and,
    where appropriate, bounded retries.
-   Database constraints shall enforce uniqueness and referential
    integrity.
-   The five-worker thread pool shall not be treated as a guarantee of
    five simultaneous database writes.

### NFR-03: Reliability and Recovery

-   A failed review operation shall not leave a partially committed
    review.
-   Redis failure shall not corrupt persistent SQLite data.
-   Redis cache data shall be rebuildable from SQLite.
-   Database backups should be taken periodically.
-   Errors shall be handled without terminating unrelated bulk-review
    tasks.

### NFR-04: Security

-   Passwords shall be hashed using a suitable password-hashing
    algorithm such as Argon2id or bcrypt.
-   SQL statements shall use parameterized queries.
-   Users shall only modify or delete their own reviews.
-   Secrets and credentials shall not be committed to Git.
-   Sensitive information, including passwords, shall not be written to
    logs.

### NFR-05: Maintainability

-   Modules shall have clear, focused responsibilities.
-   CLI handling, business logic, database access, caching, and
    notification logic shall be separated.
-   Functions, classes, and variables shall use meaningful names.
-   Code shall follow consistent Python style conventions.
-   Dependencies and setup instructions shall be documented.

### NFR-06: Testability

-   Automated tests shall use Pytest.
-   Tests shall be repeatable and independent of execution order.
-   Tests shall use an isolated test database.
-   Redis-dependent tests shall use an isolated Redis instance or mocks.
-   Tests shall cover validation, database operations, cache behaviour,
    concurrency, and notification behaviour.

### NFR-07: Portability

-   The application should run on supported Windows and Linux
    environments.
-   File paths and command execution should avoid unnecessary
    operating-system-specific assumptions.
-   Python and Redis versions should be documented.

### NFR-08: Observability

-   Application errors shall be logged with timestamps and severity
    levels.
-   Bulk processing shall report successful and failed task counts.
-   Logs shall not expose passwords or other secrets.
-   Cache hits, misses, and Redis failures should be observable during
    development.

## Architecture

The application uses a layered structure:

``` mermaid
flowchart TD
    U["User / CLI Terminal"] --> CLI["media_review.py"]
    CLI --> S["Services: auth.py, reviews.py"]
    CLI --> B["concurrency/bulk.py"]
    CSV["data/bulk_reviews.csv"] --> B
    B --> S
    S --> F["factories/media_factory.py"]
    F --> M["models/media.py"]
    S --> O["observers/review_observer.py"]
    S --> R["repositories/data.py"]
    O --> R
    R --> C["cache/redis_cache.py"]
    C --> REDIS[("Redis")]
    R --> DB["database/connection.py"]
    DB --> SQL[("media_review.db")]
    SCHEMA["database/schema.sql"] -. "initialises schema" .-> DB
```

### Layer responsibilities

  Layer          Responsibility
  -------------- ----------------------------------------------------------
  CLI            Parse commands and display results
  Services       Apply business rules and coordinate operations
  Concurrency    Process bulk-review tasks using five worker threads
  Factories      Create the appropriate media object
  Models         Represent application entities
  Observers      React to review-created events and arrange notifications
  Repositories   Encapsulate data access
  Cache          Read, write, and invalidate Redis entries
  Database       Manage SQLite connections and schema

## Project Structure

The following reflects the current structure shown during development.
Some files may be added as the project grows.

``` text
MediaReviewSystem/
├── cache/
│   ├── __init__.py
│   └── redis_cache.py
├── concurrency/
│   ├── __init__.py
│   └── bulk.py
├── data/
│   └── bulk_reviews.csv
├── database/
│   ├── __init__.py
│   ├── connection.py
│   └── schema.sql
├── factories/
│   ├── __init__.py
│   └── media_factory.py
├── models/
│   ├── __init__.py
│   └── media.py
├── observers/
│   ├── __init__.py
│   └── review_observer.py
├── repositories/
│   ├── __init__.py
│   └── data.py
├── services/
│   ├── __init__.py
│   ├── auth.py
│   └── reviews.py
├── tests/
│   ├── conftest.py
│   ├── test_factory.py
│   └── test_review.py
├── .gitignore
├── media_review.db
├── media_review.py
├── README.md
└── requirements.txt
```

Do not commit the live development database, virtual environment, cache
files, or secrets unless there is a specific reason to include them.

## Database Design

The core relational entities are:

  Table             Purpose
  ----------------- ----------------------------------------
  `users`           Registered users and password hashes
  `media`           Movies, web shows, and songs
  `reviews`         User ratings and comments
  `subscriptions`   User-to-media favourites/subscriptions
  `notifications`   Persisted review notifications

Key relationships:

-   One user can create many reviews.
-   One media item can have many reviews.
-   Users and media have a many-to-many relationship through
    `subscriptions`.
-   One user can receive many notifications.
-   Each notification references the review that triggered it.

The database should enforce foreign keys and relevant uniqueness
constraints. In SQLite, enable foreign-key enforcement on every
connection using `PRAGMA foreign_keys = ON`.

## Concurrency and Bulk Reviews

The bulk-review workflow is:

``` mermaid
flowchart TD
    A["CLI: bulk-review command"] --> B["Read CSV file"]
    B --> C["Validate records"]
    C --> D["ThreadPoolExecutor: max_workers=5"]
    D --> E["Submit review tasks"]
    E --> F["Worker thread 1"]
    E --> G["Worker thread 2"]
    E --> H["Worker thread 3"]
    E --> I["Worker thread 4"]
    E --> J["Worker thread 5"]
    F --> K["Review service"]
    G --> K
    H --> K
    I --> K
    J --> K
    K --> L["Repository"]
    L --> M[("SQLite")]
    M --> N["Collect task results"]
    N --> O["Success / failure summary"]
```

Important concurrency details:

-   Five worker threads allow up to five tasks to execute concurrently.
-   SQLite allows multiple readers but only one active writer at a time.
-   SQLite's locking mechanism coordinates writes from separate threads
    and CLI processes.
-   A Python `threading.Lock` only coordinates threads sharing that lock
    object; it does not coordinate independent CLI processes.
-   Keep transactions short and use a connection per thread or process.
-   Use a busy timeout and bounded retry policy for transient lock
    errors.
-   WAL mode is optional. If enabled, it improves reader/writer
    concurrency but does not allow multiple simultaneous writers.

## Caching Strategy

SQLite is the source of truth; Redis is a performance layer.

Expected cache-aside flow:

1.  The application requests review data.
2.  It checks Redis for the corresponding cache key.
3.  On a cache hit, it returns the cached data.
4.  On a cache miss, it queries SQLite.
5.  It stores the result in Redis with an appropriate TTL.
6.  After a review mutation commits successfully, it invalidates or
    refreshes affected cache entries.

A Redis failure should be handled gracefully so that core review
operations can continue through SQLite.

## Design Patterns

### Factory Pattern

The media factory centralises creation of supported media objects.

``` python
media = MediaFactory.create_media(
    media_type="movie",
    title="Inception"
)
```

The example assumes the factory exposes this interface; adjust it to the
actual method signature in `factories/media_factory.py`.

### Observer Pattern

A successful review submission produces an event. Registered observers
respond to the event and create persistent notifications for users
subscribed to that media.

Notifications are retrieved when users invoke the CLI. This design does
not require Redis Pub/Sub.

## Installation and Setup

### Prerequisites

-   Python version compatible with the dependencies in
    `requirements.txt`.
-   Git.
-   Redis server, running locally or through Docker.
-   Docker Desktop is optional if Redis is installed and run another
    way.

### 1. Clone the repository

``` bash
git clone <repository-url>
cd MediaReviewSystem
```

### 2. Create and activate a virtual environment

Windows PowerShell:

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Linux/macOS:

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

``` bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If `requirements.txt` does not yet contain the Redis client or Pytest,
add the required packages and reinstall.

### 4. Start Redis using Docker

Start Docker Desktop, then run:

``` bash
docker run -d \
  --name media-review-redis \
  -p 6379:6379 \
  redis:latest
```

For PowerShell, the equivalent command is:

``` powershell
docker run -d --name media-review-redis -p 6379:6379 redis:latest
```

Verify Redis:

``` bash
docker exec -it media-review-redis redis-cli ping
```

Expected output:

``` text
PONG
```

If the container already exists, start it instead of creating it again:

``` bash
docker start media-review-redis
```

### 5. Initialise the database

Use the database initialisation procedure implemented by the project. If
the application initialises the schema on startup, run the CLI entry
point. Otherwise, execute the project's database setup script.

Do not run schema creation against a database containing important data
without first taking a backup.

## Running the Application

The CLI entry point shown in the project is `media_review.py`.

Check its supported arguments:

``` bash
python media_review.py --help
```

Use the actual options displayed by `--help` for registration, login,
media listing, review submission, review retrieval, and notifications.

For bulk reviews, the intended workflow is to pass the CSV file to the
bulk-review command. Confirm the exact syntax in `media_review.py`; for
example, if the parser defines `--bulk-review` with a file argument:

``` bash
python media_review.py --bulk-review data/bulk_reviews.csv
```

## Testing

Run the full test suite:

``` bash
python -m pytest
```

Run with a summary:

``` bash
python -m pytest -v
```

Run a specific test module:

``` bash
python -m pytest tests/test_review.py -v
```

Recommended test coverage:

-   User registration and authentication.
-   Media Factory object creation.
-   Review validation and persistence.
-   Duplicate-review handling.
-   SQLite foreign-key enforcement.
-   Redis cache hit, miss, and invalidation.
-   Bulk CSV parsing and partial failures.
-   Five-worker bulk execution.
-   Concurrent submissions from separate CLI processes.
-   Observer notification generation and persistence.
-   Notification read/unread behaviour.

## Git Workflow

A simple feature-branch workflow is recommended:

``` bash
git switch -c feature/redis-cache
git add .
git commit -m "Add Redis review caching"
git push -u origin feature/redis-cache
```

Open a pull request or merge request before merging into the main
branch.

Example `.gitignore` entries:

``` gitignore
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
.env
*.db
*.db-wal
*.db-shm
```

If a database fixture is intentionally required for tests, keep it in a
dedicated test-data location and document why it is tracked.

## Future Enhancements

Potential extensions after the core requirements are complete:

-   Review update and deletion with ownership checks.
-   Recommendation based on review history and ratings.
-   Trending media based on recent review activity.
-   Media and user analytics.
-   Structured logging and performance metrics.
-   Database backup and restore commands.
-   Configurable worker count and bulk-processing limits.
-   Integration tests for simultaneous CLI processes.

## Project Completion Checklist

-   [ ] User registration and authentication work.
-   [ ] Media types can be created and retrieved.
-   [ ] Users can submit and retrieve reviews.
-   [ ] Review constraints and validation are enforced.
-   [ ] Favourite-media subscriptions work.
-   [ ] Observer notifications are persisted and retrievable.
-   [ ] Bulk CSV processing uses five worker threads.
-   [ ] Partial bulk failures are reported correctly.
-   [ ] Redis cache hit, miss, and invalidation work.
-   [ ] Redis failure does not make core SQLite operations unusable.
-   [ ] Multiple CLI processes can safely access the database.
-   [ ] Automated tests pass.
-   [ ] README commands match the actual CLI implementation.
