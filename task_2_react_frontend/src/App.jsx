import { useState } from "react";
import { createEmailDraft, sendMessage, uploadDocument } from "./services/api";

const SESSION_ID = `react-session-${Date.now()}`;

function getAnswer(data) {
  return data.answer ?? data.response ?? data.message ?? data.reply ?? JSON.stringify(data);
}

function App() {
  const [messages, setMessages] = useState([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [drafting, setDrafting] = useState(false);
  const [tone, setTone] = useState("formal");
  const [draft, setDraft] = useState(null);
  const [error, setError] = useState("");
  const [uploadStatus, setUploadStatus] = useState("");

  async function handleSend(event) {
    event.preventDefault();
    const text = message.trim();
    if (!text || loading) return;

    setMessages((items) => [...items, { role: "user", text }]);
    setMessage("");
    setError("");
    setLoading(true);

    try {
      const result = await sendMessage(text, SESSION_ID);
      setMessages((items) => [
        ...items,
        {
          role: "assistant",
          text: getAnswer(result),
          sources: result.sources ?? [],
          toolCalls: result.tool_calls ?? result.tools_used ?? result.tool_calls_used ?? []
        }
      ]);
    } catch (err) {
      setError(`Couldn't get a response: ${err.message}`);
    } finally {
      setLoading(false);
    }
  }

  async function handleUpload(event) {
    const file = event.target.files?.[0];
    if (!file) return;

    setError("");
    setUploadStatus("");
    setUploading(true);
    try {
      const result = await uploadDocument(file);
      setUploadStatus(result.message || `Uploaded ${file.name} successfully.`);
    } catch (err) {
      setError(`Upload failed: ${err.message}`);
    } finally {
      setUploading(false);
      event.target.value = "";
    }
  }

  async function handleDraft() {
    setError("");
    setDrafting(true);
    try {
      const result = await createEmailDraft(SESSION_ID, tone);
      setDraft({
        subject: result.subject || "",
        body: result.body || ""
      });
    } catch (err) {
      setError(`Email draft failed: ${err.message}`);
    } finally {
      setDrafting(false);
    }
  }

  return (
    <div className="page">
      <header className="topbar">
        <div>
          <h1>AI Chat Assistant</h1>
          <p className="subtitle">Chat with your assistant, upload documents and prepare email drafts.</p>
        </div>
       
      </header>

      <main className="layout">
        <section className="panel chat-panel">
          <div className="panel-heading">
            <div><h2>Conversation</h2><p>Ask a question about your documents or conversation.</p></div>
          </div>

          <div className="messages" aria-live="polite">
            {messages.length === 0 && (
              <div className="empty-state">
                <div className="empty-icon">✦</div>
                <h3>Start a conversation</h3>
                <p>Your messages and assistant responses will appear here.</p>
              </div>
            )}
            {messages.map((item, index) => (
              <article className={`message ${item.role}`} key={index}>
                <div className="avatar">{item.role === "user" ? "Y" : "AI"}</div>
                <div className="message-content">
                  <strong>{item.role === "user" ? "You" : "Assistant"}</strong>
                  <p>{item.text}</p>
                  {item.role === "assistant" && item.sources.length > 0 && (
                    <div className="sources">
                      <strong>Sources</strong>
                      <ul>
                        {item.sources.map((source, i) => (
                          <li key={i}>
                            {typeof source === "string"
                              ? source
                              : source.filename || source.source || source.title || JSON.stringify(source)}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  {item.role === "assistant" && item.toolCalls.length > 0 && (
                    <details className="how-panel">
                      <summary>How I got this</summary>
                      <pre>{JSON.stringify(item.toolCalls, null, 2)}</pre>
                    </details>
                  )}
                </div>
              </article>
            ))}
            {loading && <div className="loading"><span className="spinner" /> Assistant is thinking…</div>}
          </div>

          <form className="composer" onSubmit={handleSend}>
            <input
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Type your message…"
              aria-label="Message"
              disabled={loading}
            />
            <button type="submit" disabled={loading || !message.trim()}>Send</button>
          </form>
        </section>

        <aside className="side-column">
          <section className="panel">
            <h2>Upload document</h2>
            <p className="helper">Select a PDF or DOCX file to send it to the document API.</p>
            <label className="upload-button">
              <span>＋ Choose a file</span>
              <input type="file" accept=".pdf,.docx" onChange={handleUpload} disabled={uploading} />
            </label>
            {uploading && <p className="status"><span className="spinner" /> Uploading document…</p>}
            {uploadStatus && <p className="success">{uploadStatus}</p>}
          </section>

          <section className="panel">
            <h2>Email draft</h2>
            <p className="helper">Create a summary email from this session. Nothing will be sent.</p>
            <label className="field-label" htmlFor="tone">Writing tone</label>
            <select id="tone" value={tone} onChange={(event) => setTone(event.target.value)}>
              <option value="formal">Formal</option>
              <option value="friendly">Friendly</option>
            </select>
            <button className="draft-button" onClick={handleDraft} disabled={drafting || messages.length === 0}>
              {drafting ? "Generating draft…" : "Draft email"}
            </button>
            {draft && (
              <div className="draft-result">
                <label className="field-label" htmlFor="subject">Subject</label>
                <input id="subject" value={draft.subject} onChange={(e) => setDraft({ ...draft, subject: e.target.value })} />
                <label className="field-label" htmlFor="body">Email body</label>
                <textarea id="body" rows="9" value={draft.body} onChange={(e) => setDraft({ ...draft, body: e.target.value })} />
                <p className="draft-note">Draft only — no email has been sent.</p>
              </div>
            )}
          </section>
        </aside>

        {error && <div className="error" role="alert">{error}</div>}
      </main>
      <footer>Ai chat assistant - karthick raja m</footer>
    </div>
  );
}

export default App;
