"use client"

import { useState, useMemo } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Slider } from "@/components/ui/slider"
import { Filter, RotateCcw, Zap } from "lucide-react"

export function PatternControls({ patterns, onPatternsUpdate }) {
  const [supportMin, setSupportMin] = useState(0)
  const [confidenceMin, setConfidenceMin] = useState(0)
  const [liftMin, setLiftMin] = useState(0)
  const [sampleSize, setSampleSize] = useState(100)
  const [usePercentage, setUsePercentage] = useState(true)

  const filteredPatterns = useMemo(() => {
    let result = patterns.filter(
      (p) => p.support >= supportMin / 100 && p.confidence >= confidenceMin / 100 && p.lift >= liftMin,
    )

    if (usePercentage && sampleSize < 100) {
      const sampleCount = Math.ceil(result.length * (sampleSize / 100))
      result = result.slice(0, sampleCount)
    } else if (!usePercentage && sampleSize < result.length) {
      result = result.slice(0, sampleSize)
    }

    return result
  }, [patterns, supportMin, confidenceMin, liftMin, sampleSize, usePercentage])

  const resetFilters = () => {
    setSupportMin(0)
    setConfidenceMin(0)
    setLiftMin(0)
    setSampleSize(100)
  }

  const handleUpdate = () => {
    onPatternsUpdate(filteredPatterns)
  }

  return (
    <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-lg font-semibold text-foreground flex items-center gap-2">
          <Filter className="w-5 h-5 text-accent" />
          Filter & Sample Patterns
        </h2>
        <Button
          onClick={resetFilters}
          variant="ghost"
          size="sm"
          className="text-muted-foreground hover:text-accent hover:bg-accent/10"
        >
          <RotateCcw className="w-4 h-4 mr-1" />
          Reset
        </Button>
      </div>

      <div className="space-y-6">
        {/* Support Filter */}
        <div>
          <div className="flex items-center justify-between mb-3">
            <label className="text-sm font-medium text-foreground">Minimum Support</label>
            <span className="text-xs font-semibold text-accent">{supportMin.toFixed(0)}%</span>
          </div>
          <Slider
            value={[supportMin]}
            onValueChange={(val) => setSupportMin(val[0])}
            max={100}
            step={1}
            className="w-full"
          />
        </div>

        {/* Confidence Filter */}
        <div>
          <div className="flex items-center justify-between mb-3">
            <label className="text-sm font-medium text-foreground">Minimum Confidence</label>
            <span className="text-xs font-semibold text-accent">{confidenceMin.toFixed(0)}%</span>
          </div>
          <Slider
            value={[confidenceMin]}
            onValueChange={(val) => setConfidenceMin(val[0])}
            max={100}
            step={1}
            className="w-full"
          />
        </div>

        {/* Lift Filter */}
        <div>
          <div className="flex items-center justify-between mb-3">
            <label className="text-sm font-medium text-foreground">Minimum Lift</label>
            <span className="text-xs font-semibold text-accent">{liftMin.toFixed(2)}</span>
          </div>
          <Slider value={[liftMin]} onValueChange={(val) => setLiftMin(val[0])} max={5} step={0.1} className="w-full" />
        </div>

        {/* Sampling */}
        <div className="border-t border-border/30 pt-4">
          <div className="flex items-center gap-3 mb-3">
            <div className="flex items-center gap-2">
              <Button
                variant={usePercentage ? "default" : "outline"}
                size="sm"
                onClick={() => setUsePercentage(true)}
                className={usePercentage ? "bg-accent text-accent-foreground" : ""}
              >
                %
              </Button>
              <Button
                variant={!usePercentage ? "default" : "outline"}
                size="sm"
                onClick={() => setUsePercentage(false)}
                className={!usePercentage ? "bg-accent text-accent-foreground" : ""}
              >
                Count
              </Button>
            </div>
            <span className="text-xs font-semibold text-accent ml-auto">
              {usePercentage ? sampleSize : sampleSize} {usePercentage ? "%" : "items"}
            </span>
          </div>
          <Slider
            value={[sampleSize]}
            onValueChange={(val) => setSampleSize(val[0])}
            max={usePercentage ? 100 : filteredPatterns.length}
            min={usePercentage ? 1 : 1}
            step={1}
            className="w-full"
          />
          <p className="text-xs text-muted-foreground mt-2">Result: {filteredPatterns.length} patterns</p>
        </div>

        <Button
          onClick={handleUpdate}
          className="w-full bg-accent hover:bg-accent/90 text-accent-foreground font-medium"
        >
          <Zap className="w-4 h-4 mr-2" />
          Apply Filters
        </Button>
      </div>
    </Card>
  )
}
