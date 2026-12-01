<script setup lang="ts">
import {ref, computed, onMounted} from 'vue'
import type {Order} from '@/interfaces'
import {getData, postData} from '@/api'
import {useAuthStore} from '@/stores/auth.ts'
import {useRoute} from "vue-router";

type OrderItem = Order & { isMine: boolean }

const authStore = useAuthStore()
const orders = ref<OrderItem[]>([])
const activeChip = ref<'ALL' | 'RECEIVE' | 'SHIP'>('ALL')
const refererOrder = ref()
const route = useRoute()

onMounted(async () => {
  await loadData()
  refererOrder.value = route.query.id
  setTimeout(() => {
    refererOrder.value = null
  }, 10000)
})

const statuses = {
  "ACTIVE": "Активный",
  "RESERVED": "Зарезервирован",
  "IN_DELIVERY": "В доставке",
  "AWAITING_RECEIVE": "Ожидает приемки",
  "FULFILLED": "Завершен",
  "CANCELED": "Отменён"
}

async function receiveOrder(order: OrderItem) {
  await postData(`/orders/${order.id}/receive`)
  order.status = "FULFILLED"
  alert("Всё окей")
}

async function shipOrder(order: OrderItem) {
  await postData(`/orders/${order.id}/depart`)
  order.status = "AWAITING_RECEIVE"
  alert("Всё окей")
}

async function cancelOrder(order: OrderItem) {
  await postData(`/orders/${order.id}/cancel`)
  order.status = "CANCELED"
  alert("Всё окей")
}

async function loadData() {
  const [myOrders, otherOrders] = await Promise.all([
    getData<Order[]>('/orders/@me'),
    getData<Order[]>('/orders/@me', {kontr: true})
  ])

  const formattedMy: OrderItem[] = (myOrders || []).map(o => ({...o, isMine: true}))
  const formattedOther: OrderItem[] = (otherOrders || []).map(o => ({...o, isMine: false}))

  orders.value = [...formattedMy, ...formattedOther]
}

function getDisplayType(order: OrderItem): string {
  if (order.isMine) {
    return order.buy_or_sell
  }
  if (order.buy_or_sell === 'SELL') return 'BUY'
  if (order.buy_or_sell === 'BUY') return 'SELL'
  return order.buy_or_sell
}

function isMeBuyer(order: OrderItem): boolean {
  return getDisplayType(order) === 'BUY'
}

function isReceiveOrder(order: OrderItem): boolean {
  return isMeBuyer(order) && order.status === 'AWAITING_RECEIVE'
}

function isShipOrder(order: OrderItem): boolean {
  return (!isMeBuyer(order) && order.status === 'RESERVED')
}

const receiveCount = computed(() => {
  return orders.value.filter((order) => isReceiveOrder(order)).length
})

const shipCount = computed(() => {
  return orders.value.filter((order) => isShipOrder(order)).length
})

const displayedOrders = computed(() => {
  if (activeChip.value === 'RECEIVE') {
    return orders.value.filter((order) => isReceiveOrder(order))
  }
  if (activeChip.value === 'SHIP') {
    return orders.value.filter((order) => isShipOrder(order))
  }
  return orders.value
})

const getTypeColor = (type: string) => {
  if (type === 'SELL') return '#4ade80'
  if (type === 'BUY') return '#3b82f6'
  return '#ef4444'
}

const getTypeText = (type: string) => {
  if (type === 'SELL') return 'Продажа'
  if (type === 'BUY') return 'Покупка'
  return 'Списание'
}

const getStatusClass = (status: string) => {
  if (status === 'Зарезервировано' || status === 'RESERVED') return 'status-purple'
  if (status === 'Идет поиск') return 'status-yellow'
  if (status === 'Ожидает приемки' || status === 'AWAITING_RECEIVE') return 'status-orange'
  if (status === 'FULFILLED') return 'status-fulfilled'
  if (status === 'ACTIVE') return 'status-active'
  if (status === 'CANCELED') return 'status-cancelled'
  return 'status-default'
}
</script>

<template>
  <div class="orders-page">
    <div class="chips-bar">
      <button
        class="chip"
        :class="{ active: activeChip === 'ALL' }"
        @click="activeChip = 'ALL'"
      >
        Все ({{ orders.length }})
      </button>
      <button
        class="chip"
        :class="{ active: activeChip === 'RECEIVE' }"
        @click="activeChip = 'RECEIVE'"
      >
        На приемку ({{ receiveCount }})
      </button>
      <button
        class="chip"
        :class="{ active: activeChip === 'SHIP' }"
        @click="activeChip = 'SHIP'"
      >
        На отгрузку ({{ shipCount }})
      </button>
    </div>

    <div class="orders-wrapper">
      <div class="table-header">
        <div class="col-id">№ Заявки</div>
        <div class="col-status">Товар</div>
        <div class="col-type">Тип</div>
        <div class="col-qty">Кол-во</div>
        <div class="col-status">Статус</div>
        <div class="col-date">Дата создания</div>
        <div class="col-date">Активен до</div>
        <div class="col-status">Контрагент</div>
        <div class="col-actions">Действия</div>
      </div>

      <div
        v-for="order in displayedOrders"
        :key="`${order.isMine ? 'my' : 'kontr'}-${order.id}`"
        class="table-row"
        :class="{
          'is-mine': order.isMine,
          'is-kontr': !order.isMine,
          'is-active': order.id == refererOrder
        }"
      >
        <div class="col-id">№ {{ order.id }}</div>
        <div class="col-status">{{ order.product.name }}</div>
        <div class="col-type">
          <span
            class="type-dot"
            :style="{ backgroundColor: getTypeColor(getDisplayType(order)) }"
          ></span>
          {{ getTypeText(getDisplayType(order)) }}
        </div>
        <div class="col-qty">{{ order.quantity }}</div>
        <div class="col-status">
          <span class="status-badge" :class="getStatusClass(order.status)">
            {{ statuses[order.status as keyof typeof statuses] }}
          </span>
        </div>
        <div class="col-date">
          <span class="status-badge">
            {{ new Date(order.created_at).toLocaleDateString() }}
          </span>
        </div>
        <div class="col-date">
          <span class="status-badge" v-if="order.until_date">
            {{ new Date(order.until_date).toLocaleDateString() }}
          </span>
          <span class="status-badge" v-else>
            без срока
          </span>
        </div>
        <div class="col-status">
          <span class="status-badge" :class="'status-default'">
            {{
              order.isMine ? (order.workshop_kontr?.name || 'НЕТ') : (order.workshop?.name || 'НЕТ')
            }}
          </span>
        </div>
        <div class="col-actions">
          <div class="btn-open">
            <button
                    @click="cancelOrder(order)"
              class="action status-cancelled"
              v-if="order.isMine && order.status === 'ACTIVE'"
            >
              Отменить
            </button>

            <button
              class="action status-purple"
              @click="shipOrder(order)"
              v-if="isShipOrder(order)"
            >
              Отгрузить
            </button>

            <button
              class="action status-orange"
              @click="receiveOrder(order)"
              v-if="isReceiveOrder(order)"
            >
              Принять
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.orders-page {
  padding: 20px 20px 50px;
  font-family: 'Inter', sans-serif;
}

.chips-bar {
  max-width: 1400px;
  margin: 0 auto 16px;
  display: flex;
  gap: 10px;
}

.chip {
  padding: 8px 16px;
  border-radius: 10px;
  border: 2px solid #a855f7;
  color: #a855f7;
  background: transparent;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.chip:hover {
  background: #d5b1f4;
  font-weight: 500;
  color: white;

}

.chip.active {
  background: #a855f7;
  font-weight: 600;
  color: white;
}

.orders-wrapper {
  max-width: 1400px;
  margin: 0 auto;
  background-color: #546e7a;
  border-radius: 8px;
  overflow: hidden;
}

.table-header,
.table-row {
  border-radius: 10px;
  display: flex;
  align-items: center;
  padding: 12px 20px;
  border-bottom: 1px solid #352f2f;
}

.table-header {
  color: #cfd8dc;
  font-size: 14px;
  font-weight: 500;
}

.table-row {
  color: white;
  font-size: 14px;
  background-color: #4a6c6c;
  transition: background-color 0.2s;
}

.table-row.is-mine {
  background-color: #3b6e52;
}

.table-row.is-mine:hover {
  background-color: #478262;
}

.table-row.is-kontr {
  background-color: #7a4949;
}

.table-row.is-kontr:hover {
  background-color: #945858;
}

.col-id {
  width: 10%;
}

.col-type {
  width: 15%;
  display: flex;
  align-items: center;
  gap: 8px;
}

.col-qty {
  width: 6%;
}

.col-status {
  width: 18%;
}

.col-date {
  width: 10%;
}

.col-actions {
  width: 12%;
  text-align: right;
}

.type-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  display: inline-block;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  color: white;
}

.status-purple {
  background-color: #424242;
}

.status-yellow {
  background-color: #eab308;
}

.status-orange {
  background-color: #f97316;
}

.status-default {
  background-color: #64748b;
}

.status-fulfilled {
  background: #2a5c27;
}

.status-active {
  background: rgb(74 232 74 / 0.6);
}

.btn-open {
  display: inline-flex;
  gap: 6px;
}

.action {
  border: none;
  border-radius: 20px;
  color: white;
  font-size: 12px;
  padding: 4px 12px;
}

.action:hover {
  cursor: pointer;
}

.status-cancelled {
  background: darkred;
}

.is-active {
  border: #a4fca4 2px solid;
}
</style>
