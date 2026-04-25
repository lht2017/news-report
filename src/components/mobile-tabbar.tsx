"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, MessageCircle, Zap, Bookmark, User } from "lucide-react";
import { cn } from "@/lib/utils";
import { MOBILE_TAB_ITEMS } from "@/config";

const iconMap: Record<string, React.ComponentType<{ className?: string }>> = {
  Home,
  MessageCircle,
  Zap,
  Bookmark,
  User,
};

export function MobileTabbar() {
  const pathname = usePathname();

  return (
    <nav 
      className="fixed bottom-0 left-0 right-0 z-40 border-t border-gray-200 bg-white/95 backdrop-blur supports-[backdrop-filter]:bg-white/80 dark:border-gray-800 dark:bg-gray-900/95 dark:supports-[backdrop-filter]:bg-gray-900/80 lg:hidden safe-area-bottom"
      role="navigation"
      aria-label="底部导航"
    >
      <div className="flex h-14 items-center justify-around px-2">
        {MOBILE_TAB_ITEMS.map((item) => {
          const Icon = iconMap[item.icon];
          const isActive =
            item.href === "/"
              ? pathname === "/"
              : pathname.startsWith(item.href.split("?")[0]);

          return (
            <Link
              key={item.href}
              href={item.href}
              prefetch={true}
              className={cn(
                "flex flex-1 flex-col items-center justify-center gap-1 rounded-lg py-2 transition-colors touch-target",
                isActive
                  ? "text-primary-500"
                  : "text-gray-500 dark:text-gray-400"
              )}
              aria-current={isActive ? "page" : undefined}
            >
              {Icon && (
                <Icon
                  className={cn("h-5 w-5")}
                  aria-hidden="true"
                />
              )}
              <span className="text-xs font-medium">{item.label}</span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
