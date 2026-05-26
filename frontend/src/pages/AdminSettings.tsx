import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../stores/auth";
import { listUsers, inviteUser, listInvitedUsers, cancelInvitation } from "../api/admin";
import type { User } from "../types";

const STATUS_LABELS: Record<string, string> = {
  active: "正常",
  invited: "待激活",
  disabled: "已禁用",
};

export default function AdminSettings() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [tab, setTab] = useState<"users" | "invitations">("users");
  const [users, setUsers] = useState<User[]>([]);
  const [invitedUsers, setInvitedUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(false);

  // Invite form
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteMsg, setInviteMsg] = useState("");
  const [inviteError, setInviteError] = useState("");
  const [inviting, setInviting] = useState(false);

  useEffect(() => {
    if (user && user.role !== "admin") {
      navigate("/", { replace: true });
    }
  }, [user, navigate]);

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    try {
      const data = await listUsers({ limit: 100 });
      setUsers(data.items);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchInvited = useCallback(async () => {
    setLoading(true);
    try {
      const data = await listInvitedUsers({ limit: 100 });
      setInvitedUsers(data.items);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (tab === "users") fetchUsers();
    else fetchInvited();
  }, [tab, fetchUsers, fetchInvited]);

  const handleInvite = async (e: React.FormEvent) => {
    e.preventDefault();
    setInviteError("");
    setInviteMsg("");
    if (!inviteEmail.trim()) return;

    setInviting(true);
    try {
      await inviteUser(inviteEmail.trim());
      setInviteMsg(`已邀请 ${inviteEmail.trim()}，该用户可前往注册页面激活账号`);
      setInviteEmail("");
      fetchInvited();
    } catch (err: any) {
      setInviteError(err?.response?.data?.detail || "邀请失败");
    } finally {
      setInviting(false);
    }
  };

  const handleCancel = async (id: string, email: string) => {
    if (!confirm(`确定要撤销对 ${email} 的邀请吗？`)) return;
    await cancelInvitation(id);
    fetchInvited();
  };

  if (!user || user.role !== "admin") return null;

  return (
    <div className="detail-container">
      <div className="form-header">
        <button className="btn-back" onClick={() => navigate("/")}>
          &larr; 返回首页
        </button>
      </div>

      <h2>系统设置</h2>

      <div className="admin-tabs">
        <button
          className={`admin-tab ${tab === "users" ? "active" : ""}`}
          onClick={() => setTab("users")}
        >
          用户管理
        </button>
        <button
          className={`admin-tab ${tab === "invitations" ? "active" : ""}`}
          onClick={() => setTab("invitations")}
        >
          邀请管理
        </button>
      </div>

      {loading ? (
        <p className="home-empty">加载中...</p>
      ) : tab === "users" ? (
        <table className="doc-table">
          <thead>
            <tr>
              <th>名称</th>
              <th>邮箱</th>
              <th>角色</th>
              <th>状态</th>
              <th>注册时间</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id}>
                <td>{u.display_name}</td>
                <td>{u.email}</td>
                <td>
                  <span className={`badge ${u.role === "admin" ? "badge-admin" : ""}`}>
                    {u.role === "admin" ? "管理员" : "成员"}
                  </span>
                </td>
                <td>
                  <span className={`status-tag ${
                    u.status === "active" ? "status-ready" :
                    u.status === "invited" ? "status-processing" : "status-error"
                  }`}>
                    {STATUS_LABELS[u.status] || u.status}
                  </span>
                </td>
                <td>{new Date(u.created_at).toLocaleDateString("zh-CN")}</td>
              </tr>
            ))}
            {users.length === 0 && (
              <tr><td colSpan={5} className="home-empty">暂无用户</td></tr>
            )}
          </tbody>
        </table>
      ) : (
        <>
          <form className="invite-form" onSubmit={handleInvite}>
            <input
              type="email"
              placeholder="输入受邀者邮箱"
              value={inviteEmail}
              onChange={(e) => setInviteEmail(e.target.value)}
              required
            />
            <button type="submit" className="btn-primary" disabled={inviting}>
              {inviting ? "邀请中..." : "邀请用户"}
            </button>
          </form>
          {inviteError && <div className="login-error">{inviteError}</div>}
          {inviteMsg && <div className="login-success">{inviteMsg}</div>}

          <table className="doc-table" style={{ marginTop: 20 }}>
            <thead>
              <tr>
                <th>邮箱</th>
                <th>状态</th>
                <th>邀请时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              {invitedUsers.map((u) => (
                <tr key={u.id}>
                  <td>{u.email}</td>
                  <td>
                    <span className="status-tag status-processing">待激活</span>
                  </td>
                  <td>{new Date(u.created_at).toLocaleDateString("zh-CN")}</td>
                  <td>
                    <button
                      className="btn-sm btn-danger"
                      onClick={() => handleCancel(u.id, u.email)}
                    >
                      撤销
                    </button>
                  </td>
                </tr>
              ))}
              {invitedUsers.length === 0 && (
                <tr><td colSpan={4} className="home-empty">暂无待激活的邀请</td></tr>
              )}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}
