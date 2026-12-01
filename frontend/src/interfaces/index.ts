export interface Product {
  name: string
  description: string
  image_url: string
  id: number
}

export interface User {
  login: string
  email: string
  workshop_id: number
  id: number
}

export interface Workshop {
  name: string
  id: number
}

export interface Remain {
  quantity: number
  reserved_quantity: number
  product: Product
  workshop: Workshop
  id: number
}

export interface Order {
  quantity: number
  buy_or_sell: 'BUY' | 'SELL'
  product: Product
  workshop: Workshop
  workshop_kontr?: Workshop
  status: string
  id: number
  created_at: Date
  until_date?: Date
}

export interface IActiveOrder extends Order {
  type?: 'AWAITING_RECEIVE' | 'RESERVED'
}
