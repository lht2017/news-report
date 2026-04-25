"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  ChevronLeft,
  ChevronRight,
  Flame,
  TrendingUp,
  Cpu,
  Zap,
  Building2,
  Radio,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { TAG_CATEGORIES, SOURCE_PLATFORMS } from "@/config";

interface SidebarProps {
  isCollapsed: boolean;
  onToggle: () => void;
}

const categoryIcons: Record<string, React.ComponentType<{ className?: string }>> = {
  hot: Flame,
  finance: TrendingUp,
  tech: Cpu,
  energy: Zap,
};

export function Sidebar({ isCollapsed, onToggle }: SidebarProps) {
  const pathname = usePathname();
  const [expandedCategories, setExpandedCategories] = useState<string[]>(["hot"]);

  const toggleCategory = (categoryId: string) => {
    setExpandedCategories((prev) =>
      prev.includes(categoryId)
        ? prev.filter((id) => id !== categoryId)
        : [...prev, categoryId]
    );
  };

  return (
    <aside
      className={cn(
        "fixed left-0 top-16 z-30 hidden h-[calc(100vh-64px)] border-r border-gray-200 bg-white transition-all duration-300 dark:border-gray-800 dark:bg-gray-900 lg:block",
        isCollapsed ? "w-16" : "w-60"
      )}
    >
      <div className="flex h-full flex-col">
        <div className="flex items-center justify-end border-b border-gray-200 p-2 dark:border-gray-800">
          <Button
            variant="ghost"
            size="icon"
            className="h-8 w-8"
            onClick={onToggle}
          >
            {isCollapsed ? (
              <ChevronRight className="h-4 w-4" />
            ) : (
              <ChevronLeft className="h-4 w-4" />
            )}
          </Button>
        </div>

        <div className="flex-1 overflow-y-auto py-4">
          <div className="space-y-1 px-2">
            {!isCollapsed && (
              <div className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-gray-400 dark:text-gray-500">
                题材分类
              </div>
            )}

            {TAG_CATEGORIES.map((category) => {
              const Icon = categoryIcons[category.id] || Building2;
              const isExpanded = expandedCategories.includes(category.id);

              return (
                <div key={category.id}>
                  <button
                    onClick={() => toggleCategory(category.id)}
                    className={cn(
                      "flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-sm transition-colors",
                      isCollapsed ? "justify-center" : ""
                    )}
                  >
                    <Icon className="h-4 w-4 flex-shrink-0 text-gray-500 dark:text-gray-400" />
                    {!isCollapsed && (
                      <>
                        <span className="flex-1 font-medium text-gray-700 dark:text-gray-300">
                          {category.name}
                        </span>
                        <ChevronRight
                          className={cn(
                            "h-4 w-4 text-gray-400 transition-transform duration-200",
                            isExpanded ? "rotate-90" : ""
                          )}
                        />
                      </>
                    )}
                  </button>

                  {!isCollapsed && isExpanded && (
                    <div className="ml-4 mt-1 space-y-1 border-l border-gray-200 pl-4 dark:border-gray-700">
                      {category.children.map((tag) => (
                        <Link
                          key={tag.id}
                          href={`/?tag=${tag.id}`}
                          className={cn(
                            "flex items-center justify-between rounded-lg px-3 py-1.5 text-sm transition-colors",
                            pathname.includes(`tag=${tag.id}`)
                              ? "bg-primary-50 text-primary-600 dark:bg-primary-900/20 dark:text-primary-400"
                              : "text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800"
                          )}
                        >
                          <span>{tag.name}</span>
                          {tag.count && (
                            <span className="text-xs text-gray-400 dark:text-gray-500">
                              {tag.count}
                            </span>
                          )}
                        </Link>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {!isCollapsed && (
            <div className="mt-6 border-t border-gray-200 px-2 pt-4 dark:border-gray-800">
              <div className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-gray-400 dark:text-gray-500">
                数据源平台
              </div>
              <div className="space-y-1">
                {SOURCE_PLATFORMS.map((platform) => (
                  <Link
                    key={platform.id}
                    href={`/?source=${platform.id}`}
                    className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm text-gray-600 transition-colors hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800"
                  >
                    <img
                      src={platform.logo}
                      alt={platform.name}
                      className="h-5 w-5 rounded"
                    />
                    <span>{platform.name}</span>
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>

        {!isCollapsed && (
          <div className="border-t border-gray-200 p-4 dark:border-gray-800">
            <div className="flex items-center gap-2 rounded-lg bg-primary-50 p-3 dark:bg-primary-900/20">
              <Radio className="h-5 w-5 text-primary-500" />
              <div className="flex-1">
                <div className="text-xs font-medium text-gray-900 dark:text-gray-100">
                  实时监控中
                </div>
                <div className="text-xs text-gray-500 dark:text-gray-400">
                  已连接 5 个数据源
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </aside>
  );
}
