
export default function Alert({ children, type = "error" }) {
  if (!children) return null;

  const styles =
    type === "success"
      ? "bg-green-100 text-green-800 border-green-300"
      : "bg-red-100 text-red-800 border-red-300";

  return (
    <div className={`mb-4 rounded-lg border p-3 text-sm ${styles}`}>
      {children}
    </div>
  );
}
