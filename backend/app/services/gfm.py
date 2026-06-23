"""Ground Fleet Management: geofencing and speed-limit checks for apron vehicles."""
from datetime import datetime

from app.models.vehicle import GeofenceZone


def point_in_polygon(x: float, y: float, polygon: list[list[float]]) -> bool:
    n = len(polygon)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        if ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi
        ):
            inside = not inside
        j = i
    return inside


def evaluate_position(
    x: float,
    y: float,
    speed_kmh: float,
    vehicle_speed_limit: float,
    zones: list[GeofenceZone],
) -> list[dict]:
    """Returns a list of alert dicts: {alert_type, zone_id, details}."""
    alerts: list[dict] = []

    if speed_kmh > vehicle_speed_limit:
        alerts.append(
            {
                "alert_type": "SPEEDING",
                "zone_id": None,
                "details": f"Speed {speed_kmh:.1f} km/h exceeds vehicle limit {vehicle_speed_limit:.1f} km/h",
            }
        )

    for zone in zones:
        if not point_in_polygon(x, y, zone.polygon):
            continue
        if zone.zone_type == "RESTRICTED":
            alerts.append(
                {
                    "alert_type": "ZONE_INTRUSION",
                    "zone_id": str(zone.id),
                    "details": f"Vehicle entered restricted zone '{zone.name}'",
                }
            )
        elif zone.zone_type == "SPEED_LIMIT" and zone.speed_limit_kmh is not None:
            if speed_kmh > zone.speed_limit_kmh:
                alerts.append(
                    {
                        "alert_type": "SPEEDING",
                        "zone_id": str(zone.id),
                        "details": (
                            f"Speed {speed_kmh:.1f} km/h exceeds zone '{zone.name}' "
                            f"limit {zone.speed_limit_kmh:.1f} km/h"
                        ),
                    }
                )

    return alerts


IMPACT_ACCEL_THRESHOLD_KMH_PER_S = 25.0  # simplistic proxy for a collision-level deceleration


def detect_impact(prev_speed_kmh: float, curr_speed_kmh: float, dt_seconds: float) -> bool:
    if dt_seconds <= 0:
        return False
    delta = abs(curr_speed_kmh - prev_speed_kmh) / dt_seconds
    return delta > IMPACT_ACCEL_THRESHOLD_KMH_PER_S
