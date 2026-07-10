import React, { useState } from 'react'
import LogInteractionForm from './components/LogInteractionForm.jsx'
import ChatAssistant from './components/ChatAssistant.jsx'

export default function App() {
  const [mode, setMode] = useState('form') // 'form' | 'chat'

  return (
    <div className="app-shell">
      <div className="app-header">
        <div>
          <h1>Log HCP Interaction</h1>
          <div className="subtitle">AI-first CRM · HCP Module</div>
        </div>
        <div className="mode-toggle">
          <button
            className={mode === 'form' ? 'active' : ''}
            onClick={() => setMode('form')}
          >
            Structured Form
          </button>
          <button
            className={mode === 'chat' ? 'active' : ''}
            onClick={() => setMode('chat')}
          >
            Chat Assistant
          </button>
        </div>
      </div>

      <div className="layout">
        <div className="panel">
          <div className="panel-header">Interaction Details</div>
          <div className="panel-body">
            {mode === 'form' ? <LogInteractionForm /> : <FormPlaceholder />}
          </div>
        </div>

        <div className="panel chat-panel">
          <div className="panel-header">AI Assistant · Log Interaction via Chat</div>
          <ChatAssistant />
        </div>
      </div>
    </div>
  )
}

function FormPlaceholder() {
  return (
    <div className="chat-empty">
      You're logging this interaction via the chat assistant on the right.
      Describe the visit in plain language (e.g. "Met Dr. Patel, discussed
      CardioX efficacy data, positive sentiment, left a brochure") and the
      agent will fill this record in for you.
    </div>
  )
}
