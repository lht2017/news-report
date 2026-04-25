"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Home,
  MessageCircle,
  Bookmark,
  Search,
  Menu,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/theme-toggle";
import { NAV_ITEMS } from "@/config";

const iconMap: Record<string, React.ComponentType<{ className?: string }>> = {
  Home,
  MessageCircle,
  Bookmark,
};

interface NavbarProps {
  onMenuClick: () => void;
  isMobile: boolean;
}

export function Navbar({ onMenuClick, isMobile }: NavbarProps) {
  const pathname = usePathname();
  const [searchValue, setSearchValue] = useState("");
  const [isSearchFocused, setIsSearchFocused] = useState(false);

  return (
    <header
      className={cn(
        "fixed top-0 left-0 right-0 z-40 border-b border-gray-200 bg-white/95 backdrop-blur supports-[backdrop-filter]:bg-white/80 dark:border-gray-800 dark:bg-gray-900/95 dark:supports-[backdrop-filter]:bg-gray-900/80 safe-area-top",
        isMobile ? "h-14" : "h-16"
      )}
    >
      <div className="flex h-full items-center justify-between px-4 lg:px-6">
        <div className="flex items-center gap-4">
          {isMobile && (
            <Button
              variant="ghost"
              size="icon"
              className="touch-target h-11 w-11"
              onClick={onMenuClick}
              aria-label="打开菜单"
            >
              <Menu className="h-5 w-5" />
            </Button>
          )}
          <Link href="/" className="flex items-center gap-2 btn-hover">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-500">
              <span className="text-sm font-bold text-white">财</span>
            </div>
            <span className="hidden text-lg font-semibold text-gray-900 dark:text-gray-100 sm:block">
              财经快讯
            </span>
          </Link>
        </div>

        {!isMobile && (
          <nav className="flex items-center gap-1" role="navigation" aria-label="主导航">
            {NAV_ITEMS.map((item) => {
              const Icon = iconMap[item.icon];
              const isActive = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  prefetch={true}
                  className={cn(
                    "flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-all duration-200",
                    isActive
                      ? "bg-primary-50 text-primary-600 dark:bg-primary-900/20 dark:text-primary-400"
                      : "text-gray-600 hover:bg-gray-100 hover:text-gray-900 dark:text-gray-400 dark:hover:bg-gray-800 dark:hover:text-gray-100"
                  )}
                  aria-current={isActive ? "page" : undefined}
                >
                  {Icon && <Icon className="h-4 w-4" aria-hidden="true" />}
                  {item.label}
                </Link>
              );
            })}
          </nav>
        )}

        <div className="flex items-center gap-2">
          <div
            className={cn(
              "relative hidden transition-all duration-200 sm:block",
              isSearchFocused ? "w-64" : "w-48"
            )}
          >
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" aria-hidden="true" />
            <input
              type="search"
              placeholder="搜索消息、股票..."
              value={searchValue}
              onChange={(e) => setSearchValue(e.target.value)}
              onFocus={() => setIsSearchFocused(true)}
              onBlur={() => setIsSearchFocused(false)}
              className="h-9 w-full rounded-lg border border-gray-200 bg-gray-50 pl-10 pr-4 text-sm text-gray-900 placeholder:text-gray-400 focus:border-primary-500 focus:bg-white focus:outline-none focus:ring-1 focus:ring-primary-500 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-100 dark:placeholder:text-gray-500 dark:focus:bg-gray-900"
              aria-label="搜索消息、股票"
            />
          </div>

          {isMobile && (
            <Button 
              variant="ghost" 
              size="icon" 
              className="touch-target h-11 w-11 sm:hidden"
              aria-label="搜索"
            >
              <Search className="h-5 w-5" />
            </Button>
          )}

          <ThemeToggle />

          {!isMobile && (
            <Button
              variant="ghost"
              size="icon"
              className="h-9 w-9 rounded-full btn-hover"
              aria-label="用户菜单"
            >
              <img
                src="https://placehold.co/36x36/165DFF/FFFFFF?text=U"
                alt="用户头像"
                className="h-9 w-9 rounded-full"
                loading="lazy"
              />
            </Button>
          )}
        </div>
      </div>
    </header>
  );
}
