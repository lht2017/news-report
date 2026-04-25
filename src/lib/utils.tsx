import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatTime(timestamp: number): string {
  const date = new Date(timestamp);
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  
  if (diff < 60000) {
    return "刚刚";
  } else if (diff < 3600000) {
    return `${Math.floor(diff / 60000)}分钟前`;
  } else if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`;
  } else {
    return date.toLocaleDateString("zh-CN", {
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  }
}

export function formatFullTime(timestamp: number): string {
  const date = new Date(timestamp);
  return date.toLocaleDateString("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

export function formatTimeHHmm(timestamp: number): string {
  const date = new Date(timestamp);
  const hours = date.getHours().toString().padStart(2, "0");
  const minutes = date.getMinutes().toString().padStart(2, "0");
  const seconds = date.getSeconds().toString().padStart(2, "0");
  return `${hours}:${minutes}:${seconds}`;
}

export function formatTimeHHmmShort(timestamp: number): string {
  const date = new Date(timestamp);
  const hours = date.getHours().toString().padStart(2, "0");
  const minutes = date.getMinutes().toString().padStart(2, "0");
  return `${hours}:${minutes}`;
}

export function formatTimeWithToday(timestamp: number): string {
  const date = new Date(timestamp);
  const now = new Date();
  const isToday = date.toDateString() === now.toDateString();
  
  if (isToday) {
    return `今天 ${formatTimeHHmmShort(timestamp)}`;
  }
  
  return date.toLocaleDateString("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function getImportanceColor(level: 1 | 2 | 3 | 4 | 5): string {
  const colors: Record<1 | 2 | 3 | 4 | 5, string> = {
    1: "text-gray-500",
    2: "text-gray-600",
    3: "text-warning-500",
    4: "text-rise-500",
    5: "text-rise-600 font-semibold",
  };
  return colors[level];
}

export function getImportanceBgColor(level: 1 | 2 | 3 | 4 | 5): string {
  const colors: Record<1 | 2 | 3 | 4 | 5, string> = {
    1: "bg-gray-100 dark:bg-gray-800",
    2: "bg-gray-100 dark:bg-gray-800",
    3: "bg-warning-50 dark:bg-warning-900/20",
    4: "bg-rise-50 dark:bg-rise-900/20",
    5: "bg-rise-100 dark:bg-rise-900/30",
  };
  return colors[level];
}

export function getImportanceLabel(level: 1 | 2 | 3 | 4 | 5): string {
  const labels: Record<1 | 2 | 3 | 4 | 5, string> = {
    1: "普通",
    2: "一般",
    3: "重要",
    4: "重大",
    5: "特快",
  };
  return labels[level];
}

export function highlightKeywords(
  text: string,
  keywords: string[]
): React.ReactNode {
  if (!keywords.length) return text;

  const regex = new RegExp(`(${keywords.join("|")})`, "gi");
  const parts = text.split(regex);

  return parts.map((part, index) => {
    if (keywords.some((k) => k.toLowerCase() === part.toLowerCase())) {
      return (
        <span key={index} className="text-rise-500 font-medium">
          {part}
        </span>
      );
    }
    return part;
  });
}

const SUBSCRIBED_STOCKS_KEY = "dm_subscribed_stocks";

export function getSubscribedStocks(): string[] {
  if (typeof window === "undefined") return [];
  try {
    const stored = localStorage.getItem(SUBSCRIBED_STOCKS_KEY);
    return stored ? JSON.parse(stored) : [];
  } catch {
    return [];
  }
}

export function subscribeStock(stockCode: string): void {
  if (typeof window === "undefined") return;
  const subscribed = getSubscribedStocks();
  if (!subscribed.includes(stockCode)) {
    const updated = [...subscribed, stockCode];
    localStorage.setItem(SUBSCRIBED_STOCKS_KEY, JSON.stringify(updated));
  }
}

export function unsubscribeStock(stockCode: string): void {
  if (typeof window === "undefined") return;
  const subscribed = getSubscribedStocks();
  const updated = subscribed.filter((code) => code !== stockCode);
  localStorage.setItem(SUBSCRIBED_STOCKS_KEY, JSON.stringify(updated));
}

export function isStockSubscribed(stockCode: string): boolean {
  return getSubscribedStocks().includes(stockCode);
}

