export interface DocumentRec {
  id: number;
  filename: string;
  doc_type: string;
  mime_type?: string;
  ocr_used: number;
  extracted_text?: string;
  notes?: string;
  created_at: string;
}

export interface Fact {
  id: number;
  document_id?: number;
  fact: string;
  category: string;
  source?: string;
  confidence: string;
  needs_verification: number;
  created_at: string;
}

export interface TimelineEvent {
  id: number;
  event_date?: string;
  event: string;
  document_id?: number;
  document_source?: string;
  confidence: string;
  status: string;
}

export interface LegalEntry {
  id: number;
  title: string;
  citation?: string;
  category?: string;
  summary?: string;
  relevance?: string;
  uncertainty?: string;
  source_url?: string;
}

export interface Agent {
  key: string;
  name: string;
  role: string;
  focus: string[];
}

export interface Analysis {
  id: number;
  agent_key: string;
  agent_name: string;
  content: string;
  is_red_team: number;
  model_used?: string;
  created_at: string;
}

export interface Summary {
  documents: number;
  facts: number;
  facts_need_verification: number;
  timeline_events: number;
  unknowns: number;
  analyses: number;
  legal_entries: number;
  open_actions: number;
  done_actions: number;
  ai_configured: boolean;
}

export interface ActionItem {
  id: number;
  title: string;
  category: string;
  notes?: string;
  priority: string;
  status: string;
  created_at?: string;
  updated_at?: string;
}

export interface SearchResults {
  query: string;
  documents: DocumentRec[];
  facts: Fact[];
  timeline: TimelineEvent[];
  legal: LegalEntry[];
  actions: ActionItem[];
}

async function j<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  return res.json();
}

export const api = {
  health: () => fetch("/api/health").then((r) => j<any>(r)),
  summary: () => fetch("/api/summary").then((r) => j<Summary>(r)),
  caseMeta: () => fetch("/api/case").then((r) => j<Record<string, string>>(r)),
  updateMeta: (key: string, value: string) =>
    fetch("/api/case", {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ key, value }),
    }).then((r) => j<any>(r)),

  documents: () => fetch("/api/documents").then((r) => j<DocumentRec[]>(r)),
  uploadDocument: (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    fd.append("auto_extract", "true");
    return fetch("/api/documents", { method: "POST", body: fd }).then((r) => j<any>(r));
  },
  document: (id: number) => fetch(`/api/documents/${id}`).then((r) => j<any>(r)),
  deleteDocument: (id: number) =>
    fetch(`/api/documents/${id}`, { method: "DELETE" }).then((r) => j<any>(r)),

  facts: () => fetch("/api/facts").then((r) => j<Fact[]>(r)),
  updateFact: (id: number, patch: Partial<Fact>) =>
    fetch(`/api/facts/${id}`, {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(patch),
    }).then((r) => j<Fact>(r)),
  createFact: (f: Partial<Fact>) =>
    fetch("/api/facts", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(f),
    }).then((r) => j<Fact>(r)),
  deleteFact: (id: number) =>
    fetch(`/api/facts/${id}`, { method: "DELETE" }).then((r) => j<any>(r)),

  timeline: () => fetch("/api/timeline").then((r) => j<TimelineEvent[]>(r)),
  createEvent: (e: Partial<TimelineEvent>) =>
    fetch("/api/timeline", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(e),
    }).then((r) => j<TimelineEvent>(r)),
  updateEvent: (id: number, patch: Partial<TimelineEvent>) =>
    fetch(`/api/timeline/${id}`, {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(patch),
    }).then((r) => j<TimelineEvent>(r)),
  deleteEvent: (id: number) =>
    fetch(`/api/timeline/${id}`, { method: "DELETE" }).then((r) => j<any>(r)),

  legal: () => fetch("/api/legal").then((r) => j<LegalEntry[]>(r)),

  actions: () => fetch("/api/actions").then((r) => j<ActionItem[]>(r)),
  createAction: (a: Partial<ActionItem>) =>
    fetch("/api/actions", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(a),
    }).then((r) => j<ActionItem>(r)),
  updateAction: (id: number, patch: Partial<ActionItem>) =>
    fetch(`/api/actions/${id}`, {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(patch),
    }).then((r) => j<ActionItem>(r)),
  deleteAction: (id: number) =>
    fetch(`/api/actions/${id}`, { method: "DELETE" }).then((r) => j<any>(r)),

  search: (q: string) =>
    fetch(`/api/search?q=${encodeURIComponent(q)}`).then((r) => j<SearchResults>(r)),

  agents: () => fetch("/api/agents").then((r) => j<Agent[]>(r)),
  analyses: () => fetch("/api/analyses").then((r) => j<Analysis[]>(r)),
  runAgent: (agent_key: string) =>
    fetch("/api/analyses/run", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ agent_key }),
    }).then((r) => j<Analysis>(r)),
  runAll: () => fetch("/api/analyses/run_all", { method: "POST" }).then((r) => j<Analysis[]>(r)),
  redTeam: () => fetch("/api/analyses/red_team", { method: "POST" }).then((r) => j<Analysis>(r)),
  deleteAnalysis: (id: number) =>
    fetch(`/api/analyses/${id}`, { method: "DELETE" }).then((r) => j<any>(r)),
};
