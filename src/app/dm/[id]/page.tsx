"use client";

import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  Clock,
  AlertTriangle,
  Share2,
  Bookmark,
  BookmarkCheck,
  Bell,
  BellOff,
  Inbox,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { formatFullTime } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { getDmById, getStockDmList } from "@/mock/dm";
import { useGlobal } from "@/components/global-provider";
import type { DmInteractionItem } from "@/types";
import { useState, useEffect } from "react";

export default function DmDetailPage() {
  const params = useParams();
  const router = useRouter();
  const { subscribe, collect } = useGlobal();

  const [dm, setDm] = useState<DmInteractionItem | null>(null);
  const [relatedDm, setRelatedDm] = useState<DmInteractionItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCopyTip, setShowCopyTip] = useState(false);

  useEffect(() => {
    const loadDm = async () => {
      setLoading(true);
      const dmData = await getDmById(params.id as string);
      if (dmData) {
        setDm(dmData);
        const stockDm = await getStockDmList(dmData.stock.code);
        setRelatedDm(stockDm.filter((d) => d.id !== dmData.id).slice(0, 5));
      }
      setLoading(false);
    };
    loadDm();
  }, [params.id]);

  const handleCopyLink = () => {
    navigator.clipboard.writeText(window.location.href);
    setShowCopyTip(true);
    setTimeout(() => setShowCopyTip(false), 2000);
  };

  const handleCollect = () => {
    if (dm) {
      collect.toggleCollect(dm.id, "dm");
    }
  };

  const handleSubscribe = () => {
    if (dm) {
      subscribe.toggleSubscribe("dm", dm.stock.code, dm.stock.name);
    }
  };

  if (loading) {
    return (
      <div className="mx-auto max-w-4xl p-4 lg:p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-8 w-1/2 rounded bg-gray-200 dark:bg-gray-700" />
          <div className="h-32 w-full rounded bg-gray-200 dark:bg-gray-700" />
          <div className="h-32 w-full rounded bg-gray-200 dark:bg-gray-700" />
        </div>
      </div>
    );
  }

  if (!dm) {
    return (
      <div className="mx-auto max-w-4xl p-4 lg:p-6">
        <div className="flex flex-col items-center justify-center py-12 text-gray-500 dark:text-gray-400">
          <Inbox className="mb-4 h-12 w-12" />
          <p>问答不存在或已被删除</p>
          <Button
            variant="outline"
            size="sm"
            className="mt-4"
            onClick={() => router.push("/dm-interaction")}
          >
            返回列表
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
              <Link
                href={`/dm-interaction?stock=${dm.stock.code}`}
                className="flex items-center gap-2 rounded-lg bg-gray-100 px-3 py-1.5 text-sm font-medium text-gray-900 transition-colors hover:bg-gray-200 dark:bg-gray-800 dark:text-gray-100 dark:hover:bg-gray-700"
              >
                <span className="font-mono text-rise-500">{dm.stock.code}</span>
                <span>{dm.stock.name}</span>
              </Link>

              {dm.isHighPriority && (
                <span className="flex items-center gap-1 rounded-full bg-rise-500 px-2 py-0.5 text-xs font-medium text-white">
                  <AlertTriangle className="h-3 w-3" />
                  重点
                </span>
              )}
            </div>

            <div className="flex flex-wrap items-center gap-4 text-xs text-gray-500 dark:text-gray-400">
              <span className="flex items-center gap-1">
                <Clock className="h-3.5 w-3.5" />
                提问: {formatFullTime(dm.questionTime)}
              </span>
              <span className="flex items-center gap-1">
                <Clock className="h-3.5 w-3.5" />
                回复: {formatFullTime(dm.answerTime)}
              </span>
            </div>
          </header>

          <div className="space-y-4 py-6">
            <div className="rounded-lg bg-primary-50 p-4 dark:bg-primary-900/20">
              <div className="mb-2 flex items-center gap-2">
                <span className="flex h-5 w-5 items-center justify-center rounded bg-primary-100 text-[10px] font-bold text-primary-600 dark:bg-primary-900/50 dark:text-primary-400">
                  问
                </span>
                <span className="text-xs font-medium text-gray-700 dark:text-gray-300">
                  投资者提问
                </span>
              </div>
              <p className="text-sm text-gray-700 dark:text-gray-300">{dm.question}</p>
            </div>

            <div className="rounded-lg bg-gray-50 p-4 dark:bg-gray-800">
              <div className="mb-2 flex items-center gap-2">
                <span className="flex h-5 w-5 items-center justify-center rounded bg-primary-100 text-[10px] font-bold text-primary-600 dark:bg-primary-900/50 dark:text-primary-400">
                  答
                </span>
                <span className="text-xs font-medium text-gray-700 dark:text-gray-300">
                  董秘回复
                </span>
              </div>
              <div className="max-w-none">
                {dm.answer.split("\n\n").map((paragraph, index) => (
                  <p key={index} className="mb-3 text-sm text-gray-700 dark:text-gray-300">
                    {paragraph}
                  </p>
                ))}
              </div>
            </div>
          </div>

          {dm.sensitiveTags.length > 0 && (
            <div className="border-t border-gray-100 py-4 dark:border-gray-800">
              <h3 className="mb-2 text-xs font-semibold text-gray-900 dark:text-gray-100">
                敏感标签
              </h3>
              <div className="flex flex-wrap gap-1.5">
                {dm.sensitiveTags.map((tag) => (
                  <span
                    key={tag}
                    className="rounded-full bg-warning-50 px-2 py-0.5 text-xs font-medium text-warning-600 dark:bg-warning-900/20 dark:text-warning-400"
                  >
                    {tag}
                  </span>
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
                {collect.isCollected(dm.id) ? (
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
                {subscribe.isSubscribed("dm", dm.stock.code) ? (
                  <>
                    <BellOff className="h-4 w-4" />
                    已订阅
                  </>
                ) : (
                  <>
                    <Bell className="h-4 w-4" />
                    订阅
                  </>
                )}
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
          </div>
        </article>

        {relatedDm.length > 0 && (
          <div className="mt-6">
            <h3 className="mb-4 text-base font-semibold text-gray-900 dark:text-gray-100">
              该股票其他问答
            </h3>
            <div className="space-y-3">
              {relatedDm.map((item) => (
                <Link
                  key={item.id}
                  href={`/dm/${item.id}`}
                  className="block rounded-lg border border-gray-200 bg-white p-4 transition-colors hover:border-gray-300 dark:border-gray-800 dark:bg-gray-900 dark:hover:border-gray-700"
                >
                  <div className="mb-2 flex items-center gap-2">
                    <span className="text-xs text-gray-400 dark:text-gray-500">
                      {formatFullTime(item.answerTime)}
                    </span>
                    {item.isHighPriority && (
                      <span className="rounded-full bg-rise-500 px-1.5 py-0.5 text-[10px] font-medium text-white">
                        重点
                      </span>
                    )}
                  </div>
                  <h4 className="line-clamp-2 text-sm font-medium text-gray-900 dark:text-gray-100">
                    {item.question}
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
