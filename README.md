# Digital Customer Experience & Analytics Platform

A full-stack portfolio project for customer management, interaction tracking, analytics, segmentation, and AI-powered personalized recommendations.

## Stack
- Backend: Python, Flask, SQLAlchemy
- Database: PostgreSQL
- Frontend: HTML, CSS, JavaScript
- Analytics: Power BI-ready CSV export
- AI: lightweight content-based recommendation engine
- DevOps: Docker Compose
- Version control: Git

## Features
1. Customer CRUD
2. Interaction tracking
3. Customer analytics
4. Customer segmentation
5. AI-powered personalized recommendations
6. Dashboard KPI API
7. Power BI CSV export
8. PostgreSQL persistence
9. Dockerized backend + database

## Quick start with Docker

```bash
docker compose up --build
```

Open:
- Frontend: http://localhost:5000
- API health: http://localhost:5000/api/health

## Local Python setup

Create a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Set DATABASE_URL, then:

```bash
python app.py
```

## API endpoints

- GET /api/health
- GET /api/customers
- POST /api/customers
- GET /api/customers/<id>
- PUT /api/customers/<id>
- DELETE /api/customers/<id>
- POST /api/interactions
- GET /api/interactions
- GET /api/analytics/overview
- GET /api/analytics/segments
- GET /api/customers/<id>/recommendations
- GET /api/export/customers.csv
- GET /api/export/interactions.csv

## Sample customer JSON

```json
{
  "name": "Ananya Rao",
  "email": "ananya@example.com",
  "age": 24,
  "city": "Bengaluru",
  "segment": "High Value",
  "preferred_channel": "Email"
}
```

## Sample interaction JSON

```json
{
  "customer_id": 1,
  "interaction_type": "Purchase",
  "channel": "Web",
  "product": "Premium Plan",
  "amount": 2499,
  "sentiment": "Positive",
  "notes": "Customer upgraded after trial"
}
```

## Power BI

Use the CSV endpoints from the running application or import the generated CSV files into Power BI.

Recommended dashboard pages:
- Executive Overview
- Customer Segmentation
- Interaction & Channel Analytics
- Revenue & Customer Value
- Customer Satisfaction
