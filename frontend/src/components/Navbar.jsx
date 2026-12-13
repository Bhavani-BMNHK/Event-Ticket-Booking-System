
import { Link, useNavigate } from "react-router-dom";
import { isAdmin, logout } from "../auth";

export default function Navbar() {
  const navigate = useNavigate();
  const admin = isAdmin();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <nav className="bg-slate-900 px-5 py-4 text-white shadow-lg">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4">

        <Link
          to="/events"
          className="text-xl font-extrabold"
        >
          EventBooking
        </Link>

        <div className="flex flex-wrap items-center gap-5 text-sm font-medium">

          <Link
            to="/events"
            className="hover:text-blue-300"
          >
            Events
          </Link>

          <Link
            to="/my-bookings"
            className="hover:text-blue-300"
          >
            My Bookings
          </Link>

          {admin && (
            <Link
              to="/admin"
              className="hover:text-blue-300"
            >
              Admin Dashboard
            </Link>
          )}

          <button
            onClick={handleLogout}
            className="rounded-lg bg-red-600 px-4 py-2 hover:bg-red-700"
          >
            Logout
          </button>

        </div>
      </div>
    </nav>
  );
}
