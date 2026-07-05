import { RefreshCw } from "lucide-react";

import { Button } from "./Button";

// This shared button keeps refresh actions visually consistent across pages
// that refetch API-backed data.

type RefreshButtonProps = {
  isRefreshing?: boolean;
  onRefresh: () => void;
};

export function RefreshButton({
  isRefreshing = false,
  onRefresh,
}: RefreshButtonProps) {
  return (
    <Button disabled={isRefreshing} onClick={onRefresh} variant="secondary">
      <RefreshCw
        className={["h-4 w-4", isRefreshing ? "animate-spin" : ""].join(" ")}
      />
      {isRefreshing ? "Refreshing" : "Refresh"}
    </Button>
  );
}
