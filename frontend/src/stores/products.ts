import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface Product {
  id: number
  title: string
  image: string
  workshop: string
}

export const useProductsStore = defineStore('products', () => {
  const products = ref<Product[]>([
    {
      id: 1,
      title: 'Название деталей необходимое пользователю (шт.)',
      image: 'https://via.placeholder.com/400x300?text=i',
      workshop: 'Цех №1, ул. Эмиля 10 ',
    },
    {
      id: 2,
      title: 'Шестерёнки 32-ух граные (45 шт.)',
      image: 'https://via.placeholder.com/400x300?text=really',
      workshop: 'Цех №4, пр-т Мира 25',
    },
    {
      id: 3,
      title: 'Дайте мне стак алмазов (64 шт.)',
      image: 'https://via.placeholder.com/400x300?text=need',
      workshop: 'Склад А, ул. Бурганова',
    },
    {
      id: 4,
      title: 'Вкусный бургер с сычуансим соусом (423 шт.)',
      image: 'https://via.placeholder.com/400x300?text=your',
      workshop: 'Цех №2, ул. Заводская 1',
    },
    {
      id: 5,
      title: 'Важная часть человеческого мозга (1 шт.)',
      image: 'https://via.placeholder.com/400x300?text=help',
      workshop: 'Цех №3, ул. Валиева Рустама Асгатовича',
    },
    {
      id: 6,
      title: 'Мармеладный эмиль со вкусом ванили и солёной карамели (1 шт.)',
      image: 'https://via.placeholder.com/400x300?text=now',
      workshop: 'Цех №67, ул. Лентяя эт я',
    },
  ])

  return { products }
})
