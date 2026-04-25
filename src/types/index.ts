export interface NewsItem {
  id: string;
  title: string;
  content: string;
  summary: string;
  source: string;
  sourceLogo: string;
  publishTime: number;
  tags: string[];
  relatedStocks: StockItem[];
  originalUrl: string;
  importanceLevel: 1 | 2 | 3 | 4 | 5;
  isFlash: boolean;
}

export interface StockItem {
  code: string;
  name: string;
  market: "SH" | "SZ" | "HK" | "US";
}

export interface DmInteractionItem {
  id: string;
  stock: StockItem;
  question: string;
  answer: string;
  questionTime: number;
  answerTime: number;
  sensitiveTags: string[];
  isHighPriority: boolean;
}

export interface SubscribeItem {
  id: string;
  type: "tag" | "stock" | "dm";
  targetId: string;
  targetName: string;
  createTime: number;
}

export interface NavItem {
  label: string;
  href: string;
  icon: string;
}

export interface TagCategory {
  id: string;
  name: string;
  children: TagItem[];
}

export interface TagItem {
  id: string;
  name: string;
  count?: number;
}

export interface SourcePlatform {
  id: string;
  name: string;
  logo: string;
}
