export interface ParsedDataResult {
  type: "sequential" | "transactional"
  filename: string
  size: string
  patterns: Pattern[]
  metadata: {
    rowCount: number
    columnCount: number
    parseTime: number
    errors: ParseError[]
  }
}

export interface Pattern {
  id: string
  support: number
  confidence: number
  lift: number
  items: number
  itemsSet: string
  frequency: number
  coverage: number
}

export interface ParseError {
  row: number
  message: string
  value?: string
}

/**
 * Parse CSV data into patterns
 */
export function parseCSV(content: string): { rows: string[][]; errors: ParseError[] } {
  const errors: ParseError[] = []
  const lines = content.trim().split("\n")
  const rows: string[][] = []

  lines.forEach((line, index) => {
    if (!line.trim()) return

    try {
      // Handle quoted fields
      const row = line.split(",").map((field) => field.trim().replace(/^"|"$/g, ""))
      rows.push(row)
    } catch (error) {
      errors.push({
        row: index + 1,
        message: "Failed to parse row",
        value: line.substring(0, 50),
      })
    }
  })

  return { rows, errors }
}

/**
 * Parse JSON data into patterns
 */
export function parseJSON(content: string): { data: any; errors: ParseError[] } {
  const errors: ParseError[] = []

  try {
    const data = JSON.parse(content)
    if (!Array.isArray(data) && typeof data !== "object") {
      errors.push({
        row: 1,
        message: "JSON must be an array or object",
      })
      return { data: [], errors }
    }
    return { data, errors }
  } catch (error) {
    errors.push({
      row: 1,
      message: `Invalid JSON: ${error instanceof Error ? error.message : "Unknown error"}`,
    })
    return { data: null, errors }
  }
}

/**
 * Detect data type based on content characteristics
 */
export function detectDataType(rows: string[][]): "sequential" | "transactional" {
  if (rows.length === 0) return "transactional"

  // Check if data appears sequential (contains timestamp/order info)
  const firstRow = rows[0]
  const hasTimestamp = firstRow.some((field) => /time|date|seq|order|index/i.test(field))

  return hasTimestamp ? "sequential" : "transactional"
}

/**
 * Validate pattern data has required fields
 */
export function validatePatternFields(pattern: any): boolean {
  const requiredFields = ["support", "confidence", "lift", "items"]
  return requiredFields.every((field) => pattern[field] !== undefined && pattern[field] !== null)
}

/**
 * Normalize numeric values to 0-1 range
 */
export function normalizeValue(value: any, min = 0, max = 1): number {
  const num = Number.parseFloat(value)
  if (isNaN(num)) return 0

  // If already in 0-1 range, return as is
  if (num >= 0 && num <= 1) return num

  // Otherwise normalize from 0-100 to 0-1
  if (num > 1) return Math.min(num / 100, 1)

  return Math.max(num, min)
}

/**
 * Convert numeric string to appropriate number type
 */
export function parseNumber(value: string, decimals = 2): number {
  const num = Number.parseFloat(value)
  return isNaN(num) ? 0 : Math.round(num * Math.pow(10, decimals)) / Math.pow(10, decimals)
}
