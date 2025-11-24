"use client";

import { useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { DatasetHeader } from "@/app/types/dataset";
import {
  AlgoAdvantage,
  AlgoAdvantages,
  AlgoButton,
  AlgoCard,
  AlgoDescription,
} from "../mining/algo-card";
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
import { Button } from "@/components/ui/button";
import { useRunMining, type MiningAlgorithm } from "@/hooks/use-run-mining";
import { useRouter } from "next/navigation";
import MiningHistory from "./mining-history";
import { useQueryClient } from "@tanstack/react-query";

type FormValues = {
  minSupport: string;
  minConfidence: string;
  maxPatterns: string;
};

const createDefaultFormValues = (): FormValues => ({
  minSupport: "0.2",
  minConfidence: "0.5",
  maxPatterns: "100",
});

interface MiningPanelProps {
  header: DatasetHeader | null;
}

const MiningPanel = ({ header }: MiningPanelProps) => {
  if (!header) {
    return (
      // faire un skeleton ici plus tard
      <div className="text-sm text-red-300">
        Impossible de charger les informations du dataset.
      </div>
    );
  }
  const isSequential = header.data_type === "sequentiel";
  return (
    <div className="grid h-full grid-cols-1 lg:grid-cols-3 gap-6 min-h-0">
      <div className="lg:col-span-2 overflow-y-auto pr-1">
        <div className="grid gap-4 md:grid-cols-2">
          {isSequential ? (
            <>
              <AlgoCard
                name="Prefix Span"
                data_type={header.data_type ?? "none"}
                expected_data_type={"sequentiel"}
              >
                <AlgoDescription>
                  L'algorithme Prefix Span (Prefix-projected Sequential pattern
                  mining) est une méthode efficace pour l'extraction de motifs
                  séquentiels fréquents dans les bases de données séquentielles.
                  Il utilise une approche basée sur la projection des séquences
                  pour identifier rapidement les motifs fréquents sans générer
                  de candidats explicites.
                </AlgoDescription>
                <AlgoAdvantages>
                  <AlgoAdvantage>
                    Très efficace pour les grands ensembles de données
                    séquentielles.
                  </AlgoAdvantage>
                  <AlgoAdvantage>
                    Évite la génération explicite des candidats, réduisant ainsi
                    le temps de calcul.
                  </AlgoAdvantage>
                </AlgoAdvantages>
                <RunAlgorithmButton
                  header={header}
                  algo="prefixspan"
                  algorithmName="Prefix Span"
                />
              </AlgoCard>
              <AlgoCard
                name="Spade"
                data_type={header.data_type ?? "none"}
                expected_data_type={"sequentiel"}
              >
                <AlgoDescription>
                  L'algorithme Spade (Sequential PAttern Discovery using
                  Equivalence class) est une méthode efficace pour l'extraction
                  de motifs séquentiels fréquents dans les bases de données
                  séquentielles. Il utilise une approche basée sur les classes
                  d'équivalence et la traversée en profondeur pour identifier
                  rapidement les motifs fréquents.
                </AlgoDescription>
                <AlgoAdvantages>
                  <AlgoAdvantage>
                    Convient bien aux ensembles de données séquentielles de
                    taille moyenne à grande.
                  </AlgoAdvantage>
                  <AlgoAdvantage>
                    Utilise une approche structurée pour réduire le nombre de
                    candidats à évaluer.
                  </AlgoAdvantage>
                </AlgoAdvantages>
                <RunAlgorithmButton
                  header={header}
                  algo="spade"
                  algorithmName="Spade"
                />
              </AlgoCard>
              <AlgoCard
                name="Spam"
                data_type={header.data_type ?? "none"}
                expected_data_type={"sequentiel"}
              >
                <AlgoDescription>
                  L'algorithme Spam (Sequential Pattern Mining) est une méthode
                  efficace pour l'extraction de motifs séquentiels fréquents
                  dans les bases de données séquentielles. Il utilise une
                  approche basée sur la projection des séquences et
                  l'utilisation de structures de données efficaces pour
                  identifier rapidement les motifs fréquents.
                </AlgoDescription>
                <AlgoAdvantages>
                  <AlgoAdvantage>
                    Convient bien aux ensembles de données séquentielles de
                    taille moyenne à grande.
                  </AlgoAdvantage>
                  <AlgoAdvantage>
                    Utilise des structures de données efficaces pour réduire le
                    temps de calcul.
                  </AlgoAdvantage>
                </AlgoAdvantages>
                <RunAlgorithmButton
                  header={header}
                  algo="spam"
                  algorithmName="Spam"
                />
              </AlgoCard>
            </>
          ) : (
            <>
              <AlgoCard
                name="Apriori"
                data_type={header.data_type ?? "none"}
                expected_data_type={"transactionnel"}
              >
                <AlgoDescription>
                  L'algorithme Apriori est un algorithme classique d'extraction
                  de motifs fréquents dans les bases de données
                  transactionnelles. Il utilise une approche itérative pour
                  identifier les ensembles d'éléments fréquents en exploitant le
                  principe selon lequel tout sous-ensemble d'un ensemble
                  fréquent doit également être fréquent.
                </AlgoDescription>
                <AlgoAdvantages>
                  <AlgoAdvantage>
                    Facile à comprendre et à implémenter.
                  </AlgoAdvantage>
                  <AlgoAdvantage>
                    Convient bien aux petits ensembles de données.
                  </AlgoAdvantage>
                </AlgoAdvantages>
                <RunAlgorithmButton
                  header={header}
                  algo="apriori"
                  algorithmName="Apriori"
                />
              </AlgoCard>
              <AlgoCard
                name="Eclat"
                data_type={header.data_type ?? "none"}
                expected_data_type={"transactionnel"}
              >
                <AlgoDescription>
                  L'algorithme Eclat (Equivalence Class Clustering and bottom-up
                  Lattice Traversal) est une méthode efficace pour l'extraction
                  de motifs fréquents dans les bases de données
                  transactionnelles. Il utilise une approche basée sur les
                  intersections de listes d'éléments pour identifier rapidement
                  les ensembles d'éléments fréquents.
                </AlgoDescription>
                <AlgoAdvantages>
                  <AlgoAdvantage>
                    Plus rapide que Apriori pour les grands ensembles de
                    données.
                  </AlgoAdvantage>
                  <AlgoAdvantage>
                    Utilise moins de mémoire en évitant la génération explicite
                    des candidats.
                  </AlgoAdvantage>
                </AlgoAdvantages>
                <RunAlgorithmButton
                  header={header}
                  algo="eclat"
                  algorithmName="Eclat"
                />
              </AlgoCard>
              <AlgoCard
                name="FPGrowth"
                data_type={header.data_type ?? "none"}
                expected_data_type={"transactionnel"}
              >
                <AlgoDescription>
                  L'algorithme FPGrowth (Frequent Pattern Growth) est une
                  méthode efficace pour l'extraction de motifs fréquents dans
                  les bases de données transactionnelles. Il utilise une
                  structure de données appelée FP-tree pour compresser les
                  données et éviter la génération explicite des candidats, ce
                  qui le rend plus rapide que les algorithmes traditionnels
                  comme Apriori.
                </AlgoDescription>
                <AlgoAdvantages>
                  <AlgoAdvantage>
                    Très efficace pour les grands ensembles de données.
                  </AlgoAdvantage>
                  <AlgoAdvantage>
                    Évite la génération explicite des candidats, réduisant ainsi
                    le temps de calcul.
                  </AlgoAdvantage>
                </AlgoAdvantages>
                <RunAlgorithmButton
                  header={header}
                  algo="fpgrowth"
                  algorithmName="FPGrowth"
                />
              </AlgoCard>
            </>
          )}
        </div>
      </div>
      <div className="flex-1 min-h-0 lg:col-span-1">
        <MiningHistory datasetId={header.id} />
      </div>
    </div>
  );
};

export default MiningPanel;

const clamp = (value: number, min: number, max: number) =>
  Math.min(max, Math.max(min, value));

const RunAlgorithmButton = ({
  header,
  algo,
  algorithmName,
}: {
  header: DatasetHeader;
  algo: MiningAlgorithm;
  algorithmName: string;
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

  const resetForm = () => setFormValues(createDefaultFormValues());

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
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


    runMining.mutate(
      {
        datasetId: header.id,
        algo,
        params: {
          min_support: minSupport,
          min_confidence: minConfidence,
          max_patterns: maxPatterns,
          file_type: "json",
          bucket_name: "eda",
          data_type: header.data_type === "sequentiel" ? "sequential" : "transactional",
          algorithm_to_use: algo,
        },
      },
      {
        onSuccess: (response) => {
          console.log(
            `[MINING] Réponse backend pour ${algorithmName} (${header.id}) :`,
            response
          );
          resetForm();
          setOpen(false);
          queryClient.invalidateQueries({
            queryKey: ["mining-runs", header.id],
          });
          if (response?.runId) {
            router.push(`/analysis/${header.id}/results?run=${response.runId}`);
          } else if (response?.mined_file_path) {
            const query = new URLSearchParams({
              file: response.mined_file_path,
              algo,
            });
            router.push(`/analysis/${header.id}/results?${query.toString()}`);
          }
        },
        onError: (error) => {
          console.error(
            `[MINING] Erreur backend pour ${algorithmName} (${header.id}) :`,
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
          <AlgoButton disabled={runMining.isPending}>
            {runMining.isPending ? "En cours..." : "Utiliser cet algorithme"}
          </AlgoButton>
        </DialogTrigger>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{algorithmName}</DialogTitle>
            <DialogDescription>
              Ajustez les paramètres avant de lancer l'algorithme sur
              <strong className="ml-1">{header.name}</strong>.
            </DialogDescription>
          </DialogHeader>
          <form className="space-y-4" onSubmit={handleSubmit}>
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
              <Button type="submit" disabled={runMining.isPending}>
                {runMining.isPending ? "Lancement..." : "Lancer l'algorithme"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};
