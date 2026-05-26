import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../stores/auth";
import { setupPassword as setupPasswordApi } from "../api/auth";
import { getMe } from "../api/user";

export default function SetupPassword() {
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const { setUser, logout } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (password.length < 6) {
      setError("密码长度不能少于6位");
      return;
    }
    if (password !== confirm) {
      setError("两次输入的密码不一致");
      return;
    }

    setLoading(true);
    try {
      await setupPasswordApi(password);
      const user = await getMe();
      setUser(user);
      navigate("/", { replace: true });
    } catch (err: any) {
      const msg = err?.response?.data?.detail || "设置密码失败";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <form className="login-form" onSubmit={handleSubmit}>
        <h1>MyKnowledge</h1>
        <p className="login-subtitle">首次登录，请设置密码</p>

        {error && <div className="login-error">{error}</div>}

        <label htmlFor="password">新密码</label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="至少6位"
          autoComplete="new-password"
          required
        />

        <label htmlFor="confirm">确认密码</label>
        <input
          id="confirm"
          type="password"
          value={confirm}
          onChange={(e) => setConfirm(e.target.value)}
          placeholder="再次输入密码"
          autoComplete="new-password"
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? "设置中..." : "设置密码并进入"}
        </button>

        <p className="login-footer">
          <button
            type="button"
            className="btn-link"
            onClick={() => {
              logout();
              navigate("/login");
            }}
          >
            退出登录
          </button>
        </p>
      </form>
    </div>
  );
}
