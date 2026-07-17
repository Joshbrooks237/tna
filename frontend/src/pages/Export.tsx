export default function Export() {
  return (
    <div>
      <h1 className="page-title">Lawyer Packet Export</h1>
      <p className="page-desc">
        Generate a professional, organized summary of your case to bring to a qualified
        California housing attorney. It includes the case overview, timeline, documents
        reviewed, extracted facts, potential issues, questions for the attorney, and
        important unknowns.
      </p>

      <div className="banner">
        The packet clearly states that it is <strong>not legal advice</strong> and that
        facts marked "needs verification" are unconfirmed. It is meant to save the
        attorney's time, not replace their judgment.
      </div>

      <div className="card section">
        <h2 style={{ marginTop: 0 }}>Download</h2>
        <p className="small muted">The packet is generated live from your current case file.</p>
        <div className="row">
          <a className="btn" href="/api/export/pdf" target="_blank" rel="noreferrer">Download PDF</a>
          <a className="btn secondary" href="/api/export/markdown" target="_blank" rel="noreferrer">Download Markdown</a>
        </div>
      </div>

      <div className="card">
        <h2 style={{ marginTop: 0 }}>What's inside</h2>
        <ul className="small">
          <li>Case overview (location, tenancy length, situation, goal)</li>
          <li>Timeline — confirmed facts, recollection, and unknowns</li>
          <li>Documents reviewed</li>
          <li>Extracted facts, each flagged for verification</li>
          <li>Potential issues to investigate, with statute citations and uncertainty</li>
          <li>Any multi-perspective analyses you have run</li>
          <li>Suggested questions for the attorney</li>
          <li>Important unknowns</li>
        </ul>
      </div>
    </div>
  );
}
