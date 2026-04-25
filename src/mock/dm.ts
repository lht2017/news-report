import Mock from "mockjs";
import type { DmInteractionItem, StockItem } from "@/types";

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
  { code: "600309", name: "万华化学", market: "SH" },
  { code: "000333", name: "美的集团", market: "SZ" },
  { code: "002352", name: "顺丰控股", market: "SZ" },
  { code: "601888", name: "中国中免", market: "SH" },
  { code: "300760", name: "迈瑞医疗", market: "SZ" },
  { code: "688599", name: "天合光能", market: "SH" },
  { code: "601018", name: "宁波港", market: "SH" },
  { code: "002304", name: "洋河股份", market: "SZ" },
  { code: "600887", name: "伊利股份", market: "SH" },
  { code: "000002", name: "万科A", market: "SZ" },
];

const sensitiveTagsList = [
  "重大合同",
  "技术突破",
  "业绩预增",
  "重组并购",
  "行业政策",
  "产能扩张",
  "新产品发布",
  "战略合作",
];

const questionTemplates = [
  "请问公司{tag}方面的进展如何？预计何时能够贡献业绩？",
  "公司近期在{tag}领域是否有新的布局？",
  "请问公司的{tag}业务目前订单情况如何？",
  "公司在{tag}方面的技术优势是什么？与同行相比有何竞争力？",
  "请问公司{tag}项目的最新进展，是否达到预期？",
  "公司是否有{tag}相关的计划或规划？",
  "请问{tag}对公司未来业绩的影响有多大？",
  "公司在{tag}领域的市场份额是多少？主要竞争对手有哪些？",
  "请问公司{tag}产品的毛利率情况如何？",
  "公司{tag}业务的产能利用率是多少？是否有扩产计划？",
];

const answerTemplates = [
  "尊敬的投资者您好，感谢您对公司的关注！关于{tag}方面，公司正在按计划推进相关工作，具体进展请关注公司后续发布的公告。谢谢！",
  "尊敬的投资者您好！公司在{tag}领域持续投入研发，目前已取得阶段性成果。相关业务进展符合预期，感谢您的关注！",
  "感谢您的提问！公司{tag}业务发展良好，订单充足，产能利用率保持在较高水平。具体数据请关注公司定期报告。谢谢！",
  "尊敬的投资者您好，公司在{tag}方面具有明显的技术优势和市场地位，将继续加大投入，提升核心竞争力。感谢您的关注！",
  "您好！公司{tag}项目进展顺利，预计将按计划完成。该项目将为公司带来新的增长点，感谢您的关注！",
  "尊敬的投资者您好，公司高度重视{tag}领域的发展，已制定详细的战略规划。具体内容请关注公司公告。谢谢！",
  "感谢您的关注！{tag}是公司重点发展方向之一，公司将持续推进相关业务，为股东创造更大价值。谢谢！",
  "尊敬的投资者您好，公司在{tag}领域处于行业领先地位，市场份额稳步提升。感谢您的提问！",
  "您好！公司{tag}产品毛利率保持在合理水平，具体财务数据请关注公司定期报告。感谢您的关注！",
  "尊敬的投资者您好，公司{tag}业务产能利用率良好，将根据市场需求适时扩产。谢谢！",
];

function pickRandom<T>(arr: T[], count: number): T[] {
  const shuffled = [...arr].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, Math.min(count, arr.length));
}

function generateDmItem(index: number): DmInteractionItem {
  const stock = stocks[Math.floor(Math.random() * stocks.length)];
  const tagCount = Math.floor(Math.random() * 3) + 1;
  const selectedTags = pickRandom(sensitiveTagsList, tagCount);
  const isHighPriority = Math.random() < 0.2;

  const questionTemplate = questionTemplates[Math.floor(Math.random() * questionTemplates.length)];
  const question = questionTemplate.replace("{tag}", selectedTags[0]);

  const answerTemplate = answerTemplates[Math.floor(Math.random() * answerTemplates.length)];
  let answer = answerTemplate.replace("{tag}", selectedTags[0]);

  if (isHighPriority) {
    answer = answer.replace("感谢您的关注！", "【重要】感谢您的关注！");
  }

  const now = Date.now();
  const questionTime = now - (Math.floor(Math.random() * 72) + 1) * 60 * 60 * 1000;
  const answerTime = questionTime + (Math.floor(Math.random() * 48) + 1) * 60 * 60 * 1000;

  return {
    id: Mock.Random.guid(),
    stock,
    question,
    answer,
    questionTime,
    answerTime,
    sensitiveTags: selectedTags,
    isHighPriority,
  };
}

function generateDmList(count: number): DmInteractionItem[] {
  const list: DmInteractionItem[] = [];
  for (let i = 0; i < count; i++) {
    list.push(generateDmItem(i));
  }
  return list.sort((a, b) => {
    if (a.isHighPriority !== b.isHighPriority) {
      return a.isHighPriority ? -1 : 1;
    }
    return b.answerTime - a.answerTime;
  });
}

const allDmInteractions = generateDmList(80);

export function getDmList(params: {
  page?: number;
  pageSize?: number;
  stockCode?: string;
  sensitiveTag?: string;
  market?: string;
  sortBy?: "latest" | "sensitive";
  subscribedOnly?: boolean;
  subscribedStocks?: string[];
}): Promise<{ list: DmInteractionItem[]; total: number; hasMore: boolean }> {
  const {
    page = 1,
    pageSize = 20,
    stockCode,
    sensitiveTag,
    market,
    sortBy = "latest",
    subscribedOnly = false,
    subscribedStocks = [],
  } = params;

  let filtered = [...allDmInteractions];

  if (stockCode) {
    filtered = filtered.filter(
      (item) =>
        item.stock.code.includes(stockCode) ||
        item.stock.name.includes(stockCode)
    );
  }

  if (sensitiveTag && sensitiveTag !== "all") {
    filtered = filtered.filter((item) => item.sensitiveTags.includes(sensitiveTag));
  }

  if (market && market !== "all") {
    filtered = filtered.filter((item) => item.stock.market === market);
  }

  if (subscribedOnly && subscribedStocks.length > 0) {
    filtered = filtered.filter((item) =>
      subscribedStocks.includes(item.stock.code)
    );
  }

  if (sortBy === "sensitive") {
    filtered.sort((a, b) => {
      if (a.isHighPriority !== b.isHighPriority) {
        return a.isHighPriority ? -1 : 1;
      }
      return b.answerTime - a.answerTime;
    });
  } else {
    filtered.sort((a, b) => b.answerTime - a.answerTime);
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

export function searchDmList(keyword: string): Promise<DmInteractionItem[]> {
  const results = allDmInteractions.filter(
    (item) =>
      item.stock.code.includes(keyword) ||
      item.stock.name.includes(keyword) ||
      item.question.includes(keyword) ||
      item.answer.includes(keyword)
  );

  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(results.slice(0, 20));
    }, 200);
  });
}

export function getStockDmList(stockCode: string): Promise<DmInteractionItem[]> {
  const results = allDmInteractions.filter(
    (item) => item.stock.code === stockCode
  );

  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(results);
    }, 200);
  });
}

export function getDmById(id: string): Promise<DmInteractionItem | null> {
  const dm = allDmInteractions.find((item) => item.id === id) || null;

  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(dm);
    }, 200);
  });
}

export function getAllSensitiveTags(): string[] {
  return sensitiveTagsList;
}

export function getAllDmStocks(): StockItem[] {
  return stocks;
}
