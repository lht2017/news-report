"use client";

import { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import { Search, Clock, AlertTriangle, Bookmark, Check, RefreshCw, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatTime } from "@/lib/utils";
import { useIsMobile } from "@/hooks/use-media-query";
import { fetchDmList } from "@/lib/api/dm";
import { getAllSensitiveTags } from "@/mock/dm";
import { useGlobal } from "@/components/global-provider";
import { DmSkeleton, DmSkeletonList } from "@/components/dm/DmSkeleton";
import type { DmInteractionItem } from "@/types";

export default function DmInteractionPage() {
  const isMobile = useIsMobile();
  const allTags = getAllSensitiveTags();
  const { subscribe } = useGlobal();

  const [dmList, setDmList] = useState<DmInteractionItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [hasMore, setHasMore] = useState(true);
  const [page, setPage] = useState(1);

  const [searchValue, setSearchValue] = useState("");
  const [selectedTag, setSelectedTag] = useState("all");
  const [selectedMarket, setSelectedMarket] = useState("all");
  const [sortBy, setSortBy] = useState<"latest" | "sensitive">("latest");
  const [subscribedOnly, setSubscribedOnly] = useState(false);
  const [expandedIds, setExpandedIds] = useState<Set<string>>(new Set());

  const subscribedStocks = subscribe.subscribes
    .filter((s) => s.type === "stock")
    .map((s) => s.targetId);

  const loadDmList = useCallback(async (pageNum: number, reset: boolean = false) => {
    try {
      const result = await fetchDmList({
        page: pageNum,
        pageSize: 20,
        stockCode: searchValue,
        sensitiveTag: selectedTag,
        market: selectedMarket,
        sortBy,
        subscribedOnly,
        subscribedStocks,
      });

      if (reset) {
        setDmList(result.list);
      } else {
        setDmList((prev) => [...prev, ...result.list]);
      }
      setHasMore(result.hasMore);
      setPage(pageNum);
    } catch (error) {
      console.error("Failed to load DM list:", error);
    } finally {
      setLoading(false);
    }
  }, [searchValue, selectedTag, selectedMarket, sortBy, subscribedOnly, subscribedStocks]);

  useEffect(() => {
    setLoading(true);
    loadDmList(1, true);
  }, [loadDmList]);

  const handleTagChange = (tag: string) => {
    setSelectedTag(tag);
    setPage(1);
  };

  const handleSortChange = (sort: "latest" | "sensitive") => {
    setSortBy(sort);
    setPage(1);
  };

  const handleSubscribe = (stockCode: string, stockName: string) => {
    subscribe.toggleSubscribe("stock", stockCode, stockName);
  };

  const toggleExpand = (id: string) => {
    setExpandedIds((prev) => {
      const newSet = new Set(prev);
      if (newSet.has(id)) {
        newSet.delete(id);
      } else {
        newSet.add(id);
      }
      return newSet;
    });
  };

  const loadMore = () => {
    if (!loading && hasMore) {
      loadDmList(page + 1);
    }
  };

  const handleRefresh = () => {
    setLoading(true);
    loadDmList(1, true);
  };

  return (
    <div className="min-h-full p-4 lg:p-6">
      <div className="mb-6 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <h1 className="text-xl font-semibold text-gray-900 dark:text-gray-100 lg:text-2xl">
            董秘互动易
          </h1>
          <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
            沪深交易所实时问答监控
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="relative flex-1 lg:w-64">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
            <input
              type="search"
              value={searchValue}
              onChange={(e) => setSearchValue(e.target.value)}
              placeholder="搜索股票代码/名称..."
              className="h-10 w-full rounded-lg border border-gray-200 bg-white pl-10 pr-4 text-sm text-gray-900 placeholder:text-gray-400 focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-100"
            />
          </div>

          <div className="flex items-center gap-2 rounded-lg border border-gray-200 bg-white p-1 dark:border-gray-700 dark:bg-gray-800">
            <button
              onClick={() => handleSortChange("latest")}
              className={cn(
                "rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
                sortBy === "latest"
                  ? "bg-primary-500 text-white"
                  : "text-gray-600 hover:bg-gray-100 dark:text-gray-400"
              )}
            >
              最新回复
            </button>
            <button
              onClick={() => handleSortChange("sensitive")}
              className={cn(
                "rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
                sortBy === "sensitive"
                  ? "bg-rise-500 text-white"
                  : "text-gray-600 hover:bg-gray-100 dark:text-gray-400"
              )}
            >
              敏感优先
            </button>
          </div>

          <button
            onClick={() => setSubscribedOnly(!subscribedOnly)}
            className={cn(
              "flex items-center gap-2 rounded-lg border px-3 py-1.5 text-sm font-medium transition-colors",
              subscribedOnly
                ? "border-primary-500 bg-primary-50 text-primary-600 dark:border-primary-400 dark:bg-primary-900/20"
                : "border-gray-200 bg-white text-gray-600 hover:bg-gray-50 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-400"
            )}
          >
            {subscribedOnly ? (
              <Check className="h-4 w-4" />
            ) : (
              <Bookmark className="h-4 w-4" />
            )}
            仅看已订阅
          </button>
        </div>
      </div>

      <div className="mb-4 flex flex-wrap items-center gap-2">
        <button
          onClick={() => handleTagChange("all")}
          className={cn(
            "rounded-full px-3 py-1.5 text-sm font-medium transition-colors",
            selectedTag === "all"
              ? "bg-primary-500 text-white"
              : "bg-gray-100 text-gray-600 hover:bg-gray-200 dark:bg-gray-800 dark:text-gray-400"
          )}
        >
          全部
        </button>
        {allTags.map((tag) => (
          <button
            key={tag}
            onClick={() => handleTagChange(tag)}
            className={cn(
              "rounded-full px-3 py-1.5 text-sm font-medium transition-colors",
              selectedTag === tag
                ? "bg-warning-500 text-white"
                : "bg-gray-100 text-gray-600 hover:bg-gray-200 dark:bg-gray-800 dark:text-gray-400"
            )}
          >
            {tag}
          </button>
        ))}

        <select
          value={selectedMarket}
          onChange={(e) => setSelectedMarket(e.target.value)}
          className="ml-2 h-9 rounded-lg border border-gray-200 bg-white px-3 text-sm dark:border-gray-700 dark:bg-gray-800"
        >
          <option value="all">全部市场</option>
          <option value="SH">沪市</option>
          <option value="SZ">深市</option>
        </select>

        <button
          onClick={handleRefresh}
          disabled={loading}
          className="flex items-center gap-1.5 rounded-lg border border-gray-200 bg-white px-3 py-1.5 text-sm font-medium text-gray-600 transition-colors hover:bg-gray-50 disabled:opacity-50 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-400"
        >
          <RefreshCw className={cn("h-4 w-4", loading && "animate-spin")} />
          刷新
        </button>
      </div>

      {loading ? (
        <DmSkeletonList count={5} />
      ) : dmList.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-12 text-gray-500 dark:text-gray-400">
          <AlertTriangle className="mb-4 h-12 w-12 text-gray-300 dark:text-gray-600" />
          <p className="text-lg font-medium">暂无问答</p>
          <p className="mt-1 text-sm">当前筛选条件下没有找到相关问答</p>
        </div>
      ) : (
        <div className="space-y-4">
          {dmList.map((item) => (
            <Link key={item.id} href={`/dm/${item.id}`} className="block">
              <article
                className={cn(
                  "rounded-xl border bg-white p-4 transition-all hover:border-gray-300 dark:border-gray-800 dark:bg-gray-900 lg:p-5 card-hover",
                  item.isHighPriority
                    ? "border-l-4 border-l-rise-500 border-t-gray-200 border-r-gray-200 border-b-gray-200 dark:border-t-gray-800 dark:border-r-gray-800 dark:border-b-gray-800"
                    : "border-gray-200 dark:border-gray-800"
                )}
              >
                <div className="mb-3 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="rounded bg-gray-100 px-2 py-1 font-mono text-sm font-semibold text-rise-500 dark:bg-gray-800">
                      {item.stock.code}
                    </span>
                    <span className="text-sm font-medium text-gray-900 dark:text-gray-100">
                      {item.stock.name}
                    </span>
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
                  <p className="line-clamp-2 text-sm leading-relaxed text-gray-600 dark:text-gray-400">
                    {item.answer}
                  </p>
                </div>

                <div className="flex items-center justify-between">
                  <div className="flex flex-wrap gap-1.5">
                    {item.sensitiveTags.map((tag) => (
                      <span
                        key={tag}
                        className="rounded-full bg-warning-50 px-2 py-0.5 text-xs font-medium text-warning-600 dark:bg-warning-900/20 dark:text-warning-400"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={(e) => {
                        e.preventDefault();
                        handleSubscribe(item.stock.code, item.stock.name);
                      }}
                      className={cn(
                        "flex items-center gap-1 rounded-full px-3 py-1.5 text-xs font-medium transition-colors",
                        subscribe.isSubscribed("stock", item.stock.code)
                          ? "bg-primary-100 text-primary-600 dark:bg-primary-900/30 dark:text-primary-400"
                          : "bg-gray-100 text-gray-600 hover:bg-gray-200 dark:bg-gray-800 dark:text-gray-400"
                      )}
                    >
                      {subscribe.isSubscribed("stock", item.stock.code) ? (
                        <>
                          <Check className="h-3 w-3" />
                          已订阅
                        </>
                      ) : (
                        <>
                          <Bookmark className="h-3 w-3" />
                          订阅
                        </>
                      )}
                    </button>
                    <ChevronRight className="h-4 w-4 text-gray-400" />
                  </div>
                </div>
              </article>
            </Link>
          ))}

          {hasMore && (
            <div className="flex justify-center py-4">
              <button
                onClick={loadMore}
                className="rounded-lg bg-primary-500 px-6 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-600"
              >
                加载更多
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
