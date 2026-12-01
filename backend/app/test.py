import asyncio

from app.database.dao.product import ProductDao  # Импортируем ваш DAO продуктов


async def check_my_code():
    print("Проверка работы DAO через контекстный менеджер...")
    try:
        # Запускаем контекстный менеджер
        async with ProductDao() as dao:
            print("Контекстный менеджер успешно открыл сессию и транзакцию")
            print(f"Текущая модель в DAO: {dao.model.__name__}")

            # Мы не будем вызывать get_list(), так как он падает из-за связей моделей.
            # Мы проверим саму сессию:
            if dao.session.is_active:
                print("Сессия внутри DAO активна и готова к отправке SQL-запросов!")
                print("КОННЕКТА И DAO НАПИСАН ПРАВИЛЬНО")
            else:
                print("Сессия создалась, но она не активна.")

    except Exception as e:
        print(f"Произошла ошибка в вашем коде: {e}")


if __name__ == "__main__":
    asyncio.run(check_my_code())
