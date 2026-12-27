import subprocess
import sys
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


app = FastAPI()
investigation_lock = threading.Lock()
agent_script = Path(__file__).with_name("investigate.py")


class Alert(BaseModel):
    status: str
    labels: dict[str, str] = Field(default_factory=dict)


class AlertBatch(BaseModel):
    alerts: list[Alert]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/alerts")
def receive_alerts(batch: AlertBatch):
    # The investigator currently focuses only on paymentservice.
    relevant_alerts = [
        alert
        for alert in batch.alerts
        if alert.status == "firing"
        and alert.labels.get("namespace") == "boutique"
        and alert.labels.get("alertname") == "BoutiqueImagePullFailure"
        and alert.labels.get("pod", "").startswith("paymentservice-")
    ]

    if not relevant_alerts:
        return {"status": "ignored", "reason": "No matching firing alert"}

    # Avoid running multiple model investigations simultaneously.
    if not investigation_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=503,
            detail="An investigation is already running",
        )

    try:
        print("Payment image-pull alert received.", flush=True)

        result = subprocess.run(
            [sys.executable, str(agent_script)],
            cwd=agent_script.parent,
            capture_output=True,
            text=True,
            timeout=240,
        )

        # Display locally; don't return internal evidence to the HTTP caller.
        print(result.stdout, flush=True)

        if result.returncode != 0:
            print("Investigator process failed.", flush=True)
            raise HTTPException(
                status_code=500,
                detail="Investigator process failed",
            )

        return {
            "status": "process_finished",
            "note": "Review terminal output for report or model errors",
        }

    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="Investigation exceeded the time limit",
        )
    finally:
        investigation_lock.release()
