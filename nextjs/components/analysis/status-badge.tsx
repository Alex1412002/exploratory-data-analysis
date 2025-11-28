import { cn } from "@/lib/utils";
import { Badge } from "../ui/badge";

type Status = "RUNNING" | "SUCCESS" | "FAILED";

interface StatusBadgeProps {
    status: Status;
}

const statusColor: Record<Status, string> = {
  RUNNING: "bg-blue-500/20 text-blue-200",
  SUCCESS: "bg-emerald-500/20 text-emerald-200",
  FAILED: "bg-rose-500/20 text-rose-200",
};

const getPaginatedStatus = (status: Status) => {
    if (status === "RUNNING") {
        return "Running";
    } else if (status === "SUCCESS") {
        return "Success";
    } else {
        return "Failed";
    }
}   

const StatusBadge = ({ status }: StatusBadgeProps) => {
  return (
    <div className={cn(statusColor[status], "px-4 py-1 rounded-full text-xs")}>
        {getPaginatedStatus(status)}
    </div>
  );
};

export default StatusBadge;
    