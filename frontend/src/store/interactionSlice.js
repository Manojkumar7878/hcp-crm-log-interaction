import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import axios from 'axios'

export const submitInteraction = createAsyncThunk(
  'interaction/submit',
  async (payload) => {
    const { data } = await axios.post('/api/interactions/', payload)
    return data
  }
)

export const sendChatMessage = createAsyncThunk(
  'interaction/sendChatMessage',
  async ({ sessionId, message }) => {
    const { data } = await axios.post('/api/chat/', {
      session_id: sessionId,
      message,
    })
    return data
  }
)

const initialFormState = {
  hcp_name: '',
  interaction_type: 'Meeting',
  date: new Date().toISOString().slice(0, 10),
  time: new Date().toTimeString().slice(0, 5),
  attendees: [],
  topics_discussed: '',
  materials_shared: [],
  samples_distributed: [],
  sentiment: 'neutral',
  outcomes: '',
  follow_up_actions: '',
}

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    form: initialFormState,
    chatMessages: [],
    status: 'idle',
    error: null,
  },
  reducers: {
    updateField(state, action) {
      const { field, value } = action.payload
      state.form[field] = value
    },
    resetForm(state) {
      state.form = initialFormState
    },
    addChatMessage(state, action) {
      state.chatMessages.push(action.payload)
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitInteraction.pending, (state) => {
        state.status = 'loading'
      })
      .addCase(submitInteraction.fulfilled, (state) => {
        state.status = 'succeeded'
        state.form = initialFormState
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error.message
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.chatMessages.push({ role: 'assistant', content: action.payload.reply })
      })
  },
})

export const { updateField, resetForm, addChatMessage } = interactionSlice.actions
export default interactionSlice.reducer
