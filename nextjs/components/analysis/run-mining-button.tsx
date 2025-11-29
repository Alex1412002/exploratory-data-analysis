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

type FormValues = {
  algorithm?: MiningAlgorithm;
  minSupport: string;
  minConfidence: string;
  maxPatterns: string;
};

const createDefaultFormValues = (): FormValues => ({
  minSupport: "0.2",
  minConfidence: "0.5",
  maxPatterns: "100",
});

const TransAlgo = <>
                <SelectItem value="apriori" className="hover:bg-slate-100/10">Apriori</SelectItem>
                <SelectItem value="eclat" className="hover:bg-slate-100/10">Eclat</SelectItem>
                <SelectItem value="fpgrowth" className="hover:bg-slate-100/10">FPGrowth</SelectItem></>
const SeqAlgo = <>
                <SelectItem value="prefixspan" className="hover:bg-slate-100/10">PrefixSpan</SelectItem>
                <SelectItem value="spade" className="hover:bg-slate-100/10">Spade</SelectItem>
                <SelectItem value="spam" className="hover:bg-slate-100/10">Spam</SelectItem></>

const clamp = (value: number, min: number, max: number) =>
  Math.min(max, Math.max(min, value));

const RunAlgorithmButton = ({
  header,
  setIsMining,
}: {
  header: DatasetHeader;
  setIsMining: (isMining: boolean) => void;
}) => {
  const [open, setOpen] = useState(false);
  const [formValues, setFormValues] = useState<FormValues>(() =>
    createDefaultFormValues()
  );
  const router = useRouter();
  const runMining = useRunMining();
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
    if (!formValues.algorithm) {
      return;
    }
    const minSupport = clamp(
      Number(formValues.minSupport.replace(",", ".")) || 0,
      0,
      1
    );
    const minConfidence = clamp(
      Number(formValues.minConfidence.replace(",", ".")) || 0,
      0,
      1
    );
    const maxPatterns = Math.max(
      1,
      Math.floor(Number(formValues.maxPatterns) || 1)
    );

    setIsMining(true);
    runMining.mutate(
      {
        datasetId: header.id,
        algo: formValues.algorithm,
        params: {
          min_support: minSupport,
          min_confidence: minConfidence,
          max_patterns: maxPatterns,
          file_type: "json",
          bucket_name: "eda",
          data_type: header.data_type === "sequentiel" ? "sequential" : "transactional",
          algorithm_to_use: formValues.algorithm,
        },
      },
      {
        onSuccess: (response) => {
          console.log(
            `[MINING] Réponse backend pour ${formValues.algorithm} (${header.id}) :`,
            response
          );
          resetForm();
          setOpen(false);
          setIsMining(false);
          queryClient.invalidateQueries({
            queryKey: ["mining-runs", header.id, "dataset-header"],
          });
        //   if (response?.runId) {
        //     router.push(`/analysis/${header.id}/results?run=${response.runId}`);
        //   } else if (response?.mined_file_path) {
        //     const query = new URLSearchParams({
        //       file: response.mined_file_path,
        //       algo: formValues.algorithm!,
        //     });
        //     router.push(`/analysis/${header.id}/results?${query.toString()}`);
        //   }
        },
        onError: (error) => {
          console.error(
            `[MINING] Erreur backend pour ${formValues.algorithm} (${header.id}) :`,
            error
          );
        },
      }
    );
  };

  const errorMessage =
    runMining.error instanceof Error ? runMining.error.message : null;

  return (
    <div className="mt-auto">
      <Dialog
        open={open}
        onOpenChange={(nextOpen) => {
          if (runMining.isPending) return;
          if (!nextOpen) {
            resetForm();
          }
          setOpen(nextOpen);
        }}
      >
        <DialogTrigger asChild>
          <Button disabled={runMining.isPending}>
            <Play className="mr-2 h-4 w-4" />
            {runMining.isPending ? "En cours..." : "Créer une execution"}
          </Button>
        </DialogTrigger>
        <DialogContent className="bg-[#262529] border border-slate-100/10">
          <DialogHeader>
            <DialogTitle>{"Creer une execution"}</DialogTitle>
            <DialogDescription>
              Ajustez les paramètres avant de lancer l'algorithme sur
              <strong className="ml-1">{header.name}.{header.extension}</strong>
            </DialogDescription>
          </DialogHeader>
          <form className="space-y-4" onSubmit={handleSubmit}>
            <Select onValueChange={(value) => handleSelectChange(value as MiningAlgorithm)} required>
              <SelectTrigger className="bg-[#303034] border border-slate-100/10">
                <SelectValue placeholder="Select a mining algorithm" />
              </SelectTrigger>
              <SelectContent className="bg-[#303034] border border-slate-100/10">
                {header.data_type === "transactionnel" ? TransAlgo : SeqAlgo}
              </SelectContent>
            </Select>
            <div className="space-y-1">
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
            </div>
            {errorMessage && (
              <p className="text-sm text-red-400">{errorMessage}</p>
            )}
            <DialogFooter>
              <DialogClose asChild>
                <Button
                  type="button"
                  variant="ghost"
                  disabled={runMining.isPending}
                >
                  Annuler
                </Button>
              </DialogClose>
              <Button type="submit" disabled={runMining.isPending || !formValues.algorithm}>
                {runMining.isPending ? "Lancement..." : "Lancer l'algorithme"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default RunAlgorithmButton;