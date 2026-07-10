import React from 'react'
import { useDispatch, useSelector } from 'react-redux'
import {
  updateField,
  submitInteraction,
} from '../store/interactionSlice'

const SENTIMENTS = ['positive', 'neutral', 'negative']

export default function LogInteractionForm() {
  const dispatch = useDispatch()
  const form = useSelector((s) => s.interaction.form)
  const status = useSelector((s) => s.interaction.status)

  const set = (field) => (e) =>
    dispatch(updateField({ field, value: e.target.value }))

  const handleSubmit = (e) => {
    e.preventDefault()
    dispatch(
      submitInteraction({
        hcp_name: form.hcp_name,
        interaction_type: form.interaction_type,
        date: `${form.date}T${form.time}:00`,
        attendees: form.attendees,
        topics_discussed: form.topics_discussed,
        materials_shared: form.materials_shared,
        samples_distributed: form.samples_distributed,
        sentiment: form.sentiment,
        outcomes: form.outcomes,
        follow_up_actions: form.follow_up_actions,
        created_via: 'form',
      })
    )
  }

  return (
    <form onSubmit={handleSubmit}>
      <div className="field-row">
        <div className="field">
          <label>HCP Name</label>
          <input
            placeholder="Search or select HCP..."
            value={form.hcp_name}
            onChange={set('hcp_name')}
          />
        </div>
        <div className="field">
          <label>Interaction Type</label>
          <select value={form.interaction_type} onChange={set('interaction_type')}>
            <option>Meeting</option>
            <option>Call</option>
            <option>Conference</option>
            <option>Email</option>
          </select>
        </div>
      </div>

      <div className="field-row">
        <div className="field">
          <label>Date</label>
          <input type="date" value={form.date} onChange={set('date')} />
        </div>
        <div className="field">
          <label>Time</label>
          <input type="time" value={form.time} onChange={set('time')} />
        </div>
      </div>

      <div className="field">
        <label>Attendees</label>
        <input
          placeholder="Enter names or search..."
          value={form.attendees.join(', ')}
          onChange={(e) =>
            dispatch(
              updateField({
                field: 'attendees',
                value: e.target.value.split(',').map((s) => s.trim()).filter(Boolean),
              })
            )
          }
        />
      </div>

      <div className="field">
        <label>Topics Discussed</label>
        <textarea
          rows={3}
          placeholder="Enter key discussion points..."
          value={form.topics_discussed}
          onChange={set('topics_discussed')}
        />
      </div>

      <div className="field">
        <label>Materials Shared</label>
        <input
          placeholder="e.g. CardioX Efficacy Deck"
          value={form.materials_shared.join(', ')}
          onChange={(e) =>
            dispatch(
              updateField({
                field: 'materials_shared',
                value: e.target.value.split(',').map((s) => s.trim()).filter(Boolean),
              })
            )
          }
        />
      </div>

      <div className="field">
        <label>Samples Distributed</label>
        <input
          placeholder="e.g. CardioX 10mg starter pack"
          value={form.samples_distributed.join(', ')}
          onChange={(e) =>
            dispatch(
              updateField({
                field: 'samples_distributed',
                value: e.target.value.split(',').map((s) => s.trim()).filter(Boolean),
              })
            )
          }
        />
      </div>

      <div className="field">
        <label>Observed / Inferred HCP Sentiment</label>
        <div className="sentiment-group">
          {SENTIMENTS.map((s) => (
            <div
              key={s}
              className={`sentiment-option ${s} ${form.sentiment === s ? 'selected' : ''}`}
              onClick={() => dispatch(updateField({ field: 'sentiment', value: s }))}
            >
              {s[0].toUpperCase() + s.slice(1)}
            </div>
          ))}
        </div>
      </div>

      <div className="field">
        <label>Outcomes</label>
        <textarea
          rows={2}
          placeholder="Key outcomes or agreements..."
          value={form.outcomes}
          onChange={set('outcomes')}
        />
      </div>

      <div className="field">
        <label>Follow-up Actions</label>
        <textarea
          rows={2}
          placeholder="Enter next steps or tasks..."
          value={form.follow_up_actions}
          onChange={set('follow_up_actions')}
        />
      </div>

      <button className="btn-primary" type="submit" disabled={status === 'loading'}>
        {status === 'loading' ? 'Saving...' : 'Log Interaction'}
      </button>
    </form>
  )
}
