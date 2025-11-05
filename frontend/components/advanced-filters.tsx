"use client"

import { useState } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Slider } from "@/components/ui/slider"
import { Input } from "@/components/ui/input"
import { RotateCcw, Search, Settings } from "lucide-react"
import type { FilterCriteria, FilterPreset } from "@/lib/filter-engine"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

interface AdvancedFiltersProps {
  criteria: FilterCriteria
  onCriteriaChange: (criteria: FilterCriteria) => void
  onPresetApply: (preset: FilterPreset) => void
  onReset: () => void
  searchQuery: string
  onSearchChange: (query: string) => void
  resultCount: number
  totalCount: number
}

const PRESETS: Array<{ label: string; value: FilterPreset; description: string }> = [
  { label: "All Patterns", value: "all", description: "No filters applied" },
  { label: "High Quality", value: "high-quality", description: "Support ≥ 30%, Confidence ≥ 50%" },
  { label: "High Support", value: "high-support", description: "Support ≥ 50%" },
  { label: "High Confidence", value: "high-confidence", description: "Confidence ≥ 70%" },
  { label: "High Lift", value: "high-lift", description: "Lift ≥ 2.0" },
]

export function AdvancedFilters({
  criteria,
  onCriteriaChange,
  onPresetApply,
  onReset,
  searchQuery,
  onSearchChange,
  resultCount,
  totalCount,
}: AdvancedFiltersProps) {
  const [activeTab, setActiveTab] = useState("presets")

  const handleRangeChange = (field: keyof FilterCriteria, value: [number, number]) => {
    onCriteriaChange({
      ...criteria,
      [field]: value,
    })
  }

  return (
    <Card className="border-border/50 bg-card/50 backdrop-blur-sm p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-lg font-semibold text-foreground flex items-center gap-2">
          <Settings className="w-5 h-5 text-accent" />
          Advanced Filtering
        </h2>
        <div className="flex items-center gap-2">
          <span className="text-sm text-muted-foreground">
            {resultCount} of {totalCount} patterns
          </span>
          <Button
            onClick={onReset}
            variant="ghost"
            size="sm"
            className="text-muted-foreground hover:text-accent hover:bg-accent/10"
          >
            <RotateCcw className="w-4 h-4 mr-1" />
            Reset
          </Button>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
        <TabsList className="grid w-full grid-cols-2 mb-6">
          <TabsTrigger value="presets">Presets</TabsTrigger>
          <TabsTrigger value="custom">Custom Ranges</TabsTrigger>
        </TabsList>

        {/* Presets Tab */}
        <TabsContent value="presets" className="space-y-3">
          {PRESETS.map((preset) => (
            <Button
              key={preset.value}
              onClick={() => onPresetApply(preset.value)}
              variant="outline"
              className="w-full justify-start border-border/50 hover:border-accent/50 hover:bg-accent/5"
            >
              <div className="flex flex-col items-start">
                <span className="font-medium text-foreground">{preset.label}</span>
                <span className="text-xs text-muted-foreground">{preset.description}</span>
              </div>
            </Button>
          ))}
        </TabsContent>

        {/* Custom Ranges Tab */}
        <TabsContent value="custom" className="space-y-6">
          {/* Search */}
          <div>
            <label className="text-sm font-medium text-foreground mb-2 block">Search Patterns</label>
            <div className="relative">
              <Search className="absolute left-3 top-3 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Search by pattern name or items..."
                value={searchQuery}
                onChange={(e) => onSearchChange(e.target.value)}
                className="pl-9 border-border/50 bg-input/50"
              />
            </div>
          </div>

          {/* Support Range */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-sm font-medium text-foreground">Support</label>
              <span className="text-xs font-semibold text-accent">
                {(criteria.supportRange[0] * 100).toFixed(0)}% - {(criteria.supportRange[1] * 100).toFixed(0)}%
              </span>
            </div>
            <Slider
              value={criteria.supportRange}
              onValueChange={(value) => handleRangeChange("supportRange", [value[0], value[1]] as [number, number])}
              min={0}
              max={1}
              step={0.05}
              className="w-full"
            />
          </div>

          {/* Confidence Range */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-sm font-medium text-foreground">Confidence</label>
              <span className="text-xs font-semibold text-accent">
                {(criteria.confidenceRange[0] * 100).toFixed(0)}% - {(criteria.confidenceRange[1] * 100).toFixed(0)}%
              </span>
            </div>
            <Slider
              value={criteria.confidenceRange}
              onValueChange={(value) => handleRangeChange("confidenceRange", [value[0], value[1]] as [number, number])}
              min={0}
              max={1}
              step={0.05}
              className="w-full"
            />
          </div>

          {/* Lift Range */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-sm font-medium text-foreground">Lift</label>
              <span className="text-xs font-semibold text-accent">
                {criteria.liftRange[0].toFixed(1)} - {criteria.liftRange[1].toFixed(1)}
              </span>
            </div>
            <Slider
              value={criteria.liftRange}
              onValueChange={(value) => handleRangeChange("liftRange", [value[0], value[1]] as [number, number])}
              min={0}
              max={10}
              step={0.1}
              className="w-full"
            />
          </div>

          {/* Frequency Range */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-sm font-medium text-foreground">Frequency</label>
              <span className="text-xs font-semibold text-accent">
                {criteria.frequencyRange[0]} - {criteria.frequencyRange[1]}
              </span>
            </div>
            <Slider
              value={criteria.frequencyRange}
              onValueChange={(value) => handleRangeChange("frequencyRange", [value[0], value[1]] as [number, number])}
              min={0}
              max={2000}
              step={50}
              className="w-full"
            />
          </div>

          {/* Items Count Range */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-sm font-medium text-foreground">Item Count</label>
              <span className="text-xs font-semibold text-accent">
                {criteria.itemsRange[0]} - {criteria.itemsRange[1]}
              </span>
            </div>
            <Slider
              value={criteria.itemsRange}
              onValueChange={(value) => handleRangeChange("itemsRange", [value[0], value[1]] as [number, number])}
              min={0}
              max={10}
              step={1}
              className="w-full"
            />
          </div>

          {/* Coverage Range */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-sm font-medium text-foreground">Coverage</label>
              <span className="text-xs font-semibold text-accent">
                {(criteria.coverageRange[0] * 100).toFixed(0)}% - {(criteria.coverageRange[1] * 100).toFixed(0)}%
              </span>
            </div>
            <Slider
              value={criteria.coverageRange}
              onValueChange={(value) => handleRangeChange("coverageRange", [value[0], value[1]] as [number, number])}
              min={0}
              max={1}
              step={0.05}
              className="w-full"
            />
          </div>
        </TabsContent>
      </Tabs>
    </Card>
  )
}
