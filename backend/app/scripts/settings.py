# Комментарии исключительно сделаны для ознакомления с непонятными мне обьектами
# файл для получения доступа к бд, данных из .env.example,который все передает через глобальную переменную settings
# .env.example хранятся секретные данные, настройки и конфигурации вашего проекта в виде пар КЛЮЧ=ЗНАЧЕНИЕ

from functools import lru_cache  # декоратор для кеширования

from dotenv import (
    load_dotenv,  # функция, умеет искать файл .env.example(где лежат пароли) и загружать его перменны в память
)
from pydantic import ConfigDict
from pydantic_settings import BaseSettings  # класс для настроек

load_dotenv()  # взяли переменный из файла .env,сделали доступными для python


class Settings(
    BaseSettings
):  # BaseSettings - Pydantic автоматически посмотрит на имена переменных ниже и сам пойдет искать их в файле
    POSTGRES_HOST: str
    POSTGRES_PORT: str
    POSTGRES_DB: str
    POSTGRES_PASSWORD: str
    POSTGRES_USER: str
    # сверху данные для доступа к бд
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # LOAD_MOCK: bool #флажок,вроде указывает записывать ли фейковые данные в таблицы
    # LOGS_DIR = '../logs'
    # LOGS_BACKUP_DAYS = 7
    @property  # свойство содержащее url
    def get_async_url(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def get_sync_url(self) -> str:
        return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    model_config = ConfigDict(
        env_file="../.env",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
    # метод один раз вызовется создат обьект python и запишет в него данные из .env которые мы указали выше
    # в последующем использовании сразу сразу вернет этот обьект, а не будет создавать снова обьект


settings = (
    get_settings()
)  # переменная которая хранит все данные и также метод получения url
