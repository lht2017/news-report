"use client";

import { Suspense, useState, useEffect, useCallback } from "react";
import { useSearchParams } from "next/navigation";
import InfiniteScroll from "react-infinite-scroll-component";
import { Inbox } from "lucide-react";
import { cn } from "@/lib/utils";
import { useIsMobile } from "@/hooks/use-media-query";
import { fetchNewsList, fetchFlashNews } from "@/lib/api/news";
import { getAllTags, getAllSources } from "@/mock/news";
import { NewsCard } from "@/components/news/NewsCard";
import { NewsSkeleton } from "@/components/news/NewsSkeleton";
import { NewsFilterBar } from "@/components/news/NewsFilterBar";
import { FlashNewsSwiper } from "@/components/news/FlashNewsSwiper";
import type { NewsItem } from "@/types";

function HomeContent() {
  const searchParams = useSearchParams();
  const isMobile = useIsMobile();

  const initialTag = searchParams.get("tag") || "all";
  const initialSource = searchParams.get("source") || "all";
  const initialTab = searchParams.get("tab");

  const [news, setNews] = useState<NewsItem[]>([]);
  const [flashNews, setFlashNews] = useState<NewsItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [page, setPage] = useState(1);

  const [selectedSource, setSelectedSource] = useState(initialSource);
  const [selectedImportance, setSelectedImportance] = useState("all");
  const [selectedTag, setSelectedTag] = useState(initialTag);
  const [activeTab, setActiveTab] = useState<"all" | "flash">(
    initialTab === "flash" ? "flash" : "all"
  );

  const allTags = getAllTags();
  const allSources = getAllSources();

  const loadNews = useCallback(async (pageNum: number, reset: boolean = false) => {
    try {
      const result = await fetchNewsList({
        page: pageNum,
        pageSize: 10,
        tag: selectedTag,
        source: selectedSource,
        importance: selectedImportance,
      });

      if (reset) {
        setNews(result.list);
      } else {
        setNews((prev) => [...prev, ...result.list]);
      }
      setHasMore(result.hasMore);
      setPage(pageNum);
    } catch (error) {
      console.error("Failed to load news:", error);
    }
  }, [selectedTag, selectedSource, selectedImportance]);

  const loadFlashNews = useCallback(async () => {
    try {
      const flash = await fetchFlashNews(10);
      setFlashNews(flash);
    } catch (error) {
      console.error("Failed to load flash news:", error);
    }
  }, []);

  useEffect(() => {
    setLoading(true);
    loadNews(1, true).then(() => setLoading(false));
    loadFlashNews();
  }, [selectedTag, selectedSource, selectedImportance, loadNews, loadFlashNews]);

  useEffect(() => {
    const interval = setInterval(() => {
      loadFlashNews();
    }, 30000);
    return () => clearInterval(interval);
  }, [loadFlashNews]);

  const handleRefresh = async () => {
    setRefreshing(true);
    await loadNews(1, true);
    await loadFlashNews();
    setRefreshing(false);
  };

  const handleSourceChange = (source: string) => {
    setSelectedSource(source);
    setPage(1);
  };

  const handleImportanceChange = (importance: string) => {
    setSelectedImportance(importance);
    setPage(1);
  };

  const handleTagChange = (tag: string) => {
    setSelectedTag(tag);
    setPage(1);
  };

  const loadMore = () => {
    if (!loading && hasMore) {
      loadNews(page + 1);
    }
  };

  const displayNews = activeTab === "flash"
    ? flashNews.filter((n) => n.importanceLevel === 5 && n.isFlash)
    : news;

  return (
    <div className="min-h-full">
      <FlashNewsSwiper news={flashNews} />

      <div className="p-4 lg:p-6">
        <div className="mb-6">
          <h1 className="text-xl font-semibold text-gray-900 dark:text-gray-100 lg:text-2xl">
            {activeTab === "flash" ? "实时快讯" : "财经消息"}
          </h1>
          <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
            {activeTab === "flash"
              ? "重要程度5星的实时快讯"
              : "多平台聚合的财经消息"}
          </p>
        </div>

        <div className="mb-6 flex gap-2 border-b border-gray-200 dark:border-gray-800">
          <button
            onClick={() => setActiveTab("all")}
            className={cn(
              "flex items-center gap-2 border-b-2 px-4 py-3 text-sm font-medium transition-colors",
              activeTab === "all"
                ? "border-primary-500 text-primary-600 dark:text-primary-400"
                : "border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300"
            )}
          >
            全部消息
          </button>
          <button
            onClick={() => setActiveTab("flash")}
            className={cn(
              "flex items-center gap-2 border-b-2 px-4 py-3 text-sm font-medium transition-colors",
              activeTab === "flash"
                ? "border-primary-500 text-primary-600 dark:text-primary-400"
                : "border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300"
            )}
          >
            实时快讯
            <span className="rounded-full bg-rise-100 px-2 py-0.5 text-xs text-rise-600 dark:bg-rise-900/30 dark:text-rise-400">
              {flashNews.length}
            </span>
          </button>
        </div>

        {activeTab === "all" && (
          <NewsFilterBar
            sources={allSources}
            tags={allTags}
            selectedSource={selectedSource}
            selectedImportance={selectedImportance}
            selectedTag={selectedTag}
            onSourceChange={handleSourceChange}
            onImportanceChange={handleImportanceChange}
            onTagChange={handleTagChange}
            onRefresh={handleRefresh}
            isRefreshing={refreshing}
            isMobile={isMobile}
          />
        )}

        {loading ? (
          <NewsSkeleton count={isMobile ? 3 : 5} />
        ) : (
          <InfiniteScroll
            dataLength={displayNews.length}
            next={activeTab === "all" ? loadMore : () => {}}
            hasMore={activeTab === "all" ? hasMore : false}
            loader={<NewsSkeleton count={2} />}
            scrollThreshold={0.9}
            className="space-y-4"
          >
            {displayNews.map((item) => (
              <NewsCard key={item.id} news={item} isMobile={isMobile} />
            ))}
          </InfiniteScroll>
        )}

        {!loading && displayNews.length === 0 && (
          <div className="flex flex-col items-center justify-center py-16 text-gray-500 dark:text-gray-400">
            <Inbox className="mb-4 h-16 w-16 text-gray-300 dark:text-gray-600" />
            <p className="text-lg font-medium">暂无消息</p>
            <p className="mt-1 text-sm">当前筛选条件下没有找到相关消息</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default function HomePage() {
  return (
    <Suspense fallback={<NewsSkeleton count={5} />}>
      <HomeContent />
    </Suspense>
  );
}
