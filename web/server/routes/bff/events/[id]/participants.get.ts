interface ApiParticipant {
  user_id: number
  full_name: string
  email: string
  created_at: string
}

export default defineEventHandler(async (event) => {
  const id = idParam(event)
  const { status, data } = await callApi<ApiParticipant[]>(event, `/api/events/${id}/registrations`)
  setResponseStatus(event, status)
  if (status >= 400 || !Array.isArray(data)) {
    return data ?? null
  }
  return data.map(({ user_id, full_name, created_at }) => ({
    user_id,
    full_name,
    created_at,
  }))
})
