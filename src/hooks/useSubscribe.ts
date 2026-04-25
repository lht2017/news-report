"use client";

import { useCallback } from "react";
import { useLocalStorage } from "./useLocalStorage";
import type { SubscribeItem } from "@/types";

const SUBSCRIBES_KEY = "user_subscribes";

export function useSubscribe() {
  const [subscribes, setSubscribes] = useLocalStorage<SubscribeItem[]>(SUBSCRIBES_KEY, []);

  const addSubscribe = useCallback(
    (type: SubscribeItem["type"], targetId: string, targetName: string) => {
      const exists = subscribes.some(
        (s) => s.type === type && s.targetId === targetId
      );
      if (!exists) {
        const newItem: SubscribeItem = {
          id: `${type}-${targetId}`,
          type,
          targetId,
          targetName,
          createTime: Date.now(),
        };
        setSubscribes([...subscribes, newItem]);
        return true;
      }
      return false;
    },
    [subscribes, setSubscribes]
  );

  const removeSubscribe = useCallback(
    (type: SubscribeItem["type"], targetId: string) => {
      setSubscribes(
        subscribes.filter(
          (s) => !(s.type === type && s.targetId === targetId)
        )
      );
    },
    [subscribes, setSubscribes]
  );

  const isSubscribed = useCallback(
    (type: SubscribeItem["type"], targetId: string) => {
      return subscribes.some(
        (s) => s.type === type && s.targetId === targetId
      );
    },
    [subscribes]
  );

  const getSubscribesByType = useCallback(
    (type: SubscribeItem["type"]) => {
      return subscribes.filter((s) => s.type === type);
    },
    [subscribes]
  );

  const toggleSubscribe = useCallback(
    (type: SubscribeItem["type"], targetId: string, targetName: string) => {
      if (isSubscribed(type, targetId)) {
        removeSubscribe(type, targetId);
        return false;
      } else {
        addSubscribe(type, targetId, targetName);
        return true;
      }
    },
    [isSubscribed, removeSubscribe, addSubscribe]
  );

  return {
    subscribes,
    addSubscribe,
    removeSubscribe,
    isSubscribed,
    getSubscribesByType,
    toggleSubscribe,
  };
}
