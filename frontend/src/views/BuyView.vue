<script setup lang="ts">
import {ref, onMounted} from 'vue'
import {useRoute} from 'vue-router'
import {getData, postData} from '@/api'
import type {Order, Product, Remain} from '@/interfaces'
import router from '@/router'

// Прогрузка
onMounted(async () => {
  const route = useRoute()
  const productId = Number(route.params.id)
  orders.value = await getData<Order[]>(`/orders/`, {
    product: productId,
    operation: 'SELL',
  })
  products.value = await getData<Product[]>('/products/')
  remain.value = await getData<Remain>(`/remains/me/${productId}`)
  product.value = remain.value?.product
})

const remain = ref<Remain>()
const product = ref<Product>()
const products = ref<Product[]>()
const orders = ref<Order[]>([])

// 4. ЛОГИКА МОДАЛЬНОГО ОКНА (ЗАЯВКА НА ПОКУПКУ)

const isModalOpen = ref(false)
const formQty = ref(0)
const formComment = ref('')
const formDate = ref()

// Открытие окна с очисткой полей
const openModal = () => {
  formQty.value = 0
  formComment.value = ''
  formDate.value = null
  isModalOpen.value = true
}

const closeModal = () => {
  isModalOpen.value = false
}

// Отправка формы
const submitBuyRequest = async () => {
  const date = new Date(formDate.value)
  const currentDate = new Date()

  if (currentDate >= date) {
    alert("Укажите корректную дату окончания заявки!!!")
    return
  }
  if (formQty.value <= 0) {
    alert('Количество должно быть больше нуля!')
    return
  }

  if (!product.value) return

  const payload = {
    buy_or_sell: 'BUY',
    product_id: product.value.id,
    quantity: formQty.value,
    until_dat: date.toISOString()
  }

  const createdOrder = await postData<Order>(`/orders/`, payload)
  alert(`Вы успешно создали заказ с номером ${createdOrder.id}`)
  router.push(`/orders/?id=${createdOrder.id}`)
  closeModal()
}

// Обработка выбора продавца
const selectOrder = async (order: Order) => {
  await postData(`/orders/${order.id}/accept`)
  orders.value = orders.value.filter((item) => {
    return item.id !== order.id
  })
  alert(`Вы успешно приняли заказ!`)
  router.push(`/orders/?id=${order.id}`)
}
</script>

<template>
  <div class="buy-page">
    <div class="header-actions">
      <h1 class="page-title">ОКНО ДРУГИХ ПРОДАВЦОВ</h1>
      <button class="btn-create-top" @click="openModal">+ Создать заявку</button>
    </div>

    <!-- СЦЕНАРИЙ 1: Продавцы найдены -->
    <div v-if="orders.length > 0" class="sellers-wrapper">
      <p class="subtitle">ТУТ НАЙДЕН ПРОДАВЕЦ С ТОВАРОМ {{ product?.name }}</p>

      <!-- Шапка таблицы -->
      <div class="table-header">
        <div>ID заказа</div>
        <div>Артикул</div>
        <div>Название</div>
        <div>Название цеха</div>
        <div>Сколько нужно</div>
        <div class="col-action"></div>
      </div>

      <!-- Строки таблицы -->
      <div v-for="order in orders" :key="order.id" class="table-row">
        <div>{{ order.id }}</div>
        <div>{{ order.product.id }}</div>
        <div>{{ order.product.name }}</div>
        <div>{{ order.workshop.name }}</div>
        <div>{{ order.quantity }} шт.</div>
        <div class="col-action">
          <button class="btn-select" @click="selectOrder(order)">Выбрать</button>
        </div>
      </div>
    </div>

    <!-- СЦЕНАРИЙ 2: Продавцов нет -->

    <!-- МОДАЛЬНОЕ ОКНО -->
    <Teleport to="body">
      <div v-if="isModalOpen" class="modal-overlay" @click.self="closeModal">
        <div class="modal-content">
          <h2 class="modal-title">Создание заявки</h2>
          <p class="modal-subtitle">ПОКУПКА</p>

          <!-- ПОЛЕ: ТОВАР (С АВТОДОПОЛНЕНИЕМ) -->
          <div class="form-group relative-container">
            <label>Товар:</label>
            <div class="input-with-icon">
              <select name="product" id="" v-model="product" class="modal-input">
                <option v-for="item in products" :key="item.id" :value="item">
                  {{ item.name }}
                </option>
              </select>
              <span class="gear-icon">
                <input type="date" name="" id="" v-model="formDate">
              </span>
            </div>
          </div>

          <!-- ПОЛЕ: КОЛИЧЕСТВО -->
          <div class="form-group">
            <label>Количество:</label>
            <div class="input-with-icon">
              <input
                type="number"
                v-model="formQty"
                placeholder="0 шт."
                class="modal-input"
                min="1"
              />
            </div>
          </div>

          <!-- ПОЛЕ: КОММЕНТАРИЙ -->
          <div class="form-group">
            <label>Комментарий:</label>
            <textarea
              v-model="formComment"
              placeholder="Добавьте примечание..."
              class="modal-textarea"
            ></textarea>
          </div>

          <!-- КНОПКИ -->
          <div class="modal-actions">
            <button class="btn-submit" @click="submitBuyRequest">Отправить в систему</button>
            <button class="btn-cancel" @click="closeModal">Отмена</button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<style scoped>
/*ОСНОВНЫЕ СТИЛИ СТРАНИЦЫ*/
.buy-page {
  padding: 20px 20px 50px;
  font-family: 'Inter', sans-serif;
  color: #2b0a0a;
}

/* Новый блок для выравнивания */
.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto 20px auto;
  padding: 0 40px;
}

.page-title {
  font-size: 36px;
  font-style: italic;
  margin-top: 0;
  margin-bottom: 20px;
  padding-left: 40px;
}

/* Стили самой кнопки */
.btn-create-top {
  background-color: #a4fca4;
  border: 1px solid #000;
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
  transition: background-color 0.2s;
}

.page-title {
  font-size: 36px;
  font-style: italic;
  margin-top: 0;
  margin-bottom: 20px;
  padding-left: 40px;
}

/*
   СТИЛИ ТАБЛИЦЫ
 */
.sellers-wrapper {
  max-width: 1200px;
  margin: 0 auto;
}

.subtitle {
  text-align: center;
  font-weight: bold;
  margin-bottom: 10px;
}

.table-header,
.table-row {
  display: flex;
  background-color: #2b0a0a;
  color: white;
  padding: 12px 20px;
  border-radius: 4px;
  margin-bottom: 8px;
  align-items: center;
}

.table-header {
  font-weight: bold;
}

.table-header div,
.table-row div {
  flex: 1;
}

.col-action {
  flex: 0 0 120px !important;
  display: flex;
  justify-content: flex-end;
  align-items: center;
}

.btn-select {
  background-color: #a4fca4;
  color: #000;
  border: 1px solid #000;
  padding: 5px 15px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: bold;
  cursor: pointer;
}

/*
   ПУСТОЕ СОСТОЯНИЕ (НИЧЕГО НЕТ)
  */
.empty-state {
  text-align: center;
  margin-top: 100px;
}

.empty-state h2 {
  font-size: 80px;
  font-style: italic;
  color: rgba(0, 0, 0, 0.2);
  margin: 0;
}

.empty-state p {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 40px;
}

.btn-create {
  background-color: #a4fca4;
  border: none;
  padding: 15px 30px;
  font-size: 18px;
  font-weight: bold;
  border-radius: 8px;
  cursor: pointer;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
}

/*
   МОДАЛЬНОЕ ОКНО
   */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 10000;
}

.modal-content {
  background: #f8f8f8;
  padding: 30px;
  border: 1px solid #000;
  border-radius: 4px;
  width: 100%;
  max-width: 500px;
  font-family: 'Inter', sans-serif;
}

.modal-title {
  text-align: center;
  font-size: 20px;
  font-style: italic;
  font-weight: normal;
  margin: 0 0 5px 0;
}

.modal-subtitle {
  text-align: center;
  font-size: 14px;
  font-weight: bold;
  text-decoration: underline;
  margin-bottom: 25px;
}

/*
   ФОРМА ВНУТРИ МОДАЛКИ
 */
.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  font-size: 12px;
  margin-bottom: 5px;
  color: #333;
}

.input-with-icon {
  display: flex;
  align-items: center;
  gap: 10px;
}

.modal-input {
  flex-grow: 1;
  height: 35px;
  padding: 0 10px;
  border: 1px solid #777;
  border-radius: 4px;
  font-size: 14px;
  box-sizing: border-box;
  outline: none;
}

.gear-icon {
  font-size: 20px;
  color: #777;
  cursor: pointer;
}

.modal-textarea {
  width: 100%;
  min-height: 60px;
  padding: 10px;
  border: 1px solid #777;
  border-radius: 4px;
  font-family: 'Inter', sans-serif;
  font-size: 14px;
  box-sizing: border-box;
  resize: vertical;
  outline: none;
}

/*
   КНОПКИ МОДАЛКИ
    */
.modal-actions {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 25px;
}

.btn-submit {
  background-color: #c6f8c6;
  color: #000;
  border: none;
  padding: 10px 25px;
  font-size: 14px;
  cursor: pointer;
  border-radius: 2px;
}

.btn-cancel {
  background-color: #fcdada;
  color: #000;
  border: none;
  padding: 10px 25px;
  font-size: 14px;
  cursor: pointer;
  border-radius: 2px;
}

/*
   ВЫПАДАЮЩИЙ СПИСОК (АВТОДОПОЛНЕНИЕ)
 */
.relative-container {
  position: relative;
}

.dropdown-list {
  position: absolute;
  top: 100%;
  left: 0;
  width: 100%;
  background: white;
  border: 1px solid #ccc;
  border-top: none;
  border-radius: 0 0 4px 4px;
  max-height: 150px;
  overflow-y: auto;
  list-style: none;
  margin: 0;
  padding: 0;
  z-index: 100;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.dropdown-item {
  padding: 10px;
  font-size: 14px;
  cursor: pointer;
  border-bottom: 1px solid #eee;
}

.dropdown-item:hover {
  background-color: #f0f0f0;
}

.sku-text {
  color: #888;
  font-size: 12px;
}

.dropdown-empty {
  padding: 10px;
  font-size: 14px;
  color: #999;
  text-align: center;
}
</style>
