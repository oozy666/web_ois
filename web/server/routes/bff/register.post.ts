export default defineEventHandler(async (event) => {
  const body = await readBody(event)

  const reg = await callApi(event, '/api/auth/register', {
    method: 'POST',
    body,
  })
  if (reg.status >= 400) {
    setResponseStatus(event, reg.status)
    return reg.data ?? null
  }

  const login = await callApi(event, '/api/auth/login', {
    method: 'POST',
    body: {
      email: (body as { email?: string })?.email,
      password: (body as { password?: string })?.password,
    },
  })
  if (login.status >= 400) {
    setResponseStatus(event, 502)
    return { detail: 'Аккаунт создан, но автоматический вход не удался. Войдите на странице входа.' }
  }

  setResponseStatus(event, login.status)
  return login.data ?? null
})
