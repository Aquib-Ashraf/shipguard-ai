import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";

import { scanWebsite } from "../services/scanApi";

export default function useScan() {
  const [status, setStatus] = useState("idle");
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);

  const activeRequest = useRef(null);

  useEffect(() => {
    return () => {
      activeRequest.current?.abort();
      activeRequest.current = null;
    };
  }, []);

  useEffect(() => {
    if (status !== "loading") {
      return;
    }

    const started = Date.now();

    const timer = setInterval(() => {
      setElapsedSeconds(
        Math.floor((Date.now() - started) / 1000)
      );
    }, 1000);

    return () => clearInterval(timer);
  }, [status]);

  const startScan = useCallback(async (url, requirements) => {
    if (activeRequest.current) {
      return;
    }

    setResult(null);
    setError(null);
    setElapsedSeconds(0);

    if (!url.trim()) {
      setStatus("error");
      setError("Enter a website URL.");
      return;
    }

    const controller = new AbortController();

    activeRequest.current = controller;

    setStatus("loading");

    try {
      const data = await scanWebsite(
        url,
        requirements,
        controller.signal
      );

      if (controller.signal.aborted) {
        return;
      }

      setResult(data);
      setStatus(data.status);
    } catch (requestError) {
      if (controller.signal.aborted) {
        return;
      }

      setResult(requestError.result || null);

      setError(
        requestError.message ||
          "An unexpected scan error occurred."
      );

      setStatus("error");
    } finally {
      if (activeRequest.current === controller) {
        activeRequest.current = null;
      }
    }
  }, []);

  const resetScan = useCallback(() => {
    activeRequest.current?.abort();
    activeRequest.current = null;

    setStatus("idle");
    setResult(null);
    setError(null);
    setElapsedSeconds(0);
  }, []);

  return {
    status,
    result,
    error,
    elapsedSeconds,
    isLoading: status === "loading",
    startScan,
    resetScan,
  };
}
