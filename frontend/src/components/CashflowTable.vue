<template>
  <div class="cashflow-wrapper">
    <div v-if="loading" class="state-message">Loading cashflow data…</div>
    <div v-else-if="error" class="state-message error">{{ error }}</div>

    <template v-else>
      <!-- Summary bar -->
      <div class="summary-bar">
        <div v-for="(month, idx) in months" :key="idx" class="summary-chip" @click="scrollTo(month.month)">
          <span class="chip-month">{{ month.month }}</span>
          <span v-if="month.latestBalance !== null" class="chip-balance" :class="balanceClass(month.latestBalance)">
            {{ fmtCurrency(month.latestBalance) }}
          </span>
        </div>
      </div>

      <!-- Table -->
      <div class="table-scroll">
        <table class="cf-table">
          <thead>
            <tr>
              <th class="col-day">Day</th>
              <th class="col-desc">Description</th>
              <th class="col-amt">BMO</th>
              <th class="col-amt">Chase</th>
              <th class="col-amt">Discover</th>
              <th class="col-sep"></th>
              <th class="col-total">Total</th>
              <th class="col-bal">BMO Bal</th>
              <th class="col-bal">Chase Bal</th>
              <th class="col-bal">Discover</th>
            </tr>
          </thead>
          <tbody>
            <template v-for="(section, si) in months" :key="si">
              <!-- Month header -->
              <tr :id="`month-${section.month}`" class="row-month">
                <td colspan="10">
                  <div class="month-label">
                    <span class="month-name">{{ MONTH_NAMES[section.month] }} 2026</span>
                    <span v-if="section.openingBalance.runningTotal !== null" class="month-opening">
                      Opening: {{ fmtCurrency(section.openingBalance.runningTotal) }}
                    </span>
                    <span class="month-accounts">
                      <span class="acct bmo">BMO {{ fmtBal(section.openingBalance.bmoBalance) }}</span>
                      <span class="acct chase">Chase {{ fmtBal(section.openingBalance.chaseBalance) }}</span>
                      <span class="acct discover">Discover {{ fmtBal(section.openingBalance.discoverBalance) }}</span>
                    </span>
                  </div>
                </td>
              </tr>

              <!-- Data rows -->
              <template v-for="(row, ri) in section.rows" :key="ri">
                <!-- Divider -->
                <tr v-if="row.type === 'divider'" class="row-divider">
                  <td colspan="10"></td>
                </tr>

                <!-- ACTUAL snapshot -->
                <tr v-else-if="row.type === 'actual'" class="row-actual">
                  <td class="col-day">{{ row.day || '' }}</td>
                  <td class="col-desc actual-label">ACTUAL</td>
                  <td></td><td></td><td></td>
                  <td class="col-sep"></td>
                  <td class="col-total actual-total">{{ fmtCurrency(row.runningTotal) }}</td>
                  <td class="col-bal">{{ fmtBal(row.bmoBalance) }}</td>
                  <td class="col-bal">{{ fmtBal(row.chaseBalance) }}</td>
                  <td class="col-bal">{{ fmtBal(row.discoverBalance) }}</td>
                </tr>

                <!-- Transaction -->
                <tr v-else class="row-tx" :class="{ 'row-tx--even': ri % 2 === 0 }">
                  <td class="col-day">{{ row.day || '' }}</td>
                  <td class="col-desc">{{ row.description }}</td>
                  <td class="col-amt" :class="amtClass(row.bmoTx)">{{ fmtAmt(row.bmoTx) }}</td>
                  <td class="col-amt" :class="amtClass(row.chaseTx)">{{ fmtAmt(row.chaseTx) }}</td>
                  <td class="col-amt" :class="amtClass(row.discoverTx)">{{ fmtAmt(row.discoverTx) }}</td>
                  <td class="col-sep"></td>
                  <td class="col-total">{{ fmtCurrency(row.runningTotal) }}</td>
                  <td class="col-bal">{{ fmtBal(row.bmoBalance) }}</td>
                  <td class="col-bal">{{ fmtBal(row.chaseBalance) }}</td>
                  <td class="col-bal">{{ fmtBal(row.discoverBalance) }}</td>
                </tr>
              </template>

              <!-- Month spacer -->
              <tr class="row-spacer"><td colspan="10"></td></tr>
            </template>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { parseCashflowCSV, formatCurrency } from '../utils/csvParser.js'

const MONTH_NAMES = {
  Jan: 'January', Feb: 'February', Mar: 'March',    Apr: 'April',
  May: 'May',     Jun: 'June',     Jul: 'July',      Aug: 'August',
  Sep: 'September', Oct: 'October', Nov: 'November', Dec: 'December'
}

const loading = ref(true)
const error = ref(null)
const rawMonths = ref([])

onMounted(async () => {
  try {
    const res = await fetch('/data/cashflow.csv')
    if (!res.ok) throw new Error(`Failed to load CSV: ${res.status}`)
    const text = await res.text()
    rawMonths.value = parseCashflowCSV(text)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

// Enrich each month with latest balance for the summary bar
const months = computed(() =>
  rawMonths.value.map(section => {
    const lastBalRow = [...section.rows]
      .reverse()
      .find(r => r.runningTotal !== null)
    return {
      ...section,
      latestBalance: lastBalRow?.runningTotal ?? section.openingBalance.runningTotal
    }
  })
)

function fmtCurrency(val) {
  if (val === null || val === undefined) return ''
  return new Intl.NumberFormat('en-US', {
    style: 'currency', currency: 'USD',
    minimumFractionDigits: 0, maximumFractionDigits: 0
  }).format(val)
}

function fmtBal(val) {
  if (val === null || val === undefined) return ''
  return new Intl.NumberFormat('en-US', {
    style: 'currency', currency: 'USD',
    minimumFractionDigits: 0, maximumFractionDigits: 0
  }).format(val)
}

function fmtAmt(val) {
  if (val === null || val === undefined || val === 0) return ''
  const abs = Math.abs(val)
  const fmt = new Intl.NumberFormat('en-US', {
    style: 'currency', currency: 'USD',
    minimumFractionDigits: 0, maximumFractionDigits: 0
  }).format(abs)
  return val > 0 ? `+${fmt}` : `-${fmt}`
}

function amtClass(val) {
  if (val === null || val === undefined || val === 0) return ''
  return val > 0 ? 'positive' : 'negative'
}

function balanceClass(val) {
  if (val === null) return ''
  return val >= 10000 ? 'positive' : val < 5000 ? 'negative' : 'neutral'
}

function scrollTo(month) {
  document.getElementById(`month-${month}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
</script>

<style scoped>
.cashflow-wrapper {
  display: flex;
  flex-direction: column;
  gap: 0;
}

/* Summary nav bar */
.summary-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 16px 20px;
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
  position: sticky;
  top: 0;
  z-index: 10;
}

.summary-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  background: var(--color-surface-2);
  border: 1px solid var(--color-border);
  border-radius: 20px;
  cursor: pointer;
  transition: border-color 0.15s;
}
.summary-chip:hover { border-color: var(--color-accent); }

.chip-month {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.chip-balance {
  font-size: 12px;
  font-weight: 700;
}

/* Table scroll container */
.table-scroll {
  overflow-x: auto;
  padding: 0 8px 40px;
}

.cf-table {
  width: 100%;
  min-width: 900px;
  border-collapse: collapse;
  table-layout: fixed;
}

/* Column widths */
.col-day  { width: 48px; }
.col-desc { width: auto; min-width: 220px; }
.col-amt  { width: 96px; }
.col-sep  { width: 16px; background: var(--color-bg); }
.col-total { width: 100px; }
.col-bal  { width: 96px; }

/* Header */
thead tr {
  background: var(--color-surface);
  border-bottom: 2px solid var(--color-border);
  position: sticky;
  top: 53px;
  z-index: 9;
}
thead th {
  padding: 8px 10px;
  text-align: right;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--color-text-muted);
}
thead th.col-desc { text-align: left; }

/* Month header row */
.row-month td {
  padding: 0;
  background: var(--color-month-bg);
  border-top: 2px solid #3b3f6e;
  border-bottom: 1px solid #3b3f6e;
}
.month-label {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 10px 14px;
  flex-wrap: wrap;
}
.month-name {
  font-size: 14px;
  font-weight: 700;
  color: var(--color-month-text);
  letter-spacing: 0.03em;
}
.month-opening {
  font-size: 12px;
  color: var(--color-text-muted);
}
.month-accounts {
  display: flex;
  gap: 12px;
  margin-left: auto;
}
.acct {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 4px;
}
.acct.bmo      { background: #1a3a4a; color: #67e8f9; }
.acct.chase    { background: #1a2e4a; color: #93c5fd; }
.acct.discover { background: #2a1a4a; color: #c4b5fd; }

/* Transaction rows */
.row-tx td {
  padding: 5px 10px;
  text-align: right;
  border-bottom: 1px solid rgba(46, 51, 71, 0.5);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.row-tx.row-tx--even td { background: rgba(255,255,255,0.015); }
.row-tx:hover td { background: var(--color-surface-2) !important; }

.col-desc { text-align: left !important; }
.col-day { color: var(--color-text-muted); font-size: 11px; }

.positive { color: var(--color-positive); font-weight: 600; }
.negative { color: var(--color-negative); font-weight: 600; }
.neutral  { color: var(--color-neutral); }

.col-total { color: var(--color-text); font-weight: 600; }
.col-bal   { color: var(--color-text-muted); }

/* ACTUAL row */
.row-actual td {
  padding: 6px 10px;
  text-align: right;
  background: rgba(245, 158, 11, 0.08);
  border-top: 1px solid rgba(245, 158, 11, 0.25);
  border-bottom: 1px solid rgba(245, 158, 11, 0.25);
}
.actual-label {
  color: var(--color-actual) !important;
  font-weight: 700;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  text-align: left !important;
}
.actual-total { color: var(--color-actual) !important; font-weight: 700; }

/* Divider */
.row-divider td {
  padding: 2px 0;
  border-bottom: 1px dashed var(--color-border);
}

/* Month spacer */
.row-spacer td { height: 32px; }

/* State messages */
.state-message {
  padding: 60px;
  text-align: center;
  color: var(--color-text-muted);
  font-size: 14px;
}
.state-message.error { color: var(--color-negative); }
</style>
