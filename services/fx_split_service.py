import os
import requests

TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "6"))


def run(payload: dict) -> dict:
    amount = float(payload.get("amount", 0))
    participants = max(1, int(payload.get("participants", 1)))
    base = (payload.get("base") or "IDR").upper()
    target = (payload.get("target") or "IDR").upper()

    rate = 1.0
    if base != target:
        resp = requests.get(
            "https://api.frankfurter.app/latest",
            params={"amount": amount, "from": base, "to": target},
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
        rates = resp.json().get("rates", {})
        converted = float(rates.get(target, amount))
        rate = converted / amount if amount else 1.0
    else:
        converted = amount

    per_person = round(converted / participants, 2)
    wa_text = f"Patungan Avelia: {converted:.2f} {target} / {participants} orang = {per_person:.2f} {target} per orang."
    return {
        "base": base,
        "target": target,
        "rate": rate,
        "converted_total": round(converted, 2),
        "participants": participants,
        "per_person": per_person,
        "whatsapp_summary": wa_text,
    }
