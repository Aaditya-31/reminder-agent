import { useEffect, useState } from "react";
import { api } from "./api";

const CHANNELS = ["sms", "email", "phone_call"];

function formatDate(value) {
  return new Date(value).toLocaleString();
}

export default function App() {
  const [appointments, setAppointments] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function refresh() {
    setLoading(true);
    setError("");
    try {
      const data = await api.listAppointments();
      setAppointments(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  function toggle(id) {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  }

  async function onSeed() {
    setLoading(true);
    setError("");
    try {
      await api.seed();
      setSelectedIds([]);
      await refresh();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function onGenerateQueue() {
    if (selectedIds.length === 0) {
      setError("Select at least one appointment first.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      await api.generateQueue(selectedIds);
      await refresh();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function onApprove(item) {
    setLoading(true);
    setError("");
    try {
      await api.review(item.id, {
        channel: item.channel || "sms",
        approved_message: item.approved_message || item.draft_message || "",
      });
      await refresh();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function onDispatch(item) {
    setLoading(true);
    setError("");
    try {
      await api.dispatch(item.id);
      await refresh();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function updateLocal(id, field, value) {
    setAppointments((prev) =>
      prev.map((item) => (item.id === id ? { ...item, [field]: value } : item))
    );
  }

  return (
    <div className="page">
      <h1>Appointment Reminder Agent</h1>
      <p className="hint">
        Flow: seed data - select appointments - generate drafts - edit - approve -
        dispatch.
      </p>

      <div className="toolbar">
        <button onClick={onSeed} disabled={loading}>
          1) Seed Demo Data
        </button>
        <button onClick={onGenerateQueue} disabled={loading}>
          2) Generate Reminder Queue
        </button>
        <button onClick={refresh} disabled={loading}>
          Refresh
        </button>
      </div>

      {error ? <p className="error">{error}</p> : null}
      {loading ? <p>Loading...</p> : null}

      <div className="list">
        {appointments.map((item) => (
          <div key={item.id} className="card">
            <div className="row">
              <label>
                <input
                  type="checkbox"
                  checked={selectedIds.includes(item.id)}
                  onChange={() => toggle(item.id)}
                />
                Include
              </label>
              <span className="status">{item.status}</span>
            </div>

            <h3>
              {item.patient_name} ({item.age})
            </h3>
            <p>
              <strong>Appointment:</strong> {item.appointment_type}
            </p>
            <p>
              <strong>Time:</strong> {formatDate(item.scheduled_for)}
            </p>

            <label>Channel</label>
            <select
              value={item.channel || "sms"}
              onChange={(e) => updateLocal(item.id, "channel", e.target.value)}
            >
              {CHANNELS.map((channel) => (
                <option key={channel} value={channel}>
                  {channel}
                </option>
              ))}
            </select>

            <label>Draft Message</label>
            <textarea
              value={item.approved_message || item.draft_message || ""}
              onChange={(e) =>
                updateLocal(item.id, "approved_message", e.target.value)
              }
              rows={4}
            />

            <div className="row gap">
              <button
                onClick={() => onApprove(item)}
                disabled={loading || !item.draft_message}
              >
                Approve
              </button>
              <button
                onClick={() => onDispatch(item)}
                disabled={loading || item.status !== "approved"}
              >
                Dispatch (DB only)
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
