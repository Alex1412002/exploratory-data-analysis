import type { Pattern } from "./data-parser"

export type FilterPreset = "all" | "high-quality" | "high-support" | "high-confidence" | "high-lift"

export interface FilterCriteria {
  supportRange: [number, number]
  confidenceRange: [number, number]
  liftRange: [number, number]
  frequencyRange: [number, number]
  itemsRange: [number, number]
  coverageRange: [number, number]
}

export interface SortOptions {
  field: keyof Pattern
  order: "asc" | "desc"
}

export const DEFAULT_FILTER_CRITERIA: FilterCriteria = {
  supportRange: [0, 1],
  confidenceRange: [0, 1],
  liftRange: [0, 10],
  frequencyRange: [0, 10000],
  itemsRange: [0, 10],
  coverageRange: [0, 1],
}

/**
 * Get predefined filter presets
 */
export function getFilterPreset(preset: FilterPreset): FilterCriteria {
  const presets: Record<FilterPreset, FilterCriteria> = {
    all: DEFAULT_FILTER_CRITERIA,
    "high-quality": {
      supportRange: [0.3, 1],
      confidenceRange: [0.5, 1],
      liftRange: [1.2, 10],
      frequencyRange: [50, 10000],
      itemsRange: [0, 10],
      coverageRange: [0.3, 1],
    },
    "high-support": {
      supportRange: [0.5, 1],
      confidenceRange: [0, 1],
      liftRange: [0, 10],
      frequencyRange: [0, 10000],
      itemsRange: [0, 10],
      coverageRange: [0, 1],
    },
    "high-confidence": {
      supportRange: [0, 1],
      confidenceRange: [0.7, 1],
      liftRange: [0, 10],
      frequencyRange: [0, 10000],
      itemsRange: [0, 10],
      coverageRange: [0, 1],
    },
    "high-lift": {
      supportRange: [0, 1],
      confidenceRange: [0, 1],
      liftRange: [2, 10],
      frequencyRange: [0, 10000],
      itemsRange: [0, 10],
      coverageRange: [0, 1],
    },
  }

  return presets[preset]
}

/**
 * Apply filters to patterns
 */
export function applyFilters(patterns: Pattern[], criteria: FilterCriteria): Pattern[] {
  return patterns.filter((pattern) => {
    return (
      pattern.support >= criteria.supportRange[0] &&
      pattern.support <= criteria.supportRange[1] &&
      pattern.confidence >= criteria.confidenceRange[0] &&
      pattern.confidence <= criteria.confidenceRange[1] &&
      pattern.lift >= criteria.liftRange[0] &&
      pattern.lift <= criteria.liftRange[1] &&
      pattern.frequency >= criteria.frequencyRange[0] &&
      pattern.frequency <= criteria.frequencyRange[1] &&
      pattern.items >= criteria.itemsRange[0] &&
      pattern.items <= criteria.itemsRange[1] &&
      pattern.coverage >= criteria.coverageRange[0] &&
      pattern.coverage <= criteria.coverageRange[1]
    )
  })
}

/**
 * Sort patterns by field
 */
export function sortPatterns(patterns: Pattern[], options: SortOptions): Pattern[] {
  return [...patterns].sort((a, b) => {
    const aVal = a[options.field]
    const bVal = b[options.field]

    if (typeof aVal === "number" && typeof bVal === "number") {
      return options.order === "asc" ? aVal - bVal : bVal - aVal
    }

    if (typeof aVal === "string" && typeof bVal === "string") {
      return options.order === "asc" ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal)
    }

    return 0
  })
}

/**
 * Group patterns by a specific field
 */
export function groupPatterns(patterns: Pattern[], field: string): Record<string, Pattern[]> {
  const grouped: Record<string, Pattern[]> = {}

  patterns.forEach((pattern) => {
    const key = String((pattern as any)[field] || "unknown")
    if (!grouped[key]) {
      grouped[key] = []
    }
    grouped[key].push(pattern)
  })

  return grouped
}

/**
 * Get filter statistics for UI ranges
 */
export function getFilterStatistics(patterns: Pattern[]): {
  support: { min: number; max: number; avg: number }
  confidence: { min: number; max: number; avg: number }
  lift: { min: number; max: number; avg: number }
  frequency: { min: number; max: number; avg: number }
  items: { min: number; max: number; avg: number }
  coverage: { min: number; max: number; avg: number }
} {
  if (patterns.length === 0) {
    return {
      support: { min: 0, max: 1, avg: 0 },
      confidence: { min: 0, max: 1, avg: 0 },
      lift: { min: 0, max: 10, avg: 0 },
      frequency: { min: 0, max: 1000, avg: 0 },
      items: { min: 0, max: 10, avg: 0 },
      coverage: { min: 0, max: 1, avg: 0 },
    }
  }

  const getStats = (values: number[]) => {
    const sorted = values.sort((a, b) => a - b)
    return {
      min: sorted[0],
      max: sorted[sorted.length - 1],
      avg: values.reduce((a, b) => a + b, 0) / values.length,
    }
  }

  return {
    support: getStats(patterns.map((p) => p.support)),
    confidence: getStats(patterns.map((p) => p.confidence)),
    lift: getStats(patterns.map((p) => p.lift)),
    frequency: getStats(patterns.map((p) => p.frequency)),
    items: getStats(patterns.map((p) => p.items)),
    coverage: getStats(patterns.map((p) => p.coverage)),
  }
}

/**
 * Search patterns by keyword
 */
export function searchPatterns(patterns: Pattern[], keyword: string): Pattern[] {
  const lower = keyword.toLowerCase()
  return patterns.filter((p) => p.itemsSet.toLowerCase().includes(lower) || p.id.toLowerCase().includes(lower))
}
