"use client"

import { useMemo } from "react"
import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

import { CheckCircle2, AlertCircle, TrendingUp, Zap, BarChart3 } from "lucide-react"
import { analyzeCoverage, generateQualityReport, getQualityMetrics } from "@/lib/quality-assessment"

interface Pattern {
  id: string
  support: number
  confidence: number
  lift: number
  items: number
  itemsSet: string
  frequency: number
  coverage: number
}

interface QualityAssessmentProps {
  patterns: Pattern[]
}

const getHealthColor = (health: string) => {
  switch (health) {
    case "excellent":
      return "text-green-500"
    case "good":
      return "text-blue-500"
    case "fair":
      return "text-yellow-500"
    case "poor":
      return "text-red-500"
    default:
      return "text-gray-500"
  }
}

const getHealthBgColor = (health: string) => {
  switch (health) {
    case "excellent":
      return "bg-green-500/10"
    case "good":
      return "bg-blue-500/10"
    case "fair":
      return "bg-yellow-500/10"
    case "poor":
      return "bg-red-500/10"
    default:
      return "bg-gray-500/10"
  }
}

export function QualityAssessment({ patterns }: QualityAssessmentProps) {
  const metrics = useMemo(() => getQualityMetrics(patterns), [patterns])
  const coverage = useMemo(() => analyzeCoverage(patterns), [patterns])
  const report = useMemo(() => generateQualityReport(patterns), [patterns])

  if (patterns.length === 0) {
    return (
      <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-8">
        <p className="text-center text-muted-foreground">No patterns to assess</p>
      </Card>
    )
  }

  const qualityPercentage = (metrics.patterns.highQuality / metrics.patterns.total) * 100

  return (
    <div className="space-y-6">
      {/* Overall Health */}
      <Card className={`border-border/50 backdrop-blur-sm p-6 ${getHealthBgColor(report.overallHealth)}`}>
        <div className="flex items-start justify-between mb-4">
          <div>
            <h2 className="text-2xl font-bold text-foreground mb-2">Dataset Health</h2>
            <p className="text-muted-foreground text-sm">{report.summary}</p>
          </div>
          <Badge className={`capitalize ${getHealthColor(report.overallHealth)}`}>{report.overallHealth}</Badge>
        </div>
      </Card>

      {/* Quality Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* High Quality Patterns */}
        <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-4">
          <div className="flex items-start justify-between mb-3">
            <div>
              <p className="text-xs text-muted-foreground mb-1">High Quality</p>
              <p className="text-2xl font-bold text-accent">{metrics.patterns.highQuality}</p>
            </div>
            <CheckCircle2 className="w-5 h-5 text-accent" />
          </div>
          <div className="space-y-2">
            <div className="w-full bg-border/30 rounded-full h-2">
              <div
                className="bg-accent h-2 rounded-full transition-all"
                style={{ width: `${qualityPercentage}%` }}
              ></div>
            </div>
            <p className="text-xs text-muted-foreground">{qualityPercentage.toFixed(1)}% of total</p>
          </div>
        </Card>

        {/* Average Support */}
        <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-4">
          <div className="flex items-start justify-between mb-3">
            <div>
              <p className="text-xs text-muted-foreground mb-1">Avg Support</p>
              <p className="text-2xl font-bold text-foreground">{(metrics.statistics.avgSupport * 100).toFixed(1)}%</p>
            </div>
            <TrendingUp className="w-5 h-5 text-primary" />
          </div>
          <div className="space-y-2">
            <div className="w-full bg-border/30 rounded-full h-2">
              <div
                className="bg-primary h-2 rounded-full transition-all"
                style={{ width: `${metrics.statistics.avgSupport * 100}%` }}
              ></div>
            </div>
            <p className="text-xs text-muted-foreground">Pattern frequency</p>
          </div>
        </Card>

        {/* Average Confidence */}
        <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-4">
          <div className="flex items-start justify-between mb-3">
            <div>
              <p className="text-xs text-muted-foreground mb-1">Avg Confidence</p>
              <p className="text-2xl font-bold text-foreground">
                {(metrics.statistics.avgConfidence * 100).toFixed(1)}%
              </p>
            </div>
            <Zap className="w-5 h-5 text-accent" />
          </div>
          <div className="space-y-2">
            <div className="w-full bg-border/30 rounded-full h-2">
              <div
                className="bg-accent h-2 rounded-full transition-all"
                style={{ width: `${metrics.statistics.avgConfidence * 100}%` }}
              ></div>
            </div>
            <p className="text-xs text-muted-foreground">Rule reliability</p>
          </div>
        </Card>

        {/* Coverage */}
        <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-4">
          <div className="flex items-start justify-between mb-3">
            <div>
              <p className="text-xs text-muted-foreground mb-1">Coverage</p>
              <p className="text-2xl font-bold text-foreground">{(coverage.totalCoverage * 100).toFixed(1)}%</p>
            </div>
            <BarChart3 className="w-5 h-5 text-primary" />
          </div>
          <div className="space-y-2">
            <div className="w-full bg-border/30 rounded-full h-2">
              <div
                className="bg-primary h-2 rounded-full transition-all"
                style={{ width: `${coverage.totalCoverage * 100}%` }}
              ></div>
            </div>
            <p className="text-xs text-muted-foreground">Dataset coverage</p>
          </div>
        </Card>
      </div>

      {/* Coverage Analysis */}
      <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-6">
        <h3 className="text-lg font-semibold text-foreground mb-4">Coverage Analysis</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-3 rounded-lg bg-primary/5 border border-primary/20">
            <p className="text-xs text-muted-foreground mb-1">Unique Items</p>
            <p className="text-2xl font-bold text-foreground">{coverage.uniqueItems}</p>
            <p className="text-xs text-muted-foreground mt-2">Distinct elements</p>
          </div>
          <div className="p-3 rounded-lg bg-accent/5 border border-accent/20">
            <p className="text-xs text-muted-foreground mb-1">Avg Items/Pattern</p>
            <p className="text-2xl font-bold text-accent">{coverage.avgItemsPerPattern.toFixed(1)}</p>
            <p className="text-xs text-muted-foreground mt-2">Pattern complexity</p>
          </div>
          <div className="p-3 rounded-lg bg-primary/5 border border-primary/20">
            <p className="text-xs text-muted-foreground mb-1">Diversity Score</p>
            <p className="text-2xl font-bold text-foreground">{coverage.gapAnalysis.diversityScore.toFixed(1)}%</p>
            <p className="text-xs text-muted-foreground mt-2">Item variety</p>
          </div>
          <div className="p-3 rounded-lg bg-accent/5 border border-accent/20">
            <p className="text-xs text-muted-foreground mb-1">Uncovered Areas</p>
            <p className="text-2xl font-bold text-accent">{coverage.gapAnalysis.uncoveredAreas.toFixed(1)}%</p>
            <p className="text-xs text-muted-foreground mt-2">Gaps detected</p>
          </div>
        </div>

        {/* Frequency Distribution */}
        <div className="mt-6 pt-6 border-t border-border/30">
          <p className="text-sm font-medium text-foreground mb-4">Frequency Distribution</p>
          <div className="space-y-3">
            {[
              {
                label: "Low Frequency",
                count: coverage.frequencyDistribution.low,
                color: "bg-yellow-500/50",
              },
              {
                label: "Medium Frequency",
                count: coverage.frequencyDistribution.medium,
                color: "bg-blue-500/50",
              },
              {
                label: "High Frequency",
                count: coverage.frequencyDistribution.high,
                color: "bg-green-500/50",
              },
            ].map((item) => (
              <div key={item.label} className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="text-muted-foreground">{item.label}</span>
                  <span className="text-foreground font-medium">{item.count} patterns</span>
                </div>
                <div className="w-full bg-border/30 rounded-full h-2">
                  <div
                    className={`${item.color} h-2 rounded-full`}
                    style={{ width: `${(item.count / metrics.patterns.total) * 100}%` }}
                  ></div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </Card>

      {/* Insights and Recommendations */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Insights */}
        <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-6">
          <h3 className="text-lg font-semibold text-foreground mb-4 flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5 text-accent" />
            Insights
          </h3>
          <ul className="space-y-3">
            {report.insights.map((insight, i) => (
              <li key={i} className="text-sm text-muted-foreground flex items-start gap-2">
                <span className="text-accent mt-1">•</span>
                <span>{insight}</span>
              </li>
            ))}
          </ul>
        </Card>

        {/* Recommendations */}
        <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-6">
          <h3 className="text-lg font-semibold text-foreground mb-4 flex items-center gap-2">
            <AlertCircle className="w-5 h-5 text-yellow-500" />
            Recommendations
          </h3>
          <ul className="space-y-3">
            {report.recommendations.map((rec, i) => (
              <li key={i} className="text-sm text-muted-foreground flex items-start gap-2">
                <span className="text-yellow-500 mt-1">→</span>
                <span>{rec}</span>
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </div>
  )
}
