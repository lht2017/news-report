import type { NewsItem } from "@/types";
import {
  getNewsList as mockGetNewsList,
  getFlashNews as mockGetFlashNews,
  getNewsById as mockGetNewsById,
  refreshNews as mockRefreshNews,
} from "../../../mock/news";

export interface NewsListParams {
  page?: number;
  pageSize?: number;
  tag?: string;
  source?: string;
  importance?: string;
}

export interface NewsListResult {
  list: NewsItem[];
  total: number;
  hasMore: boolean;
}

const USE_MOCK = true;

export async function fetchNewsList(params: NewsListParams): Promise<NewsListResult> {
  if (USE_MOCK) {
    return mockGetNewsList(params);
  }
  
  const queryParams = new URLSearchParams();
  if (params.page) queryParams.set("page", params.page.toString());
  if (params.pageSize) queryParams.set("pageSize", params.pageSize.toString());
  if (params.tag) queryParams.set("tag", params.tag);
  if (params.source) queryParams.set("source", params.source);
  if (params.importance) queryParams.set("importance", params.importance);
  
  const response = await fetch(`/api/news?${queryParams.toString()}`);
  if (!response.ok) {
    throw new Error("Failed to fetch news list");
  }
  return response.json();
}

export async function fetchFlashNews(count: number = 10): Promise<NewsItem[]> {
  if (USE_MOCK) {
    return mockGetFlashNews(count);
  }
  
  const response = await fetch(`/api/news/flash?count=${count}`);
  if (!response.ok) {
    throw new Error("Failed to fetch flash news");
  }
  return response.json();
}

export async function fetchNewsById(id: string): Promise<NewsItem | null> {
  if (USE_MOCK) {
    return mockGetNewsById(id);
  }
  
  const response = await fetch(`/api/news/${id}`);
  if (!response.ok) {
    if (response.status === 404) return null;
    throw new Error("Failed to fetch news detail");
  }
  return response.json();
}

export async function fetchRefreshNews(): Promise<NewsItem[]> {
  if (USE_MOCK) {
    return mockRefreshNews();
  }
  
  const response = await fetch("/api/news/refresh", { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to refresh news");
  }
  return response.json();
}
