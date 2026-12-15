import type { SeatsUpdate } from '~/types/api'

export default defineNuxtPlugin(() => {
  const live = useLiveSeats()
  const liveStatus = useLiveStatus()
  const connected = useLiveConnected()

  let source: EventSource | null = null
  let hideTimer: ReturnType<typeof setTimeout> | undefined

  function connect() {
    if (source && source.readyState !== EventSource.CLOSED) {
      return
    }
    source = new EventSource('/api/live/seats')

    source.addEventListener('open', () => {
      connected.value = true
    })

    source.addEventListener('error', () => {
      connected.value = source?.readyState === EventSource.OPEN
    })

    source.addEventListener('snapshot', (message) => {
      const items: SeatsUpdate[] = JSON.parse(message.data)
      live.value = Object.fromEntries(items.map(item => [item.event_id, item.free_seats]))
      connected.value = true
    })

    source.addEventListener('seats', (message) => {
      const { event_id, free_seats, status }: SeatsUpdate = JSON.parse(message.data)
      live.value[event_id] = free_seats
      if (status) {
        liveStatus.value[event_id] = status
      }
    })
  }

  function disconnect() {
    if (source) {
      source.close()
      source = null
    }
    connected.value = false
  }

  onNuxtReady(() => {
    connect()

    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'hidden') {
        clearTimeout(hideTimer)
        hideTimer = setTimeout(() => {
          disconnect()
        }, 60_000)
      }
      else {
        clearTimeout(hideTimer)
        if (!source || source.readyState === EventSource.CLOSED) {
          connect()
        }
      }
    })
  })
})
