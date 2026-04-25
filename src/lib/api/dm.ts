import type { DmInteractionItem } from "@/types";
import {
  getDmList as mockGetDmList,
  searchDmList as mockSearchDmList,
  getStockDmList as mockGetStockDmList,
  getDmById as mockGetDmById,
} from "@/mock/dm";

export interface DmListParams {
  page?: number;
  pageSize?: number;
  stockCode?: string;
  sensitiveTag?: string;
  market?: string;
  sortBy?: "latest" | "sensitive";
  subscribedOnly?: boolean;
  subscribedStocks?: string[];
}

export interface DmListResult {
  list: DmInteractionItem[];
  total: number;
  hasMore: boolean;
}

const USE_MOCK = true;

export async function fetchDmList(params: DmListParams): Promise<DmListResult> {
  if (USE_MOCK) {
    return mockGetDmList(params);
  }

  const queryParams = new URLSearchParams();
  if (params.page) queryParams.set("page", params.page.toString());
  if (params.pageSize) queryParams.set("pageSize", params.pageSize.toString());
  if (params.stockCode) queryParams.set("stockCode", params.stockCode);
  if (params.sensitiveTag) queryParams.set("sensitiveTag", params.sensitiveTag);
  if (params.market) queryParams.set("market", params.market);
  if (params.sortBy) queryParams.set("sortBy", params.sortBy);
  if (params.subscribedOnly) queryParams.set("subscribedOnly", "true");

  const response = await fetch(`/api/dm?${queryParams.toString()}`);
  if (!response.ok) {
    throw new Error("Failed to fetch dm list");
  }
  return response.json();
}

export async function searchDm(keyword: string): Promise<DmInteractionItem[]> {
  if (USE_MOCK) {
    return mockSearchDmList(keyword);
  }

  const response = await fetch(`/api/dm/search?keyword=${encodeURIComponent(keyword)}`);
  if (!response.ok) {
    throw new Error("Failed to search dm");
  }
  return response.json();
}

export async function fetchStockDmList(stockCode: string): Promise<DmInteractionItem[]> {
  if (USE_MOCK) {
    return mockGetStockDmList(stockCode);
  }

  const response = await fetch(`/api/dm/stock/${stockCode}`);
  if (!response.ok) {
    throw new Error("Failed to fetch stock dm list");
  }
  return response.json();
}

export async function fetchDmById(id: string): Promise<DmInteractionItem | null> {
  if (USE_MOCK) {
    return mockGetDmById(id);
  }

  const response = await fetch(`/api/dm/${id}`);
  if (!response.ok) {
    if (response.status === 404) return null;
    throw new Error("Failed to fetch dm detail");
  }
  return response.json();
}
