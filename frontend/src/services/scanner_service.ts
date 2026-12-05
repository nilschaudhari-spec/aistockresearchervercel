import { apiRequest } from "@/services/api_client";
import { ScanProfile, ScannerResultItem } from "@/types/scanner";

export async function fetchScanProfiles() {
  return apiRequest<ScanProfile[]>("/scanner/profiles");
}

export async function runScanner(payload: Record<string, unknown>) {
  return apiRequest<{ total: number; page: number; page_size: number; results: ScannerResultItem[] }>(
    "/scanner/run",
    { method: "POST", body: JSON.stringify(payload) }
  );
}
