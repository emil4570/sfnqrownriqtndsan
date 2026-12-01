<template>
  <div class="banner-container">
    <img src="@/assets/KamazPhone.jpg" alt="KAMAZ Phone" class="main-banner-img" />

    <div class="banner-text">
      <span class="top-word">НАЙДЁМ</span>
      <span class="mid-word">ВСЕ</span>
      <span class="main-word">ДЕТАЛИ</span>
    </div>
  </div>
</template>

<style scoped>
/* Подключаем брутальный тяжелый шрифт */
@import url('https://googleapis.com');

.banner-container {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  box-sizing: border-box;
  container-type: inline-size;
}

.main-banner-img {
  width: 100%;
  height: auto;
  border-radius: none;
  box-shadow: 0 20px 40px rgba(0, 82, 165, 0.15);
  display: block;
}

.banner-text {
  position: absolute;
  top: 12%; /* Сбалансированное положение по высоте */
  left: 6%; /* Аккуратный отступ от левого края и там крч сочетается */
  display: flex;
  flex-direction: column;
  align-items: flex-start;

  font-family: 'Montserrat', sans-serif;
  font-weight: 900;
  text-transform: uppercase;

  /* Очень плотный межстрочный интервал для монолитного эффекта */
  line-height: 0.82;
  pointer-events: none;
}

/* Общие стили для всех слов */
.banner-text span {
  display: block;
  color: #ffffff;
  /* Глубокая тень, чтобы белый текст не терялся на светлых элементах машины */
  filter: drop-shadow(4px 4px 15px rgba(0, 0, 0, 0.75));
}

/*  крупное стартовое слово */
.top-word {
  font-size: 8.5cqw;
  letter-spacing: -1px;
}

/* ВСЕ  */
.mid-word {
  font-size: 9cqw;
  letter-spacing: 2px;
}

/* ДЕТАЛИ  */
.main-word {
  font-size: 13.5cqw; /* Максимально увеличили размер */
  color: transparent !important;
  -webkit-text-stroke: 4px #ffffff;
}
/* Корректировка отступа на мобильных экранах */
@media (max-width: 500px) {
  .banner-text {
    top: 10%;
  }
}
</style>
