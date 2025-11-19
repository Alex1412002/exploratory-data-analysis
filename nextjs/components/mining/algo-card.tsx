import { Dot } from "lucide-react";
import { cn } from "@/lib/utils";

interface AlgoCardProps {
  name: string;
  children?: React.ReactNode;
  data_type: "transactionnel" | "sequentiel" | "none";
  expected_data_type: "transactionnel" | "sequentiel" | "none";
}

interface AlgoDescriptionProps {
  children?: React.ReactNode;
}

interface AlgoAdvantagesProps {
  children?: React.ReactNode;
}

const AlgoDescription = ({ children }: AlgoDescriptionProps) => {
  return (
    <div className="mb-8">
      <div className="text-slate-100/50 mb-2">Description</div>
      <div className="bg-slate-100/10 p-2 rounded-md">{children}</div>
    </div>
  );
};

const AlgoAdvantages = ({ children }: AlgoAdvantagesProps) => {
  return (
    <div className="mb-8">
      <div className="text-slate-100/50 mb-2">Avantages</div>
      <div className="bg-slate-100/10 p-2 rounded-md">{children}</div>
    </div>
  );
};

const AlgoAdvantage = ({ children }: { children?: React.ReactNode }) => {
  return (
    <div className="flex space-x-2">
      <Dot className="w-8 h-8 text-slate-100" />
      <div>{children}</div>
    </div>
  );
};

const AlgoButton = ({
  children = "Utiliser cet algorithme",
  className,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement>) => {
  return (
    <div>
      <button
        {...props}
        className={cn(
          "w-full bg-slate-100/10 hover:bg-slate-100/20 text-slate-100 py-2 px-4 rounded-md mt-4 transition-colors",
          props.disabled && "cursor-not-allowed opacity-60",
          className
        )}
      >
        {children}
      </button>
    </div>
  );
};

const AlgoCard = ({
  name,
  children,
  data_type,
  expected_data_type,
}: AlgoCardProps) => {
  if (data_type !== expected_data_type || data_type === "none") {
    return <></>;
  }
  return (
    <div className="border border-slate-100/20 rounded-lg p-4 h-full flex flex-col">
      <h2 className="text-lg font-semibold mb-8">{name}</h2>
      <div className="text-sm text-muted-foreground flex flex-col gap-4 flex-1">
        {children}
      </div>
    </div>
  );
};

export { AlgoCard, AlgoDescription, AlgoAdvantages, AlgoAdvantage, AlgoButton };
