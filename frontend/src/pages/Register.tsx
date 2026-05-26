import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../stores/auth";
import { register as registerApi } from "../api/auth";
import { getMe } from "../api/user";

export default function Register() {
  const [email, setEmail] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const { isAuthenticated, login } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    if (isAuthenticated) {
      navigate("/", { replace: true });
    }
  }, [isAuthenticated, navigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (password.length < 6) {
      setError("密码长度不能少于6位");
      return;
    }
    if (password !== confirmPassword) {
      setError("两次输入的密码不一致");
      return;
    }

    setLoading(true);
    try {
      const resp = await registerApi({ email, display_name: displayName, password });
      localStorage.setItem("access_token", resp.access_token);
      const user = await getMe();
      login(resp.access_token, user);
      navigate("/", { replace: true });
    } catch (err: any) {
      setError(err?.response?.data?.detail || "注册失败，请稍后重试");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <form className="login-form" onSubmit={handleSubmit}>
        <h1>MyKnowledge</h1>
        <p className="login-subtitle">注册账号</p>

        {error && <div className="login-error">{error}</div>}

        <label htmlFor="email">邮箱</label>
        <input
          id="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="your@email.com"
          autoComplete="email"
          required
        />

        <label htmlFor="displayName">显示名称</label>
        <input
          id="displayName"
          type="text"
          value={displayName}
          onChange={(e) => setDisplayName(e.target.value)}
          placeholder="您的姓名或昵称"
          required
        />

        <label htmlFor="regPassword">密码</label>
        <input
          id="regPassword"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="至少6位"
          autoComplete="new-password"
          required
        />

        <label htmlFor="regConfirm">确认密码</label>
        <input
          id="regConfirm"
          type="password"
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
          placeholder="再次输入密码"
          autoComplete="new-password"
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? "注册中..." : "注册"}
        </button>

        <p className="login-footer">
          已有账号？<Link to="/login">立即登录</Link>
        </p>
      </form>
    </div>
  );
}
