<template>
  <div class="app">
    <header class="app-header">
      <div class="header-inner">
        <div class="header-brand">
          <span class="brand-icon">$</span>
          <span class="brand-name">FinFun</span>
        </div>
        <div class="header-title">Cashflow 2026</div>
        <div class="header-meta">
          <span class="meta-tag">SQLite</span>
          <span class="meta-tag accent">FastAPI</span>
        </div>
      </div>
    </header>

    <main class="app-main">
      <CashflowTable />
    </main>
  </div>
</template>

<script setup>
import CashflowTable from './components/CashflowTable.vue'
</script>

<style scoped>
.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.app-header {
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
  padding: 0 20px;
}

.header-inner {
  display: flex;
  align-items: center;
  gap: 16px;
  height: 52px;
}

.header-brand {
  display: flex;
  align-items: center;
  gap: 8px;
}

.brand-icon {
  width: 28px;
  height: 28px;
  background: var(--color-accent);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 900;
  font-size: 14px;
  color: white;
}

.brand-name {
  font-size: 16px;
  font-weight: 700;
  color: var(--color-text);
}

.header-title {
  font-size: 13px;
  color: var(--color-text-muted);
  border-left: 1px solid var(--color-border);
  padding-left: 16px;
}

.header-meta {
  margin-left: auto;
  display: flex;
  gap: 6px;
}

.meta-tag {
  font-size: 10px;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 4px;
  background: var(--color-surface-2);
  color: var(--color-text-muted);
  border: 1px solid var(--color-border);
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
.meta-tag.accent {
  background: rgba(99, 102, 241, 0.15);
  color: #818cf8;
  border-color: rgba(99, 102, 241, 0.3);
}

.app-main {
  flex: 1;
  display: flex;
  flex-direction: column;
}
</style>
