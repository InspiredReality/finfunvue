<template>
  <div class="transactions-wrapper">
    <div v-if="loading" class="state-message">Loading transactions...</div>
    <div v-else-if="error" class="state-message error">{{ error }}</div>

    <template v-else>
      <!-- Sticky header -->
      <div class="table-header">
        <div class="header-row">
          <div class="col-day">Day</div>
          <div class="col-desc">Description</div>
          <div class="col-amt">BMO</div>
          <div class="col-amt">Chase</div>
          <div class="col-amt">Discover</div>
          <div class="col-sep"></div>
          <div class="col-total">Total</div>
          <div class="col-bal">BMO Bal</div>
          <div class="col-bal">Chase Bal</div>
          <div class="col-bal">Discover</div>
        </div>
      </div>

      <!-- Scrollable table body -->
      <div class="table-body">
        <table class="cf-table">
          <colgroup>
            <col class="col-day" />
            <col class="col-desc" />
            <col class="col-amt" />
            <col class="col-amt" />
            <col class="col-amt" />
            <col class="col-sep" />
            <col class="col-total" />
            <col class="col-bal" />
            <col class="col-bal" />
            <col class="col-bal" />
          </colgroup>
          <tbody>
            <template v-for="(section, si) in months" :key="si">
              <!-- Month header -->
              <tr :id="`month-${section.month}`" class="row-month">
                <td class="col-day"></td>
                <td class="col-desc">
                  <span class="month-name">{{ MONTH_NAMES[section.month] }} 2026</span>
                  <span v-if="section.openingBalance.runningTotal !== null" class="month-opening">
                    Opening: {{ fmtCurrency(section.openingBalance.runningTotal) }}
                  </span>
                </td>
                <td class="col-amt"></td>
                <td class="col-amt"></td>
                <td class="col-amt"></td>
                <td class="col-sep"></td>
                <td class="col-total"></td>
                <td class="col-bal acct bmo">{{ fmtBal(section.openingBalance.bmoBalance) }}</td>
                <td class="col-bal acct chase">{{ fmtBal(section.openingBalance.chaseBalance) }}</td>
                <td class="col-bal acct discover">{{ fmtBal(section.openingBalance.discoverBalance) }}</td>
              </tr>

              <!-- Data rows -->
              <template v-for="(row, ri) in section.rows" :key="ri">
                <!-- Divider -->
                <tr v-if="row.type === 'divider'" class="row-divider">
                  <td colspan="10"></td>
                </tr>

                <!-- ACTUAL snapshot -->
                <tr v-else-if="row.type === 'actual'" class="row-actual">
                  <td
                    class="col-day day-cell"
                    @mouseenter="showInsertButton(si, ri)"
                    @mouseleave="hideInsertButton"
                  >
                    <span>{{ row.day || '' }}</span>
                    <button
                      v-if="hoverPosition?.si === si && hoverPosition?.ri === ri && !isInserting"
                      class="insert-btn"
                      @click.stop="startInsert(si, ri)"
                      title="Insert row below"
                    >+</button>
                  </td>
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
                  <td
                    class="col-day day-cell"
                    @mouseenter="showInsertButton(si, ri)"
                    @mouseleave="hideInsertButton"
                  >
                    <span>{{ row.day || '' }}</span>
                    <button
                      v-if="hoverPosition?.si === si && hoverPosition?.ri === ri && !isInserting"
                      class="insert-btn"
                      @click.stop="startInsert(si, ri)"
                      title="Insert row below"
                    >+</button>
                  </td>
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

                <!-- Insert form rows (appear AFTER the selected row) -->
                <template v-if="insertPosition?.si === si && insertPosition?.ri === ri">
                  <!-- Input row -->
                  <tr class="row-insert-input">
                    <td class="col-day">
                      <input
                        v-model="newRow.day"
                        type="text"
                        placeholder="Day"
                        class="input-field input-day"
                        maxlength="2"
                      />
                    </td>
                    <td class="col-desc">
                      <input
                        v-model="newRow.description"
                        type="text"
                        placeholder="Description"
                        class="input-field input-desc"
                        ref="descInput"
                      />
                    </td>
                    <td class="col-amt">
                      <input
                        v-model="newRow.bmo"
                        type="text"
                        placeholder="BMO"
                        class="input-field input-amt"
                      />
                    </td>
                    <td class="col-amt">
                      <input
                        v-model="newRow.chase"
                        type="text"
                        placeholder="Chase"
                        class="input-field input-amt"
                      />
                    </td>
                    <td class="col-amt">
                      <input
                        v-model="newRow.discover"
                        type="text"
                        placeholder="Discover"
                        class="input-field input-amt"
                      />
                    </td>
                    <td class="col-sep"></td>
                    <td class="col-total"></td>
                    <td class="col-bal"></td>
                    <td class="col-bal"></td>
                    <td class="col-bal"></td>
                  </tr>
                  <!-- Confirmation row -->
                  <tr class="row-insert-actions">
                    <td class="col-day"></td>
                    <td class="col-desc"></td>
                    <td class="col-amt"></td>
                    <td class="col-amt action-cell">
                      <button class="action-btn save-btn" @click="saveRow" title="Save">
                        <span class="btn-icon">&#10003;</span>
                      </button>
                    </td>
                    <td class="col-amt action-cell">
                      <button class="action-btn cancel-btn" @click="cancelInsert" title="Cancel">
                        <span class="btn-icon">&#10005;</span>
                      </button>
                    </td>
                    <td class="col-sep"></td>
                    <td class="col-total"></td>
                    <td class="col-bal"></td>
                    <td class="col-bal"></td>
                    <td class="col-bal"></td>
                  </tr>
                </template>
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
import { ref, computed, onMounted, nextTick } from 'vue'
import { parseCashflowCSV } from '../utils/csvParser.js'

const MONTH_NAMES = {
  Jan: 'January', Feb: 'February', Mar: 'March',    Apr: 'April',
  May: 'May',     Jun: 'June',     Jul: 'July',      Aug: 'August',
  Sep: 'September', Oct: 'October', Nov: 'November', Dec: 'December'
}

const loading = ref(true)
const error = ref(null)
const rawMonths = ref([])

// Insert row state
const hoverPosition = ref(null)
const insertPosition = ref(null)
const descInput = ref(null)
const newRow = ref({
  day: '',
  description: '',
  bmo: '',
  chase: '',
  discover: ''
})

const isInserting = computed(() => insertPosition.value !== null)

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

const months = computed(() => rawMonths.value)

function showInsertButton(si, ri) {
  if (!isInserting.value) {
    hoverPosition.value = { si, ri }
  }
}

function hideInsertButton() {
  if (!isInserting.value) {
    hoverPosition.value = null
  }
}

async function startInsert(si, ri) {
  insertPosition.value = { si, ri }
  hoverPosition.value = null
  newRow.value = { day: '', description: '', bmo: '', chase: '', discover: '' }

  await nextTick()
  descInput.value?.focus()
}

function cancelInsert() {
  insertPosition.value = null
  newRow.value = { day: '', description: '', bmo: '', chase: '', discover: '' }
}

function saveRow() {
  const { si, ri } = insertPosition.value
  const section = rawMonths.value[si]

  // Parse amounts
  const parseAmt = (val) => {
    if (!val || val.trim() === '') return null
    const cleaned = val.replace(/[$,]/g, '')
    const num = parseFloat(cleaned)
    return isNaN(num) ? null : num
  }

  // Create new row object
  const newTx = {
    type: 'transaction',
    day: newRow.value.day ? parseInt(newRow.value.day) : null,
    description: newRow.value.description || '',
    bmoTx: parseAmt(newRow.value.bmo),
    chaseTx: parseAmt(newRow.value.chase),
    discoverTx: parseAmt(newRow.value.discover),
    runningTotal: null,
    bmoBalance: null,
    chaseBalance: null,
    discoverBalance: null
  }

  // Insert after the current row (where the + button visually appears)
  section.rows.splice(ri + 1, 0, newTx)

  // Clear insert state
  cancelInsert()
}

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
</script>

<style scoped>
.transactions-wrapper {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
}

/* Fixed header row */
.table-header {
  background: var(--color-surface);
  border-bottom: 2px solid var(--color-border);
  flex-shrink: 0;
}

.header-row {
  display: flex;
  min-width: 900px;
  padding: 0 8px;
}

.header-row > div {
  padding: 10px;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--color-text-muted);
  text-align: right;
  flex-shrink: 0;
}

.header-row .col-desc {
  text-align: left;
}

/* Scrollable body */
.table-body {
  flex: 1;
  overflow: auto;
  padding: 0 8px 40px;
}

.cf-table {
  width: 100%;
  min-width: 900px;
  border-collapse: collapse;
  table-layout: fixed;
}

/* Column widths - must match header */
.col-day  { width: 48px; }
.col-desc { width: auto; min-width: 220px; flex: 1; }
.col-amt  { width: 96px; }
.col-sep  { width: 16px; background: var(--color-bg); }
.col-total { width: 100px; }
.col-bal  { width: 96px; }

/* Month header row */
.row-month td {
  padding: 10px;
  background: var(--color-month-bg);
  border-top: 2px solid #3b3f6e;
  border-bottom: 1px solid #3b3f6e;
}
.row-month .col-desc {
  display: flex;
  align-items: center;
  gap: 16px;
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
.acct {
  font-size: 11px;
  font-weight: 600;
  text-align: right;
}
.acct.bmo      { color: #67e8f9; }
.acct.chase    { color: #93c5fd; }
.acct.discover { color: #c4b5fd; }

/* Transaction rows */
.row-tx td {
  padding: 5px 10px;
  text-align: right;
  border-bottom: 1px solid rgba(46, 51, 71, 0.5);
  white-space: nowrap;
  text-overflow: ellipsis;
}
.row-tx td:not(.day-cell) {
  overflow: hidden;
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

/* Day cell with insert button */
.day-cell {
  position: relative;
  overflow: visible !important;
  z-index: 1;
}

.row-tx:hover .day-cell,
.row-actual:hover .day-cell {
  z-index: 15;
}

.day-cell span {
  display: block;
}

.insert-btn {
  position: absolute;
  bottom: -12px;
  left: 50%;
  transform: translateX(-50%);
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--color-accent);
  color: white;
  border: 2px solid var(--color-surface);
  font-size: 18px;
  font-weight: 700;
  line-height: 1;
  cursor: pointer;
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.1s, background 0.1s;
  box-shadow: 0 2px 6px rgba(0,0,0,0.3);
}

.insert-btn:hover {
  transform: translateX(-50%) scale(1.2);
  background: var(--color-accent-hover, #7c3aed);
}

/* Insert input row */
.row-insert-input td {
  padding: 8px 4px;
  background: rgba(99, 102, 241, 0.08);
  border: none;
}

.input-field {
  width: 100%;
  padding: 6px 8px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 4px;
  color: var(--color-text);
  font-size: 12px;
  outline: none;
  transition: border-color 0.15s;
}

.input-field:focus {
  border-color: var(--color-accent);
}

.input-field::placeholder {
  color: var(--color-text-muted);
  opacity: 0.6;
}

.input-day {
  text-align: center;
}

.input-amt {
  text-align: right;
}

/* Insert actions row */
.row-insert-actions td {
  padding: 8px 4px 12px;
  background: rgba(99, 102, 241, 0.08);
  border-bottom: 2px solid var(--color-accent);
}

.action-cell {
  padding: 8px 4px !important;
}

.action-btn {
  width: 100%;
  height: 32px;
  border-radius: 6px;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.1s, opacity 0.15s;
  font-weight: 600;
}

.action-btn:hover {
  transform: scale(1.05);
}

.save-btn {
  background: var(--color-positive);
  color: white;
}

.cancel-btn {
  background: var(--color-negative);
  color: white;
}

.btn-icon {
  font-size: 18px;
  font-weight: 700;
}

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
