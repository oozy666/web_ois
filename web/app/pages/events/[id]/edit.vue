<script setup lang="ts">
import type { Club, EventItem, Room } from '~/types/api'

definePageMeta({ middleware: 'organizer' })
useSeoMeta({ title: 'Редактировать мероприятие', robots: 'noindex' })

const route = useRoute()
const user = useUser()
const id = String(route.params.id)

const { data: event, error: eventError } = await useFetch<EventItem>(`/api/events/${id}`)

if (eventError.value || !event.value) {
  const notFound = eventError.value?.status === 404 || eventError.value?.status === 422 || !event.value
  throw createError({
    status: notFound ? 404 : 502,
    statusText: notFound ? 'Not Found' : 'Bad Gateway',
    message: notFound ? 'Такого мероприятия нет' : 'Не удалось загрузить мероприятие',
    fatal: true,
  })
}

const canManage = computed(() => {
  if (!user.value || !event.value) return false
  if (user.value.role === 'admin') return true
  return user.value.role === 'organizer' && user.value.clubs.some(c => c.id === event.value!.club_id)
})

if (!canManage.value) {
  throw createError({
    status: 403,
    statusText: 'Forbidden',
    message: 'Нет прав на редактирование этого мероприятия',
    fatal: true,
  })
}

const { data: options } = await useFetch<{ clubs: Club[], rooms: Room[] }>('/bff/event-form')

const error = ref('')
const pending = ref(false)

async function submit(body: Record<string, unknown>) {
  error.value = ''
  pending.value = true
  try {
    await $fetch<EventItem>(`/bff/events/${id}`, {
      method: 'PATCH',
      body: {
        title: body.title,
        description: body.description,
        room_id: body.room_id,
        starts_at: body.starts_at,
        ends_at: body.ends_at,
        capacity: body.capacity,
      },
    })
    await navigateTo(`/events/${id}`)
  }
  catch (e) {
    error.value = apiErrorMessage(e)
  }
  finally {
    pending.value = false
  }
}
</script>

<template>
  <EventForm
    v-if="event"
    :clubs="options?.clubs ?? [event.club]"
    :rooms="options?.rooms ?? [event.room]"
    :initial="event"
    :disable-club="true"
    submit-label="Сохранить"
    pending-label="Сохраняем…"
    hint="Время — по Томску."
    :error="error"
    :pending="pending"
    @submit="submit"
  >
    <template #title>
      <h1>Редактировать мероприятие</h1>
    </template>
  </EventForm>
</template>
