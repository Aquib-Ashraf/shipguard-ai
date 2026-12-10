import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";

import {
  discoverWebsite,
} from "../services/discoveryApi";

export default function useDiscovery() {
  const [status, setStatus] = useState("idle");
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const activeRequest = useRef(null);

  useEffect(() => {
    return () => {
      activeRequest.current?.abort();
      activeRequest.current = null;
    };
  }, []);

  const inspectWebsite = useCallback(async (url) => {
    if (activeRequest.current) {
      return;
    }

    const target = url.trim();

    setResult(null);
    setError(null);

    if (!target) {
      setStatus("error");
      setError("Enter a website URL.");
      return;
    }

    const controller = new AbortController();

    activeRequest.current = controller;

    setStatus("loading");

    try {
      const data = await discoverWebsite(
        target,
        controller.signal
      );

      if (controller.signal.aborted) {
        return;
      }

      setResult(data);
      setStatus("success");
    } catch (requestError) {
      if (controller.signal.aborted) {
        return;
      }

      setResult(requestError.result || null);

      setError(
        requestError.message ||
          "Website discovery failed."
      );

      setStatus("error");
    } finally {
      if (activeRequest.current === controller) {
        activeRequest.current = null;
      }
    }
  }, []);

  const resetDiscovery = useCallback(() => {
    activeRequest.current?.abort();
    activeRequest.current = null;

    setStatus("idle");
    setResult(null);
    setError(null);
  }, []);

  return {
    status,
    result,
    error,
    isLoading: status === "loading",
    inspectWebsite,
    resetDiscovery,
  };
}
