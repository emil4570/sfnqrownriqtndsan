<script setup lang="ts">
import meow1 from '@/assets/meow1.mp3'
import meow2 from '@/assets/meow2.mp3'

const playMeow = () => {
  const sounds = [meow1, meow2]
  const randomIndex = Math.floor(Math.random() * sounds.length)
  const audio = new Audio(sounds[randomIndex])
  audio.play()
}
</script>

<template>
  <img src="@/assets/CatYellow.png" alt="Secret Cat" class="scrolling-cat" @click="playMeow" />
</template>

<style scoped>
.scrolling-cat {
  position: fixed;

  bottom: 20px;
  right: 20px;

  width: 100px;
  height: auto;

  z-index: 9998;
  cursor: pointer;
}
</style>
