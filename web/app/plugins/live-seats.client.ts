import type { SeatsUpdate } from '~/types/api'

export default defineNuxtPlugin(() => {
    const live = useLiveSeats()

    onNuxtReady(() => {
        const source = new EventSource('/api/live/seats')

        source.addEventListener('snapshot', (message) => {
            console.log('!!!! snap', JSON.parse(message.data))
            const items: SeatsUpdate[] = JSON.parse(message.data)
            live.value = Object.fromEntries(items.map(item => [item.event_id, item.free_seats]))
        })

        source.addEventListener('seats', (message) => {
            console.log('!!!! seats', JSON.parse(message.data))
            const { event_id, free_seats }: SeatsUpdate = JSON.parse(message.data)
            live.value[event_id] = free_seats
        })
    })
})