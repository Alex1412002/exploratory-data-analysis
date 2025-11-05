"use client"

import { useMemo, useState } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import {
  BarChart,
  Bar,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from "recharts"
import { Grid3x3 } from "lucide-react"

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

interface PatternChartsProps {
  patterns: Pattern[]
}

type ChartType = "scatter" | "bar" | "radar" | "distribution"

export function PatternCharts({ patterns }: PatternChartsProps) {
  const [chartType, setChartType] = useState<ChartType>("scatter")

  // Prepare scatter chart data (support vs confidence)
  const scatterData = useMemo(() => {
    return patterns.map((p) => ({
      x: p.support,
      y: p.confidence,
      z: p.lift * 10,
      name: p.itemsSet,
      frequency: p.frequency,
    }))
  }, [patterns])

  // Prepare bar chart data (top patterns by lift)
  const barData = useMemo(() => {
    return patterns
      .slice()
      .sort((a, b) => b.lift - a.lift)
      .slice(0, 10)
      .map((p) => ({
        name: `Pattern ${p.id.split("-")[1]}`,
        lift: Number.parseFloat(p.lift.toFixed(2)),
        confidence: Number.parseFloat((p.confidence * 100).toFixed(1)),
        support: Number.parseFloat((p.support * 100).toFixed(1)),
      }))
  }, [patterns])

  // Prepare radar chart data (pattern characteristics)
  const radarData = useMemo(() => {
    const avgSupport = (patterns.reduce((sum, p) => sum + p.support, 0) / patterns.length) * 100 || 0
    const avgConfidence = (patterns.reduce((sum, p) => sum + p.confidence, 0) / patterns.length) * 100 || 0
    const avgLift = patterns.reduce((sum, p) => sum + p.lift, 0) / patterns.length || 0
    const avgFrequency =
      Math.min((patterns.reduce((sum, p) => sum + p.frequency, 0) / patterns.length / 100) * 10, 100) || 0
    const avgCoverage = (patterns.reduce((sum, p) => sum + p.coverage, 0) / patterns.length) * 100 || 0

    return [
      { metric: "Support", value: Number.parseFloat(avgSupport.toFixed(1)), fullMark: 100 },
      { metric: "Confidence", value: Number.parseFloat(avgConfidence.toFixed(1)), fullMark: 100 },
      { metric: "Lift", value: Number.parseFloat(Math.min(avgLift * 10, 100).toFixed(1)), fullMark: 100 },
      { metric: "Coverage", value: Number.parseFloat(avgCoverage.toFixed(1)), fullMark: 100 },
      { metric: "Frequency", value: Number.parseFloat(avgFrequency.toFixed(1)), fullMark: 100 },
    ]
  }, [patterns])

  // Prepare distribution data (patterns by frequency ranges)
  const distributionData = useMemo(() => {
    const ranges = [
      { label: "0-100", min: 0, max: 100, count: 0 },
      { label: "100-300", min: 100, max: 300, count: 0 },
      { label: "300-500", min: 300, max: 500, count: 0 },
      { label: "500-750", min: 500, max: 750, count: 0 },
      { label: "750+", min: 750, max: Number.POSITIVE_INFINITY, count: 0 },
    ]

    patterns.forEach((p) => {
      ranges.forEach((range) => {
        if (p.frequency >= range.min && p.frequency < range.max) {
          range.count++
        }
      })
    })

    return ranges.map(({ label, count }) => ({ name: label, patterns: count }))
  }, [patterns])

  if (patterns.length === 0) {
    return (
      <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-8">
        <p className="text-center text-muted-foreground">No patterns to visualize</p>
      </Card>
    )
  }

  return (
    <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-foreground flex items-center gap-2">
          <Grid3x3 className="w-5 h-5 text-accent" />
          Pattern Analysis
        </h2>

        {/* Chart Type Selector */}
        <div className="flex gap-2">
          {(["scatter", "bar", "radar", "distribution"] as ChartType[]).map((type) => (
            <Button
              key={type}
              size="sm"
              variant={chartType === type ? "default" : "outline"}
              onClick={() => setChartType(type)}
              className={
                chartType === type
                  ? "bg-accent text-accent-foreground hover:bg-accent/90"
                  : "border-border/50 hover:border-accent/50"
              }
            >
              {type === "scatter"
                ? "Scatter"
                : type === "bar"
                  ? "Lift Comparison"
                  : type === "radar"
                    ? "Characteristics"
                    : "Distribution"}
            </Button>
          ))}
        </div>
      </div>

      {/* Scatter Chart - Support vs Confidence */}
      {chartType === "scatter" && (
        <div className="w-full h-96">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart
              margin={{
                top: 20,
                right: 20,
                bottom: 20,
                left: 20,
              }}
            >
              <CartesianGrid strokeDasharray="3 3" className="stroke-border/30" />
              <XAxis
                dataKey="x"
                name="Support"
                label={{ value: "Support", position: "insideBottomRight", offset: -10 }}
                tick={{ fill: "var(--color-muted-foreground)", fontSize: 12 }}
              />
              <YAxis
                dataKey="y"
                name="Confidence"
                label={{ value: "Confidence", angle: -90, position: "insideLeft" }}
                tick={{ fill: "var(--color-muted-foreground)", fontSize: 12 }}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--color-background)",
                  border: "1px solid var(--color-border)",
                  borderRadius: "8px",
                  color: "var(--color-foreground)",
                }}
                cursor={{ strokeDasharray: "3 3" }}
              />
              <Scatter
                name="Patterns"
                data={scatterData}
                fill="var(--color-accent)"
                fillOpacity={0.6}
                strokeWidth={1}
                stroke="var(--color-accent)"
              />
            </ScatterChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Bar Chart - Top 10 Patterns by Lift */}
      {chartType === "bar" && (
        <div className="w-full h-96">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={barData}
              margin={{
                top: 20,
                right: 20,
                bottom: 60,
                left: 20,
              }}
            >
              <CartesianGrid strokeDasharray="3 3" className="stroke-border/30" />
              <XAxis
                dataKey="name"
                angle={-45}
                textAnchor="end"
                height={100}
                tick={{ fill: "var(--color-muted-foreground)", fontSize: 12 }}
              />
              <YAxis tick={{ fill: "var(--color-muted-foreground)", fontSize: 12 }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--color-background)",
                  border: "1px solid var(--color-border)",
                  borderRadius: "8px",
                  color: "var(--color-foreground)",
                }}
              />
              <Legend wrapperStyle={{ paddingTop: "20px" }} />
              <Bar dataKey="lift" fill="var(--color-accent)" name="Lift" radius={[4, 4, 0, 0]} />
              <Bar dataKey="confidence" fill="var(--color-primary)" name="Confidence %" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Radar Chart - Pattern Characteristics */}
      {chartType === "radar" && (
        <div className="w-full h-96 flex justify-center items-center">
          <ResponsiveContainer width="100%" height="100%">
            <RadarChart data={radarData}>
              <PolarGrid stroke="var(--color-border)" strokeDasharray="3 3" />
              <PolarAngleAxis dataKey="metric" tick={{ fill: "var(--color-muted-foreground)", fontSize: 12 }} />
              <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fill: "var(--color-muted-foreground)" }} />
              <Radar
                name="Average Value"
                dataKey="value"
                stroke="var(--color-accent)"
                fill="var(--color-accent)"
                fillOpacity={0.3}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--color-background)",
                  border: "1px solid var(--color-border)",
                  borderRadius: "8px",
                  color: "var(--color-foreground)",
                }}
              />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Distribution Chart - Frequency Distribution */}
      {chartType === "distribution" && (
        <div className="w-full h-96">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={distributionData}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-border/30" />
              <XAxis dataKey="name" tick={{ fill: "var(--color-muted-foreground)", fontSize: 12 }} />
              <YAxis tick={{ fill: "var(--color-muted-foreground)", fontSize: 12 }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--color-background)",
                  border: "1px solid var(--color-border)",
                  borderRadius: "8px",
                  color: "var(--color-foreground)",
                }}
              />
              <Bar dataKey="patterns" fill="var(--color-accent)" name="Number of Patterns" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Chart Info */}
      <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="p-3 rounded-lg bg-primary/5 border border-primary/20">
          <p className="text-xs text-muted-foreground mb-1">Total Patterns</p>
          <p className="text-lg font-semibold text-foreground">{patterns.length}</p>
        </div>
        <div className="p-3 rounded-lg bg-accent/5 border border-accent/20">
          <p className="text-xs text-muted-foreground mb-1">Avg Support</p>
          <p className="text-lg font-semibold text-accent">
            {((patterns.reduce((sum, p) => sum + p.support, 0) / patterns.length) * 100).toFixed(1)}%
          </p>
        </div>
        <div className="p-3 rounded-lg bg-accent/5 border border-accent/20">
          <p className="text-xs text-muted-foreground mb-1">Avg Confidence</p>
          <p className="text-lg font-semibold text-accent">
            {((patterns.reduce((sum, p) => sum + p.confidence, 0) / patterns.length) * 100).toFixed(1)}%
          </p>
        </div>
        <div className="p-3 rounded-lg bg-primary/5 border border-primary/20">
          <p className="text-xs text-muted-foreground mb-1">Max Lift</p>
          <p className="text-lg font-semibold text-foreground">{Math.max(...patterns.map((p) => p.lift)).toFixed(2)}</p>
        </div>
      </div>
    </Card>
  )
}
