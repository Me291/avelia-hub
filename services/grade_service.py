def _to_float(value, field_name: str, default: float | None = None) -> float:
    if value is None or value == "":
        if default is not None:
            return default
        raise ValueError(f"{field_name} wajib diisi.")
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} harus berupa angka.") from exc
    return num


def run(payload: dict) -> dict:
    payload = payload or {}
    courses = payload.get("courses") or []

    total_sks = 0.0
    weighted = 0.0
    for idx, c in enumerate(courses, start=1):
        c = c or {}
        sks = _to_float(c.get("sks", 0), f"SKS mata kuliah ke-{idx}", 0.0)
        bobot = _to_float(c.get("grade_point", 0), f"Bobot mata kuliah ke-{idx}", 0.0)
        if sks < 0:
            raise ValueError(f"SKS mata kuliah ke-{idx} tidak boleh negatif.")
        total_sks += sks
        weighted += sks * bobot

    ips = round(weighted / total_sks, 2) if total_sks > 0 else 0.0

    current_score = _to_float(payload.get("current_score", 0), "Nilai berjalan", 0.0)
    current_weight = _to_float(payload.get("current_weight", 0.6), "Bobot nilai berjalan", 0.6)
    target_score = _to_float(payload.get("target_score", 75), "Target nilai akhir", 75.0)

    if not (0.0 <= current_weight <= 1.0):
        raise ValueError("Bobot nilai berjalan harus berada di antara 0 dan 1.")

    final_weight = round(1.0 - current_weight, 6)
    if final_weight > 0:
        needed_final = round((target_score - current_score * current_weight) / final_weight, 2)
    else:
        needed_final = None

    return {
        "total_sks": total_sks,
        "ips_projected": ips,
        "needed_final_score": needed_final,
        "achievable": needed_final is not None and 0 <= needed_final <= 100,
    }