<script setup lang="ts">
import { computed } from 'vue'
import type { AppointmentWithDetails } from '@/types/api'
import {
  appointmentStatusLabels,
  appointmentStatusTagType,
} from '@/utils/labels'
import {
  addDays,
  formatDateInput,
  formatTime,
  localDateKeyFromIso,
  parseApiDateTime,
  startOfWeek,
} from '@/utils/datetime'

const props = withDefaults(
  defineProps<{
    appointments: AppointmentWithDetails[]
    mode: 'day' | 'week'
    anchorDate: string
    dayStartHour?: number
    dayEndHour?: number
  }>(),
  {
    dayStartHour: 8,
    dayEndHour: 20,
  },
)

const emit = defineEmits<{
  select: [appointment: AppointmentWithDetails]
}>()

const hourHeight = 52
const totalMinutes =
  (props.dayEndHour - props.dayStartHour) * 60

function minutesFromDayStart(iso: string): number {
  const d = parseApiDateTime(iso)
  const mins = d.getHours() * 60 + d.getMinutes() - props.dayStartHour * 60
  return Math.max(0, Math.min(totalMinutes, mins))
}

function durationMinutes(start: string, end: string): number {
  const diff =
  (parseApiDateTime(end).getTime() - parseApiDateTime(start).getTime()) /
    60000
  return Math.max(15, diff)
}

const hours = computed(() => {
  const list: number[] = []
  for (let h = props.dayStartHour; h < props.dayEndHour; h++) {
    list.push(h)
  }
  return list
})

const weekDays = computed(() => {
  const [y, m, d] = props.anchorDate.split('-').map(Number)
  const start = startOfWeek(new Date(y, m - 1, d))
  return Array.from({ length: 7 }, (_, i) => {
    const date = addDays(start, i)
    const key = formatDateInput(date)
    return {
      key,
      label: date.toLocaleDateString('ru-RU', {
        weekday: 'short',
        day: 'numeric',
        month: 'short',
      }),
    }
  })
})

const dayAppointments = computed(() =>
  props.appointments.filter(
    (a) => localDateKeyFromIso(a.start_time) === props.anchorDate,
  ),
)

function weekAppointmentsFor(dayKey: string) {
  return props.appointments.filter(
    (a) => localDateKeyFromIso(a.start_time) === dayKey,
  )
}

function blockStyle(start: string, end: string) {
  const top = (minutesFromDayStart(start) / totalMinutes) * 100
  const height = (durationMinutes(start, end) / totalMinutes) * 100
  return {
    top: `${top}%`,
    height: `${Math.min(100 - top, height)}%`,
  }
}
</script>

<template>
  <div v-if="mode === 'day'" class="timeline timeline--day">
    <div class="timeline-hours" :style="{ height: `${hours.length * hourHeight}px` }">
      <div
        v-for="h in hours"
        :key="h"
        class="timeline-hour"
        :style="{ height: `${hourHeight}px` }"
      >
        {{ String(h).padStart(2, '0') }}:00
      </div>
    </div>
    <div
      class="timeline-grid"
      :style="{ height: `${hours.length * hourHeight}px` }"
    >
      <div
        v-for="h in hours"
        :key="`line-${h}`"
        class="timeline-grid-line"
        :style="{ top: `${(h - dayStartHour) * hourHeight}px` }"
      />
      <button
        v-for="item in dayAppointments"
        :key="item.id"
        type="button"
        class="timeline-block"
        :class="`timeline-block--${item.status}`"
        :style="blockStyle(item.start_time, item.end_time)"
        @click="emit('select', item)"
      >
        <div class="timeline-block__time">
          {{ formatTime(item.start_time) }} – {{ formatTime(item.end_time) }}
        </div>
        <div class="timeline-block__title">{{ item.patient.full_name }}</div>
        <div class="timeline-block__meta">
          {{ item.doctor.full_name }} · {{ item.service.name }}
        </div>
        <el-tag
          size="small"
          :type="appointmentStatusTagType[item.status]"
          class="timeline-block__tag"
        >
          {{ appointmentStatusLabels[item.status] }}
        </el-tag>
      </button>
      <p v-if="dayAppointments.length === 0" class="timeline-empty">
        На этот день записей нет
      </p>
    </div>
  </div>

  <div v-else class="timeline timeline--week">
    <div
      v-for="day in weekDays"
      :key="day.key"
      class="timeline-week-col"
    >
      <div class="timeline-week-head">{{ day.label }}</div>
      <template v-if="weekAppointmentsFor(day.key).length">
        <button
          v-for="item in weekAppointmentsFor(day.key)"
          :key="item.id"
          type="button"
          class="timeline-week-card"
          :class="`timeline-block--${item.status}`"
          @click="emit('select', item)"
        >
          <div class="timeline-week-card__time">
            {{ formatTime(item.start_time) }} – {{ formatTime(item.end_time) }}
          </div>
          <div class="timeline-week-card__title">{{ item.patient.full_name }}</div>
          <div class="timeline-week-card__meta">{{ item.service.name }}</div>
        </button>
      </template>
      <div v-else class="timeline-week-empty">—</div>
    </div>
  </div>
</template>

<style scoped>
.timeline--day {
  display: grid;
  grid-template-columns: 64px 1fr;
  gap: 12px;
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  border: 1px solid #ebeef5;
}

.timeline-hours {
  position: relative;
}

.timeline-hour {
  font-size: 12px;
  color: #909399;
  text-align: right;
  padding-right: 8px;
  box-sizing: border-box;
}

.timeline-grid {
  position: relative;
  border-left: 1px solid #e4e7ed;
  background: linear-gradient(
    to bottom,
    #fafafa 0%,
    #fff 100%
  );
}

.timeline-grid-line {
  position: absolute;
  left: 0;
  right: 0;
  height: 1px;
  background: #ebeef5;
}

.timeline-block {
  position: absolute;
  left: 8px;
  right: 8px;
  min-height: 48px;
  border: none;
  border-radius: 8px;
  padding: 8px 10px;
  text-align: left;
  cursor: pointer;
  overflow: hidden;
  background: #ecf5ff;
  border-left: 4px solid #409eff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.timeline-block:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.timeline-block--completed {
  background: #f0f9eb;
  border-left-color: #67c23a;
}

.timeline-block--cancelled {
  background: #f4f4f5;
  border-left-color: #909399;
  opacity: 0.85;
}

.timeline-block__time {
  font-size: 11px;
  color: #606266;
}

.timeline-block__title {
  font-weight: 600;
  font-size: 13px;
  margin-top: 2px;
}

.timeline-block__meta {
  font-size: 11px;
  color: #909399;
  margin-top: 2px;
}

.timeline-block__tag {
  margin-top: 4px;
}

.timeline-empty {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #909399;
  margin: 0;
  font-size: 14px;
}

.timeline--week {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 8px;
}

.timeline-week-col {
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  min-height: 200px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 8px;
}

.timeline-week-head {
  font-size: 12px;
  font-weight: 600;
  color: #303133;
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 6px;
  margin-bottom: 4px;
}

.timeline-week-card {
  border: none;
  border-radius: 6px;
  padding: 8px;
  text-align: left;
  cursor: pointer;
  background: #ecf5ff;
  border-left: 3px solid #409eff;
}

.timeline-week-card__time {
  font-size: 11px;
  color: #606266;
}

.timeline-week-card__title {
  font-size: 12px;
  font-weight: 600;
  margin-top: 2px;
}

.timeline-week-card__meta {
  font-size: 11px;
  color: #909399;
}

.timeline-week-empty {
  color: #c0c4cc;
  font-size: 12px;
  text-align: center;
  padding: 24px 0;
}
</style>