from typing import Annotated, List

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

API_KEY = "ak_c364tqvmmchi6tbcywi9or00"
EMAIL = "23f1002476@ds.study.iitm.ac.in"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Event(BaseModel):
    user: str
    amount: float
    ts: int


class AnalyticsRequest(BaseModel):
    events: List[Event]


@app.post("/analytics")
def analytics(
    data: AnalyticsRequest,
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
):
    # Authentication
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )

    total_events = len(data.events)

    unique_users = len({event.user for event in data.events})

    revenue = sum(
        event.amount
        for event in data.events
        if event.amount > 0
    )

    user_totals = {}

    for event in data.events:
        if event.amount > 0:
            user_totals[event.user] = (
                user_totals.get(event.user, 0) + event.amount
            )

    top_user = max(user_totals, key=user_totals.get) if user_totals else ""

    return {
        "email": EMAIL,
        "total_events": total_events,
        "unique_users": unique_users,
        "revenue": revenue,
        "top_user": top_user,
    }


@app.get("/")
def root():
    return {
        "message": "Analytics API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }
