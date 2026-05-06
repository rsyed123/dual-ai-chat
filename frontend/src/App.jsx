import { useState, useRef, useEffect } from 'react'
import ChatMessage from './components/ChatMessage.jsx'

export default function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  async function handleSubmit(e) {
    e.preventDefault()
    const trimmed = input.trim()
    if (!trimmed || loading) return

    setInput('')
    setError(null)
    setLoading(true)

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: trimmed }),
      })

      if (!res.ok) {
        let detail = `HTTP ${res.status}`
        try {
          const errBody = await res.json()
          detail = errBody.detail || errBody.error || detail
        } catch (_) {}
        throw new Error(detail)
      }

      const data = await res.json()
      setMessages(prev => [...prev, data])
    } catch (err) {
      setError(err.message || 'An unexpected error occurred.')
    } finally {
      setLoading(false)
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      handleSubmit(e)
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Dual-AI Chat</h1>
        <p className="header-sub">GPT-4o drafts → Claude critiques → GPT-4o finalizes</p>
      </header>

      <main className="message-list">
        {messages.length === 0 && !loading && (
          <div className="empty-state">
            Ask anything. You'll see all three stages of the AI pipeline.
          </div>
        )}
        {messages.map((msg, i) => (
          <ChatMessage key={i} message={msg} />
        ))}
        {loading && (
          <div className="loading-indicator">
            <span className="spinner" />
            Running pipeline… (3 API calls)
          </div>
        )}
        {error && (
          <div className="error-banner" role="alert">
            Error: {error}
          </div>
        )}
        <div ref={bottomRef} />
      </main>

      <form className="input-form" onSubmit={handleSubmit}>
        <textarea
          className="input-textarea"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question… (Enter to send, Shift+Enter for newline)"
          rows={3}
          disabled={loading}
        />
        <button
          type="submit"
          className="send-button"
          disabled={loading || !input.trim()}
        >
          {loading ? 'Thinking…' : 'Send'}
        </button>
      </form>
    </div>
  )
}
