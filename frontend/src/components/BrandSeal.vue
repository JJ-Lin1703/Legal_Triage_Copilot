<script setup lang="ts">
defineProps<{ size?: number; showText?: boolean }>()
</script>

<template>
  <div class="brand" :style="{ '--seal-size': `${size ?? 46}px` }">
    <div class="seal" aria-hidden="true">
      <span class="seal-inner">法</span>
    </div>
    <div v-if="showText !== false" class="brand-text">
      <strong>法律分诊</strong>
      <span>LEGAL TRIAGE COPILOT</span>
    </div>
  </div>
</template>

<style scoped>
.brand {
  display: flex;
  align-items: center;
  gap: 13px;
}

.seal {
  display: grid;
  flex: none;
  width: var(--seal-size);
  height: var(--seal-size);
  padding: 3px;
  border: 1px solid rgba(247, 242, 231, 0.38);
  border-radius: 6px;
  background: linear-gradient(150deg, #b8482f, #8f2f21);
  box-shadow:
    inset 0 0 0 1px rgba(255, 255, 255, 0.12),
    0 6px 16px -8px rgba(0, 0, 0, 0.55);
}

.seal-inner {
  display: grid;
  place-items: center;
  border: 1px solid rgba(247, 242, 231, 0.34);
  border-radius: 3px;
  font-family: var(--font-serif);
  font-size: calc(var(--seal-size) * 0.46);
  font-weight: 600;
  line-height: 1;
  color: #f8f2e5;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.25);
}

.brand-text {
  display: flex;
  flex-direction: column;
  gap: 1px;
  line-height: 1.2;
}

.brand-text strong {
  font-family: var(--font-serif);
  font-size: 17px;
  font-weight: 600;
  letter-spacing: 0.14em;
  color: #f3ecdd;
}

.brand-text span {
  font-size: 8.5px;
  letter-spacing: 0.17em;
  color: rgba(243, 236, 221, 0.48);
}
</style>
