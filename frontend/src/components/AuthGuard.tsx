import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../stores/auth";

export default function AuthGuard({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, user } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  // Force password setup for users without password
  if (
    user &&
    !user.has_password &&
    location.pathname !== "/setup-password"
  ) {
    return <Navigate to="/setup-password" replace />;
  }

  return <>{children}</>;
}
