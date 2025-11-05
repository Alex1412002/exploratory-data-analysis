"use client"

import { useMemo, useState } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { ChevronDown, ChevronUp, TrendingUp } from "lucide-react"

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

interface PatternsViewerProps {
  patterns: Pattern[]
}

export function PatternsViewer({ patterns }: PatternsViewerProps) {
  const [expandedId, setExpandedId] = useState<string | null>(null)
  const [sortBy, setSortBy] = useState<keyof Pattern>("support")
  const [sortOrder, setSortOrder] = useState<"desc" | "asc">("desc")

  const sortedPatterns = useMemo(() => {
    const sorted = [...patterns].sort((a, b) => {
      const aVal = a[sortBy]
      const bVal = b[sortBy]
      if (typeof aVal === "number" && typeof bVal === "number") {
        return sortOrder === "desc" ? bVal - aVal : aVal - bVal
      }
      return 0
    })
    return sorted
  }, [patterns, sortBy, sortOrder])

  const toggleExpand = (id: string) => {
    setExpandedId(expandedId === id ? null : id)
  }

  const toggleSort = (column: keyof Pattern) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === "desc" ? "asc" : "desc")
    } else {
      setSortBy(column)
      setSortOrder("desc")
    }
  }

  return (
    <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
      <div className="p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-semibold text-foreground flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-accent" />
            Extracted Patterns ({patterns.length})
          </h2>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border/50">
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Pattern</th>
                {["support", "confidence", "lift", "frequency"].map((col) => (
                  <th
                    key={col}
                    onClick={() => toggleSort(col as keyof Pattern)}
                    className="text-left py-3 px-4 text-muted-foreground font-medium cursor-pointer hover:text-foreground transition-colors"
                  >
                    <div className="flex items-center gap-1 capitalize">
                      {col}
                      {sortBy === col &&
                        (sortOrder === "desc" ? (
                          <ChevronDown className="w-4 h-4" />
                        ) : (
                          <ChevronUp className="w-4 h-4" />
                        ))}
                    </div>
                  </th>
                ))}
                <th className="text-left py-3 px-4"></th>
              </tr>
            </thead>
            <tbody>
              {sortedPatterns.map((pattern) => (
                <tr key={pattern.id} className="border-b border-border/30 hover:bg-accent/5 transition-colors">
                  <td className="py-4 px-4">
                    <code className="text-xs bg-primary/10 text-primary px-2 py-1 rounded">{pattern.itemsSet}</code>
                  </td>
                  <td className="py-4 px-4">
                    <div className="flex items-center gap-2">
                      <div className="w-16 bg-border/30 rounded-full h-1.5">
                        <div
                          className="bg-accent h-1.5 rounded-full transition-all"
                          style={{ width: `${pattern.support * 100}%` }}
                        ></div>
                      </div>
                      <span className="text-foreground font-medium">{(pattern.support * 100).toFixed(1)}%</span>
                    </div>
                  </td>
                  <td className="py-4 px-4">
                    <span className="text-foreground font-medium">{(pattern.confidence * 100).toFixed(1)}%</span>
                  </td>
                  <td className="py-4 px-4">
                    <span className="text-foreground font-medium">{pattern.lift.toFixed(2)}</span>
                  </td>
                  <td className="py-4 px-4">
                    <span className="text-foreground font-medium">{pattern.frequency}</span>
                  </td>
                  <td className="py-4 px-4 text-right">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => toggleExpand(pattern.id)}
                      className="text-accent hover:bg-accent/10"
                    >
                      {expandedId === pattern.id ? "Hide" : "View"}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Expanded Details */}
        {expandedId && (
          <div className="mt-6 p-4 bg-primary/5 border border-primary/20 rounded-lg">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {sortedPatterns.find((p) => p.id === expandedId) && (
                <>
                  <div>
                    <p className="text-xs text-muted-foreground mb-1">Coverage</p>
                    <p className="text-lg font-semibold text-foreground">
                      {(sortedPatterns.find((p) => p.id === expandedId)!.coverage * 100).toFixed(1)}%
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-muted-foreground mb-1">Items Count</p>
                    <p className="text-lg font-semibold text-foreground">
                      {sortedPatterns.find((p) => p.id === expandedId)!.items}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-muted-foreground mb-1">Quality Score</p>
                    <p className="text-lg font-semibold text-accent">
                      {(
                        sortedPatterns.find((p) => p.id === expandedId)!.support *
                        sortedPatterns.find((p) => p.id === expandedId)!.confidence *
                        100
                      ).toFixed(1)}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-muted-foreground mb-1">Rank</p>
                    <p className="text-lg font-semibold text-foreground">
                      #{sortedPatterns.findIndex((p) => p.id === expandedId) + 1}
                    </p>
                  </div>
                </>
              )}
            </div>
          </div>
        )}
      </div>
    </Card>
  )
}
