import { useEffect, useRef, useState } from 'react';

export interface ProgressUpdate {
  status: 'started' | 'processing' | 'saving' | 'complete';
  total_lines?: number;
  processed?: number;
  progress?: number;
  stats?: {
    basic: number;
    extended: number;
    hex: number;
    errors: number;
  };
  saved?: number;
  total?: number;
  total_records?: number;
  message?: string;
}

export const useWebSocket = (clientId: string) => {
  const [progress, setProgress] = useState<ProgressUpdate | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const ws = useRef<WebSocket | null>(null);

  useEffect(() => {
    const wsUrl = import.meta.env.VITE_WS_URL || 'ws://localhost:8000';
    ws.current = new WebSocket(`${wsUrl}/ws/${clientId}`);

    ws.current.onopen = () => {
      console.log('WebSocket connected');
      setIsConnected(true);
    };

    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setProgress(data);
    };

    ws.current.onclose = () => {
      console.log('WebSocket disconnected');
      setIsConnected(false);
    };

    ws.current.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    return () => {
      ws.current?.close();
    };
  }, [clientId]);

  const resetProgress = () => setProgress(null);

  return { progress, isConnected, resetProgress };
};
