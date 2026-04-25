"use client";

import Link from "next/link";
import { Clock, ChevronDown, ChevronUp } from "lucide-react";
import { useState } from "react";
import { cn } from "@/lib/utils";
import {
  formatTime,
  formatTimeWithToday,
  getImportanceBgColor,
  getImportanceLabel,
} from "@/lib/utils";
import type { NewsItem } from "@/types";

interface NewsCardProps {
  news: NewsItem;
  isMobile?: boolean;
}

export function NewsCard({ news, isMobile = false }: NewsCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  const isHighImportance = news.importanceLevel >= 4;
  const isCritical = news.importanceLevel === 5;

  if (isMobile) {
    return (
      <Link href={`/news/${news.id}`}>
        <article
          className={cn(
            "rounded-xl border bg-white p-4 transition-all active:scale-[0.98] dark:bg-gray-900",
            isCritical
              ? "border-l-4 border-l-rise-500 border-t-gray-200 border-r-gray-200 border-b-gray-200 dark:border-t-gray-800 dark:border-r-gray-800 dark:border-b-gray-800"
              : "border-gray-200 dark:border-gray-800",
            isHighImportance && !isCritical && "border-primary-300 dark:border-primary-700"
          )}
        >
          <div className="mb-2 flex items-center gap-2">
            <img
              src={news.sourceLogo}
              alt={news.source}
              className="h-4 w-4 rounded"
            />
            <span className="text-xs text-gray-500 dark:text-gray-400">
              {news.source}
            </span>
            <span className="text-gray-300 dark:text-gray-600">·</span>
            <span className="flex items-center gap-1 text-xs text-gray-400 dark:text-gray-500">
              <Clock className="h-3 w-3" />
              {formatTime(news.publishTime)}
            </span>
            {news.isFlash && (
              <span className="rounded-full bg-rise-100 px-1.5 py-0.5 text-[10px] font-medium text-rise-600 dark:bg-rise-900/30 dark:text-rise-400">
                快讯
              </span>
            )}
            {isCritical && (
              <span className="rounded-full bg-rise-500 px-1.5 py-0.5 text-[10px] font-medium text-white">
                置顶
              </span>
            )}
          </div>

          <h3
            className={cn(
              "mb-2 text-sm font-medium leading-snug",
              isCritical ? "text-rise-600 dark:text-rise-400" : "text-gray-900 dark:text-gray-100"
            )}
          >
            {isHighImportance && !isCritical && (
              <span className="mr-1 text-primary-500">[重要]</span>
            )}
            {news.title}
          </h3>

          <div className="mb-2 flex flex-wrap gap-1.5">
            {news.tags.slice(0, 3).map((tag) => (
              <span
                key={tag}
                className="rounded-full bg-primary-50 px-2 py-0.5 text-[10px] font-medium text-primary-600 dark:bg-primary-900/20 dark:text-primary-400"
              >
                {tag}
              </span>
            ))}
          </div>

          {news.relatedStocks.length > 0 && (
            <div className="flex gap-2 overflow-x-auto pb-1">
              {news.relatedStocks.map((stock) => (
                <span
                  key={stock.code}
                  className="flex-shrink-0 rounded bg-gray-100 px-2 py-0.5 text-[10px] font-medium text-gray-700 dark:bg-gray-800 dark:text-gray-300"
                >
                  <span className="text-rise-500">{stock.code}</span> {stock.name}
                </span>
              ))}
            </div>
          )}
        </article>
      </Link>
    );
  }

  return (
    <article
      className={cn(
        "rounded-xl border bg-white p-5 transition-all hover:border-gray-300 hover:shadow-sm dark:bg-gray-900 dark:hover:border-gray-700 lg:p-6",
        isCritical
          ? "border-l-4 border-l-rise-500 border-t-gray-200 border-r-gray-200 border-b-gray-200 dark:border-t-gray-800 dark:border-r-gray-800 dark:border-b-gray-800"
          : "border-gray-200 dark:border-gray-800",
        isHighImportance && !isCritical && "border-primary-300 dark:border-primary-700"
      )}
    >
      <div className="mb-3 flex flex-wrap items-center gap-2">
        <img
          src={news.sourceLogo}
          alt={news.source}
          className="h-5 w-5 rounded"
        />
        <span className="text-sm text-gray-500 dark:text-gray-400">
          {news.source}
        </span>
        <span className="text-gray-300 dark:text-gray-600">|</span>
        <span className="flex items-center gap-1 text-sm text-gray-400 dark:text-gray-500">
          <Clock className="h-3.5 w-3.5" />
          {formatTimeWithToday(news.publishTime)}
        </span>
        {news.isFlash && (
          <span className="rounded-full bg-rise-100 px-2 py-0.5 text-xs font-medium text-rise-600 dark:bg-rise-900/30 dark:text-rise-400">
            快讯
          </span>
        )}
        <span
          className={cn(
            "ml-auto rounded-full px-2 py-0.5 text-xs font-medium",
            getImportanceBgColor(news.importanceLevel),
            isCritical ? "text-rise-600 dark:text-rise-400" : ""
          )}
        >
          {getImportanceLabel(news.importanceLevel)}
        </span>
      </div>

      <Link href={`/news/${news.id}`}>
        <h2
          className={cn(
            "mb-3 text-lg font-semibold leading-snug transition-colors hover:text-primary-600 dark:hover:text-primary-400",
            isCritical ? "text-rise-600 dark:text-rise-400" : "text-gray-900 dark:text-gray-100"
          )}
        >
          {isHighImportance && !isCritical && (
            <span className="mr-1 text-primary-500">[重要]</span>
          )}
          {news.title}
        </h2>
      </Link>

      <p
        className={cn(
          "mb-3 text-sm leading-relaxed text-gray-600 dark:text-gray-400",
          !isExpanded && "line-clamp-2"
        )}
      >
        {news.summary}
      </p>

      {news.summary.length > 80 && (
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="mb-3 flex items-center gap-1 text-xs text-primary-500 hover:text-primary-600"
        >
          {isExpanded ? "收起" : "展开全文"}
          {isExpanded ? (
            <ChevronUp className="h-3 w-3" />
          ) : (
            <ChevronDown className="h-3 w-3" />
          )}
        </button>
      )}

      <div className="mb-3 flex flex-wrap gap-2">
        {news.tags.map((tag) => (
          <Link
            key={tag}
            href={`/?tag=${tag}`}
            className="rounded-full bg-primary-50 px-3 py-1 text-xs font-medium text-primary-600 transition-colors hover:bg-primary-100 dark:bg-primary-900/20 dark:text-primary-400 dark:hover:bg-primary-900/30"
          >
            {tag}
          </Link>
        ))}
      </div>

      {news.relatedStocks.length > 0 && (
        <div className="flex flex-wrap items-center gap-2 border-t border-gray-100 pt-3 dark:border-gray-800">
          <span className="text-xs text-gray-400 dark:text-gray-500">
            关联股票:
          </span>
          {news.relatedStocks.map((stock) => (
            <Link
              key={stock.code}
              href={`/?stock=${stock.code}`}
              className="flex items-center gap-1 rounded bg-gray-100 px-2 py-1 text-xs font-medium text-gray-700 transition-colors hover:bg-gray-200 dark:bg-gray-800 dark:text-gray-300 dark:hover:bg-gray-700"
            >
              <span className="text-rise-500">{stock.code}</span>
              <span>{stock.name}</span>
            </Link>
          ))}
        </div>
      )}
    </article>
  );
}
