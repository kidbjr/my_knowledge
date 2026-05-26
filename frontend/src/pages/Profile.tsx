import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../stores/auth";
import { updateMe, changePassword } from "../api/user";

export default function Profile() {
  const { user, setUser } = useAuth();
  const navigate = useNavigate();

  const [displayName, setDisplayName] = useState(user?.display_name || "");
  const [nameMsg, setNameMsg] = useState("");
  const [saving, setSaving] = useState(false);

  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [pwConfirm, setPwConfirm] = useState("");
  const [pwMsg, setPwMsg] = useState("");
  const [pwError, setPwError] = useState("");
  const [pwLoading, setPwLoading] = useState(false);

  const handleSaveName = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!displayName.trim()) return;
    setSaving(true);
    try {
      const updated = await updateMe({ display_name: displayName.trim() });
      setUser(updated);
      setNameMsg("保存成功");
      setTimeout(() => setNameMsg(""), 2000);
    } catch {
      setNameMsg("保存失败");
    } finally {
      setSaving(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwError("");
    setPwMsg("");

    if (newPassword.length < 6) {
      setPwError("新密码长度不能少于6位");
      return;
    }
    if (newPassword !== pwConfirm) {
      setPwError("两次输入的密码不一致");
      return;
    }

    setPwLoading(true);
    try {
      await changePassword({ old_password: oldPassword, new_password: newPassword });
      setPwMsg("密码修改成功");
      setOldPassword("");
      setNewPassword("");
      setPwConfirm("");
    } catch (err: any) {
      setPwError(err?.response?.data?.detail || "修改失败");
    } finally {
      setPwLoading(false);
    }
  };

  if (!user) {
    return (
      <div className="detail-container">
        <p className="home-empty">加载中...</p>
      </div>
    );
  }

  return (
    <div className="detail-container">
      <div className="form-header">
        <button className="btn-back" onClick={() => navigate("/")}>
          &larr; 返回首页
        </button>
      </div>

      <h2>个人中心</h2>

      <div className="profile-grid">
        {/* User info card */}
        <div className="profile-card">
          <div className="profile-avatar">
            {user.display_name.charAt(0).toUpperCase()}
          </div>
          <div className="profile-info">
            <h3>{user.display_name}</h3>
            <p>{user.email}</p>
            <p className="profile-meta">
              <span className={`badge ${user.role === "admin" ? "badge-admin" : ""}`}>
                {user.role === "admin" ? "管理员" : "成员"}
              </span>
              <span>注册时间: {new Date(user.created_at).toLocaleDateString("zh-CN")}</span>
            </p>
          </div>
        </div>

        {/* Edit display name */}
        <div className="profile-card">
          <h4>编辑名称</h4>
          <form onSubmit={handleSaveName}>
            <input
              type="text"
              value={displayName}
              onChange={(e) => setDisplayName(e.target.value)}
              required
            />
            <button type="submit" className="btn-primary" disabled={saving}>
              {saving ? "保存中..." : "保存"}
            </button>
            {nameMsg && <span className="profile-msg">{nameMsg}</span>}
          </form>
        </div>

        {/* Change password — only if password already set */}
        {user.has_password && (
          <div className="profile-card">
            <h4>修改密码</h4>
            <form onSubmit={handleChangePassword}>
              <label>旧密码</label>
              <input
                type="password"
                value={oldPassword}
                onChange={(e) => setOldPassword(e.target.value)}
                required
              />
              <label>新密码</label>
              <input
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="至少6位"
                required
              />
              <label>确认新密码</label>
              <input
                type="password"
                value={pwConfirm}
                onChange={(e) => setPwConfirm(e.target.value)}
                required
              />
              <button type="submit" className="btn-primary" disabled={pwLoading}>
                {pwLoading ? "修改中..." : "修改密码"}
              </button>
              {pwError && <div className="login-error">{pwError}</div>}
              {pwMsg && <span className="profile-msg">{pwMsg}</span>}
            </form>
          </div>
        )}
      </div>
    </div>
  );
}
