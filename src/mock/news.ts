import Mock from "mockjs";
import type { NewsItem, StockItem } from "@/types";

const sources = [
  { name: "东方财富", logo: "https://placehold.co/20x20/165DFF/FFFFFF?text=东" },
  { name: "同花顺", logo: "https://placehold.co/20x20/F53F3F/FFFFFF?text=同" },
  { name: "第一财经", logo: "https://placehold.co/20x20/00B42A/FFFFFF?text=一" },
  { name: "路透社", logo: "https://placehold.co/20x20/FF7D00/FFFFFF?text=路" },
  { name: "X平台", logo: "https://placehold.co/20x20/000000/FFFFFF?text=X" },
];

const tagGroups = {
  hot: ["商业航天", "CPO", "半导体", "人工智能", "新能源汽车", "机器人", "算力", "数据要素"],
  finance: ["降息", "货币政策", "宏观经济", "国企改革", "金融科技"],
  tech: ["芯片", "5G通信", "消费电子", "云计算", "网络安全"],
  energy: ["光伏", "风电", "储能", "氢能源", "锂电池"],
  medical: ["创新药", "医疗器械", "生物疫苗", "中药"],
};

const allTags = Object.values(tagGroups).flat();

const stocks: StockItem[] = [
  { code: "002594", name: "比亚迪", market: "SZ" },
  { code: "300750", name: "宁德时代", market: "SZ" },
  { code: "688981", name: "中芯国际", market: "SH" },
  { code: "601398", name: "工商银行", market: "SH" },
  { code: "600519", name: "贵州茅台", market: "SH" },
  { code: "000858", name: "五粮液", market: "SZ" },
  { code: "601012", name: "隆基绿能", market: "SH" },
  { code: "002475", name: "立讯精密", market: "SZ" },
  { code: "300059", name: "东方财富", market: "SZ" },
  { code: "600036", name: "招商银行", market: "SH" },
  { code: "000001", name: "平安银行", market: "SZ" },
  { code: "601166", name: "兴业银行", market: "SH" },
  { code: "002049", name: "紫光国微", market: "SZ" },
  { code: "002465", name: "海格通信", market: "SZ" },
  { code: "300124", name: "汇川技术", market: "SZ" },
  { code: "002371", name: "北方华创", market: "SZ" },
  { code: "600900", name: "长江电力", market: "SH" },
  { code: "601899", name: "紫金矿业", market: "SH" },
  { code: "002415", name: "海康威视", market: "SZ" },
  { code: "300033", name: "同花顺", market: "SZ" },
];

const titleTemplates = [
  "【重磅】{tag}板块迎来重大利好，{stock}涨停",
  "{stock}发布{tag}领域新产品，市场反应强烈",
  "政策利好！{tag}概念股集体走强，{stock}领涨",
  "{source}独家：{tag}产业链迎来爆发期",
  "{stock}：{tag}业务订单大增，业绩有望超预期",
  "行业深度：{tag}赛道投资机会分析",
  "{tag}板块异动拉升，{stock}等多股涨停",
  "央行最新政策利好{tag}板块，{stock}受益明显",
  "{stock}获机构调研，{tag}业务成关注焦点",
  "外资大幅买入{tag}概念股，{stock}获增持",
  "{tag}技术突破！{stock}研发取得重大进展",
  "市场分析：{tag}板块估值处于历史低位",
  "{stock}发布业绩预告，{tag}业务贡献突出",
  "发改委支持{tag}产业发展，{stock}等受益",
  "{tag}行业峰会召开，{stock}作为龙头出席",
  "【突发】{tag}板块重大利好消息",
  "央行宣布降息，{tag}板块集体大涨",
  "{stock}签订重大合同，金额超百亿",
  "【快讯】{tag}概念股异动，{stock}直线涨停",
];

function pickRandom<T>(arr: T[], count: number): T[] {
  const shuffled = [...arr].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, Math.min(count, arr.length));
}

function generateNewsItem(index: number, isFlash: boolean = false): NewsItem {
  const source = sources[Math.floor(Math.random() * sources.length)];
  const tagCount = Math.floor(Math.random() * 3) + 1;
  const selectedTags = pickRandom(allTags, tagCount);
  const stockCount = Math.floor(Math.random() * 4);
  const relatedStocks = pickRandom(stocks, stockCount);
  
  const titleTemplate = titleTemplates[Math.floor(Math.random() * titleTemplates.length)];
  let title = titleTemplate
    .replace(/{tag}/g, selectedTags[0])
    .replace(/{stock}/g, relatedStocks[0]?.name || "龙头股")
    .replace(/{source}/g, source.name);
  
  if (isFlash) {
    title = "【快讯】" + title.replace("【快讯】", "");
  }
  
  const importanceLevel = isFlash ? 5 : (Math.floor(Math.random() * 5) + 1) as 1 | 2 | 3 | 4 | 5;
  
  const contentParagraphs: string[] = [];
  const paragraphCount = Math.floor(Math.random() * 3) + 2;
  for (let i = 0; i < paragraphCount; i++) {
    const sentences: string[] = [];
    const sentenceCount = Math.floor(Math.random() * 4) + 3;
    for (let j = 0; j < sentenceCount; j++) {
      const sentenceLength = Math.floor(Math.random() * 20) + 10;
      let sentence = "";
      for (let k = 0; k < sentenceLength; k++) {
        sentence += Mock.Random.cword();
      }
      sentences.push(sentence);
    }
    contentParagraphs.push(sentences.join("，") + "。");
  }
  const content = contentParagraphs.join("\n\n");
  
  const summary = content.substring(0, Math.min(80, content.length)) + "...";
  
  const now = Date.now();
  const timeOffset = index * (Math.floor(Math.random() * 30) + 5) * 60 * 1000;
  const publishTime = now - timeOffset;
  
  return {
    id: Mock.Random.guid(),
    title,
    content,
    summary,
    source: source.name,
    sourceLogo: source.logo,
    publishTime,
    tags: selectedTags,
    relatedStocks,
    originalUrl: `https://example.com/news/${Mock.Random.guid()}`,
    importanceLevel,
    isFlash,
  };
}

function generateNewsList(count: number): NewsItem[] {
  const list: NewsItem[] = [];
  for (let i = 0; i < count; i++) {
    list.push(generateNewsItem(i));
  }
  return list.sort((a, b) => b.publishTime - a.publishTime);
}

function generateFlashNews(count: number): NewsItem[] {
  const list: NewsItem[] = [];
  for (let i = 0; i < count; i++) {
    list.push(generateNewsItem(i, true));
  }
  return list.sort((a, b) => b.publishTime - a.publishTime);
}

const allNews = generateNewsList(50);
const allFlashNews = generateFlashNews(20);

export function getNewsList(params: {
  page?: number;
  pageSize?: number;
  tag?: string;
  source?: string;
  importance?: string;
}): Promise<{ list: NewsItem[]; total: number; hasMore: boolean }> {
  const { page = 1, pageSize = 10, tag, source, importance } = params;
  
  let filtered = [...allNews];
  
  if (tag && tag !== "all") {
    filtered = filtered.filter((item) => item.tags.includes(tag));
  }
  
  if (source && source !== "all") {
    filtered = filtered.filter((item) => item.source === source);
  }
  
  if (importance === "high") {
    filtered = filtered.filter((item) => item.importanceLevel >= 4);
  }
  
  const total = filtered.length;
  const start = (page - 1) * pageSize;
  const end = start + pageSize;
  const list = filtered.slice(start, end);
  
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        list,
        total,
        hasMore: end < total,
      });
    }, 300);
  });
}

export function getFlashNews(count: number = 10): Promise<NewsItem[]> {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(allFlashNews.slice(0, count));
    }, 200);
  });
}

export function getNewsById(id: string): Promise<NewsItem | null> {
  return new Promise((resolve) => {
    setTimeout(() => {
      const news = allNews.find((item) => item.id === id) || 
                   allFlashNews.find((item) => item.id === id) || 
                   null;
      resolve(news);
    }, 200);
  });
}

export function getAllTags(): string[] {
  return allTags;
}

export function getAllSources(): { name: string; logo: string }[] {
  return sources;
}

export function refreshNews(): Promise<NewsItem[]> {
  const newNews: NewsItem[] = [];
  for (let i = 0; i < 5; i++) {
    newNews.push(generateNewsItem(i));
  }
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(newNews.sort((a, b) => b.publishTime - a.publishTime));
    }, 500);
  });
}
