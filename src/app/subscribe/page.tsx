"use client";

import { useState } from "react";
import Link from "next/link";
import {
  Plus,
  Trash2,
  Bell,
  Bookmark,
  Tag,
  TrendingUp,
  MessageCircle,
  Search,
  X,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { useGlobal } from "@/components/global-provider";
import type { SubscribeItem } from "@/types";

const typeConfig = {
  tag: {
    label: "题材",
    icon: Tag,
    color: "text-primary-500",
    bgColor: "bg-primary-50 dark:bg-primary-900/20",
  },
  stock: {
    label: "股票",
    icon: TrendingUp,
    color: "text-rise-500",
    bgColor: "bg-rise-50 dark:bg-rise-900/20",
  },
  dm: {
    label: "董秘问答",
    icon: MessageCircle,
    color: "text-warning-500",
    bgColor: "bg-warning-50 dark:bg-warning-900/20",
  },
};

const popularTags = [
  { id: "tag-ai", name: "人工智能" },
  { id: "tag-chip", name: "半导体" },
  { id: "tag-ev", name: "新能源汽车" },
  { id: "tag-solar", name: "光伏" },
  { id: "tag-space", name: "商业航天" },
  { id: "tag-cpo", name: "CPO" },
  { id: "tag-medical", name: "医药" },
  { id: "tag-fintech", name: "金融科技" },
];

const popularStocks = [
  { id: "002594", name: "比亚迪" },
  { id: "300750", name: "宁德时代" },
  { id: "600519", name: "贵州茅台" },
  { id: "000858", name: "五粮液" },
  { id: "688981", name: "中芯国际" },
  { id: "002475", name: "立讯精密" },
];

export default function SubscribePage() {
  const { subscribe } = useGlobal();
  const [activeFilter, setActiveFilter] = useState<"all" | "tag" | "stock" | "dm">("all");
  const [searchValue, setSearchValue] = useState("");
  const [showAddModal, setShowAddModal] = useState(false);
  const [addType, setAddType] = useState<"tag" | "stock">("tag");
  const [addSearchValue, setAddSearchValue] = useState("");

  const filteredSubscriptions = subscribe.subscribes.filter((sub) => {
    if (activeFilter !== "all" && sub.type !== activeFilter) return false;
    if (searchValue && !sub.targetName.toLowerCase().includes(searchValue.toLowerCase())) return false;
    return true;
  });

  const handleDelete = (type: SubscribeItem["type"], targetId: string) => {
    subscribe.removeSubscribe(type, targetId);
  };

  const handleAddSubscribe = (type: "tag" | "stock", id: string, name: string) => {
    subscribe.addSubscribe(type, id, name);
    setShowAddModal(false);
    setAddSearchValue("");
  };

  const groupedSubscriptions = {
    tag: filteredSubscriptions.filter((s) => s.type === "tag"),
    stock: filteredSubscriptions.filter((s) => s.type === "stock"),
    dm: filteredSubscriptions.filter((s) => s.type === "dm"),
  };

  const filteredPopularItems = addType === "tag"
    ? popularTags.filter((item) =>
        !subscribe.isSubscribed("tag", item.id) &&
        item.name.includes(addSearchValue)
      )
    : popularStocks.filter((item) =>
        !subscribe.isSubscribed("stock", item.id) &&
        (item.name.includes(addSearchValue) || item.id.includes(addSearchValue))
      );

  return (
    <div className="p-4 lg:p-6">
      <div className="mb-6 flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">
              订阅管理
            </h1>
            <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
              管理您的题材、股票和董秘问答订阅
            </p>
          </div>
          <Button className="gap-2" onClick={() => setShowAddModal(true)}>
            <Plus className="h-4 w-4" />
            添加订阅
          </Button>
        </div>

        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="搜索订阅..."
              value={searchValue}
              onChange={(e) => setSearchValue(e.target.value)}
              className="h-10 w-full rounded-lg border border-gray-200 bg-white pl-10 pr-4 text-sm text-gray-900 placeholder:text-gray-400 focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-100 dark:placeholder:text-gray-500"
            />
          </div>

          <div className="flex items-center gap-2">
            {(["all", "tag", "stock", "dm"] as const).map((filter) => (
              <Button
                key={filter}
                variant={activeFilter === filter ? "default" : "outline"}
                size="sm"
                onClick={() => setActiveFilter(filter)}
              >
                {filter === "all" ? "全部" : typeConfig[filter].label}
              </Button>
            ))}
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {(Object.keys(groupedSubscriptions) as Array<keyof typeof groupedSubscriptions>).map(
          (type) => {
            const config = typeConfig[type];
            const items = groupedSubscriptions[type];
            const Icon = config.icon;

            if (activeFilter !== "all" && activeFilter !== type) return null;

            return (
              <div
                key={type}
                className="rounded-xl border border-gray-200 bg-white p-4 dark:border-gray-800 dark:bg-gray-900"
              >
                <div className="mb-4 flex items-center gap-2">
                  <div className={cn("rounded-lg p-2", config.bgColor)}>
                    <Icon className={cn("h-5 w-5", config.color)} />
                  </div>
                  <h2 className="font-semibold text-gray-900 dark:text-gray-100">
                    {config.label}订阅
                  </h2>
                  <span className="ml-auto rounded-full bg-gray-100 px-2 py-0.5 text-xs text-gray-600 dark:bg-gray-800 dark:text-gray-400">
                    {items.length}
                  </span>
                </div>

                <div className="space-y-2">
                  {items.map((item) => (
                    <div
                      key={item.id}
                      className="flex items-center justify-between rounded-lg border border-gray-100 bg-gray-50 p-3 transition-colors hover:bg-gray-100 dark:border-gray-800 dark:bg-gray-800/50 dark:hover:bg-gray-800"
                    >
                      <div className="flex items-center gap-2">
                        <Bookmark className="h-4 w-4 text-gray-400" />
                        <span className="text-sm font-medium text-gray-900 dark:text-gray-100">
                          {item.targetName}
                        </span>
                        {item.type === "stock" && (
                          <span className="text-xs text-gray-400">
                            {item.targetId}
                          </span>
                        )}
                      </div>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8 text-gray-400 hover:text-rise-500"
                        onClick={() => handleDelete(item.type, item.targetId)}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  ))}

                  {items.length === 0 && (
                    <div className="py-8 text-center text-sm text-gray-400 dark:text-gray-500">
                      暂无订阅
                    </div>
                  )}
                </div>
              </div>
            );
          }
        )}
      </div>

      {filteredSubscriptions.length === 0 && subscribe.subscribes.length === 0 && (
        <div className="flex flex-col items-center justify-center py-12 text-gray-500 dark:text-gray-400">
          <Bell className="mb-4 h-12 w-12 text-gray-300 dark:text-gray-600" />
          <p>暂无订阅内容</p>
          <Button
            variant="outline"
            size="sm"
            className="mt-4 gap-2"
            onClick={() => setShowAddModal(true)}
          >
            <Plus className="h-4 w-4" />
            添加订阅
          </Button>
        </div>
      )}

      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-md rounded-xl bg-white p-6 dark:bg-gray-900">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                添加订阅
              </h3>
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8"
                onClick={() => setShowAddModal(false)}
              >
                <X className="h-4 w-4" />
              </Button>
            </div>

            <div className="mb-4 flex gap-2">
              <Button
                variant={addType === "tag" ? "default" : "outline"}
                size="sm"
                onClick={() => setAddType("tag")}
                className="flex-1"
              >
                <Tag className="mr-2 h-4 w-4" />
                题材
              </Button>
              <Button
                variant={addType === "stock" ? "default" : "outline"}
                size="sm"
                onClick={() => setAddType("stock")}
                className="flex-1"
              >
                <TrendingUp className="mr-2 h-4 w-4" />
                股票
              </Button>
            </div>

            <div className="relative mb-4">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
              <input
                type="text"
                placeholder={`搜索${addType === "tag" ? "题材" : "股票"}...`}
                value={addSearchValue}
                onChange={(e) => setAddSearchValue(e.target.value)}
                className="h-10 w-full rounded-lg border border-gray-200 bg-white pl-10 pr-4 text-sm text-gray-900 placeholder:text-gray-400 focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-100 dark:placeholder:text-gray-500"
              />
            </div>

            <div className="max-h-60 space-y-2 overflow-y-auto">
              {filteredPopularItems.map((item) => (
                <button
                  key={item.id}
                  onClick={() => handleAddSubscribe(addType, item.id, item.name)}
                  className="flex w-full items-center justify-between rounded-lg border border-gray-100 bg-gray-50 p-3 text-left transition-colors hover:bg-gray-100 dark:border-gray-800 dark:bg-gray-800/50 dark:hover:bg-gray-800"
                >
                  <span className="text-sm font-medium text-gray-900 dark:text-gray-100">
                    {item.name}
                  </span>
                  {addType === "stock" && (
                    <span className="text-xs text-gray-400">{item.id}</span>
                  )}
                </button>
              ))}
              {filteredPopularItems.length === 0 && (
                <div className="py-4 text-center text-sm text-gray-400">
                  {addSearchValue ? "未找到匹配项" : "暂无可添加项"}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
