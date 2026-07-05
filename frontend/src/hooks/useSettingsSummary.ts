import { useQuery } from "@tanstack/react-query";

import { getSettingsSummary } from "../services";
import { queryKeys } from "./queryKeys";

// This hook loads the backend-backed Settings page summary object.

export function useSettingsSummary() {
  return useQuery({
    queryKey: queryKeys.settingsSummary(),
    queryFn: getSettingsSummary,
  });
}
