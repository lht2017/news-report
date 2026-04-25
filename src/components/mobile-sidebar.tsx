"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { ChevronRight, X } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { TAG_CATEGORIES, SOURCE_PLATFORMS } from "@/config";
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet";

interface MobileSidebarProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function MobileSidebar({ open, onOpenChange }: MobileSidebarProps) {
  const [expandedCategories, setExpandedCategories] = useState<string[]>(["hot"]);

  const toggleCategory = (categoryId: string) => {
    setExpandedCategories((prev) =>
      prev.includes(categoryId)
        ? prev.filter((id) => id !== categoryId)
        : [...prev, categoryId]
    );
  };

  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent side="left" className="w-[280px] p-0">
        <SheetHeader className="border-b border-gray-200 p-4 dark:border-gray-800">
          <SheetTitle className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-500">
              <span className="text-sm font-bold text-white">财</span>
            </div>
            <span>财经快讯</span>
          </SheetTitle>
        </SheetHeader>

        <div className="h-[calc(100vh-120px)] overflow-y-auto py-4">
          <div className="space-y-1 px-3">
            <div className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-gray-400 dark:text-gray-500">
              题材分类
            </div>

            {TAG_CATEGORIES.map((category) => {
              const isExpanded = expandedCategories.includes(category.id);

              return (
                <div key={category.id}>
                  <button
                    onClick={() => toggleCategory(category.id)}
                    className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-sm transition-colors hover:bg-gray-100 dark:hover:bg-gray-800"
                  >
                    <span className="flex-1 font-medium text-gray-700 dark:text-gray-300">
                      {category.name}
                    </span>
                    <ChevronRight
                      className={cn(
                        "h-4 w-4 text-gray-400 transition-transform duration-200",
                        isExpanded ? "rotate-90" : ""
                      )}
                    />
                  </button>

                  {isExpanded && (
                    <div className="ml-4 mt-1 space-y-1 border-l border-gray-200 pl-4 dark:border-gray-700">
                      {category.children.map((tag) => (
                        <Link
                          key={tag.id}
                          href={`/?tag=${tag.id}`}
                          onClick={() => onOpenChange(false)}
                          className="flex items-center justify-between rounded-lg px-3 py-1.5 text-sm text-gray-600 transition-colors hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800"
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

          <div className="mt-6 border-t border-gray-200 px-3 pt-4 dark:border-gray-800">
            <div className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-gray-400 dark:text-gray-500">
              数据源平台
            </div>
            <div className="space-y-1">
              {SOURCE_PLATFORMS.map((platform) => (
                <Link
                  key={platform.id}
                  href={`/?source=${platform.id}`}
                  onClick={() => onOpenChange(false)}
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
        </div>
      </SheetContent>
    </Sheet>
  );
}
