"use client";

import { useState, useEffect } from "react";
import { LAYOUT_CONFIG } from "@/config";

export function useMediaQuery(query: string): boolean {
  const [matches, setMatches] = useState(false);

  useEffect(() => {
    const media = window.matchMedia(query);
    if (media.matches !== matches) {
      setMatches(media.matches);
    }
    const listener = (e: MediaQueryListEvent) => setMatches(e.matches);
    media.addEventListener("change", listener);
    return () => media.removeEventListener("change", listener);
  }, [matches, query]);

  return matches;
}

export function useIsMobile(): boolean {
  return !useMediaQuery(`(min-width: ${LAYOUT_CONFIG.breakpoints.lg}px)`);
}

export function useIsTablet(): boolean {
  const isMobile = useMediaQuery(`(max-width: ${LAYOUT_CONFIG.breakpoints.lg - 1}px)`);
  const isDesktop = useMediaQuery(`(min-width: ${LAYOUT_CONFIG.breakpoints.lg}px)`);
  return isMobile && !isDesktop;
}

export function useIsDesktop(): boolean {
  return useMediaQuery(`(min-width: ${LAYOUT_CONFIG.breakpoints.lg}px)`);
}
