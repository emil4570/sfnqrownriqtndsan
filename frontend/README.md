# АИС «Стоматология» — фронтенд

Vue 3 + TypeScript + Vite + Element Plus + Pinia + Axios.

## Запуск

1. Поднимите бэкенд на `http://localhost:8000` (например, `docker compose up backend`).
2. В каталоге `frontend`:

```bash
npm install
npm run dev
```

Приложение: `http://localhost:5173`. Запросы к API идут через прокси Vite: `/api` → `localhost:8000`.

## Разделы

- Главная — `/dashboard`
- Пациенты, врачи, услуги — CRUD
- Записи — фильтры, создание и редактирование
- Расписание — таймлайн день/неделя
- Карточки пациента и врача — история записей