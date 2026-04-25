"use client";

import { useState } from "react";
import Link from "next/link";
import { Clock, Bookmark, BookmarkCheck, ChevronDown, ChevronUp } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatTime } from "@/lib/utils";
import { useGlobal } from "@/components/global-provider";
import type { DmInteractionItem } from "@/types";

interface DmCardProps {
  item: DmInteractionItem;
  onTagClick: (tag: string) => void;
  onStockClick: (stockCode: string) => void;
}

export function DmCard({ item, onTagClick, onStockClick }: DmCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const { subscribe } = useGlobal();
  const isSubscribed = subscribe.isSubscribed("stock", item.stock.code);

  const handleSubscribe = (e: React.MouseEvent) => {
    e.stopPropagation();
    subscribe.toggleSubscribe("stock", item.stock.code, item.stock.name);
  };

  return (
    <article
      className={cn(
        "rounded-xl border bg-white p-4 transition-all dark:bg-gray-900 card-hover",
        item.isHighPriority
          ? "border-l-4 border-l-rise-500 border-t-gray-200 border-r-gray-200 border-b-gray-200 dark:border-t-gray-800 dark:border-r-gray-800 dark:border-b-gray-800"
          : "border-gray-200 dark:border-gray-800"
      )}
    >
      <div className="mb-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <button
            onClick={() => onStockClick(item.stock.code)}
            className="flex items-center gap-1.5 rounded-lg bg-gray-100 px-2.5 py-1 text-sm font-medium text-gray-900 transition-colors hover:bg-gray-200 dark:bg-gray-800 dark:text-gray-100 dark:hover:bg-gray-700"
          >
            <span className="text-rise-500">{item.stock.code}</span>
            <span>{item.stock.name}</span>
          </button>
          {item.isHighPriority && (
            <span className="rounded-full bg-rise-500 px-2 py-0.5 text-xs font-medium text-white">
              重点
            </span>
          )}
        </div>
        <span className="flex items-center gap-1 text-xs text-gray-400 dark:text-gray-500">
          <Clock className="h-3 w-3" />
          {formatTime(item.answerTime)}
        </span>
      </div>

      <div className="mb-3">
        <div className="mb-1 text-xs text-gray-400 dark:text-gray-500">投资者提问：</div>
        <p className="text-sm text-gray-700 dark:text-gray-300">{item.question}</p>
      </div>

      <div className="mb-3">
        <div className="mb-1 text-xs text-gray-400 dark:text-gray-500">董秘回复：</div>
        <p
          className={cn(
            "text-sm leading-relaxed text-gray-600 dark:text-gray-400",
            !isExpanded && "line-clamp-2"
          )}
        >
          {item.answer}
        </p>
        {item.answer.length > 80 && (
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="mt-1 flex items-center gap-1 text-xs text-primary-500 hover:text-primary-600"
          >
            {isExpanded ? "收起" : "展开全文"}
            {isExpanded ? (
              <ChevronUp className="h-3 w-3" />
            ) : (
              <ChevronDown className="h-3 w-3" />
            )}
          </button>
        )}
      </div>

      <div className="mb-3 flex flex-wrap gap-1.5">
        {item.sensitiveTags.map((tag) => (
          <button
            key={tag}
            onClick={(e) => {
              e.stopPropagation();
              onTagClick(tag);
            }}
            className="rounded-full bg-warning-50 px-2 py-0.5 text-xs font-medium text-warning-600 transition-colors hover:bg-warning-100 dark:bg-warning-900/20 dark:text-warning-400 dark:hover:bg-warning-900/30"
          >
            {tag}
          </button>
        ))}
      </div>

      <div className="flex items-center justify-end">
        <button
          onClick={handleSubscribe}
          className={cn(
            "flex items-center gap-1 rounded-full px-3 py-1.5 text-xs font-medium transition-colors touch-target",
            isSubscribed
              ? "bg-primary-100 text-primary-600 dark:bg-primary-900/30 dark:text-primary-400"
              : "bg-gray-100 text-gray-600 hover:bg-gray-200 dark:bg-gray-800 dark:text-gray-400 dark:hover:bg-gray-700"
          )}
        >
          {isSubscribed ? (
            <BookmarkCheck className="h-3.5 w-3.5" />
          ) : (
            <Bookmark className="h-3.5 w-3.5" />
          )}
          {isSubscribed ? "已订阅" : "订阅"}
        </button>
      </div>
    </article>
  );
}
