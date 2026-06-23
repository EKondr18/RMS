import axios from "axios";

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000",
});

export interface Flight {
  id: string;
  flight_number: string;
  airline_iata: string;
  direction: "ARRIVAL" | "DEPARTURE";
  category: "DOMESTIC" | "INTERNATIONAL";
  status: string;
  aircraft_type: string;
  aircraft_reg?: string | null;
  origin_iata?: string | null;
  destination_iata?: string | null;
  scheduled_time: string;
  estimated_time?: string | null;
  actual_time?: string | null;
  pax_count: number;
}

export interface Stand {
  id: string;
  code: string;
  stand_type: "CONTACT" | "REMOTE";
  max_wingspan_m: number;
  compatible_aircraft_types: string;
  distance_weight: number;
  supports_international: boolean;
  is_active: boolean;
}

export interface StandAssignment {
  id: string;
  flight_id: string;
  stand_id: string;
  start_time: string;
  end_time: string;
  is_optimized: boolean;
  is_manual_lock: boolean;
}

export interface CheckInDesk {
  id: string;
  code: string;
  zone: string;
  throughput_per_hour: number;
  is_active: boolean;
}

export interface CheckInAssignment {
  id: string;
  flight_id: string;
  desk_id: string;
  start_time: string;
  end_time: string;
}

export interface MilestoneCatalogEntry {
  code: string;
  name: string;
}

export interface MilestoneRecord {
  id: string;
  flight_id: string;
  code: string;
  timestamp: string;
  source: string;
}

export interface VehicleLatest {
  vehicle_id: string;
  code: string;
  vehicle_type: string;
  engine_locked: boolean;
  position: { x: number; y: number; speed_kmh: number; timestamp: string } | null;
  maintenance_due_in_hours: number;
}

export interface GeofenceAlert {
  id: string;
  vehicle_id: string;
  zone_id: string | null;
  timestamp: string;
  alert_type: string;
  details: string | null;
}

export const FlightsAPI = {
  list: () => apiClient.get<Flight[]>("/api/flights").then((r) => r.data),
};

export const StandsAPI = {
  list: () => apiClient.get<Stand[]>("/api/stands").then((r) => r.data),
  assignments: () => apiClient.get<StandAssignment[]>("/api/stands/assignments").then((r) => r.data),
  optimize: (params?: { window_start?: string; window_end?: string }) =>
    apiClient.post("/api/stands/optimize", null, { params }).then((r) => r.data),
};

export const CheckInAPI = {
  desks: () => apiClient.get<CheckInDesk[]>("/api/checkin/desks").then((r) => r.data),
  assignments: () => apiClient.get<CheckInAssignment[]>("/api/checkin/assignments").then((r) => r.data),
  optimize: (payload: { window_start: string; window_end: string; interval_minutes?: number }) =>
    apiClient.post("/api/checkin/optimize", payload).then((r) => r.data),
};

export const MilestonesAPI = {
  catalog: () => apiClient.get<MilestoneCatalogEntry[]>("/api/milestones/catalog").then((r) => r.data),
  forFlight: (flightId: string) =>
    apiClient.get<MilestoneRecord[]>(`/api/flights/${flightId}/milestones`).then((r) => r.data),
  set: (flightId: string, code: string, timestamp: string) =>
    apiClient
      .put(`/api/flights/${flightId}/milestones`, { code, timestamp, source: "MANUAL" })
      .then((r) => r.data),
};

export const GfmAPI = {
  latest: () => apiClient.get<VehicleLatest[]>("/api/gfm/positions/latest").then((r) => r.data),
  alerts: () => apiClient.get<GeofenceAlert[]>("/api/gfm/alerts").then((r) => r.data),
};
