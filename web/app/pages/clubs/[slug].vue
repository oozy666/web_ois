<script setup lang="ts">
import type { Club, EventPage } from '~/types/api'

const route = useRoute()
const config = useRuntimeConfig()
const slug = String(route.params.slug)

const { data: club, error: clubError } = await useFetch<Club>(`/api/clubs/slug/${encodeURIComponent(slug)}`)

if (clubError.value || !club.value) {
  if (clubError.value?.statusCode === 404 || !clubError.value) {
    throw createError({ status: 404, statusText: 'Not Found', message: 'Клуб не найден', fatal: true })
  }
  throw createError({ status: 502, statusText: 'Bad Gateway', message: 'Не удалось загрузить клуб', fatal: true })
}

const { data: afisha, error: eventsError } = await useFetch<EventPage>('/api/events', {
  query: { club_id: club.value.id, size: 100 },
})

if (eventsError.value) {
  throw createError({ status: 502, statusText: 'Bad Gateway', message: 'Не удалось загрузить мероприятия клуба', fatal: true })
}

const description = club.value.description || `Мероприятия клуба «${club.value.name}»`
const pageUrl = `${config.public.siteUrl}/clubs/${club.value.slug}`

useSeoMeta({
  title: club.value.name,
  description,
  ogTitle: `${club.value.name} · WEB-ОИС`,
  ogDescription: description,
  ogImage: `${config.public.siteUrl}/og-default.png`,
  ogUrl: pageUrl,
  ogType: 'website',
  ogLocale: 'ru_RU',
  twitterCard: 'summary_large_image',
})
</script>

<template>
  <div v-if="club">
    <h1>{{ club.name }}</h1>
    <p v-if="club.description" class="empty">{{ club.description }}</p>

    <p v-if="!afisha?.items.length" class="empty">У клуба пока нет мероприятий</p>

    <div v-else class="grid">
      <EventCard v-for="event in afisha.items" :key="event.id" :event="event" />
    </div>
  </div>
</template>
