<script setup lang="ts">
import type { Club, EventItem, Room } from '~/types/api'

definePageMeta({ middleware: 'organizer' })
useSeoMeta({ title: 'Новое мероприятие', robots: 'noindex' })

const { data: options } = await useFetch<{ clubs: Club[], rooms: Room[] }>('/bff/event-form')

const error = ref('')
const pending = ref(false)

async function submit(body: Record<string, unknown>) {
  error.value = ''
  pending.value = true
  try {
    const created = await $fetch<EventItem>('/bff/events', {
      method: 'POST',
      body,
    })
    await navigateTo(`/events/${created.id}`)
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
    :clubs="options?.clubs ?? []"
    :rooms="options?.rooms ?? []"
    submit-label="Создать"
    pending-label="Создаём…"
    hint="Время — по Томску. После создания мероприятие уходит на модерацию."
    :error="error"
    :pending="pending"
    @submit="submit"
  >
    <template #title>
      <h1>Новое мероприятие</h1>
    </template>
  </EventForm>
</template>
