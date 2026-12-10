import { useRef, useState } from "react";

import {
  fetchDemoTestPlan,
  executeTestPlan,
} from "../services/executionApi";

export default function useTestExecution() {
  const running = useRef(false);

  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [stage, setStage] = useState("idle");

  async function runSuite(targetUrl) {
    if (running.current) {
      return;
    }

    running.current = true;

    setLoading(true);
    setResult(null);
    setError(null);
    setStage("loading-plan");

    try {
      const plan = await fetchDemoTestPlan();

      setStage("executing");

      const execution = await executeTestPlan(
        targetUrl,
        plan,
      );

      setResult(execution);
      setStage("complete");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Test execution failed.",
      );

      setStage("error");
    } finally {
      running.current = false;
      setLoading(false);
    }
  }

  function reset() {
    if (running.current) {
      return;
    }

    setResult(null);
    setError(null);
    setStage("idle");
  }

  return {
    result,
    error,
    loading,
    stage,
    runSuite,
    reset,
  };
}
