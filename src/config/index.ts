import type { NavItem, TagCategory, SourcePlatform } from "@/types";

export const NAV_ITEMS: NavItem[] = [
  { label: "首页", href: "/", icon: "Home" },
  { label: "董秘互动", href: "/dm-interaction", icon: "MessageCircle" },
  { label: "订阅管理", href: "/subscribe", icon: "Bookmark" },
];

export const MOBILE_TAB_ITEMS: NavItem[] = [
  { label: "首页", href: "/", icon: "Home" },
  { label: "董秘互动", href: "/dm-interaction", icon: "MessageCircle" },
  { label: "快讯", href: "/?tab=flash", icon: "Zap" },
  { label: "订阅", href: "/subscribe", icon: "Bookmark" },
  { label: "我的", href: "/profile", icon: "User" },
];

export const TAG_CATEGORIES: TagCategory[] = [
  {
    id: "hot",
    name: "热门题材",
    children: [
      { id: "tag-1", name: "商业航天", count: 128 },
      { id: "tag-2", name: "CPO", count: 96 },
      { id: "tag-3", name: "半导体", count: 245 },
      { id: "tag-4", name: "人工智能", count: 312 },
      { id: "tag-5", name: "新能源汽车", count: 178 },
      { id: "tag-6", name: "机器人", count: 156 },
    ],
  },
  {
    id: "finance",
    name: "金融财经",
    children: [
      { id: "tag-7", name: "降息", count: 45 },
      { id: "tag-8", name: "货币政策", count: 32 },
      { id: "tag-9", name: "宏观经济", count: 67 },
    ],
  },
  {
    id: "tech",
    name: "科技前沿",
    children: [
      { id: "tag-10", name: "芯片", count: 189 },
      { id: "tag-11", name: "5G通信", count: 78 },
      { id: "tag-12", name: "消费电子", count: 134 },
    ],
  },
  {
    id: "energy",
    name: "能源环保",
    children: [
      { id: "tag-13", name: "光伏", count: 156 },
      { id: "tag-14", name: "风电", count: 89 },
      { id: "tag-15", name: "储能", count: 112 },
    ],
  },
];

export const SOURCE_PLATFORMS: SourcePlatform[] = [
  { id: "eastmoney", name: "东方财富", logo: "https://placehold.co/24x24/165DFF/FFFFFF?text=东" },
  { id: "ths", name: "同花顺", logo: "https://placehold.co/24x24/F53F3F/FFFFFF?text=同" },
  { id: "yicai", name: "第一财经", logo: "https://placehold.co/24x24/00B42A/FFFFFF?text=一" },
  { id: "reuters", name: "路透社", logo: "https://placehold.co/24x24/FF7D00/FFFFFF?text=路" },
  { id: "x", name: "X平台", logo: "https://placehold.co/24x24/000000/FFFFFF?text=X" },
];

export const LAYOUT_CONFIG = {
  pc: {
    navHeight: 64,
    sidebarWidth: 240,
    sidebarCollapsedWidth: 64,
    flashBarWidth: 280,
    minContentWidth: 800,
  },
  mobile: {
    navHeight: 56,
    tabbarHeight: 56,
  },
  breakpoints: {
    sm: 640,
    md: 768,
    lg: 1024,
    xl: 1280,
    "2xl": 1536,
  },
};
