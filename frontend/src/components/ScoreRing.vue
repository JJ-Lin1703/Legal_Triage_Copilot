<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(
  defineProps<{
    value: number
    size?: number
    stroke?: number
    tone?: 'ink' | 'red' | 'jade' | 'gold'
    suffix?: string
    label?: string
  }>(),
  { size: 96, stroke: 6, tone: 'ink', suffix: '', label: '' },
)

const radius = computed(() => (props.size - props.stroke) / 2)
const circumference = computed(() => 2 * Math.PI * radius.value)
const dash = computed(() => `${(Math.min(100, Math.max(0, props.value)) / 100) * circumference.value} ${circumference.value}`)
const colors = {
  ink: ['#21405a', '#0e2033'],
  red: ['#c05b47', '#a63b2a'],
  jade: ['#6f9987', '#3e6b59'],
  gold: ['#cfae74', '#b08d57'],
}
</script>

<template>
  <div class="ring" :style="{ width: `${size}px`, height: `${size}px` }">
    <svg :width="size" :height="size" :viewBox="`0 0 ${size} ${size}`">
      <defs>
        <linearGradient :id="`ring-${tone}-${size}`" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" :stop-color="colors[tone][0]" />
          <stop offset="100%" :stop-color="colors[tone][1]" />
        </linearGradient>
      </defs>
      <circle
        :cx="size / 2"
        :cy="size / 2"
        :r="radius"
        fill="none"
        stroke="rgba(23,41,58,0.09)"
        :stroke-width="stroke"
      />
      <circle
        :cx="size / 2"
        :cy="size / 2"
        :r="radius"
        fill="none"
        :stroke="`url(#ring-${tone}-${size})`"
        :stroke-width="stroke"
        stroke-linecap="round"
        :stroke-dasharray="dash"
        :transform="`rotate(-90 ${size / 2} ${size / 2})`"
        class="ring-bar"
      />
    </svg>
    <div class="ring-center">
      <strong>{{ value }}<small>{{ suffix }}</small></strong>
      <span v-if="label">{{ label }}</span>
    </div>
  </div>
</template>

<style scoped>
.ring {
  position: relative;
  display: grid;
  place-items: center;
  flex: none;
}

.ring svg {
  position: absolute;
  inset: 0;
}

.ring-bar {
  transition: stroke-dasharray 0.9s var(--ease);
}

.ring-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  line-height: 1.15;
}

.ring-center strong {
  font-family: var(--font-serif);
  font-size: 28px;
  font-weight: 600;
  color: var(--ink-900);
}

.ring-center small {
  margin-left: 2px;
  font-size: 11px;
  font-family: var(--font-sans);
  color: var(--muted);
}

.ring-center span {
  margin-top: 2px;
  font-size: 10px;
  letter-spacing: 0.12em;
  color: var(--muted);
}
</style>
