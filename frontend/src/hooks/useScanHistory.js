
import { useEffect, useRef, useState } from "react";

import {
  listScans,
  getScan,
} from "../services/reportsApi";

const PAGE_SIZE = 20;

export default function useScanHistory() {
  const [scans, setScans] = useState([]);
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const activeRequest = useRef(null);

  useEffect(() => {
    return () => {
      activeRequest.current?.abort();
      activeRequest.current = null;
    };
  }, []);

  async function performRequest(operation) {
    if (activeRequest.current) return null;

    const controller = new AbortController();

    activeRequest.current = controller;

    setLoading(true);
    setError(null);

    try {
      const result = await operation(
        controller.signal
      );

      if (controller.signal.aborted) {
        return null;
      }

      return result;
    } catch (err) {
      if (!controller.signal.aborted) {
        setError(
          err.message ||
            "Unable to retrieve saved reports."
        );
      }

      return null;
    } finally {
      if (activeRequest.current === controller) {
        activeRequest.current = null;
        setLoading(false);
      }
    }
  }

  async function loadHistory(nextOffset = 0) {
    const safeOffset = Math.max(0, nextOffset);

    const result = await performRequest(
      (signal) =>
        listScans(
          PAGE_SIZE,
          safeOffset,
          signal
        )
    );

    if (result !== null) {
      setScans(result);
      setOffset(safeOffset);
    }

    return result;
  }

  async function openReport(scanId) {
    return performRequest(
      (signal) => getScan(scanId, signal)
    );
  }

  function refresh() {
    return loadHistory(offset);
  }

  function nextPage() {
    if (scans.length < PAGE_SIZE) return;

    return loadHistory(offset + PAGE_SIZE);
  }

  function previousPage() {
    return loadHistory(
      Math.max(0, offset - PAGE_SIZE)
    );
  }

  return {
    scans,
    offset,
    pageSize: PAGE_SIZE,
    loading,
    error,
    loadHistory,
    openReport,
    refresh,
    nextPage,
    previousPage,
  };
}
