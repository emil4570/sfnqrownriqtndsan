<script setup lang="ts">
import {onMounted, ref} from 'vue'
import {useRouter} from 'vue-router'
import {getData, postData} from "@/api";
import type {Product, Remain} from "@/interfaces";

// Прогружаем данные
onMounted(async () => {
  try {
    inventory.value = await getData<Remain[]>("/remains/me")
    untrackedProducts.value = await getData<Product[]>("/products/untracked")
  } catch (error) {
  }
})

//  тестовые данные
const inventory = ref<Remain[]>([])
const untrackedProducts = ref<Product[]>([])

// ==========================================
// ЛОГИКА МОДАЛЬНОГО ОКНА СПИСАНИЯ
// ==========================================
const isModalOpen = ref(false)
const selectedItem = ref<Remain | null>(null)
const inputQty = ref(1)
const inputComment = ref('')

const openWriteOffModal = (item: any) => {
  selectedItem.value = item
  inputQty.value = 1
  inputComment.value = ''
  isModalOpen.value = true
}

const closeModal = () => {
  isModalOpen.value = false
  selectedItem.value = null
}

const confirmWriteOff = async () => {
  if (!selectedItem.value) return
  if (inputQty.value <= 0 || inputQty.value > selectedItem.value.quantity) {
    alert("Некорректное количество")
    return
  }

  await postData(`/remains/${selectedItem.value.id}/subtract`, {}, {
    quantity: inputQty.value
  })
  selectedItem.value.quantity -= inputQty.value

  closeModal()
}

// ==========================================
// ЛОГИКА МОДАЛЬНОГО ОКНА "ДОБАВИТЬ" (ПОПОЛНЕНИЕ)
// ==========================================
const isAddOpen = ref(false)
const selectedAddItem = ref<Remain | null>(null)
const addQtyValue = ref(1)
const addQtyComment = ref('')

const openAddQtyModal = (item: any) => {
  selectedAddItem.value = item
  addQtyValue.value = 1
  addQtyComment.value = ''
  isAddOpen.value = true
}

const closeAddModal = () => {
  isAddOpen.value = false
  selectedAddItem.value = null
}

const confirmAddQty = async () => {
  if (addQtyValue.value <= 0 || !selectedAddItem.value) {
    alert('Количество должно быть больше нуля!')
    return
  }

  await postData(`/remains/${selectedAddItem.value.id}/add`, {}, {
    quantity: addQtyValue.value
  })

  selectedAddItem.value.quantity += addQtyValue.value

  closeAddModal()
}

// ==========================================
// ЛОГИКА МОДАЛЬНОГО ОКНА ДОБАВЛЕНИЯ НОВОЙ ДЕТАЛИ
// ==========================================
const isNewDetailOpen = ref(false)
const selectedProduct = ref<Product | null>()
const newDetailQty = ref(1)

const openNewDetailModal = () => {
  selectedProduct.value = null
  newDetailQty.value = 1
  isNewDetailOpen.value = true
}

const closeNewDetailModal = () => {
  isNewDetailOpen.value = false
}

const confirmNewDetail = async () => {
  if (!selectedProduct.value) return alert("Выберите продукт!!!!")
  if (newDetailQty.value < 0) return alert("Укажите корректный остаток!!!")

  try{
    const payload = {
      product_id: selectedProduct.value.id,
      quantity: newDetailQty.value
    }
    console.log(payload)
    const createdRemain = await postData<Remain>("/remains/me", payload)
    untrackedProducts.value = untrackedProducts.value.filter((item) => {
      return item.id !== selectedProduct.value?.id
    })
    inventory.value.push(createdRemain)
    closeNewDetailModal()
  } catch (error) {
    alert('Ошибка при добавлении новой детали')
  }
}
</script>

<template>
  <div class="workshop-page">
    <div class="MainText-1">ПРОСМОТР ВСЕХ ТОВАРОВ ВАШЕГО ЦЕХА</div>

    <!-- ЗЕЛЕНАЯ КНОПКА -->
    <div class="top-action-wrapper" v-if="untrackedProducts.length > 0">
      <button class="btn-add-detail" @click="openNewDetailModal">+ Добавить деталь</button>
    </div>

    <!-- Обертка для центрирования контента -->
    <div class="content-wrapper">

      <!-- Заголовок таблицы -->
      <div class="inventory-header">
        <div class="col-sku">Артикул</div>
        <div class="col-name">Имя</div>
        <div class="col-qty">Кол-во</div>
        <div class="col-actions"></div>
      </div>

      <!-- Список деталей -->
      <div class="inventory-list">
        <div v-for="item in inventory" :key="item.id" class="inventory-row">
          <div class="col-sku">{{ item.product.id }}</div>
          <div class="col-name">{{ item.product.name }}</div>
          <div class="col-qty">{{ item.quantity }} + {{ item.reserved_quantity }}</div>

          <div class="col-actions">
            <button class="btn-action" @click="openWriteOffModal(item)">Списать</button>
            <button class="btn-action" @click="$router.push(`/sell/${item.product.id}`)">Продать</button>
            <button class="btn-action" @click="$router.push(`/buy/${item.product.id}`)">Купить</button>
            <button class="btn-action" @click="openAddQtyModal(item)">Добавить</button>
          </div>
        </div>
      </div>

    </div>

    <!-- МОДАЛЬНОЕ ОКНО: СПИСАНИЕ -->
    <Teleport to="body">
      <div v-if="isModalOpen" class="modal-overlay" @click.self="closeModal">
        <div class="modal-content">
          <h2 class="modal-title">Списание товара</h2>
          <p class="modal-subtitle">Товар: <strong>{{ selectedItem?.product.name }}</strong></p>

          <div class="form-group">
            <label>Количество:</label>
            <input
              type="number"
              v-model="inputQty"
              min="1"
              :max="selectedItem?.quantity"
              class="modal-input"
            />
          </div>

          <div class="form-group">
            <label>Комментарий:</label>
            <textarea
              v-model="inputComment"
              placeholder="Причина списания товара..."
              class="modal-textarea"
            ></textarea>
          </div>

          <div class="modal-actions">
            <button class="btn-confirm" @click="confirmWriteOff">Подтвердить</button>
            <button class="btn-cancel" @click="closeModal">Отмена</button>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- МОДАЛЬНОЕ ОКНО: ПОПОЛНЕНИЕ -->
    <Teleport to="body">
      <div v-if="isAddOpen" class="modal-overlay" @click.self="closeAddModal">
        <div class="modal-content">
          <h2 class="modal-title">Пополнение товара</h2>
          <p class="modal-subtitle">Товар: <strong>{{ selectedAddItem?.product.name }}</strong></p>

          <div class="form-group">
            <label>Сколько добавить:</label>
            <input
              type="number"
              v-model="addQtyValue"
              min="1"
              class="modal-input"
            />
          </div>

          <div class="form-group">
            <label>Комментарий:</label>
            <textarea
              v-model="addQtyComment"
              placeholder="Причина пополнения (например, поставка)..."
              class="modal-textarea"
            ></textarea>
          </div>

          <div class="modal-actions">
            <button class="btn-confirm" @click="confirmAddQty">Добавить</button>
            <button class="btn-cancel" @click="closeAddModal">Отмена</button>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- МИНИМАЛИСТИЧНОЕ МОДАЛЬНОЕ ОКНО: НОВАЯ ДЕТАЛЬ -->
    <Teleport to="body">
      <div v-if="isNewDetailOpen" class="modal-overlay" @click.self="closeNewDetailModal">
        <div class="modal-content">
          <h2 class="modal-title">Новая деталь</h2>
          <p class="modal-subtitle">Добавление позиции в цех</p>

          <div class="form-group">
            <label>Продукт:</label>
            <select name="" id="" v-model="selectedProduct" class="modal-input">
              <option v-for="item in untrackedProducts" :value="item">{{item.name}}</option>
            </select>
          </div>

          <div class="form-group">
            <label>Количество:</label>
            <input
              type="number"
              v-model="newDetailQty"
              min="1"
              class="modal-input"
            />
          </div>

          <div class="modal-actions">
            <button class="btn-confirm" @click="confirmNewDetail">Создать</button>
            <button class="btn-cancel" @click="closeNewDetailModal">Отмена</button>
          </div>
        </div>
      </div>
    </Teleport>

  </div>
</template>

<style scoped>

.workshop-page {
  padding-top: 18px;
  padding-bottom: 50px;
  font-family: 'Inter', sans-serif;
}

.MainText-1 {
  background-color: #2b0a0a;
  color: white;
  padding: 20px;
  margin: -30px 0 20px 0;
  text-align: center;
  font-size: 48px;
  font-weight: 700;
  text-transform: uppercase;
  -webkit-mask-image: linear-gradient(to right, transparent 0%, black 15%, black 85%, transparent 100%);
  mask-image: linear-gradient(to right, transparent 0%, black 15%, black 85%, transparent 100%);
}

/* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ */
/* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ */
/* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ *//* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ *//* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ *//* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ *//* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ *//* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ *//* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ *//* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ *//* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ *//* БЛОК С ЗЕЛЕНОЙ КНОПКОЙ ПОД ЗАГОЛОВКОМ */


.top-action-wrapper {
  max-width: 1400px;
  margin: 0 auto 20px auto;
  padding: 0 20px;
  display: flex;
  justify-content: center; /* Было flex-end */
}


.btn-add-detail {
  background-color: #a4fca4;
  color: #000;
  border: 1px solid #000;
  padding: 10px 22px;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-add-detail:hover {
  background-color: #8ce88c;
}

.content-wrapper {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
}

.inventory-header {
  display: flex;
  align-items: center;
  background-color: #2b0a0a;
  color: white;
  padding: 15px 20px;
  border-radius: 8px;
  margin-bottom: 15px;
  font-weight: 600;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
}

.inventory-row {
  display: flex;
  align-items: center;
  background-color: #4a0e0e;
  color: white;
  padding: 12px 20px;
  border-radius: 8px;
  margin-bottom: 10px;
}

.col-sku {
  width: 15%;
}

.col-name {
  width: 35%;
font-weight: 500;
}
.col-qty {
width: 15%;
}
.col-actions {
width: 35%;
display: flex;
justify-content: flex-end;
gap: 8px;
align-items: center;
}
.btn-action {
background-color: #8a2b2b;
color: white;
border: none;
padding: 6px 12px;
border-radius: 12px;
font-size: 12px;
font-weight: 600;
cursor: pointer;
}
/* = СТИЛИ ДЛЯ МОДАЛЬНЫХ ОКОН = */
.modal-overlay {
position: fixed;
top: 0;
left: 0;
width: 100vw;
height: 100vh;
background-color: rgba(0, 0, 0, 0.5);
display: flex;
justify-content: center;
align-items: center;
z-index: 10000;
}
.modal-content {
background: #f4f4f4;
width: 100%;
max-width: 500px;
padding: 30px;
border: 1px solid #000;
font-family: 'Inter', sans-serif;
}
.modal-title {
text-align: center;
font-size: 22px;
font-style: italic;
margin-top: 0;
margin-bottom: 5px;
}
.modal-subtitle {
text-align: center;
font-size: 14px;
color: #666;
margin-bottom: 25px;
}
.form-group {
margin-bottom: 20px;
}
.form-group label {
display: block;
font-size: 14px;
font-weight: 600;
margin-bottom: 5px;
}
.modal-input {
width: 100%;
height: 38px;
padding: 0 10px;
border: 1px solid #333;
border-radius: 0;
font-size: 16px;
font-family: 'Inter', sans-serif;
box-sizing: border-box;
}
.modal-input::-webkit-outer-spin-button,
.modal-input::-webkit-inner-spin-button {
-webkit-appearance: none;
margin: 0;
}
.modal-textarea {
width: 100%;
min-height: 80px;
padding: 10px;
border: 1px solid #333;
border-radius: 0;
font-family: 'Inter', sans-serif;
font-size: 14px;
box-sizing: border-box;
resize: both;
}
.modal-actions {
display: flex;
justify-content: center;
gap: 20px;
margin-top: 30px;
}
.btn-confirm {
background-color: #d4f8d4;
color: #000;
border: 1px solid #000;
padding: 10px 20px;
font-size: 16px;
cursor: pointer;
}
.btn-cancel {
background-color: #fce4e4;
color: #000;
border: 1px solid #000;
padding: 10px 20px;
font-size: 16px;
cursor: pointer;
}

</style>
