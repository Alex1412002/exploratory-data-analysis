import { DatasetHeader } from "@/app/types/dataset";
import { Button } from "../ui/button";
import { useState, useEffect, use } from "react";
import { prettyFetch } from "@/lib/pretty-fetch";
import { Spinner } from "../ui/spinner";
import { useRouter } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  EditDatasetHeaderInput,
  useEditDatasetHeader,
} from "@/hooks/use-edit-dataset-header";
import { UseMutationResult } from "@tanstack/react-query";

interface PreprocessingButtonProps {
  header: DatasetHeader;
  setSettingsOpen: (state: boolean) => void;
  setSettingsTab: (tab: string) => void;
  setPanel: (panel: "mining" | "content") => void;
}

const CLEAN_STEPS = [
  "Suppression des valeurs manquantes",
  "Suppression des duplicatas",
  "Nettoyage des strings",
  "Normalisation des noms",
  "Filtrage du nombre d'items par transaction",
];

const AGGREGATE_STEPS = ["Réalisation du regroupement"];

const ENCODE_STEPS = ["Encodage des variables"];

const process = async (
  header: DatasetHeader,
  setProgress: (state: string) => void,
  editHeader: UseMutationResult<
    DatasetHeader,
    Error,
    EditDatasetHeaderInput,
    unknown
  >
) => {
  try {
    console.log(header);
    let cleaned_file_path = header.s3Key;
    if (header.file_type != "spmf") {
      setProgress("clean");
      const data_clean = await prettyFetch("/api/preprocess/clean", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: { id: header.id },
      });
      if (data_clean.error) {
        console.error("Preprocessing error:", data_clean.error);
        setProgress("default");
        return;
      }
      cleaned_file_path = data_clean.cleaned_file_path;
    }

    setProgress("aggregate");
    const data_aggregate = await prettyFetch("/api/preprocess/aggregate", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: { id: header.id, cleaned_file_path: cleaned_file_path },
    });
    if (data_aggregate.error) {
      console.error("Preprocessing error:", data_aggregate.error);
      setProgress("default");
      return;
    }

    // setProgress("encode");
    // const data_encode = await prettyFetch("/api/preprocess/encode", {
    //   method: "POST",
    //   headers: {
    //     "Content-Type": "application/json",
    //   },
    //   body: {
    //     id: header.id,
    //     aggregated_file_path: data_aggregate.aggregated_file_path,
    //   },
    // });

    // if (data_encode.error) {
    //   console.error("Preprocessing error:", data_encode.error);
    //   setProgress("default");
    //   return;
    // }

    editHeader.mutate({
      ...header,
      preprocessing: "DONE",
    });
    setProgress("done");
    return;
  } catch (e) {
    console.error("Preprocessing error:", e);
    setProgress("default");
  }
};

interface ProgressModalProps {
  progress: string;
  dataType: DatasetHeader["data_type"];
  fileType: DatasetHeader["file_type"];
  setPanel: (panel: "mining" | "content") => void;
}

const PreprocessingProgressModal = ({
  progress,
  dataType,
  fileType,
  setPanel,
}: ProgressModalProps) => {
  const [visibleChecks, setVisibleChecks] = useState({
    clean: 0,
    aggregate: 0,
    encode: 0,
  });
  const router = useRouter();

  useEffect(() => {
    let interval: number | null = null;

    if (progress === "clean") {
      setVisibleChecks({
        clean: 0,
        aggregate: 0,
        encode: 0,
      });

      interval = window.setInterval(() => {
        setVisibleChecks((prev) => {
          const max = CLEAN_STEPS.length;
          if (prev.clean >= max) {
            if (interval) window.clearInterval(interval);
            return prev;
          }
          return { ...prev, clean: prev.clean + 1 };
        });
      }, 500);
    } else if (progress === "aggregate") {
      setVisibleChecks((prev) => ({
        ...prev,
        clean: CLEAN_STEPS.length,
        aggregate: 0,
      }));

      interval = window.setInterval(() => {
        setVisibleChecks((prev) => {
          const max = AGGREGATE_STEPS.length;
          if (prev.aggregate >= max) {
            if (interval) window.clearInterval(interval);
            return prev;
          }
          return { ...prev, aggregate: prev.aggregate + 1 };
        });
      }, 500);
    } else if (progress === "done") {
      setVisibleChecks({
        clean: CLEAN_STEPS.length,
        aggregate: AGGREGATE_STEPS.length,
        encode: ENCODE_STEPS.length,
      });
    } else if (progress === "default") {
      setVisibleChecks({
        clean: 0,
        aggregate: 0,
        encode: 0,
      });
    }

    return () => {
      if (interval) window.clearInterval(interval);
    };
  }, [progress, dataType]);

  if (progress === "default") return null;

  const renderBlock = (
    title: string,
    steps: string[],
    completedSteps: number
  ) => (
    <div className="rounded-xl bg-black/10 p-4 space-y-2">
      <h3 className="text-sm font-semibold text-slate-100">{title}</h3>
      <ul className="space-y-1">
        {steps.map((step, index) => {
          const done = index < completedSteps;
          return (
            <li key={step} className="flex items-center gap-2 text-xs">
              <span
                className={`flex h-4 w-4 items-center justify-center rounded-full border text-[10px] ${
                  done
                    ? "border-emerald-400 bg-emerald-500 text-white"
                    : "border-slate-100/20 text-transparent"
                }`}
              >
                ✓
              </span>
              <span className={done ? "text-slate-100" : "text-slate-100/30"}>
                {step}
              </span>
            </li>
          );
        })}
      </ul>
    </div>
  );

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/20">
      <div className="w-full max-w-lg rounded-2xl bg-[#46464a] border border-slate-100/30 p-6 shadow-2xl">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-slate-50 ">
            Prétraitement du dataset
          </h2>
          {progress !== "done" && <Spinner className="text-slate-100" />}
          {progress === "done" && (
            <Button
              className="bg-slate-100/10 hover:bg-slate-100/20"
              onClick={() => setPanel("mining")}
            >
              Demarrer le pattern mining
            </Button>
          )}
        </div>

        <p
          className={cn(
            "text-xs text-slate-100/30 mb-4",
            progress === "done" && "text-transparent"
          )}
        >
          Merci de patienter pendant les différentes étapes de préparation de
          vos données.
        </p>
        <div className="space-y-3">
          {fileType != "spmf" &&
            renderBlock(
              "Nettoyage du dataset",
              CLEAN_STEPS,
              visibleChecks.clean
            )}
          {renderBlock(
            "Aggregation du dataset",
            AGGREGATE_STEPS,
            visibleChecks.aggregate
          )}
          {renderBlock(
            "Binarisation du dataset",
            ENCODE_STEPS,
            visibleChecks.encode
          )}
        </div>
      </div>
    </div>
  );
};

const PreprocessingButton = ({
  header,
  setSettingsOpen,
  setSettingsTab,
  setPanel,
}: PreprocessingButtonProps) => {
  const [progress, setProgress] = useState("default");
  const editHeader = useEditDatasetHeader();
  const preprocessingStatus = header.preprocessing;

  const handleClick = () => {
    // Vérifier que les colonnes nécessaires sont configurées
    const needsGroupBy =
      header.group_by_columns === "none" || !header.group_by_columns;
    const needsOrderBy =
      header.data_type === "sequentiel" &&
      (header.order_by_column === "none" || !header.order_by_column);

    if ((needsGroupBy || needsOrderBy) && header.file_type !== "spmf") {
      setSettingsTab("preprocessing");
      setSettingsOpen(true);
      return;
    }
    process(header, setProgress, editHeader);
  };

  return (
    <>
      {/* Modal de progression */}
      <PreprocessingProgressModal
        progress={progress}
        dataType={header.data_type}
        setPanel={setPanel}
        fileType={header.file_type}
      />

      {/* Bouton principal */}
      {progress === "clean" ? (
        <Button disabled className="bg-slate-100/10 cursor-not-allowed">
          {"Nettoyage en cours..."}
        </Button>
      ) : progress === "aggregate" ? (
        <Button disabled className="bg-slate-100/10 cursor-not-allowed">
          {"Agrégation en cours..."}
        </Button>
      ) : progress === "encode" ? (
        <Button disabled className="bg-slate-100/10 cursor-not-allowed">
          {"Encodage en cours..."}
        </Button>
      ) : preprocessingStatus === "DONE" || progress === "done" ? (
        <></>
      ) : (
        <Button
          className="bg-slate-100/10 hover:bg-slate-100/20"
          onClick={handleClick}
        >
          Démarrer le prétraitement
        </Button>
      )}
    </>
  );
};

export default PreprocessingButton;
