import { useState } from "react";

interface Props {
  onSearch: (query: string, mode: "semantic" | "keyword" | "hybrid") => void;
  initialMode?: "semantic" | "keyword" | "hybrid";
  placeholder?: string;
  loading?: boolean;
}

const modes: { value: "semantic" | "keyword" | "hybrid"; label: string }[] = [
  { value: "semantic", label: "语义搜索" },
  { value: "keyword", label: "关键字搜索" },
  { value: "hybrid", label: "混合搜索" },
];

export default function SearchBar({ onSearch, initialMode = "hybrid", placeholder, loading }: Props) {
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<"semantic" | "keyword" | "hybrid">(initialMode);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = query.trim();
    if (!trimmed) return;
    onSearch(trimmed, mode);
  };

  return (
    <div className="search-section">
      <form className="search-form" onSubmit={handleSubmit}>
        <input
          type="text"
          className="search-input"
          placeholder={placeholder || "输入您的问题..."}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button type="submit" className="btn-primary search-submit" disabled={loading}>
          {loading ? "搜索中..." : "搜索"}
        </button>
      </form>
      <div className="search-mode-tabs">
        {modes.map((m) => (
          <button
            key={m.value}
            className={`search-mode-tab ${mode === m.value ? "active" : ""}`}
            onClick={() => setMode(m.value)}
          >
            {m.label}
          </button>
        ))}
      </div>
    </div>
  );
}
