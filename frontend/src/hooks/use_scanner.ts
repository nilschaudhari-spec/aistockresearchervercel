import { useState } from "react";
import { runScanner } from "@/services/scanner_service";
import { ScannerResultItem } from "@/types/scanner";

export function useScanner() {
  const [results, setResults] = useState<ScannerResultItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function executeScan(payload: Record<string, unknown>) {
    setLoading(true);
    setError(null);
    try {
      const res = await runScanner(payload);
      setResults(res.results);
      setTotal(res.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Scan failed");
    } finally {
      setLoading(false);
    }
  }

  return { results, total, loading, error, executeScan };
}
