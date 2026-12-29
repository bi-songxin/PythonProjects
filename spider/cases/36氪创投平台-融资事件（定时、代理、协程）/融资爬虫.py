# -*- coding: utf-8 -*-
"""
36氪融资事件全量爬虫（含官网字段）—— 温和抓取版

接口:  https://gateway.36kr.com/api/pms/project/financing/list (列表)
官网:  pitchhub.36kr.com/project/{pid} 的 HTML 中 corpWebUrl

抓取策略(温和, 避免触发限流):
  - 低并发 + 请求间隔 + 超时
  - 403 限流自动检测: 暂停一段时间后自动恢复
  - 断点续传: 列表按组合、官网按 projectId 落盘

用法:  python 融资爬虫.py list   # 只抓列表
      python 融资爬虫.py web    # 只抓官网
      python 融资爬虫.py merge  # 只合并
      python 融资爬虫.py update # 增量更新(抓第1页最新融资追加到CSV)
      python 融资爬虫.py all    # 全流程
"""

import json
import csv
import re
import asyncio
import aiohttp
import time
import os
import datetime

LIST_API = "https://gateway.36kr.com/api/pms/project/financing/list"
DETAIL_URL = "https://pitchhub.36kr.com/project/{pid}"

STATE_EVENTS = "_state_events.jsonl"
STATE_WEBS = "_state_webs.json"
STATE_SEG = "_state_seg_done.json"
OUTPUT_CSV = "融资.csv"

# 温和参数
LIST_CONCURRENCY = 2
PAGE_CONCURRENCY = 10   # 详情页代理并发(快代理隧道上限 10 次/s)
LIST_DELAY = 0.5       # 列表请求间隔(秒)
PAGE_DELAY = 0.2       # 详情页请求间隔(秒)
TIMEOUT = 20           # 单请求超时(秒)
RATE_LIMIT_WAIT = 3600  # 遇 403 限流后静默等待(秒), 1 小时
PAGE_WAF_WAIT = 60      # 详情页触发 WAF 后冷却(秒), 代理下缩短到 60s
RATE_LIMIT_CODE = 403

HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://pitchhub.36kr.com/investevent",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://pitchhub.36kr.com",
}
PAGE_HEADERS = {"User-Agent": HEADERS["User-Agent"]}

# 快代理隧道代理(每次请求换 IP)
PROXY_URL = "http://t19844638516520:bvg26fk1@p253.kdltpspro.com:15818"

PAGE_SIZE = 20

YEARS = [2026, 2025, 2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017,
         2016, 2015, 2014, 2013, 2012, 2011, 2010]
INDUSTRIES = list(range(1, 29)) + [999]
ROUNDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 19, 24,
          21, 26, 20, 27, 25, 23, 28, 29, 30, 999]


def now_ms():
    return int(time.time() * 1000)


def gen_body(param):
    return {"partner_id": "web", "timestamp": now_ms(), "partner_version": "1.0.0", "param": param}


def base_param(**kw):
    p = {"pageNo": 1, "pageSize": PAGE_SIZE, "siteId": 1, "platformId": 2,
         "industryIdList": [], "financingRoundIdList": [], "financingTimeList": [],
         "provinceIdList": [], "financingUnitIdList": []}
    p.update(kw)
    return p


def ts_to_date(ts):
    if not ts:
        return ""
    try:
        ts = int(ts)
        if ts > 1e12:
            ts = ts / 1000
        return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
    except (ValueError, OSError, OverflowError):
        return str(ts)


# ---------------------------------------------------------------------------
# 限流等待
# ---------------------------------------------------------------------------
last_rate_limited = [0.0]  # 简单全局状态


async def handle_rate_limit():
    """检测到限流后等待冷却"""
    global last_rate_limited
    now = time.time()
    if now - last_rate_limited[0] < RATE_LIMIT_WAIT:
        wait = RATE_LIMIT_WAIT - (now - last_rate_limited[0])
        print(f"  [限流] 距上次限流不足 {RATE_LIMIT_WAIT}s, 再等 {int(wait)}s...", flush=True)
        await asyncio.sleep(wait)
    else:
        print(f"  [限流] 检测到 403, 等待 {RATE_LIMIT_WAIT}s 冷却...", flush=True)
        last_rate_limited[0] = time.time()
        await asyncio.sleep(RATE_LIMIT_WAIT)


async def wait_until_recovered(session):
    """启动前: 持续探测列表接口直到不被限流(无限等待)"""
    sem = asyncio.Semaphore(1)
    attempt = 0
    while True:
        attempt += 1
        status, _ = await probe_once(session, sem, {"financingTimeList": [2026]})
        if status == "ok":
            return True
        print(f"  [等待恢复] 第 {attempt} 次探测未通过(仍限流), 等待 {RATE_LIMIT_WAIT}s ...", flush=True)
        await asyncio.sleep(RATE_LIMIT_WAIT)


async def probe_once(session, sem, kw):
    """探测一次, 返回 (status, count)"""
    async with sem:
        await asyncio.sleep(LIST_DELAY)
        body = gen_body(base_param(pageNo=1, pageSize=1, **kw))
        try:
            async with session.post(LIST_API, json=body, headers=HEADERS, timeout=aiohttp.ClientTimeout(total=TIMEOUT)) as r:
                if r.status == RATE_LIMIT_CODE:
                    return "limited", 0
                if r.status != 200:
                    return "error", 0
                d = await r.json()
            if d.get("code") != 0:
                return "error", 0
            return "ok", int((d.get("data") or {}).get("page", {}).get("totalCount") or 0)
        except Exception:
            return "error", 0


async def probe_count(session, sem, kw):
    """探测 totalCount, 遇限流会等待恢复, 返回 (count, continue_flag)"""
    status, n = await probe_once(session, sem, kw)
    while status == "limited":
        await handle_rate_limit()
        status, n = await probe_once(session, sem, kw)
    return n


async def fetch_list_page(session, sem, kw, page_no):
    """抓单页列表, 返回 (items, status)"""
    async with sem:
        await asyncio.sleep(LIST_DELAY)
        body = gen_body(base_param(pageNo=page_no, **kw))
        for attempt in range(4):
            try:
                async with session.post(LIST_API, json=body, headers=HEADERS, timeout=aiohttp.ClientTimeout(total=TIMEOUT)) as r:
                    if r.status == RATE_LIMIT_CODE:
                        return [], "limited"
                    if r.status != 200:
                        await asyncio.sleep(1.0 * (attempt + 1))
                        continue
                    d = await r.json()
                data = d.get("data") or {}
                return data.get("financingList") or [], "ok"
            except Exception:
                await asyncio.sleep(1.0 * (attempt + 1))
        return [], "error"


# ---------------------------------------------------------------------------
# 细分组合
# ---------------------------------------------------------------------------
def gen_segments():
    return [{"financingTimeList": [y], "industryIdList": [ind]}
            for y in YEARS for ind in INDUSTRIES]


def seg_key(seg):
    return json.dumps(seg, sort_keys=True)


async def resolve_segments(session, sem):
    coarse = gen_segments()
    print(f"  粗组合 {len(coarse)} 个, 温和探测中(并发{LIST_CONCURRENCY} 间隔{LIST_DELAY}s)...", flush=True)
    counts = []
    for seg in coarse:
        n = await probe_count(session, sem, seg)
        counts.append(n)
        print(f"    探测进度 {len(counts)}/{len(coarse)}", end="\r", flush=True)
    print(flush=True)

    final = []
    over = []
    for seg, n in zip(coarse, counts):
        if n <= 0:
            continue
        if n <= 1000:
            final.append((seg, n))
        else:
            over.append((seg, n))
    print(f"  ≤1000 的组合 {len(final)} 个, 超1000 的 {len(over)} 个需轮次细分", flush=True)

    for seg, n in over:
        for rd in ROUNDS:
            sub = dict(seg)
            sub["financingRoundIdList"] = [rd]
            m = await probe_count(session, sem, sub)
            if m > 0:
                final.append((sub, min(m, 1000)))
    return final


def load_seg_done():
    if not os.path.exists(STATE_SEG):
        return set()
    try:
        with open(STATE_SEG, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except (json.JSONDecodeError, OSError):
        return set()


def save_seg_done(done):
    try:
        with open(STATE_SEG, "w", encoding="utf-8") as f:
            json.dump(list(done), f)
    except OSError:
        pass


async def run_list_stage():
    sem = asyncio.Semaphore(LIST_CONCURRENCY)
    async with aiohttp.ClientSession() as session:
        if not await wait_until_recovered(session):
            print("启动前探测未通过, 可能持续限流, 请稍后再试", flush=True)
            return
        print("列表接口已恢复, 开始解析细分组合...", flush=True)
        segments = await resolve_segments(session, sem)
        done_segs = load_seg_done()
        remaining = [(seg, n) for seg, n in segments if seg_key(seg) not in done_segs]
        print(f"共 {len(segments)} 组合, 已完成 {len(segments)-len(remaining)}, 待抓 {len(remaining)}", flush=True)

        written = 0
        with open(STATE_EVENTS, "a", encoding="utf-8") as f:
            for idx, (seg, n) in enumerate(remaining, 1):
                pages = (n + PAGE_SIZE - 1) // PAGE_SIZE
                page_items = []
                for p in range(1, pages + 1):
                    items, status = await fetch_list_page(session, sem, seg, p)
                    while status == "limited":
                        await handle_rate_limit()
                        items, status = await fetch_list_page(session, sem, seg, p)
                    page_items.extend(items)
                for it in page_items:
                    f.write(json.dumps(it, ensure_ascii=False) + "\n")
                    written += 1
                f.flush()
                done_segs.add(seg_key(seg))
                save_seg_done(done_segs)
                if idx % 10 == 0 or idx == len(remaining):
                    print(f"  [列表] {idx}/{len(remaining)} 组合, 累计 {written} 条", flush=True)

        print(f"列表抓取完成: 本次新增 {written} 条", flush=True)


# ---------------------------------------------------------------------------
# 官网
# ---------------------------------------------------------------------------
def load_events():
    if not os.path.exists(STATE_EVENTS):
        return []
    events = []
    with open(STATE_EVENTS, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return events


def load_webs():
    if not os.path.exists(STATE_WEBS):
        return {}
    try:
        with open(STATE_WEBS, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


async def fetch_web(session, sem, pid):
    async with sem:
        await asyncio.sleep(PAGE_DELAY)
        for attempt in range(3):
            try:
                async with session.get(DETAIL_URL.format(pid=pid), headers=PAGE_HEADERS,
                                       proxy=PROXY_URL, timeout=aiohttp.ClientTimeout(total=TIMEOUT)) as r:
                    html = await r.text()
                # WAF 安全检测页(火山引擎)检测
                if "安全检测" in html and "corpWebUrl" not in html:
                    return pid, "__WAF__"
                m = re.search(r'"corpWebUrl":"([^"]*)"', html)
                return pid, (m.group(1) if m else "")
            except Exception:
                await asyncio.sleep(1.0 * (attempt + 1))
        return pid, ""


async def run_web_stage():
    events = load_events()
    if not events:
        print("无事件数据, 请先运行 list", flush=True)
        return
    pids = list(dict.fromkeys(str(e.get("projectId")) for e in events if e.get("projectId")))
    webs = load_webs()
    todo = [p for p in pids if p not in webs]
    has_web = sum(1 for v in webs.values() if v)
    print(f"唯一项目 {len(pids)} 个, 已缓存 {len(webs)} (其中有官网 {has_web}), 待抓 {len(todo)}", flush=True)

    sem = asyncio.Semaphore(PAGE_CONCURRENCY)
    async with aiohttp.ClientSession() as session:
        done = 0
        total = len(todo)
        B = 200  # 每批 200 个
        for i in range(0, total, B):
            chunk = todo[i:i + B]
            results = await asyncio.gather(*[fetch_web(session, sem, p) for p in chunk])
            waf_hit = 0
            for pid, url in results:
                if url == "__WAF__":
                    waf_hit += 1
                    continue  # 不缓存, 代理下偶发, 下轮重抓
                webs[pid] = url
            done += len(chunk) - waf_hit
            with open(STATE_WEBS, "w", encoding="utf-8") as f:
                json.dump(webs, f, ensure_ascii=False)
            print(f"  [官网] 进度 {i+len(chunk)}/{total} (有官网 {sum(1 for v in webs.values() if v)})", flush=True)

        with open(STATE_WEBS, "w", encoding="utf-8") as f:
            json.dump(webs, f, ensure_ascii=False)

    has_web = sum(1 for v in webs.values() if v)
    print(f"官网抓取完成: 共 {len(webs)} 个项目, 其中有官网 {has_web} 个", flush=True)


# ---------------------------------------------------------------------------
# 增量更新
# ---------------------------------------------------------------------------
def event_key(it):
    """融资事件的去重指纹(整条记录的排序 JSON)"""
    return json.dumps(it, sort_keys=True, ensure_ascii=False)


async def run_update_stage():
    """增量更新: 抓第 1 页最新融资, 对比已有数据找出新增, 补官网后追加并重生成 CSV"""
    sem = asyncio.Semaphore(LIST_CONCURRENCY)
    async with aiohttp.ClientSession() as session:
        print("抓取第 1 页最新融资(pageNo=1, pageSize=20)...", flush=True)
        items, status = await fetch_list_page(session, sem, {}, 1)
        while status == "limited":
            await handle_rate_limit()
            items, status = await fetch_list_page(session, sem, {}, 1)
        if not items:
            print("第 1 页无数据或抓取失败", flush=True)
            return

    # 已有事件指纹集合
    events = load_events()
    existed = {event_key(it) for it in events}

    # 对比找出新增
    new_items = [it for it in items if event_key(it) not in existed]
    if not new_items:
        print(f"第 1 页共 {len(items)} 条, 无新增(均为已有数据)", flush=True)
        return

    print(f"第 1 页共 {len(items)} 条, 发现新增 {len(new_items)} 条", flush=True)

    # 新增事件里的新项目抓官网
    webs = load_webs()
    new_pids = [str(it.get("projectId")) for it in new_items
                if it.get("projectId") and str(it.get("projectId")) not in webs]
    if new_pids:
        print(f"  其中新项目 {len(new_pids)} 个, 抓官网...", flush=True)
        sem2 = asyncio.Semaphore(PAGE_CONCURRENCY)
        async with aiohttp.ClientSession() as session:
            results = await asyncio.gather(*[fetch_web(session, sem2, p) for p in new_pids])
            for pid, url in results:
                if url != "__WAF__":
                    webs[pid] = url
        with open(STATE_WEBS, "w", encoding="utf-8") as f:
            json.dump(webs, f, ensure_ascii=False)
        got = sum(1 for p in new_pids if webs.get(p))
        print(f"  官网抓取完成, 新项目命中官网 {got}/{len(new_pids)}", flush=True)

    # 追加新增事件到事件文件
    with open(STATE_EVENTS, "a", encoding="utf-8") as f:
        for it in new_items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"  已追加 {len(new_items)} 条到事件文件", flush=True)

    # 重新生成 CSV
    run_merge()


# ---------------------------------------------------------------------------
# 合并
# ---------------------------------------------------------------------------
def parse_item(item, webs):
    industry = item.get("industryList") or []
    if isinstance(industry, list):
        industry = "、".join(str(x) for x in industry if x)
    else:
        industry = str(industry) if industry else ""
    pid = str(item.get("projectId") or "")
    return {
        "融资时间": ts_to_date(item.get("financingDate")),
        "项目名称": item.get("projectName") or "",
        "所属行业": industry,
        "融资轮次": item.get("financingRoundRemark") or "",
        "融资金额": item.get("financingMoney") or "",
        "投资方": item.get("investor") or "",
        "官网": webs.get(pid, ""),
    }


def run_merge():
    events = load_events()
    webs = load_webs()
    if not events:
        print("无事件数据", flush=True)
        return
    seen = set()
    rows = []
    for it in events:
        key = event_key(it)
        if key in seen:
            continue
        seen.add(key)
        rows.append(parse_item(it, webs))
    fieldnames = ["融资时间", "项目名称", "所属行业", "融资轮次", "融资金额", "投资方", "官网"]
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"CSV 生成: {OUTPUT_CSV}, 共 {len(rows)} 条", flush=True)


def main():
    import sys
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    for s in ("list", "web", "merge") if stage == "all" else [stage]:
        t0 = time.time()
        print(f"=== 阶段: {s} ===", flush=True)
        if s == "list":
            asyncio.run(run_list_stage())
        elif s == "web":
            asyncio.run(run_web_stage())
        elif s == "merge":
            run_merge()
        elif s == "update":
            asyncio.run(run_update_stage())
        print(f"阶段 {s} 耗时 {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()