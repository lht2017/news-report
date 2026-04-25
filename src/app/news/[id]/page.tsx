"use client";

import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  Clock,
  ExternalLink,
  Share2,
  Bookmark,
  BookmarkCheck,
  ChevronRight,
  Inbox,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { formatFullTime, getImportanceLabel } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { getNewsById, getNewsList } from "@/mock/news";
import { useGlobal } from "@/components/global-provider";
import { useIsMobile } from "@/hooks/use-media-query";
import type { NewsItem } from "@/types";
import { useState, useEffect } from "react";

export default function NewsDetailPage() {
  const params = useParams();
  const router = useRouter();
  const isMobile = useIsMobile();
  const { collect, subscribe } = useGlobal();
  const [news, setNews] = useState<NewsItem | null>(null);
  const [relatedNews, setRelatedNews] = useState<NewsItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCopyTip, setShowCopyTip] = useState(false);

  useEffect(() => {
    const loadNews = async () => {
      setLoading(true);
      const newsData = await getNewsById(params.id as string);
      if (newsData) {
        setNews(newsData);
        const allNews = await getNewsList({ pageSize: 50 });
        const related = allNews.list
          .filter(
            (n) =>
              n.id !== newsData.id &&
              (n.tags.some((t) => newsData.tags.includes(t)) ||
                n.relatedStocks.some((s) =>
                  newsData.relatedStocks.some((ns) => ns.code === s.code)
                ))
          )
          .slice(0, 5);
        setRelatedNews(related);
      }
      setLoading(false);
    };
    loadNews();
  }, [params.id]);

  const handleCopyLink = () => {
    navigator.clipboard.writeText(window.location.href);
    setShowCopyTip(true);
    setTimeout(() => setShowCopyTip(false), 2000);
  };

  const handleCollect = () => {
    if (news) {
      collect.toggleCollect(news.id, "news");
    }
  };

  const handleSubscribe = () => {
    if (news && news.relatedStocks.length > 0) {
      const stock = news.relatedStocks[0];
      subscribe.toggleSubscribe("stock", stock.code, stock.name);
    }
  };

  if (loading) {
    return (
      <div className="mx-auto max-w-4xl p-4 lg:p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-8 w-3/4 rounded bg-gray-200 dark:bg-gray-700" />
          <div className="h-4 w-1/2 rounded bg-gray-200 dark:bg-gray-700" />
          <div className="space-y-2">
            <div className="h-4 w-full rounded bg-gray-200 dark:bg-gray-700" />
            <div className="h-4 w-full rounded bg-gray-200 dark:bg-gray-700" />
            <div className="h-4 w-3/4 rounded bg-gray-200 dark:bg-gray-700" />
          </div>
        </div>
      </div>
    );
  }

  if (!news) {
    return (
      <div className="mx-auto max-w-4xl p-4 lg:p-6">
        <div className="flex flex-col items-center justify-center py-12 text-gray-500 dark:text-gray-400">
          <Inbox className="mb-4 h-12 w-12" />
          <p>消息不存在或已被删除</p>
          <Button
            variant="outline"
            size="sm"
            className="mt-4"
            onClick={() => router.push("/")}
          >
            返回首页
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-full">
      <div className="mx-auto max-w-4xl p-4 lg:p-6">
        <div className="mb-4 flex items-center gap-4">
          <button
            onClick={() => router.back()}
            className="flex items-center gap-1 text-sm text-gray-500 transition-colors hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
          >
            <ArrowLeft className="h-4 w-4" />
            返回
          </button>
        </div>

        <article className="rounded-xl border border-gray-200 bg-white dark:border-gray-800 dark:bg-gray-900 lg:p-6">
          <header className="border-b border-gray-100 pb-4 dark:border-gray-800">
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
                {formatFullTime(news.publishTime)}
              </span>
              {news.isFlash && (
                <span className="rounded-full bg-rise-100 px-2 py-0.5 text-xs font-medium text-rise-600 dark:bg-rise-900/30 dark:text-rise-400">
                  快讯
                </span>
              )}
              <span className="rounded-full bg-primary-50 px-2 py-0.5 text-xs font-medium text-primary-600 dark:bg-primary-900/20 dark:text-primary-400">
                {getImportanceLabel(news.importanceLevel)}
              </span>
            </div>

            <h1 className="text-lg font-semibold leading-snug text-gray-900 dark:text-gray-100 lg:text-xl">
              {news.title}
            </h1>

            <div className="mt-3 flex flex-wrap gap-2">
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
          </header>

          <div className="py-6">
            {news.content.split("\n\n").map((paragraph, index) => (
              <p
                key={index}
                className="mb-4 leading-relaxed text-gray-700 dark:text-gray-300"
              >
                {paragraph}
              </p>
            ))}
          </div>

          {news.relatedStocks.length > 0 && (
            <div className="border-t border-gray-100 py-4 dark:border-gray-800">
              <h3 className="mb-3 text-sm font-semibold text-gray-900 dark:text-gray-100">
                关联股票
              </h3>
              <div className="flex flex-wrap gap-2">
                {news.relatedStocks.map((stock) => (
                  <Link
                    key={stock.code}
                    href={`/dm-interaction?stock=${stock.code}`}
                    className="flex items-center gap-2 rounded-lg border border-gray-200 bg-gray-50 px-3 py-1.5 text-sm transition-colors hover:border-primary-300 hover:bg-primary-50 dark:border-gray-700 dark:bg-gray-800 dark:hover:border-primary-600 dark:hover:bg-primary-900/20"
                  >
                    <span className="font-mono text-rise-500">{stock.code}</span>
                    <span className="text-gray-900 dark:text-gray-100">{stock.name}</span>
                  </Link>
                ))}
              </div>
            </div>
          )}

          <div className="flex items-center justify-between border-t border-gray-100 py-4 dark:border-gray-800">
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                className="gap-2"
                onClick={handleCollect}
              >
                {collect.isCollected(news.id) ? (
                  <>
                    <BookmarkCheck className="h-4 w-4" />
                    已收藏
                  </>
                ) : (
                  <>
                    <Bookmark className="h-4 w-4" />
                    收藏
                  </>
                )}
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="gap-2"
                onClick={handleSubscribe}
              >
                {news.relatedStocks.length > 0 &&
                  subscribe.isSubscribed("stock", news.relatedStocks[0].code)
                  ? "已订阅"
                  : "订阅"}
              </Button>
              <div className="relative">
                <Button
                  variant="outline"
                  size="sm"
                  className="gap-2"
                  onClick={handleCopyLink}
                >
                  <Share2 className="h-4 w-4" />
                  分享
                </Button>
                {showCopyTip && (
                  <div className="absolute bottom-full left-1/2 mb-2 -translate-x-1/2 whitespace-nowrap rounded bg-gray-800 px-2 py-1 text-xs text-white">
                    链接已复制
                  </div>
                )}
              </div>
            </div>

            <a
              href={news.originalUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 text-sm text-primary-500 transition-colors hover:text-primary-600"
            >
              查看原文
              <ExternalLink className="h-4 w-4" />
            </a>
          </div>
        </article>

        {relatedNews.length > 0 && (
          <div className="mt-6">
            <h3 className="mb-4 text-base font-semibold text-gray-900 dark:text-gray-100">
              相关推荐
            </h3>
            <div className="space-y-3">
              {relatedNews.map((item) => (
                <Link
                  key={item.id}
                  href={`/news/${item.id}`}
                  className="block rounded-lg border border-gray-200 bg-white p-4 transition-colors hover:border-gray-300 dark:border-gray-800 dark:bg-gray-900 dark:hover:border-gray-700"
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
                  </div>
                  <h4 className="line-clamp-2 text-sm font-medium text-gray-900 dark:text-gray-100">
                    {item.title}
                  </h4>
                </Link>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
