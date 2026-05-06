import { useState } from 'react'

const STAGE_META = {
  gpt_draft: {
    label: 'GPT-4o Draft',
    sublabel: 'Stage 1 — Initial response',
    color: '#10a37f',
  },
  claude_critique: {
    label: 'Claude Critique',
    sublabel: 'Stage 2 — Verification & corrections',
    color: '#d97706',
  },
  final_response: {
    label: 'Final Answer',
    sublabel: 'Stage 3 — GPT merged with Claude feedback',
    color: '#2563eb',
  },
}

function StageBlock({ stageKey, content }) {
  const meta = STAGE_META[stageKey]
  const [open, setOpen] = useState(stageKey === 'final_response')

  return (
    <div className="stage-block" style={{ borderLeftColor: meta.color }}>
      <button
        className="stage-header"
        onClick={() => setOpen(o => !o)}
        aria-expanded={open}
      >
        <span className="stage-label" style={{ color: meta.color }}>
          {meta.label}
        </span>
        <span className="stage-sublabel">{meta.sublabel}</span>
        <span className="stage-chevron">{open ? '▲' : '▼'}</span>
      </button>
      {open && (
        <div className="stage-content">{content}</div>
      )}
    </div>
  )
}

export default function ChatMessage({ message }) {
  return (
    <div className="chat-message">
      <div className="user-bubble">
        <span className="bubble-label">You</span>
        <p className="bubble-text">{message.user_message}</p>
      </div>
      <div className="ai-stages">
        <StageBlock stageKey="gpt_draft"       content={message.gpt_draft} />
        <StageBlock stageKey="claude_critique" content={message.claude_critique} />
        <StageBlock stageKey="final_response"  content={message.final_response} />
      </div>
    </div>
  )
}
