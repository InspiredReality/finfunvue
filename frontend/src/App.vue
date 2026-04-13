<template>
  <div class="app">
    <header class="app-header">
      <div class="header-inner">
        <div class="header-brand">
          <span class="brand-icon">$</span>
          <span class="brand-name">FinFun</span>
        </div>
        <div class="header-title">Cashflow 2026</div>
        <nav class="header-nav">
          <button
            class="nav-tab"
            :class="{ active: currentView === 'transactions' }"
            @click="currentView = 'transactions'"
          >
            Transactions
          </button>
          <button
            class="nav-tab"
            :class="{ active: currentView === 'trends' }"
            @click="currentView = 'trends'"
          >
            Trends
          </button>
        </nav>
      </div>
    </header>

    <main class="app-main">
      <Transactions v-if="currentView === 'transactions'" />
      <Trends v-else-if="currentView === 'trends'" />
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Transactions from './components/Transactions.vue'
import Trends from './components/Trends.vue'

const currentView = ref('transactions')
</script>

<style scoped>
.app {
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

.app-header {
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
  padding: 0 20px;
  flex-shrink: 0;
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

.header-nav {
  margin-left: auto;
  display: flex;
  gap: 4px;
}

.nav-tab {
  font-size: 12px;
  font-weight: 600;
  padding: 6px 14px;
  border-radius: 6px;
  background: transparent;
  border: 1px solid transparent;
  color: var(--color-text-muted);
  cursor: pointer;
  transition: all 0.15s;
}

.nav-tab:hover {
  background: var(--color-surface-2);
  color: var(--color-text);
}

.nav-tab.active {
  background: rgba(99, 102, 241, 0.15);
  color: #818cf8;
  border-color: rgba(99, 102, 241, 0.3);
}

.app-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
</style>
