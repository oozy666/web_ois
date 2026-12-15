<script setup lang="ts">
import type { EventItem, Participant } from '~/types/api'

const route = useRoute()
const config = useRuntimeConfig()
const user = useUser()

const { data: event, error, refresh } = await useFetch<EventItem>(() => `/api/events/${route.params.id}`)

if (error.value) {
  const notFound = error.value.status === 404 || error.value.status === 422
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

const participants = ref<Participant[]>([])
const participantsLoaded = ref(false)
const viewersCount = ref<number | null>(null)
let viewersSource: EventSource | null = null

async function loadParticipants() {
  if (!canManage.value || !event.value) return
  try {
    participants.value = await $fetch<Participant[]>(`/bff/events/${event.value.id}/participants`)
    participantsLoaded.value = true
  }
  catch {
    participants.value = []
  }
}

onMounted(() => {
  if (canManage.value) {
    loadParticipants()
  }
  if (event.value) {
    viewersSource = new EventSource(`/api/live/events/${event.value.id}/viewers`)
    viewersSource.addEventListener('viewers', (message) => {
      const data = JSON.parse(message.data) as { count: number }
      viewersCount.value = data.count
    })
  }
})

onUnmounted(() => {
  viewersSource?.close()
  viewersSource = null
})

const liveStatus = useEventStatus(() => event.value ?? { id: 0, status: '' })

function onChanged() {
  refresh()
  if (canManage.value) {
    loadParticipants()
  }
}

const when = computed(() =>
  event.value ? `${formatDate(event.value.starts_at)}, ${formatTimeRange(event.value.starts_at, event.value.ends_at)}` : '',
)

const description = computed(() =>
  event.value ? `${when.value}, ${event.value.room.name}. ${event.value.description}` : '',
)

useSeoMeta({
  title: () => event.value?.title,
  description,
  ogTitle: () => event.value?.title,
  ogDescription: description,
  ogImage: `${config.public.siteUrl}/og-default.png`,
  ogImageWidth: 1200,
  ogImageHeight: 630,
  ogUrl: () => `${config.public.siteUrl}/events/${route.params.id}`,
  ogType: 'website',
  ogSiteName: 'WEB-ОИС',
  ogLocale: 'ru_RU',
  twitterCard: 'summary_large_image',
})
</script>

<template>
  <article v-if="event" class="event">
    <NuxtLink to="/" class="back">← Вся афиша</NuxtLink>
    <p v-if="event.club" class="card__club">
      <NuxtLink :to="`/clubs/${event.club.slug}`">{{ event.club.name }}</NuxtLink>
    </p>
    <h1>{{ event.title }}</h1>

    <dl class="facts">
      <dt>Когда</dt>
      <dd>{{ when }}</dd>
      <dt>Где</dt>
      <dd>{{ event.room?.name }}, {{ event.room?.building }}</dd>
      <dt>Места</dt>
      <dd><SeatsLabel :event="event" show-capacity /></dd>
      <template v-if="viewersCount !== null">
        <dt>Сейчас смотрят</dt>
        <dd>{{ viewersCount }}</dd>
      </template>
    </dl>

    <p class="event__description">{{ event.description }}</p>

    <div class="event__actions">
      <RegisterButton v-if="liveStatus === 'published'" :event="event" @changed="onChanged" />
      <NuxtLink v-if="canManage" :to="`/events/${event.id}/edit`" class="button button--secondary">
        Изменить
      </NuxtLink>
    </div>

    <section v-if="canManage && participantsLoaded" class="participants">
      <h2>Участники ({{ participants.length }})</h2>
      <p v-if="!participants.length" class="empty">Пока никто не записался.</p>
      <ol v-else>
        <li v-for="p in participants" :key="p.user_id">
          {{ p.full_name }} — {{ formatDate(p.created_at) }}
        </li>
      </ol>
    </section>
  </article>
</template>
