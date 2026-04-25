"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Zap, TrendingUp, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatTime } from "@/lib/utils";
import type { NewsItem } from "@/types";

const mockFlashNews: NewsItem[] = [
  {
    id: "flash-1",
    title: "央行宣布下调存款准备金率0.5个百分点",
    content: "中国人民银行决定于2024年X月X日下调金融机构存款准备金率0.5个百分点，释放长期资金约1万亿元。",
    summary: "央行降准0.5个百分点，释放长期资金约1万亿元",
    source: "央行官网",
    sourceLogo: "https://placehold.co/20x20/165DFF/FFFFFF?text=央",
    publishTime: Date.now() - 1000 * 60 * 5,
    tags: ["降息", "货币政策"],
    relatedStocks: [
      { code: "601398", name: "工商银行", market: "SH" },
      { code: "601288", name: "农业银行", market: "SH" },
    ],
    originalUrl: "https://example.com/news/1",
    importanceLevel: 5,
    isFlash: true,
  },
  {
    id: "flash-2",
    title: "某半导体公司发布新一代AI芯片",
    content: "某半导体公司今日发布新一代AI芯片，性能提升200%，功耗降低50%。",
    summary: "某半导体公司发布新一代AI芯片，性能提升200%",
    source: "第一财经",
    sourceLogo: "https://placehold.co/20x20/00B42A/FFFFFF?text=一",
    publishTime: Date.now() - 1000 * 60 * 15,
    tags: ["半导体", "人工智能"],
    relatedStocks: [
      { code: "688981", name: "中芯国际", market: "SH" },
    ],
    originalUrl: "https://example.com/news/2",
    importanceLevel: 5,
    isFlash: true,
  },
  {
    id: "flash-3",
    title: "新能源汽车销量创历史新高",
    content: "2024年第一季度新能源汽车销量突破200万辆，同比增长45%。",
    summary: "Q1新能源汽车销量突破200万辆，同比增长45%",
    source: "东方财富",
    sourceLogo: "https://placehold.co/20x20/165DFF/FFFFFF?text=东",
    publishTime: Date.now() - 1000 * 60 * 30,
    tags: ["新能源汽车"],
    relatedStocks: [
      { code: "002594", name: "比亚迪", market: "SZ" },
    ],
    originalUrl: "https://example.com/news/3",
    importanceLevel: 5,
    isFlash: true,
  },
  {
    id: "flash-4",
    title: "某光伏企业签订百亿订单",
    content: "某光伏企业与欧洲客户签订100亿元光伏组件供货合同。",
    summary: "某光伏企业签订百亿欧洲订单",
    source: "同花顺",
    sourceLogo: "https://placehold.co/20x20/F53F3F/FFFFFF?text=同",
    publishTime: Date.now() - 1000 * 60 * 45,
    tags: ["光伏"],
    relatedStocks: [
      { code: "601012", name: "隆基绿能", market: "SH" },
    ],
    originalUrl: "https://example.com/news/4",
    importanceLevel: 5,
    isFlash: true,
  },
  {
    id: "flash-5",
    title: "美联储暗示年内可能降息",
    content: "美联储主席在最新讲话中暗示，年内可能考虑降息，市场预期升温。",
    summary: "美联储暗示年内可能降息，市场预期升温",
    source: "路透社",
    sourceLogo: "https://placehold.co/20x20/FF7D00/FFFFFF?text=路",
    publishTime: Date.now() - 1000 * 60 * 60,
    tags: ["降息", "宏观经济"],
    relatedStocks: [],
    originalUrl: "https://example.com/news/5",
    importanceLevel: 5,
    isFlash: true,
  },
];

export function FlashNewsBar() {
  const [news, setNews] = useState<NewsItem[]>(mockFlashNews);

  useEffect(() => {
    const interval = setInterval(() => {
      setNews((prev) => {
        const updated = prev.map((item) => ({
          ...item,
          publishTime: item.publishTime - 1000 * 60,
        }));
        return updated;
      });
    }, 60000);

    return () => clearInterval(interval);
  }, []);

  return (
    <aside className="fixed right-0 top-16 z-30 hidden h-[calc(100vh-64px)] w-[280px] border-l border-gray-200 bg-white xl:block dark:border-gray-800 dark:bg-gray-900">
      <div className="flex h-full flex-col">
        <div className="flex items-center gap-2 border-b border-gray-200 p-4 dark:border-gray-800">
          <Zap className="h-5 w-5 text-rise-500" />
          <span className="font-semibold text-gray-900 dark:text-gray-100">
            重大快讯
          </span>
          <span className="ml-auto rounded-full bg-rise-100 px-2 py-0.5 text-xs font-medium text-rise-600 dark:bg-rise-900/30 dark:text-rise-400">
            5星
          </span>
        </div>

        <div className="flex-1 overflow-y-auto">
          <div className="space-y-0">
            {news.map((item, index) => (
              <Link
                key={item.id}
                href={`/news/${item.id}`}
                className="block border-b border-gray-100 p-4 transition-colors last:border-b-0 hover:bg-gray-50 dark:border-gray-800 dark:hover:bg-gray-800/50"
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
                  <span className="ml-auto text-xs text-gray-400 dark:text-gray-500">
                    {formatTime(item.publishTime)}
                  </span>
                </div>
                <h4 className="mb-2 line-clamp-2 text-sm font-medium leading-snug text-gray-900 dark:text-gray-100">
                  {item.title}
                </h4>
                <div className="flex flex-wrap gap-1">
                  {item.tags.slice(0, 2).map((tag) => (
                    <span
                      key={tag}
                      className="rounded bg-primary-50 px-1.5 py-0.5 text-xs text-primary-600 dark:bg-primary-900/20 dark:text-primary-400"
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
