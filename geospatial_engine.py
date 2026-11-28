# geospatial_engine.py
# ==============================================================================
# NIRVYTH Geospatial Tactical Intelligence (GEOINT) & Intercept Engine
# Calculates Haversine distances, ETA & nearest UP Police Dial 112 PRV vehicle routing.
# ==============================================================================

import math
from config import PATROL_UNITS

class GeospatialEngine:
    def __init__(self):
        self.patrol_units = list(PATROL_UNITS)

    def haversine_distance_meters(self, lat1, lon1, lat2, lon2):
        """Calculates great-circle distance between two GPS coordinates in meters."""
        R = 6371000.0  # Earth radius in meters
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = (math.sin(delta_phi / 2.0) ** 2 +
             math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2)
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
        return R * c

    def find_nearest_patrol_unit(self, incident_lat, incident_lon):
        """Identifies closest available UP Police Dial 112 PRV vehicle and estimates ETA."""
        best_unit = None
        min_dist_m = float("inf")

        for unit in self.patrol_units:
            dist_m = self.haversine_distance_meters(incident_lat, incident_lon, unit["lat"], unit["lon"])
            if dist_m < min_dist_m:
                min_dist_m = dist_m
                best_unit = unit

        # Realistic urban & crowd corridor patrol speed: 32 km/h (8.88 m/s) with 1.30 road curvature factor
        speed_mps = 8.88
        effective_dist_m = min_dist_m * 1.30
        eta_seconds = max(20, int(effective_dist_m / speed_mps))
        mins = eta_seconds // 60
        secs = eta_seconds % 60
        eta_str = f"{mins}m {secs:02d}s" if mins > 0 else f"{secs}s"

        return {
            "selected_unit": best_unit,
            "straight_distance_meters": round(min_dist_m, 1),
            "estimated_road_meters": round(effective_dist_m, 1),
            "eta_formatted": eta_str,
            "eta_seconds": eta_seconds,
            "target_lat": incident_lat,
            "target_lon": incident_lon
        }

    def get_tactical_zones(self):
        """Returns tactical GeoJSON polygon features for Prayagraj Maha Kumbh / UP Sector."""
        return [
            {
                "zone_id": "ZONE_RED_01",
                "name": "High-Density Ghat Corridor (Sangam Sector 4 - Prayagraj Maha Kumbh)",
                "risk_tier": "CRITICAL_RED",
                "color": "#ef4444",
                "center": [25.4282, 81.8845]
            },
            {
                "zone_id": "ZONE_AMBER_02",
                "name": "Pilgrim Choke Point - Pontoon Bridge 3 & Transit Corridor",
                "risk_tier": "CROWD_WATCH_AMBER",
                "color": "#f59e0b",
                "center": [25.4310, 81.8820]
            },
            {
                "zone_id": "ZONE_GREEN_03",
                "name": "Designated Medical Evacuation & UP 112 Command Post (Sector 1)",
                "risk_tier": "SAFE_HAVEN_GREEN",
                "color": "#10b981",
                "center": [25.4255, 81.8890]
            }
        ]
