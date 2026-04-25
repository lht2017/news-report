"use client";

import { useState } from "react";
import { Filter, RefreshCw, ChevronDown } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

interface NewsFilterBarProps {
  sources: { name: string; logo: string }[];
  tags: string[];
  selectedSource: string;
  selectedImportance: string;
  selectedTag: string;
  onSourceChange: (source: string) => void;
  onImportanceChange: (importance: string) => void;
  onTagChange: (tag: string) => void;
  onRefresh: () => void;
  isRefreshing: boolean;
  isMobile?: boolean;
}

export function NewsFilterBar({
  sources,
  tags,
  selectedSource,
  selectedImportance,
  selectedTag,
  onSourceChange,
  onImportanceChange,
  onTagChange,
  onRefresh,
  isRefreshing,
  isMobile = false,
}: NewsFilterBarProps) {
  const [showTagDropdown, setShowTagDropdown] = useState(false);

  if (isMobile) {
    return (
      <div className="mb-4 space-y-3">
        <div className="flex items-center gap-2">
          <select
            value={selectedSource}
            onChange={(e) => onSourceChange(e.target.value)}
            className="h-9 flex-1 rounded-lg border border-gray-200 bg-white px-3 text-sm text-gray-900 focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-100"
          >
            <option value="all">全部来源</option>
            {sources.map((source) => (
              <option key={source.name} value={source.name}>
                {source.name}
              </option>
            ))}
          </select>

          <select
            value={selectedImportance}
            onChange={(e) => onImportanceChange(e.target.value)}
            className="h-9 flex-1 rounded-lg border border-gray-200 bg-white px-3 text-sm text-gray-900 focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-100"
          >
            <option value="all">全部消息</option>
            <option value="high">重大消息</option>
          </select>

          <Button
            variant="ghost"
            size="icon"
            className="h-9 w-9"
            onClick={onRefresh}
            disabled={isRefreshing}
          >
            <RefreshCw className={cn("h-4 w-4", isRefreshing && "animate-spin")} />
          </Button>
        </div>

        <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-thin">
          <button
            onClick={() => onTagChange("all")}
            className={cn(
              "flex-shrink-0 rounded-full px-3 py-1.5 text-xs font-medium transition-colors",
              selectedTag === "all"
                ? "bg-primary-500 text-white"
                : "bg-gray-100 text-gray-600 hover:bg-gray-200 dark:bg-gray-800 dark:text-gray-400 dark:hover:bg-gray-700"
            )}
          >
            全部
          </button>
          {tags.slice(0, 10).map((tag) => (
            <button
              key={tag}
              onClick={() => onTagChange(tag)}
              className={cn(
                "flex-shrink-0 rounded-full px-3 py-1.5 text-xs font-medium transition-colors",
                selectedTag === tag
                  ? "bg-primary-500 text-white"
                  : "bg-gray-100 text-gray-600 hover:bg-gray-200 dark:bg-gray-800 dark:text-gray-400 dark:hover:bg-gray-700"
              )}
            >
              {tag}
            </button>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex flex-wrap items-center gap-2">
        <div className="flex items-center gap-1 rounded-lg border border-gray-200 bg-white p-1 dark:border-gray-700 dark:bg-gray-800">
          <button
            onClick={() => onSourceChange("all")}
            className={cn(
              "rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
              selectedSource === "all"
                ? "bg-primary-500 text-white"
                : "text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700"
            )}
          >
            全部
          </button>
          {sources.map((source) => (
            <button
              key={source.name}
              onClick={() => onSourceChange(source.name)}
              className={cn(
                "flex items-center gap-1.5 rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
                selectedSource === source.name
                  ? "bg-primary-500 text-white"
                  : "text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700"
              )}
            >
              <img src={source.logo} alt={source.name} className="h-4 w-4 rounded" />
              {source.name}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-1 rounded-lg border border-gray-200 bg-white p-1 dark:border-gray-700 dark:bg-gray-800">
          <button
            onClick={() => onImportanceChange("all")}
            className={cn(
              "rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
              selectedImportance === "all"
                ? "bg-primary-500 text-white"
                : "text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700"
            )}
          >
            全部
          </button>
          <button
            onClick={() => onImportanceChange("high")}
            className={cn(
              "rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
              selectedImportance === "high"
                ? "bg-rise-500 text-white"
                : "text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700"
            )}
          >
            重大消息
          </button>
        </div>

        <div className="relative">
          <button
            onClick={() => setShowTagDropdown(!showTagDropdown)}
            className="flex items-center gap-2 rounded-lg border border-gray-200 bg-white px-3 py-1.5 text-sm font-medium text-gray-600 transition-colors hover:bg-gray-100 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-400 dark:hover:bg-gray-700"
          >
            <Filter className="h-4 w-4" />
            {selectedTag === "all" ? "题材筛选" : selectedTag}
            <ChevronDown className="h-4 w-4" />
          </button>

          {showTagDropdown && (
            <div className="absolute left-0 top-full z-50 mt-2 max-h-60 w-48 overflow-y-auto rounded-lg border border-gray-200 bg-white p-2 shadow-lg dark:border-gray-700 dark:bg-gray-800">
              <button
                onClick={() => {
                  onTagChange("all");
                  setShowTagDropdown(false);
                }}
                className={cn(
                  "w-full rounded-md px-3 py-1.5 text-left text-sm transition-colors",
                  selectedTag === "all"
                    ? "bg-primary-500 text-white"
                    : "text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700"
                )}
              >
                全部题材
              </button>
              {tags.map((tag) => (
                <button
                  key={tag}
                  onClick={() => {
                    onTagChange(tag);
                    setShowTagDropdown(false);
                  }}
                  className={cn(
                    "w-full rounded-md px-3 py-1.5 text-left text-sm transition-colors",
                    selectedTag === tag
                      ? "bg-primary-500 text-white"
                      : "text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700"
                  )}
                >
                  {tag}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      <Button
        variant="outline"
        size="sm"
        className="gap-2"
        onClick={onRefresh}
        disabled={isRefreshing}
      >
        <RefreshCw className={cn("h-4 w-4", isRefreshing && "animate-spin")} />
        刷新
      </Button>
    </div>
  );
}
