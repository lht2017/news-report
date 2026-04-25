"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Zap, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatTimeHHmm } from "@/lib/utils";
import type { NewsItem } from "@/types";

interface FlashNewsBarProps {
  news: NewsItem[];
  onNewNews?: () => void;
}

export function FlashNewsBar({ news, onNewNews }: FlashNewsBarProps) {
  const [displayNews, setDisplayNews] = useState<NewsItem[]>([]);
  const [isNewItem, setIsNewItem] = useState(false);

  useEffect(() => {
    if (news.length > 0) {
      const prevFirstId = displayNews[0]?.id;
      setDisplayNews(news);
      
      if (prevFirstId && news[0]?.id !== prevFirstId) {
        setIsNewItem(true);
        setTimeout(() => setIsNewItem(false), 1000);
        onNewNews?.();
      }
    }
  }, [news]);

  return (
    <aside className="fixed right-0 top-16 z-30 hidden h-[calc(100vh-64px)] w-[280px] border-l border-gray-200 bg-white xl:block dark:border-gray-800 dark:bg-gray-900">
      <div className="flex h-full flex-col">
        <div className="flex items-center gap-2 border-b border-gray-200 p-4 dark:border-gray-800">
          <Zap className={cn("h-5 w-5 text-rise-500", isNewItem && "animate-pulse")} />
          <span className="font-semibold text-gray-900 dark:text-gray-100">
            实时快讯
          </span>
          <span className="ml-auto rounded-full bg-rise-100 px-2 py-0.5 text-xs font-medium text-rise-600 dark:bg-rise-900/30 dark:text-rise-400">
            5星
          </span>
        </div>

        <div className="flex-1 overflow-y-auto scrollbar-thin">
          <div className="space-y-0">
            {displayNews.map((item, index) => (
              <Link
                key={item.id}
                href={`/news/${item.id}`}
                className={cn(
                  "block border-b border-gray-100 p-4 transition-colors last:border-b-0 hover:bg-gray-50 dark:border-gray-800 dark:hover:bg-gray-800/50",
                  index === 0 && isNewItem && "bg-rise-50 dark:bg-rise-900/20"
                )}
              >
                <div className="mb-2 flex items-center gap-2">
                  <img
                    src={item.sourceLogo}
                    alt={item.source}
                    className="h-4 w-4 rounded"
                  />
                  <span className="text-xs text-gray-500 dark:text-gray-400">
                    {item.source}
                  </span>
                  <span className="ml-auto font-mono text-xs text-gray-400 dark:text-gray-500">
                    {formatTimeHHmm(item.publishTime)}
                  </span>
                </div>
                <h4 className="line-clamp-2 text-sm font-medium leading-snug text-gray-900 dark:text-gray-100">
                  {item.title}
                </h4>
                <div className="mt-2 flex flex-wrap gap-1">
                  {item.tags.slice(0, 2).map((tag) => (
                    <span
                      key={tag}
                      className="rounded bg-primary-50 px-1.5 py-0.5 text-[10px] text-primary-600 dark:bg-primary-900/20 dark:text-primary-400"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </Link>
            ))}
          </div>
        </div>

        <div className="border-t border-gray-200 p-3 dark:border-gray-800">
          <Link
            href="/?tab=flash"
            className="flex items-center justify-center gap-1 text-sm text-primary-500 transition-colors hover:text-primary-600"
          >
            查看全部快讯
            <ChevronRight className="h-4 w-4" />
          </Link>
        </div>
      </div>
    </aside>
  );
}
