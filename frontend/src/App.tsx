import { useState } from "react";
import Dashboard from "./pages/Dashboard";
import Documents from "./pages/Documents";
import Facts from "./pages/Facts";
import Timeline from "./pages/Timeline";
import Actions from "./pages/Actions";
import Legal from "./pages/Legal";
import Panel from "./pages/Panel";
import Search from "./pages/Search";
import Export from "./pages/Export";

const TABS = [
  { key: "dashboard", label: "Dashboard", el: <Dashboard /> },
  { key: "documents", label: "Documents", el: <Documents /> },
  { key: "facts", label: "Facts", el: <Facts /> },
  { key: "timeline", label: "Timeline", el: <Timeline /> },
  { key: "actions", label: "Actions", el: <Actions /> },
  { key: "legal", label: "Legal Research", el: <Legal /> },
  { key: "panel", label: "Perspective Panel", el: <Panel /> },
  { key: "search", label: "Search", el: <Search /> },
  { key: "export", label: "Lawyer Packet", el: <Export /> },
];

export default function App() {
  const [tab, setTab] = useState("dashboard");
  const active = TABS.find((t) => t.key === tab)!;

  return (
    <div className="app">
      <aside className="sidebar">
        <h1>California Tenant Rights</h1>
        <div className="sub">Case Intelligence System · runs locally · private</div>
        {TABS.map((t) => (
          <button
            key={t.key}
            className={"nav-item" + (t.key === tab ? " active" : "")}
            onClick={() => setTab(t.key)}
          >
            {t.label}
          </button>
        ))}
        <div className="nav-spacer" />
        <div className="disclaimer">
          Not a lawyer. This tool organizes documents and research to help you prepare for a
          qualified California housing attorney. It does not provide legal advice.
        </div>
      </aside>
      <main className="main">{active.el}</main>
    </div>
  );
}
