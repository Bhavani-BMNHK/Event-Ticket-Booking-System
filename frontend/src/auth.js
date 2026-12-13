
export function getToken() {
  return localStorage.getItem("token");
}

export function getUserFromToken() {
  const token = getToken();

  if (!token) return null;

  try {
    const payload = token.split(".")[1];

    const base64 = payload
      .replace(/-/g, "+")
      .replace(/_/g, "/");

    const decoded = atob(
      base64 + "=".repeat((4 - (base64.length % 4)) % 4)
    );

    return JSON.parse(decoded);
  } catch {
    return null;
  }
}

export function isAuthenticated() {
  const user = getUserFromToken();

  if (!user) return false;

  if (user.exp && user.exp * 1000 < Date.now()) {
    logout();
    return false;
  }

  return true;
}

export function isAdmin() {
  const user = getUserFromToken();
  return user?.role === "admin";
}

export function logout() {
  localStorage.removeItem("token");
}
