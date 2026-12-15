import type { MaybeRefOrGetter } from 'vue'
import type { EventItem } from '~/types/api'

export const useLiveSeats = () => useState<Record<number, number>>('live-seats', () => ({}))
export const useLiveStatus = () => useState<Record<number, string>>('live-status', () => ({}))
export const useLiveConnected = () => useState<boolean>('live-connected', () => false)

export function useFreeSeats(event: MaybeRefOrGetter<Pick<EventItem, 'id' | 'free_seats'>>) {
  const live = useLiveSeats()
  return computed(() => {
    const { id, free_seats } = toValue(event)
    return live.value[id] ?? free_seats
  })
}

export function useEventStatus(event: MaybeRefOrGetter<Pick<EventItem, 'id' | 'status'>>) {
  const liveStatus = useLiveStatus()
  return computed(() => {
    const { id, status } = toValue(event)
    return liveStatus.value[id] ?? status
  })
}
