"use client"

import { useMemo } from "react"
import { Card } from "@/components/ui/card"
import { BarChart3, TrendingUp, Activity } from "lucide-react"

export function QualityMetrics({ patterns }) {
  const metrics = useMemo(() => {
    if (!patterns.length) return null

    const avgSupport = patterns.reduce((sum, p) => sum + p.support, 0) / patterns.length
    const avgConfidence = patterns.reduce((sum, p) => sum + p.confidence, 0) / patterns.length
    const avgLift = patterns.reduce((sum, p) => sum + p.lift, 0) / patterns.length
    const totalCoverage = patterns.reduce((sum, p) => sum + p.coverage, 0)
    const maxLift = Math.max(...patterns.map((p) => p.lift))
    const qualityScore = (avgSupport * avgConfidence * 100).toFixed(1)

    return {
      count: patterns.length,
      avgSupport: (avgSupport * 100).toFixed(1),
      avgConfidence: (avgConfidence * 100).toFixed(1),
      avgLift: avgLift.toFixed(2),
      totalCoverage: (totalCoverage * 100).toFixed(1),
      maxLift: maxLift.toFixed(2),
      qualityScore,
    }
  }, [patterns])

  if (!metrics) {
    return (
      <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-6">
        <p className="text-sm text-muted-foreground">No data to analyze</p>
      </Card>
    )
  }

  const metricCards = [
    {
      label: "Quality Score",
      value: metrics.qualityScore,
      unit: "",
      icon: TrendingUp,
      highlight: true,
    },
    {
      label: "Avg Support",
      value: metrics.avgSupport,
      unit: "%",
      icon: Activity,
    },
    {
      label: "Avg Confidence",
      value: metrics.avgConfidence,
      unit: "%",
      icon: BarChart3,
    },
    {
      label: "Coverage",
      value: metrics.totalCoverage,
      unit: "%",
      icon: Activity,
    },
  ]

  return (
    <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-6">
      <h3 className="text-lg font-semibold text-foreground mb-4 flex items-center gap-2">
        <Activity className="w-5 h-5 text-accent" />
        Quality & Coverage
      </h3>

      <div className="space-y-4">
        {metricCards.map((metric) => {
          const Icon = metric.icon
          return (
            <div
              key={metric.label}
              className={`p-3 rounded-lg border transition-all ${
                metric.highlight ? "border-accent/50 bg-accent/10" : "border-border/30 bg-primary/5"
              }`}
            >
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-xs text-muted-foreground font-medium mb-1">{metric.label}</p>
                  <p className={`text-2xl font-bold ${metric.highlight ? "text-accent" : "text-foreground"}`}>
                    {metric.value}
                    {metric.unit}
                  </p>
                </div>
                <Icon className={`w-5 h-5 ${metric.highlight ? "text-accent" : "text-muted-foreground"}`} />
              </div>
            </div>
          )
        })}
      </div>

      <div className="mt-4 pt-4 border-t border-border/30">
        <p className="text-xs text-muted-foreground">
          <span className="font-semibold">Max Lift:</span> {metrics.maxLift}
        </p>
        <p className="text-xs text-muted-foreground mt-2">
          <span className="font-semibold">Total Patterns:</span> {metrics.count}
        </p>
      </div>
    </Card>
  )
}
