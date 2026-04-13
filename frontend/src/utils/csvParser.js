const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

/**
 * Parse a single CSV line respecting double-quoted fields.
 * @param {string} line
 * @returns {string[]}
 */
function parseLine(line) {
  const cells = []
  let current = ''
  let inQuotes = false

  for (let i = 0; i < line.length; i++) {
    const ch = line[i]
    if (ch === '"') {
      inQuotes = !inQuotes
    } else if (ch === ',' && !inQuotes) {
      cells.push(current.trim())
      current = ''
    } else {
      current += ch
    }
  }
  cells.push(current.trim())
  return cells
}

/**
 * Parse a dollar/number string like "$14,812" or "-2400" into a float.
 * Returns null for empty / non-numeric strings.
 * @param {string} val
 * @returns {number|null}
 */
export function parseAmount(val) {
  if (!val || val === '?' || val === '') return null
  const cleaned = val.replace(/[$,]/g, '')
  const num = parseFloat(cleaned)
  return isNaN(num) ? null : num
}

/**
 * Format a number as a dollar amount for display.
 * @param {number|null} val
 * @param {boolean} showSign  - prefix + for positive values
 */
export function formatCurrency(val, showSign = false) {
  if (val === null || val === undefined) return ''
  const abs = Math.abs(val)
  const formatted = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0
  }).format(abs)
  if (showSign && val > 0) return `+${formatted}`
  if (val < 0) return `-${formatted}`
  return val === 0 ? '' : formatted
}

/**
 * Classify a parsed row array into a typed object.
 * CSV columns (0-indexed):
 *  0  - day / month name
 *  1  - description
 *  2  - BMO transaction amount
 *  3  - Chase transaction amount
 *  4  - Discover transaction amount
 *  5  - flag (?, empty)
 *  6  - ACTUAL marker or empty
 *  7  - running total (formatted $X,XXX)
 *  8  - BMO balance
 *  9  - Chase balance
 *  10 - Discover balance
 *  11-17 - summary columns (In, Out var, Rent/Util, Invest, Cash Flow, Delta, Total)
 */
function classifyRow(cells) {
  const [c0, c1, c2, c3, c4, c5, c6, c7, c8, c9, c10] = cells

  // Skip the column header row
  if (c2 === 'Bmo') return null

  const balances = {
    runningTotal: parseAmount(c7),
    bmoBalance:      c8  ? parseInt(c8)  : null,
    chaseBalance:    c9  ? parseInt(c9)  : null,
    discoverBalance: c10 ? parseInt(c10) : null
  }

  // Month header row
  if (MONTHS.includes(c0)) {
    return { type: 'month', month: c0, ...balances }
  }

  // Fully empty row → thin divider
  const hasContent = cells.slice(0, 11).some(c => c !== '')
  if (!hasContent) return { type: 'divider' }

  // ACTUAL snapshot row
  if (c6 === 'ACTUAL') {
    return { type: 'actual', day: c0 || null, ...balances }
  }

  // Transaction / balance row
  if (c0 || c1 || c2 || c3 || c4) {
    return {
      type: 'transaction',
      day: c0 && /^\d+$/.test(c0) ? parseInt(c0) : null,
      description: c1 || '',
      bmoTx:      parseAmount(c2),
      chaseTx:    parseAmount(c3),
      discoverTx: parseAmount(c4),
      ...balances
    }
  }

  return null
}

/**
 * Parse full CSV text into an array of typed row objects grouped by month.
 * @param {string} text  - raw CSV content
 * @returns {{ month: string, rows: object[] }[]}
 */
export function parseCashflowCSV(text) {
  const lines = text.split(/\r?\n/)
  const allRows = lines
    .map(parseLine)
    .map(classifyRow)
    .filter(Boolean)

  // Group by month sections
  const months = []
  let current = null

  for (const row of allRows) {
    if (row.type === 'month') {
      current = { month: row.month, openingBalance: row, rows: [] }
      months.push(current)
    } else if (current) {
      // Skip leading dividers
      if (row.type === 'divider' && current.rows.length === 0) continue
      current.rows.push(row)
    }
  }

  return months
}
