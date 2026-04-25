"use client";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { Zap, ChevronLeft, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatTimeHHmm } from "@/lib/utils";
import type { NewsItem } from "@/types";

interface FlashNewsSwiperProps {
  news: NewsItem[];
}

export function FlashNewsSwiper({ news }: FlashNewsSwiperProps) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isPaused, setIsPaused] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (isPaused || news.length <= 1) return;

    const interval = setInterval(() => {
      setCurrentIndex((prev) => (prev + 1) % news.length);
    }, 4000);

    return () => clearInterval(interval);
  }, [isPaused, news.length]);

  if (news.length === 0) return null;

  const currentNews = news[currentIndex];

  const goToPrev = () => {
    setCurrentIndex((prev) => (prev - 1 + news.length) % news.length);
  };

  const goToNext = () => {
    setCurrentIndex((prev) => (prev + 1) % news.length);
  };

  return (
    <div
      ref={containerRef}
      className="mx-4 mb-4 overflow-hidden rounded-xl border border-rise-200 bg-rise-50 lg:hidden dark:border-rise-900/30 dark:bg-rise-900/10"
      onMouseEnter={() => setIsPaused(true)}
      onMouseLeave={() => setIsPaused(false)}
      onTouchStart={() => setIsPaused(true)}
      onTouchEnd={() => setIsPaused(false)}
    >
      <div className="flex items-center gap-2 border-b border-rise-200 px-3 py-2 dark:border-rise-900/30">
        <Zap className="h-4 w-4 text-rise-500" />
        <span className="text-xs font-medium text-rise-600 dark:text-rise-400">
          实时快讯
        </span>
        <span className="ml-auto text-xs text-rise-500 dark:text-rise-400">
          {currentIndex + 1}/{news.length}
        </span>
      </div>

      <div className="relative">
        <Link
          href={`/news/${currentNews.id}`}
          className="block p-3"
        >
          <div className="mb-1 flex items-center gap-2">
            <img
              src={currentNews.sourceLogo}
              alt={currentNews.source}
              className="h-3.5 w-3.5 rounded"
            />
            <span className="text-xs text-gray-500 dark:text-gray-400">
              {currentNews.source}
            </span>
            <span className="font-mono text-xs text-gray-400 dark:text-gray-500">
              {formatTimeHHmm(currentNews.publishTime)}
            </span>
          </div>
          <p className="line-clamp-2 text-sm font-medium leading-snug text-gray-900 dark:text-gray-100">
            {currentNews.title}
          </p>
        </Link>

        {news.length > 1 && (
          <div className="absolute right-2 top-1/2 flex -translate-y-1/2 gap-1">
            <button
              onClick={(e) => {
                e.preventDefault();
                goToPrev();
              }}
              className="rounded-full bg-white/80 p-1 shadow-sm transition-colors hover:bg-white dark:bg-gray-800/80 dark:hover:bg-gray-800"
            >
              <ChevronLeft className="h-4 w-4 text-gray-600 dark:text-gray-400" />
            </button>
            <button
              onClick={(e) => {
                e.preventDefault();
                goToNext();
              }}
              className="rounded-full bg-white/80 p-1 shadow-sm transition-colors hover:bg-white dark:bg-gray-800/80 dark:hover:bg-gray-800"
            >
              <ChevronRight className="h-4 w-4 text-gray-600 dark:text-gray-400" />
            </button>
          </div>
        )}
      </div>

      <div className="flex justify-center gap-1 pb-2">
        {news.slice(0, 5).map((_, index) => (
          <button
            key={index}
            onClick={() => setCurrentIndex(index)}
            className={cn(
              "h-1.5 rounded-full transition-all",
              index === currentIndex
                ? "w-4 bg-rise-500"
                : "w-1.5 bg-rise-300 dark:bg-rise-700"
            )}
          />
        ))}
      </div>
    </div>
  );
}
