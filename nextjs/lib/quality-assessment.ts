import type { Pattern } from "./data-parser"

export interface QualityScore {
  overall: number
  reliability: number
  strength: number
  interestingness: number
  coverage: number
  category: "low" | "medium" | "high" | "very-high"
  recommendations: string[]
}

export interface CoverageAnalysis {
  totalCoverage: number
  uniqueItems: number
  avgItemsPerPattern: number
  frequencyDistribution: {
    low: number
    medium: number
    high: number
  }
  gapAnalysis: {
    uncoveredAreas: number
    overlappingPatterns: number
    diversityScore: number
  }
}

export interface QualityMetrics {
  patterns: {
    total: number
    highQuality: number
    mediumQuality: number
    lowQuality: number
  }
  statistics: {
    avgSupport: number
    avgConfidence: number
    avgLift: number
    avgCoverage: number
    avgFrequency: number
  }
}

/**
 * Calculate quality score for a single pattern
 */
export function calculatePatternQuality(pattern: Pattern): QualityScore {
  // Reliability: Based on support and confidence
  const reliability = (pattern.support + pattern.confidence) / 2

  // Strength: Based on confidence and lift
  const strength = pattern.confidence * 0.6 + Math.min(pattern.lift / 5, 1) * 0.4

  // Interestingness: Based on lift and frequency
  const interestingness = Math.min(pattern.lift / 3, 1) * 0.6 + Math.min(pattern.frequency / 1000, 1) * 0.4

  // Coverage: Direct from pattern
  const coverage = pattern.coverage

  // Overall score: Weighted combination
  const overall = reliability * 0.3 + strength * 0.3 + interestingness * 0.2 + coverage * 0.2

  // Determine category
  let category: "low" | "medium" | "high" | "very-high" = "low"
  if (overall >= 0.75) category = "very-high"
  else if (overall >= 0.6) category = "high"
  else if (overall >= 0.4) category = "medium"

  // Generate recommendations
  const recommendations: string[] = []
  if (pattern.support < 0.2) recommendations.push("Low support - pattern may be too rare")
  if (pattern.confidence < 0.3) recommendations.push("Low confidence - pattern may be unreliable")
  if (pattern.lift < 1) recommendations.push("Lift < 1 - pattern shows negative correlation")
  if (pattern.coverage < 0.2) recommendations.push("Low coverage - affects limited dataset")
  if (pattern.frequency < 50) recommendations.push("Low frequency - consider collecting more data")
  if (recommendations.length === 0) recommendations.push("Good pattern quality - consider for deeper analysis")

  return {
    overall: Number.parseFloat(overall.toFixed(3)),
    reliability: Number.parseFloat(reliability.toFixed(3)),
    strength: Number.parseFloat(strength.toFixed(3)),
    interestingness: Number.parseFloat(interestingness.toFixed(3)),
    coverage: Number.parseFloat(coverage.toFixed(3)),
    category,
    recommendations,
  }
}

/**
 * Analyze coverage of patterns across dataset
 */
export function analyzeCoverage(patterns: Pattern[]): CoverageAnalysis {
  if (patterns.length === 0) {
    return {
      totalCoverage: 0,
      uniqueItems: 0,
      avgItemsPerPattern: 0,
      frequencyDistribution: { low: 0, medium: 0, high: 0 },
      gapAnalysis: { uncoveredAreas: 100, overlappingPatterns: 0, diversityScore: 0 },
    }
  }

  // Calculate total coverage (normalized)
  const totalCoverage = Math.min(patterns.reduce((sum, p) => sum + p.coverage, 0) / patterns.length, 1)

  // Count unique items
  const itemSet = new Set<string>()
  patterns.forEach((p) => {
    const items = p.itemsSet.match(/\w+/g) || []
    items.forEach((item) => itemSet.add(item))
  })
  const uniqueItems = itemSet.size

  // Calculate average items per pattern
  const avgItemsPerPattern = patterns.reduce((sum, p) => sum + p.items, 0) / patterns.length

  // Frequency distribution
  const frequencies = patterns.map((p) => p.frequency)
  const freqMean = frequencies.reduce((a, b) => a + b, 0) / frequencies.length
  const frequencyDistribution = {
    low: patterns.filter((p) => p.frequency < freqMean * 0.5).length,
    medium: patterns.filter((p) => p.frequency >= freqMean * 0.5 && p.frequency < freqMean * 1.5).length,
    high: patterns.filter((p) => p.frequency >= freqMean * 1.5).length,
  }

  // Gap analysis
  const uncoveredAreas = Math.max(0, (1 - totalCoverage) * 100)
  const overlappingPatterns = Math.max(0, patterns.length - uniqueItems)
  const diversityScore = uniqueItems > 0 ? Math.min((uniqueItems / patterns.length) * 100, 100) : 0

  return {
    totalCoverage: Number.parseFloat(totalCoverage.toFixed(3)),
    uniqueItems,
    avgItemsPerPattern: Number.parseFloat(avgItemsPerPattern.toFixed(2)),
    frequencyDistribution,
    gapAnalysis: {
      uncoveredAreas: Number.parseFloat(uncoveredAreas.toFixed(1)),
      overlappingPatterns,
      diversityScore: Number.parseFloat(diversityScore.toFixed(1)),
    },
  }
}

/**
 * Get overall quality metrics for pattern set
 */
export function getQualityMetrics(patterns: Pattern[]): QualityMetrics {
  if (patterns.length === 0) {
    return {
      patterns: { total: 0, highQuality: 0, mediumQuality: 0, lowQuality: 0 },
      statistics: {
        avgSupport: 0,
        avgConfidence: 0,
        avgLift: 0,
        avgCoverage: 0,
        avgFrequency: 0,
      },
    }
  }

  const qualityScores = patterns.map((p) => calculatePatternQuality(p))

  const qualityDistribution = {
    highQuality: qualityScores.filter((q) => q.category === "high" || q.category === "very-high").length,
    mediumQuality: qualityScores.filter((q) => q.category === "medium").length,
    lowQuality: qualityScores.filter((q) => q.category === "low").length,
  }

  return {
    patterns: {
      total: patterns.length,
      ...qualityDistribution,
    },
    statistics: {
      avgSupport: Number.parseFloat((patterns.reduce((sum, p) => sum + p.support, 0) / patterns.length).toFixed(3)),
      avgConfidence: Number.parseFloat(
        (patterns.reduce((sum, p) => sum + p.confidence, 0) / patterns.length).toFixed(3),
      ),
      avgLift: Number.parseFloat((patterns.reduce((sum, p) => sum + p.lift, 0) / patterns.length).toFixed(3)),
      avgCoverage: Number.parseFloat((patterns.reduce((sum, p) => sum + p.coverage, 0) / patterns.length).toFixed(3)),
      avgFrequency: Number.parseFloat((patterns.reduce((sum, p) => sum + p.frequency, 0) / patterns.length).toFixed(1)),
    },
  }
}

/**
 * Get quality assessment report
 */
export function generateQualityReport(patterns: Pattern[]): {
  summary: string
  insights: string[]
  recommendations: string[]
  overallHealth: "excellent" | "good" | "fair" | "poor"
} {
  const metrics = getQualityMetrics(patterns)
  const coverage = analyzeCoverage(patterns)
  const qualityRatio = metrics.patterns.highQuality / metrics.patterns.total

  let overallHealth: "excellent" | "good" | "fair" | "poor" = "fair"
  if (qualityRatio > 0.7 && coverage.totalCoverage > 0.7) overallHealth = "excellent"
  else if (qualityRatio > 0.5 && coverage.totalCoverage > 0.5) overallHealth = "good"
  else if (qualityRatio > 0.2) overallHealth = "fair"

  const summary =
    metrics.patterns.total === 0
      ? "No patterns available for analysis"
      : `${metrics.patterns.highQuality} high-quality patterns out of ${metrics.patterns.total} (${(qualityRatio * 100).toFixed(1)}%)`

  const insights: string[] = []
  if (metrics.statistics.avgSupport > 0.3) insights.push("Strong support values indicate frequent patterns")
  if (metrics.statistics.avgConfidence > 0.6) insights.push("High confidence suggests reliable relationships")
  if (metrics.statistics.avgLift > 1.5) insights.push("Good lift values show positive correlations")
  if (coverage.totalCoverage > 0.7) insights.push("High coverage indicates comprehensive pattern discovery")
  if (coverage.gapAnalysis.diversityScore > 70) insights.push("Good diversity across unique items")

  const recommendations: string[] = []
  if (qualityRatio < 0.3) recommendations.push("Consider adjusting thresholds to find higher quality patterns")
  if (coverage.totalCoverage < 0.5) recommendations.push("Pattern coverage is low - consider exploring more patterns")
  if (metrics.statistics.avgFrequency < 100)
    recommendations.push("Low average frequency - collect more data for stable patterns")
  if (coverage.gapAnalysis.diversityScore < 50)
    recommendations.push("Increase diversity - look for more varied patterns")
  if (recommendations.length === 0)
    recommendations.push("Pattern set is well-balanced - consider deeper analysis of specific subsets")

  return { summary, insights, recommendations, overallHealth }
}
