import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./stores/auth";
import AuthGuard from "./components/AuthGuard";
import Login from "./pages/Login";
import Register from "./pages/Register";
import SetupPassword from "./pages/SetupPassword";
import Home from "./pages/Home";
import KBForm from "./pages/KBForm";
import KBDetail from "./pages/KBDetail";
import Profile from "./pages/Profile";
import AdminSettings from "./pages/AdminSettings";

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route
            path="/setup-password"
            element={
              <AuthGuard>
                <SetupPassword />
              </AuthGuard>
            }
          />
          <Route
            path="/"
            element={
              <AuthGuard>
                <Home />
              </AuthGuard>
            }
          />
          <Route
            path="/kb/create"
            element={
              <AuthGuard>
                <KBForm mode="create" />
              </AuthGuard>
            }
          />
          <Route
            path="/kb/:id"
            element={
              <AuthGuard>
                <KBDetail />
              </AuthGuard>
            }
          />
          <Route
            path="/kb/:id/edit"
            element={
              <AuthGuard>
                <KBForm mode="edit" />
              </AuthGuard>
            }
          />
          <Route
            path="/profile"
            element={
              <AuthGuard>
                <Profile />
              </AuthGuard>
            }
          />
          <Route
            path="/admin"
            element={
              <AuthGuard>
                <AdminSettings />
              </AuthGuard>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
