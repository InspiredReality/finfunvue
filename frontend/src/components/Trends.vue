<template>
  <div class="trends-wrapper">
    <div v-if="loading" class="state-message">Loading trends...</div>
    <div v-else-if="error" class="state-message error">{{ error }}</div>

    <template v-else>
      <div class="trends-content">
        <h2 class="section-title">Monthly Net Change</h2>
        <p class="section-desc">Net cashflow change from opening to closing balance each month</p>

        <div class="month-grid">
          <div
            v-for="(month, idx) in months"
            :key="idx"
            class="month-card"
            :class="{ positive: month.netChange > 0, negative: month.netChange < 0 }"
          >
            <div class="month-name">{{ MONTH_NAMES[month.month] }}</div>
            <div class="month-change" :class="changeClass(month.netChange)">
              {{ fmtChange(month.netChange) }}
            </div>
            <div class="month-details">
              <div class="detail-row">
                <span class="label">Opening</span>
                <span class="value">{{ fmtCurrency(month.openingTotal) }}</span>
              </div>
              <div class="detail-row">
                <span class="label">Closing</span>
                <span class="value">{{ fmtCurrency(month.closingTotal) }}</span>
              </div>
            </div>
          </div>
        </div>

        <h2 class="section-title">Year-to-Date Summary</h2>
        <div class="ytd-stats">
          <div class="stat-card">
            <div class="stat-label">Total Net Change</div>
            <div class="stat-value" :class="changeClass(ytdTotal)">{{ fmtChange(ytdTotal) }}</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">Best Month</div>
            <div class="stat-value positive" v-if="bestMonth">
              {{ bestMonth.month }}: {{ fmtChange(bestMonth.netChange) }}
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-label">Worst Month</div>
            <div class="stat-value negative" v-if="worstMonth">
              {{ worstMonth.month }}: {{ fmtChange(worstMonth.netChange) }}
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { parseCashflowCSV } from '../utils/csvParser.js'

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

const months = computed(() =>
  rawMonths.value.map(section => {
    const firstBalRow = section.rows.find(r => r.runningTotal !== null)
    const lastBalRow = [...section.rows].reverse().find(r => r.runningTotal !== null)

    const openingTotal = section.openingBalance.runningTotal ?? firstBalRow?.runningTotal ?? 0
    const closingTotal = lastBalRow?.runningTotal ?? openingTotal
    const netChange = closingTotal - openingTotal

    return {
      month: section.month,
      openingTotal,
      closingTotal,
      netChange
    }
  })
)

const ytdTotal = computed(() =>
  months.value.reduce((sum, m) => sum + m.netChange, 0)
)

const bestMonth = computed(() =>
  months.value.length ? [...months.value].sort((a, b) => b.netChange - a.netChange)[0] : null
)

const worstMonth = computed(() =>
  months.value.length ? [...months.value].sort((a, b) => a.netChange - b.netChange)[0] : null
)

function fmtCurrency(val) {
  if (val === null || val === undefined) return ''
  return new Intl.NumberFormat('en-US', {
    style: 'currency', currency: 'USD',
    minimumFractionDigits: 0, maximumFractionDigits: 0
  }).format(val)
}

function fmtChange(val) {
  if (val === null || val === undefined) return ''
  const abs = Math.abs(val)
  const fmt = new Intl.NumberFormat('en-US', {
    style: 'currency', currency: 'USD',
    minimumFractionDigits: 0, maximumFractionDigits: 0
  }).format(abs)
  return val >= 0 ? `+${fmt}` : `-${fmt}`
}

function changeClass(val) {
  if (val === null || val === 0) return 'neutral'
  return val > 0 ? 'positive' : 'negative'
}
</script>

<style scoped>
.trends-wrapper {
  padding: 24px;
  overflow: auto;
}

.trends-content {
  max-width: 1200px;
  margin: 0 auto;
}

.section-title {
  font-size: 18px;
  font-weight: 700;
  color: var(--color-text);
  margin: 0 0 8px 0;
}

.section-desc {
  font-size: 13px;
  color: var(--color-text-muted);
  margin: 0 0 24px 0;
}

/* Month grid */
.month-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 16px;
  margin-bottom: 48px;
}

.month-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  padding: 16px;
  transition: border-color 0.15s;
}

.month-card:hover {
  border-color: var(--color-accent);
}

.month-card .month-name {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 8px;
}

.month-card .month-change {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 12px;
}

.month-details {
  border-top: 1px solid var(--color-border);
  padding-top: 12px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  margin-bottom: 4px;
}

.detail-row .label {
  color: var(--color-text-muted);
}

.detail-row .value {
  color: var(--color-text);
  font-weight: 500;
}

/* YTD stats */
.ytd-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.stat-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  padding: 20px;
}

.stat-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
}

/* Colors */
.positive { color: var(--color-positive); }
.negative { color: var(--color-negative); }
.neutral { color: var(--color-text-muted); }

/* State messages */
.state-message {
  padding: 60px;
  text-align: center;
  color: var(--color-text-muted);
  font-size: 14px;
}
.state-message.error { color: var(--color-negative); }
</style>
