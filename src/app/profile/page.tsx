"use client";

import { useState } from "react";
import Link from "next/link";
import {
  User,
  Settings,
  Bell,
  Moon,
  Sun,
  ChevronRight,
  LogOut,
  HelpCircle,
  Shield,
  Smartphone,
  Bookmark,
  Tag,
  TrendingUp,
  MessageCircle,
  Clock,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/theme-toggle";
import { useGlobal } from "@/components/global-provider";

interface MenuItem {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  description?: string;
  href?: string;
  action?: () => void;
  rightElement?: React.ReactNode;
}

export default function ProfilePage() {
  const { subscribe, collect, pushSettings, setPushSettings } = useGlobal();

  const tagCount = subscribe.subscribes.filter((s) => s.type === "tag").length;
  const stockCount = subscribe.subscribes.filter((s) => s.type === "stock").length;
  const dmCount = subscribe.subscribes.filter((s) => s.type === "dm").length;
  const newsCollectCount = collect.collects.filter((c) => c.type === "news").length;
  const dmCollectCount = collect.collects.filter((c) => c.type === "dm").length;

  const menuSections: { title: string; items: MenuItem[] }[] = [
    {
      title: "账户设置",
      items: [
        {
          icon: User,
          label: "个人资料",
          description: "修改头像、昵称等信息",
          href: "/profile/edit",
          rightElement: <ChevronRight className="h-4 w-4 text-gray-400" />,
        },
        {
          icon: Shield,
          label: "账号安全",
          description: "密码、绑定手机等",
          href: "/profile/security",
          rightElement: <ChevronRight className="h-4 w-4 text-gray-400" />,
        },
      ],
    },
    {
      title: "偏好设置",
      items: [
        {
          icon: Bell,
          label: "消息推送",
          description: pushSettings.enabled ? `已开启 (${pushSettings.timeStart}-${pushSettings.timeEnd})` : "已关闭",
          rightElement: (
            <button
              onClick={() => setPushSettings({ ...pushSettings, enabled: !pushSettings.enabled })}
              className={cn(
                "relative h-6 w-11 rounded-full transition-colors",
                pushSettings.enabled ? "bg-primary-500" : "bg-gray-200 dark:bg-gray-700"
              )}
            >
              <span
                className={cn(
                  "absolute top-1 h-4 w-4 rounded-full bg-white transition-transform",
                  pushSettings.enabled ? "left-6" : "left-1"
                )}
              />
            </button>
          ),
        },
        {
          icon: Clock,
          label: "推送时段",
          description: `${pushSettings.timeStart} - ${pushSettings.timeEnd}`,
          rightElement: <ChevronRight className="h-4 w-4 text-gray-400" />,
        },
        {
          icon: Smartphone,
          label: "显示设置",
          description: "字体大小、列表样式等",
          href: "/profile/display",
          rightElement: <ChevronRight className="h-4 w-4 text-gray-400" />,
        },
      ],
    },
    {
      title: "其他",
      items: [
        {
          icon: HelpCircle,
          label: "帮助与反馈",
          href: "/profile/help",
          rightElement: <ChevronRight className="h-4 w-4 text-gray-400" />,
        },
        {
          icon: Settings,
          label: "关于我们",
          href: "/profile/about",
          rightElement: <ChevronRight className="h-4 w-4 text-gray-400" />,
        },
      ],
    },
  ];

  return (
    <div className="p-4 lg:p-6">
      <div className="mx-auto max-w-2xl">
        <div className="mb-6">
          <h1 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">
            个人中心
          </h1>
        </div>

        <div className="mb-6 rounded-xl border border-gray-200 bg-white p-6 dark:border-gray-800 dark:bg-gray-900">
          <div className="flex items-center gap-4">
            <img
              src="https://placehold.co/80x80/165DFF/FFFFFF?text=U"
              alt="用户头像"
              className="h-16 w-16 rounded-full lg:h-20 lg:w-20"
            />
            <div className="flex-1">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                投资者用户
              </h2>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                user@example.com
              </p>
              <p className="mt-1 text-xs text-gray-400 dark:text-gray-500">
                注册时间: 2024-01-01
              </p>
            </div>
            <Button variant="outline" size="sm">
              编辑资料
            </Button>
          </div>
        </div>

        <div className="mb-6 grid grid-cols-2 gap-4 sm:grid-cols-5">
          <Link
            href="/subscribe"
            className="flex flex-col items-center rounded-xl border border-gray-200 bg-white p-4 transition-colors hover:bg-gray-50 dark:border-gray-800 dark:bg-gray-900 dark:hover:bg-gray-800"
          >
            <Tag className="mb-2 h-6 w-6 text-primary-500" />
            <span className="text-2xl font-bold text-gray-900 dark:text-gray-100">{tagCount}</span>
            <span className="text-xs text-gray-500 dark:text-gray-400">题材订阅</span>
          </Link>
          <Link
            href="/subscribe"
            className="flex flex-col items-center rounded-xl border border-gray-200 bg-white p-4 transition-colors hover:bg-gray-50 dark:border-gray-800 dark:bg-gray-900 dark:hover:bg-gray-800"
          >
            <TrendingUp className="mb-2 h-6 w-6 text-rise-500" />
            <span className="text-2xl font-bold text-gray-900 dark:text-gray-100">{stockCount}</span>
            <span className="text-xs text-gray-500 dark:text-gray-400">股票订阅</span>
          </Link>
          <Link
            href="/subscribe"
            className="flex flex-col items-center rounded-xl border border-gray-200 bg-white p-4 transition-colors hover:bg-gray-50 dark:border-gray-800 dark:bg-gray-900 dark:hover:bg-gray-800"
          >
            <MessageCircle className="mb-2 h-6 w-6 text-warning-500" />
            <span className="text-2xl font-bold text-gray-900 dark:text-gray-100">{dmCount}</span>
            <span className="text-xs text-gray-500 dark:text-gray-400">董秘订阅</span>
          </Link>
          <Link
            href="/profile/collections?type=news"
            className="flex flex-col items-center rounded-xl border border-gray-200 bg-white p-4 transition-colors hover:bg-gray-50 dark:border-gray-800 dark:bg-gray-900 dark:hover:bg-gray-800"
          >
            <Bookmark className="mb-2 h-6 w-6 text-info-500" />
            <span className="text-2xl font-bold text-gray-900 dark:text-gray-100">{newsCollectCount}</span>
            <span className="text-xs text-gray-500 dark:text-gray-400">新闻收藏</span>
          </Link>
          <Link
            href="/profile/collections?type=dm"
            className="flex flex-col items-center rounded-xl border border-gray-200 bg-white p-4 transition-colors hover:bg-gray-50 dark:border-gray-800 dark:bg-gray-900 dark:hover:bg-gray-800"
          >
            <Bookmark className="mb-2 h-6 w-6 text-success-500" />
            <span className="text-2xl font-bold text-gray-900 dark:text-gray-100">{dmCollectCount}</span>
            <span className="text-xs text-gray-500 dark:text-gray-400">问答收藏</span>
          </Link>
        </div>

        <div className="space-y-6">
          {menuSections.map((section) => (
            <div
              key={section.title}
              className="rounded-xl border border-gray-200 bg-white overflow-hidden dark:border-gray-800 dark:bg-gray-900"
            >
              <div className="border-b border-gray-100 px-4 py-3 dark:border-gray-800">
                <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400">
                  {section.title}
                </h3>
              </div>
              <div className="divide-y divide-gray-100 dark:divide-gray-800">
                {section.items.map((item, index) => {
                  const Icon = item.icon;
                  const content = (
                    <div className="flex items-center gap-4 px-4 py-4 transition-colors hover:bg-gray-50 dark:hover:bg-gray-800/50">
                      <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-gray-100 dark:bg-gray-800">
                        <Icon className="h-5 w-5 text-gray-600 dark:text-gray-400" />
                      </div>
                      <div className="flex-1">
                        <div className="font-medium text-gray-900 dark:text-gray-100">
                          {item.label}
                        </div>
                        {item.description && (
                          <div className="text-sm text-gray-500 dark:text-gray-400">
                            {item.description}
                          </div>
                        )}
                      </div>
                      {item.rightElement}
                    </div>
                  );

                  if (item.href) {
                    return (
                      <Link key={index} href={item.href}>
                        {content}
                      </Link>
                    );
                  }

                  return <div key={index}>{content}</div>;
                })}
              </div>
            </div>
          ))}
        </div>

        <div className="mt-6 rounded-xl border border-gray-200 bg-white p-4 dark:border-gray-800 dark:bg-gray-900">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Sun className="h-5 w-5 text-gray-400" />
              <span className="font-medium text-gray-900 dark:text-gray-100">
                主题模式
              </span>
            </div>
            <ThemeToggle />
          </div>
        </div>

        <div className="mt-6">
          <Button
            variant="outline"
            className="w-full gap-2 text-rise-500 hover:bg-rise-50 hover:text-rise-600 dark:hover:bg-rise-900/20"
          >
            <LogOut className="h-4 w-4" />
            退出登录
          </Button>
        </div>

        <div className="mt-8 text-center text-xs text-gray-400 dark:text-gray-500">
          <p>财经快讯 v1.0.0</p>
          <p className="mt-1">© 2024 财经快讯. All rights reserved.</p>
        </div>
      </div>
    </div>
  );
}
