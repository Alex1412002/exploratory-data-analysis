import type { Pattern, ParseError } from "./data-parser"
import { parseNumber, normalizeValue, validatePatternFields } from "./data-parser"

export interface ProcessingOptions {
  minSupport?: number
  minConfidence?: number
  minLift?: number
  maxPatterns?: number
}

export interface QualityScore {
  score: number
  category: "low" | "medium" | "high"
  metrics: {
    avgSupport: number
    avgConfidence: number
    avgLift: number
    coverage: number
  }
}

/**
 * Generate mock patterns for demonstration
 */
export function generateMockPatterns(type: "sequential" | "transactional", count = 50): Pattern[] {
  const patterns: Pattern[] = []

  for (let i = 0; i < count; i++) {
    patterns.push({
      id: `pattern-${i}`,
      support: Math.random() * 0.8 + 0.1,
      confidence: Math.random() * 0.9 + 0.05,
      lift: Math.random() * 3 + 0.8,
      items: Math.floor(Math.random() * 5) + 2,
      itemsSet: `{A${Math.floor(i / 10)}, B${i % 5}, C${i % 3}}`,
      frequency: Math.floor(Math.random() * 1000) + 50,
      coverage: Math.random() * 0.6 + 0.3,
    })
  }

  return patterns
}

/**
 * Convert raw data rows to patterns
 */
export function rowsToPatterns(rows: string[][], errors: ParseError[]): { patterns: Pattern[]; errors: ParseError[] } {
  if (rows.length === 0) {
    return {
      patterns: [],
      errors: [...errors, { row: 1, message: "No data rows found" }],
    }
  }

  const patterns: Pattern[] = []
  const header = rows[0]

  rows.slice(1).forEach((row, index) => {
    try {
      const obj: any = {}
      header.forEach((col, i) => {
        obj[col.toLowerCase()] = row[i]
      })

      if (!validatePatternFields(obj)) {
        errors.push({
          row: index + 2,
          message: "Missing required pattern fields",
        })
        return
      }

      patterns.push({
        id: `pattern-${index}`,
        support: normalizeValue(obj.support),
        confidence: normalizeValue(obj.confidence),
        lift: parseNumber(obj.lift),
        items: Number.parseInt(obj.items) || 0,
        itemsSet: obj.items_set || obj.itemsset || `{${obj.items}}`,
        frequency: Number.parseInt(obj.frequency) || 0,
        coverage: normalizeValue(obj.coverage || 0.5),
      })
    } catch (error) {
      errors.push({
        row: index + 2,
        message: `Error processing row: ${error instanceof Error ? error.message : "Unknown error"}`,
      })
    }
  })

  return { patterns, errors }
}

/**
 * Filter patterns based on quality thresholds
 */
export function filterPatterns(patterns: Pattern[], options: ProcessingOptions): Pattern[] {
  let filtered = patterns

  if (options.minSupport !== undefined) {
    filtered = filtered.filter((p) => p.support >= options.minSupport!)
  }

  if (options.minConfidence !== undefined) {
    filtered = filtered.filter((p) => p.confidence >= options.minConfidence!)
  }

  if (options.minLift !== undefined) {
    filtered = filtered.filter((p) => p.lift >= options.minLift!)
  }

  if (options.maxPatterns !== undefined) {
    filtered = filtered.slice(0, options.maxPatterns)
  }

  return filtered
}

/**
 * Sort patterns by specified metric
 */
export function sortPatterns(patterns: Pattern[], sortBy: keyof Pattern = "support", ascending = false): Pattern[] {
  return [...patterns].sort((a, b) => {
    const aVal = a[sortBy]
    const bVal = b[sortBy]

    if (typeof aVal === "number" && typeof bVal === "number") {
      return ascending ? aVal - bVal : bVal - aVal
    }

    return 0
  })
}

/**
 * Calculate quality metrics for patterns
 */
export function calculateQualityMetrics(patterns: Pattern[]): QualityScore {
  if (patterns.length === 0) {
    return {
      score: 0,
      category: "low",
      metrics: {
        avgSupport: 0,
        avgConfidence: 0,
        avgLift: 0,
        coverage: 0,
      },
    }
  }

  const avgSupport = patterns.reduce((sum, p) => sum + p.support, 0) / patterns.length
  const avgConfidence = patterns.reduce((sum, p) => sum + p.confidence, 0) / patterns.length
  const avgLift = patterns.reduce((sum, p) => sum + p.lift, 0) / patterns.length
  const coverage = Math.min(patterns.reduce((sum, p) => sum + p.coverage, 0) / patterns.length, 1)

  const score = (avgSupport * avgConfidence * 100 + avgLift * 10) / 2
  let category: "low" | "medium" | "high" = "low"
  if (score >= 40) category = "high"
  else if (score >= 20) category = "medium"

  return {
    score: parseNumber(score.toString()),
    category,
    metrics: {
      avgSupport: parseNumber(avgSupport.toString()),
      avgConfidence: parseNumber(avgConfidence.toString()),
      avgLift: parseNumber(avgLift.toString()),
      coverage: parseNumber(coverage.toString()),
    },
  }
}

/**
 * Batch process and deduplicate patterns
 */
export function deduplicatePatterns(patterns: Pattern[]): Pattern[] {
  const seen = new Set<string>()
  return patterns.filter((p) => {
    const key = p.itemsSet
    if (seen.has(key)) return false
    seen.add(key)
    return true
  })
}

/**
 * Generate patterns index for fast lookup
 */
export function indexPatterns(patterns: Pattern[]): Map<string, Pattern> {
  const index = new Map<string, Pattern>()
  patterns.forEach((p) => {
    index.set(p.id, p)
  })
  return index
}
