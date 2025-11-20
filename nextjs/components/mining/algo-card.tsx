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
    <div className="mb-2">
      <div className="text-slate-100/50 mb-1 text-xs uppercase">
        Description
      </div>
      <div className="bg-slate-100/10 p-2 rounded-md text-xs leading-relaxed">
        {children}
      </div>
    </div>
  );
};

const AlgoAdvantages = ({ children }: AlgoAdvantagesProps) => {
  return (
    <div className="mb-2">
      <div className="text-slate-100/50 mb-1 text-xs uppercase">Avantages</div>
      <div className="bg-slate-100/10 p-2 rounded-md text-xs leading-relaxed">
        {children}
      </div>
    </div>
  );
};

const AlgoAdvantage = ({ children }: { children?: React.ReactNode }) => {
  return (
    <div className="flex items-start space-x-1">
      <Dot className="w-4 h-4 text-slate-100 mt-0.5 flex-shrink-0" />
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
          "w-full bg-slate-100/10 hover:bg-slate-100/20 text-slate-100 py-1.5 px-3 text-xs font-medium rounded-md mt-2 transition-colors",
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
    <div className="border border-slate-100/20 rounded-lg p-3 h-full flex flex-col">
      <h2 className="text-base font-semibold mb-3">{name}</h2>
      <div className="text-sm text-muted-foreground flex flex-col gap-1 flex-1">
        {children}
      </div>
    </div>
  );
};

export { AlgoCard, AlgoDescription, AlgoAdvantages, AlgoAdvantage, AlgoButton };
