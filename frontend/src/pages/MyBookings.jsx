
import { useEffect, useState } from "react";
import API, { getApiError } from "../api";
import Alert from "../components/Alert";
import Navbar from "../components/Navbar";

export default function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Fetch current user's bookings
  async function fetchBookings() {
    setLoading(true);
    setError("");

    try {
      const response = await API.get("/bookings/me");
      setBookings(response.data);
    } catch (err) {
      setError(
        getApiError(err, "Unable to load your bookings.")
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchBookings();
  }, []);

  // Cancel booking
  async function handleCancel(bookingId) {
    const confirmed = window.confirm(
      "Are you sure you want to cancel this booking?"
    );

    if (!confirmed) return;

    setBusyId(bookingId);
    setError("");
    setMessage("");

    try {
      const response = await API.post(
        `/bookings/${bookingId}/cancel`
      );

      setMessage(
        response.data.message || "Booking cancelled successfully."
      );

      await fetchBookings();
    } catch (err) {
      setError(
        getApiError(err, "Unable to cancel booking.")
      );
    } finally {
      setBusyId(null);
    }
  }

  return (
    <>
      <Navbar />

      <main className="mx-auto max-w-6xl px-5 py-10">
        <h1 className="text-3xl font-extrabold text-slate-900">
          My Bookings
        </h1>

        <p className="mb-7 mt-2 text-slate-600">
          View your booking history and manage your tickets.
        </p>

        <Alert>{error}</Alert>
        <Alert type="success">{message}</Alert>

        {loading ? (
          <div className="panel text-center">
            Loading bookings...
          </div>
        ) : bookings.length === 0 ? (
          <div className="panel py-12 text-center">
            <h2 className="text-xl font-bold">
              No bookings found
            </h2>

            <p className="mt-2 text-slate-500">
              Browse upcoming events to book your first ticket.
            </p>
          </div>
        ) : (
          <div className="space-y-5">
            {bookings.map((booking) => (
              <div key={booking.id} className="panel">
                <div className="flex flex-col justify-between gap-5 sm:flex-row">
                  <div>
                    <h2 className="text-xl font-bold">
                      {booking.event_title ||
                        `Event #${booking.event_id}`}
                    </h2>

                    <p className="mt-2 text-sm text-slate-600">
                      Booking ID: {booking.id}
                    </p>

                    <p className="mt-1 text-sm text-slate-600">
                      Event Code: {booking.event_code || "—"}
                    </p>

                    <p className="mt-1 text-sm text-slate-600">
                      Location: {booking.event_location || "—"}
                    </p>

                    <p className="mt-1 text-sm text-slate-600">
                      Event Date:{" "}
                      {booking.event_date
                        ? new Date(
                            booking.event_date
                          ).toLocaleString()
                        : "—"}
                    </p>

                    <p className="mt-1 text-sm text-slate-600">
                      Booking Date:{" "}
                      {booking.booking_date
                        ? new Date(
                            booking.booking_date
                          ).toLocaleString()
                        : "—"}
                    </p>
                  </div>

                  <div className="sm:text-right">
                    <span
                      className={`rounded-full px-3 py-1 text-xs font-bold ${
                        booking.status === "confirmed"
                          ? "bg-green-100 text-green-800"
                          : "bg-slate-100 text-slate-600"
                      }`}
                    >
                      {booking.status}
                    </span>

                    <p className="mt-4 text-sm text-slate-500">
                      Tickets
                    </p>

                    <p className="text-2xl font-bold">
                      {booking.tickets}
                    </p>

                    <p className="mt-2 text-sm text-slate-500">
                      Total Price
                    </p>

                    <p className="text-xl font-bold">
                      ₹{Number(booking.total_price).toFixed(2)}
                    </p>

                    {booking.status === "confirmed" && (
                      <button
                        onClick={() =>
                          handleCancel(booking.id)
                        }
                        disabled={busyId === booking.id}
                        className="btn-danger mt-4 w-full"
                      >
                        {busyId === booking.id
                          ? "Cancelling..."
                          : "Cancel Booking"}
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </>
  );
}
