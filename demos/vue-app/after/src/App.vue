<script setup>
import { computed, ref } from 'vue';
const rooms = ref([
  { id: 1, name: 'Atrium', seats: 12, booked: false },
  { id: 2, name: 'Library', seats: 4, booked: false },
  { id: 3, name: 'Studio', seats: 8, booked: true },
]);
const minimum = ref(0);
const person = ref('');
const message = ref('');
const visible = computed(() => rooms.value.filter((room) => room.seats >= minimum.value));
function book(room) {
  if (!person.value.trim()) { message.value = 'Enter your name first.'; return; }
  room.booked = true;
  message.value = `${room.name} booked for ${person.value.trim()}.`;
}
</script>

<template>
  <main>
    <h1>Room booking</h1>
    <div class="filters">
      <label>Your name <input v-model="person" /></label>
      <label>Seats needed <input v-model.number="minimum" type="number" min="0" /></label>
    </div>
    <ul>
      <li v-for="room in visible" :key="room.id" class="room">
        <strong>{{ room.name }}</strong> <span class="seats">{{ room.seats }} seats</span>
        <button :disabled="room.booked" :aria-label="`Book ${room.name}`" @click="book(room)">{{ room.booked ? 'Booked' : 'Book' }}</button>
      </li>
    </ul>
    <p role="status">{{ message }}</p>
  </main>
</template>
