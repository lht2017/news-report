"use client";

import { useCallback } from "react";
import { useLocalStorage } from "./useLocalStorage";

interface CollectItem {
  id: string;
  type: "news" | "dm";
  createTime: number;
}

const COLLECTS_KEY = "user_collects";

export function useCollect() {
  const [collects, setCollects] = useLocalStorage<CollectItem[]>(COLLECTS_KEY, []);

  const addCollect = useCallback(
    (id: string, type: "news" | "dm") => {
      const exists = collects.some((c) => c.id === id);
      if (!exists) {
        const newItem: CollectItem = {
          id,
          type,
          createTime: Date.now(),
        };
        setCollects([...collects, newItem]);
        return true;
      }
      return false;
    },
    [collects, setCollects]
  );

  const removeCollect = useCallback(
    (id: string) => {
      setCollects(collects.filter((c) => c.id !== id));
    },
    [collects, setCollects]
  );

  const isCollected = useCallback(
    (id: string) => {
      return collects.some((c) => c.id === id);
    },
    [collects]
  );

  const toggleCollect = useCallback(
    (id: string, type: "news" | "dm") => {
      if (isCollected(id)) {
        removeCollect(id);
        return false;
      } else {
        addCollect(id, type);
        return true;
      }
    },
    [isCollected, removeCollect, addCollect]
  );

  const getCollectsByType = useCallback(
    (type: "news" | "dm") => {
      return collects.filter((c) => c.type === type);
    },
    [collects]
  );

  return {
    collects,
    addCollect,
    removeCollect,
    isCollected,
    toggleCollect,
    getCollectsByType,
  };
}
