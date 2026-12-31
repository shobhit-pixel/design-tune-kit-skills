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
    <h1 style="color: #6b3fa0; font-size: 28px">Room booking</h1>
    <label>Your name <input v-model="person" /></label>
    <label>Seats needed <input v-model.number="minimum" type="number" min="0" /></label>
    <ul>
      <li v-for="room in visible" :key="room.id" style="border: 1px solid #ccc; padding: 6px; margin-bottom: 4px">
        <strong>{{ room.name }}</strong> <span style="color: #999">{{ room.seats }} seats</span>
        <button :disabled="room.booked" :aria-label="`Book ${room.name}`" @click="book(room)">{{ room.booked ? 'Booked' : 'Book' }}</button>
      </li>
    </ul>
    <p role="status">{{ message }}</p>
  </main>
</template>
