
import { useEffect, useState } from "react";
import API, { getApiError } from "../api";
import Alert from "../components/Alert";
import Navbar from "../components/Navbar";

const initialForm = {
  title: "",
  description: "",
  event_code: "",
  location: "",
  event_date: "",
  price: "",
  total_seats: "",
};

function formatDateForInput(value) {
  if (!value) return "";

  const date = new Date(value);
  const localDate = new Date(
    date.getTime() - date.getTimezoneOffset() * 60000
  );

  return localDate.toISOString().slice(0, 16);
}

export default function AdminDashboard() {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(initialForm);
  const [editingId, setEditingId] = useState(null);
  const [seatInputs, setSeatInputs] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Fetch events
  async function fetchEvents() {
    setLoading(true);

    try {
      const response = await API.get("/events/");
      setEvents(response.data);
    } catch (err) {
      setError(getApiError(err, "Unable to load events."));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchEvents();
  }, []);

  function handleChange(event) {
    setForm({
      ...form,
      [event.target.name]: event.target.value,
    });
  }

  function resetForm() {
    setForm(initialForm);
    setEditingId(null);
  }

  // Edit event
  function handleEdit(event) {
    setEditingId(event.id);

    setForm({
      title: event.title || "",
      description: event.description || "",
      event_code: event.event_code || "",
      location: event.location || "",
      event_date: formatDateForInput(event.event_date),
      price: String(event.price),
      total_seats: String(event.total_seats),
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // Create or update event
  async function handleSubmit(event) {
    event.preventDefault();

    setError("");
    setMessage("");
    setSaving(true);

    try {
      const payload = {
        title: form.title.trim(),
        description: form.description.trim() || null,
        location: form.location.trim(),
        event_date: new Date(form.event_date).toISOString(),
        price: Number(form.price),
        total_seats: Number(form.total_seats),
      };

      if (editingId) {
        await API.put(
          `/events/${editingId}`,
          payload
        );

        setMessage("Event updated successfully.");
      } else {
        await API.post("/events/", {
          ...payload,
          event_code: form.event_code.trim(),
        });

        setMessage("Event created successfully.");
      }

      resetForm();
      await fetchEvents();
    } catch (err) {
      setError(getApiError(err, "Unable to save event."));
    } finally {
      setSaving(false);
    }
  }

  // Delete event
  async function handleDelete(eventId) {
    if (!window.confirm("Are you sure you want to delete this event?")) {
      return;
    }

    setError("");
    setMessage("");

    try {
      await API.delete(`/events/${eventId}`);

      setMessage("Event deleted successfully.");
      await fetchEvents();
    } catch (err) {
      setError(getApiError(err, "Unable to delete event."));
    }
  }

  // Add seats
  async function handleAddSeats(eventId) {
    const seats = Number(seatInputs[eventId]);

    if (!Number.isInteger(seats) || seats <= 0) {
      setError("Enter a valid positive number of seats.");
      return;
    }

    setError("");
    setMessage("");

    try {
      await API.post(
        `/events/${eventId}/add-seats`,
        { seats }
      );

      setMessage("Seats added successfully.");

      setSeatInputs({
        ...seatInputs,
        [eventId]: "",
      });

      await fetchEvents();
    } catch (err) {
      setError(getApiError(err, "Unable to add seats."));
    }
  }

  return (
    <>
      <Navbar />

      <main className="mx-auto max-w-7xl px-5 py-10">
        <h1 className="text-3xl font-extrabold text-slate-900">
          Admin Dashboard
        </h1>

        <p className="mb-7 mt-2 text-slate-600">
          Manage events and ticket availability.
        </p>

        <Alert>{error}</Alert>
        <Alert type="success">{message}</Alert>

        {/* Create or update event */}
        <section className="panel mb-10">
          <h2 className="mb-5 text-xl font-bold">
            {editingId ? "Update Event" : "Create New Event"}
          </h2>

          <form
            onSubmit={handleSubmit}
            className="grid gap-4 md:grid-cols-2"
          >
            <label className="text-sm font-semibold">
              Event Title

              <input
                className="field mt-2"
                name="title"
                value={form.title}
                onChange={handleChange}
                minLength="3"
                required
              />
            </label>

            {!editingId && (
              <label className="text-sm font-semibold">
                Event Code

                <input
                  className="field mt-2"
                  name="event_code"
                  value={form.event_code}
                  onChange={handleChange}
                  minLength="3"
                  required
                />
              </label>
            )}

            <label className="text-sm font-semibold">
              Location

              <input
                className="field mt-2"
                name="location"
                value={form.location}
                onChange={handleChange}
                required
              />
            </label>

            <label className="text-sm font-semibold">
              Event Date

              <input
                className="field mt-2"
                type="datetime-local"
                name="event_date"
                value={form.event_date}
                onChange={handleChange}
                required
              />
            </label>

            <label className="text-sm font-semibold">
              Ticket Price

              <input
                className="field mt-2"
                type="number"
                name="price"
                value={form.price}
                onChange={handleChange}
                min="0.01"
                step="0.01"
                required
              />
            </label>

            <label className="text-sm font-semibold">
              Total Seats

              <input
                className="field mt-2"
                type="number"
                name="total_seats"
                value={form.total_seats}
                onChange={handleChange}
                min="1"
                step="1"
                required
              />
            </label>

            <label className="text-sm font-semibold md:col-span-2">
              Description

              <textarea
                className="field mt-2"
                name="description"
                rows="3"
                value={form.description}
                onChange={handleChange}
              />
            </label>

            <div className="flex gap-3 md:col-span-2">
              <button
                className="btn-primary"
                disabled={saving}
              >
                {saving
                  ? "Saving..."
                  : editingId
                  ? "Update Event"
                  : "Create Event"}
              </button>

              {editingId && (
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={resetForm}
                >
                  Cancel
                </button>
              )}
            </div>
          </form>
        </section>

        {/* Event management */}
        <section>
          <h2 className="mb-5 text-xl font-bold">
            Manage Events
          </h2>

          {loading ? (
            <div className="panel">Loading events...</div>
          ) : events.length === 0 ? (
            <div className="panel text-center">
              No events available.
            </div>
          ) : (
            <div className="grid gap-5 lg:grid-cols-2">
              {events.map((event) => (
                <article key={event.id} className="panel">
                  <h3 className="text-xl font-bold">
                    {event.title}
                  </h3>

                  <p className="mt-2 text-sm text-slate-600">
                    Code: {event.event_code}
                  </p>

                  <p className="mt-1 text-sm text-slate-600">
                    Location: {event.location}
                  </p>

                  <p className="mt-1 text-sm text-slate-600">
                    Price: ₹{event.price}
                  </p>

                  <p className="mt-1 text-sm text-slate-600">
                    Available Seats: {event.available_seats}
                  </p>

                  <p className="mt-1 text-sm text-slate-600">
                    Total Seats: {event.total_seats}
                  </p>

                  <div className="mt-4 flex flex-wrap gap-3">
                    <button
                      className="btn-secondary"
                      onClick={() => handleEdit(event)}
                    >
                      Edit
                    </button>

                    <button
                      className="btn-danger"
                      onClick={() => handleDelete(event.id)}
                    >
                      Delete
                    </button>
                  </div>

                  <div className="mt-5 flex flex-wrap gap-3 border-t pt-4">
                    <input
                      className="field max-w-40"
                      type="number"
                      min="1"
                      step="1"
                      placeholder="Number of seats"
                      value={seatInputs[event.id] || ""}
                      onChange={(e) =>
                        setSeatInputs({
                          ...seatInputs,
                          [event.id]: e.target.value,
                        })
                      }
                    />

                    <button
                      className="btn-primary"
                      onClick={() => handleAddSeats(event.id)}
                    >
                      Add Seats
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </main>
    </>
  );
}
