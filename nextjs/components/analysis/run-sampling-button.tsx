import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useState, type ChangeEvent, type FormEvent } from "react";

import { useRunMining, type MiningAlgorithm } from "@/hooks/use-run-mining";
import { DatasetHeader } from "@/app/types/dataset";
import { useRouter } from "next/navigation";
import { useQueryClient } from "@tanstack/react-query";
import { Button } from "../ui/button";
import { Play } from "lucide-react";
import { useRunSampling } from "@/hooks/use-run-sampling";

type FormValues = {
};

const createDefaultFormValues = (): FormValues => ({
});

const clamp = (value: number, min: number, max: number) =>
  Math.min(max, Math.max(min, value));

const RunSamplingButton = ({
  header,
  miningRunId,
}: {
  header: DatasetHeader;
  miningRunId: string;
}) => {
  const [open, setOpen] = useState(false);
  const [formValues, setFormValues] = useState<FormValues>(() =>
    createDefaultFormValues()
  );
  const runSampling = useRunSampling();
  const queryClient = useQueryClient();

  const handleInputChange = (
    field: keyof FormValues,
    event: ChangeEvent<HTMLInputElement>
  ) => {
    setFormValues((prev) => ({ ...prev, [field]: event.target.value }));
  };
  
  const handleSelectChange = (value: string) => {
    setFormValues((prev) => ({ ...prev, algorithm: value as MiningAlgorithm}));
  };
  const resetForm = () => setFormValues(createDefaultFormValues());

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    runSampling.mutate({
      runId: miningRunId,
      feedback: [],
      k: 10,
      strategy: "composite",
    }, {
      onSuccess: () => {
        setOpen(false);
        resetForm();
      },
    });
  };

  const errorMessage =
    runSampling.error instanceof Error ? runSampling.error.message : null;

  return (
    <div className="mt-auto">
      <Dialog
        open={open}
        onOpenChange={(nextOpen) => {
          if (runSampling.isPending) return;
          if (!nextOpen) {
            resetForm();
          }
          setOpen(nextOpen);
        }}
      >
        <DialogTrigger asChild>
          <Button disabled={runSampling.isPending}>
            <Play className="mr-2 h-4 w-4" />
            {runSampling.isPending ? "En cours..." : "Créer un sampling"}
          </Button>
        </DialogTrigger>
        <DialogContent className="bg-[#262529] border border-slate-100/10">
          <DialogHeader>
            <DialogTitle>{"Créer un sampling"}</DialogTitle>
            <DialogDescription>
              Ajustez les paramètres avant de lancer l'algorithme sur
              <strong className="ml-1">{header.name}.{header.extension}</strong>
            </DialogDescription>
          </DialogHeader>
          <form className="space-y-4" onSubmit={handleSubmit}>

            {/*<div className="space-y-1">
               <label className="text-sm text-slate-200">
                Support minimum (0-1)
              </label>
              <Input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={formValues.minSupport}
                onChange={(event) => handleInputChange("minSupport", event)}
                required
              />
            </div>
            <div className="space-y-1">
              <label className="text-sm text-slate-200">
                Confiance minimum (0-1)
              </label>
              <Input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={formValues.minConfidence}
                onChange={(event) => handleInputChange("minConfidence", event)}
                required
              />
            </div>
            <div className="space-y-1">
              <label className="text-sm text-slate-200">
                Nombre max de motifs
              </label>
              <Input
                type="number"
                min="1"
                value={formValues.maxPatterns}
                onChange={(event) => handleInputChange("maxPatterns", event)}
                required
              />
            </div> */}
            {errorMessage && (
              <p className="text-sm text-red-400">{errorMessage}</p>
            )}
            <DialogFooter>
              <DialogClose asChild>
                <Button
                  type="button"
                  variant="ghost"
                  disabled={runSampling.isPending}
                >
                  Annuler
                </Button>
              </DialogClose>
              <Button type="submit">
                {runSampling.isPending ? "Lancement..." : "Lancer le sampling"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default RunSamplingButton;