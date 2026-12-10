
import { useEffect, useRef, useState } from "react";

import {
  runRegression as requestRegression,
} from "../services/reportsApi";

export default function useRegression() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [elapsedSeconds, setElapsedSeconds] =
    useState(0);

  const activeRequest = useRef(null);

  useEffect(() => {
    return () => {
      activeRequest.current?.abort();
      activeRequest.current = null;
    };
  }, []);

  useEffect(() => {
    if (!loading) return undefined;

    const started = Date.now();

    const timer = setInterval(() => {
      setElapsedSeconds(
        Math.floor(
          (Date.now() - started) / 1000
        )
      );
    }, 1000);

    return () => clearInterval(timer);
  }, [loading]);

  async function startRegression(scanId, url) {
    if (activeRequest.current) return null;

    const controller = new AbortController();

    activeRequest.current = controller;

    setLoading(true);
    setResult(null);
    setError(null);
    setElapsedSeconds(0);

    try {
      const report = await requestRegression(
        scanId,
        url,
        controller.signal
      );

      if (controller.signal.aborted) {
        return null;
      }

      setResult(report);

      return report;
    } catch (err) {
      if (!controller.signal.aborted) {
        setError(
          err.message ||
            "Regression execution failed."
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

  function reset() {
    if (activeRequest.current) return;

    setResult(null);
    setError(null);
    setElapsedSeconds(0);
  }

  return {
    loading,
    result,
    error,
    elapsedSeconds,
    startRegression,
    reset,
  };
}
