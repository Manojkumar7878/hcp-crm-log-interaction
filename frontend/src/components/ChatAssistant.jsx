import React, { useState, useRef } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { sendChatMessage, addChatMessage } from '../store/interactionSlice'

const SESSION_ID =
  window.crypto?.randomUUID?.() || `session-${Date.now()}`

export default function ChatAssistant() {
  const [input, setInput] = useState('')
  const dispatch = useDispatch()
  const messages = useSelector((s) => s.interaction.chatMessages)
  const listRef = useRef(null)

  const send = async () => {
    if (!input.trim()) return
    dispatch(addChatMessage({ role: 'user', content: input }))
    const message = input
    setInput('')
    await dispatch(sendChatMessage({ sessionId: SESSION_ID, message }))
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: 'smooth' })
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') send()
  }

  return (
    <>
      <div className="chat-messages" ref={listRef}>
        {messages.length === 0 && (
          <div className="chat-empty">
            Log interaction details here (e.g. "Met Dr. Smith, discussed
            Product X efficacy, positive sentiment, shared brochure") or ask
            for help — e.g. "What did we last discuss with Dr. Patel?" or
            "What materials should I bring to a cardiology visit?"
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`chat-bubble ${m.role}`}>
            {m.content}
          </div>
        ))}
      </div>
      <div className="chat-input-row">
        <input
          placeholder="Describe interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button className="btn-primary" onClick={send}>
          Log
        </button>
      </div>
    </>
  )
}
