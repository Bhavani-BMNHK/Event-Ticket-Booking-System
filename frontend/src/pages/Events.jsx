
import { useEffect, useState } from "react";
import API, { getApiError } from "../api";
import Alert from "../components/Alert";
import Navbar from "../components/Navbar";

export default function Events() {
  const [events, setEvents] = useState([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [bookingId, setBookingId] = useState(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Fetch upcoming events
  async function fetchEvents(searchTerm = "") {
    setLoading(true);
    setError("");

    try {
      const response = searchTerm.trim()
        ? await API.get("/events/search", {
            params: { q: searchTerm },
          })
        : await API.get("/events/");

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

  // Search events
  function handleSearch(event) {
    event.preventDefault();
    fetchEvents(search);
  }

  // Book tickets
  async function handleBooking(eventItem) {
    const input = window.prompt(
      `Enter number of tickets for ${eventItem.title}:`,
      "1"
    );

    if (input === null) return;

    const tickets = Number(input);

    if (!Number.isInteger(tickets) || tickets <= 0) {
      setError("Enter a valid positive number of tickets.");
      return;
    }

    if (tickets > eventItem.available_seats) {
      setError(`Only ${eventItem.available_seats} seats are available.`);
      return;
    }

    setError("");
    setMessage("");
    setBookingId(eventItem.id);

    try {
      const response = await API.post(
        `/events/${eventItem.id}/book`,
        { tickets }
      );

      setMessage(
        response.data.message || "Tickets booked successfully!"
      );

      await fetchEvents(search);
    } catch (err) {
      setError(getApiError(err, "Booking failed."));
    } finally {
      setBookingId(null);
    }
  }

  return (
    <>
      <Navbar />

      <main className="mx-auto max-w-7xl px-5 py-10">
        <h1 className="text-3xl font-extrabold text-slate-900">
          Discover Events
        </h1>

        <p className="mb-7 mt-2 text-slate-600">
          Explore upcoming events and book your tickets.
        </p>

        {/* Search form */}
        <form
          onSubmit={handleSearch}
          className="mb-8 flex flex-col gap-3 sm:flex-row"
        >
          <input
            className="field flex-1"
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search events..."
          />

          <button className="btn-primary" type="submit">
            Search
          </button>

          <button
            className="btn-secondary"
            type="button"
            onClick={() => {
              setSearch("");
              fetchEvents("");
            }}
          >
            Reset
          </button>
        </form>

        <Alert>{error}</Alert>
        <Alert type="success">{message}</Alert>

        {/* Events list */}
        {loading ? (
          <div className="panel text-center">
            Loading events...
          </div>
        ) : events.length === 0 ? (
          <div className="panel py-12 text-center">
            <h2 className="text-xl font-bold">
              No events found
            </h2>
            <p className="mt-2 text-slate-500">
              Please check back later.
            </p>
          </div>
        ) : (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {events.map((item) => (
              <div
                key={item.id}
                className="rounded-2xl border bg-white p-6 shadow-soft transition hover:-translate-y-1"
              >
                <span className="rounded-full bg-blue-100 px-3 py-1 text-xs font-bold text-blue-700">
                  {item.event_code}
                </span>

                <h2 className="mt-4 text-xl font-bold text-slate-900">
                  {item.title}
                </h2>

                <p className="mt-2 text-sm text-slate-600">
                  {item.description || "No description available."}
                </p>

                <div className="mt-5 space-y-2 text-sm text-slate-700">
                  <p>
                    <strong>Location:</strong> {item.location}
                  </p>

                  <p>
                    <strong>Date:</strong>{" "}
                    {new Date(item.event_date).toLocaleString()}
                  </p>

                  <p>
                    <strong>Price:</strong> ₹{item.price}
                  </p>

                  <p>
                    <strong>Available seats:</strong>{" "}
                    {item.available_seats}
                  </p>
                </div>

                <button
                  onClick={() => handleBooking(item)}
                  disabled={
                    item.available_seats <= 0 ||
                    bookingId === item.id
                  }
                  className="btn-primary mt-6 w-full"
                >
                  {bookingId === item.id
                    ? "Booking..."
                    : item.available_seats <= 0
                    ? "Sold Out"
                    : "Book Tickets"}
                </button>
              </div>
            ))}
          </div>
        )}
      </main>
    </>
  );
}
