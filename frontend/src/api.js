const API_BASE = "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed: ${response.status}`);
  }
  return response.json();
}

export const api = {
  seed: () => request("/seed", { method: "POST" }),
  listAppointments: () => request("/appointments"),
  generateQueue: (appointmentIds) =>
    request("/generate-queue", {
      method: "POST",
      body: JSON.stringify({ appointment_ids: appointmentIds }),
    }),
  review: (appointmentId, payload) =>
    request(`/appointments/${appointmentId}/review`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
  dispatch: (appointmentId) =>
    request(`/appointments/${appointmentId}/dispatch`, {
      method: "POST",
    }),
};
