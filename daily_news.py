# -*- coding: utf-8 -*-
"""每日 08:30 后生成「消息催化」早盘 2-3 只，输出 data/news_pick.json
数据源：晴红付费接口（财联社+金十）；环境变量 QINGHONG_KEY 提供 Key。
"""
import json, os, re, sys, urllib.request, datetime

BASE = 'http://124.223.180.129:3220'
KEY = os.environ.get('QINGHONG_KEY', '').strip()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'news_pick.json')
CST = datetime.timezone(datetime.timedelta(hours=8))
CUTOFF = 8 * 60 + 30  # 08:30

THEMES = {
 'AI算力': (['算力', '数据中心', 'GPU', '英伟达', '大模型', '智算', '光模块', 'CPO'], '算力租赁', '通信设备',
            [('300308', '中际旭创'), ('300502', '新易盛'), ('000977', '浪潮信息'), ('601138', '工业富联')]),
 '半导体': (['半导体', '芯片', '晶圆', '光刻', '封装', '存储芯片', '掩膜版', 'EDA'], '芯片', '半导体',
            [('688981', '中芯国际'), ('002371', '北方华创'), ('688256', '寒武纪'), ('603986', '兆易创新')]),
 '脑机接口': (['脑机', '神经接口', '侵入式', '脑科学'], '脑机接口', '医疗器械',
              [('002173', '创新医疗'), ('301293', '三博脑科'), ('300753', '爱朋医疗'), ('300238', '冠昊生物')]),
 '人形机器人': (['机器人', '人形', '具身智能', '灵巧手', 'Optimus'], '人形机器人', '通用设备',
                [('002050', '三花智控'), ('601689', '拓普集团'), ('603728', '鸣志电器'), ('688017', '绿的谐波')]),
 '智能驾驶': (['智能驾驶', '自动驾驶', 'L3', 'L4', 'FSD', '车路云', 'Robotaxi'], '智能驾驶', '汽车零部件',
              [('002920', '德赛西威'), ('603596', '伯特利'), ('603786', '科博达'), ('688326', '经纬恒润')]),
 '固态电池': (['固态电池', '锂电', '动力电池', '钠电'], '固态电池', '电池',
              [('300750', '宁德时代'), ('002074', '国轩高科'), ('300014', '亿纬锂能')]),
 '小金属': (['铟', '稀土', '钨', '锑', '锗', '镓', '镍', '钴', '小金属', '算力金属'], '小金属', '小金属',
            [('600961', '株冶集团'), ('000960', '锡业股份'), ('600111', '北方稀土'), ('000831', '中国稀土')]),
 '黄金': (['黄金', '金价', '贵金属', '金饰'], '黄金概念', '贵金属',
          [('600547', '山东黄金'), ('601899', '紫金矿业'), ('600489', '中金黄金')]),
 '商业航天': (['商业航天', '卫星', '火箭', '低空经济', 'eVTOL', '飞行汽车'], '商业航天', '航天装备',
              [('600893', '航发动力'), ('002025', '航天电器'), ('300719', '安达维尔')]),
 '军工': (['军工', '国防', '导弹', '战机', '航母', '军贸'], '军工', '航空装备',
          [('600893', '航发动力'), ('000768', '中航西飞'), ('600760', '中航沈飞')]),
 '海上风电': (['海上风电', '风电', '风电装机'], '风电', '风电设备',
              [('603606', '东方电缆'), ('002487', '大金重工'), ('601615', '明阳智能'), ('002202', '金风科技')]),
 '光伏': (['光伏', '硅料', '组件', '硅片'], '光伏', '光伏设备',
          [('601012', '隆基绿能'), ('002459', '晶澳科技'), ('300274', '阳光电源')]),
 '储能': (['储能', '液流电池', '抽水蓄能'], '储能', '电力设备',
          [('300274', '阳光电源'), ('300014', '亿纬锂能'), ('002074', '国轩高科')]),
 '创新药': (['创新药', '医保', '集采', '授权许可', 'BD', '临床试验', 'ADC'], '创新药', '化学制药',
            [('600276', '恒瑞医药'), ('300760', '迈瑞医疗'), ('688180', '君实生物')]),
 '大消费': (['消费', '白酒', '旅游', '免税', '零售', '餐饮', '家电', '以旧换新', '游客'], '消费', '旅游酒店',
            [('601888', '中国中免'), ('600519', '贵州茅台'), ('300144', '宋城演艺'), ('600754', '锦江酒店')]),
 '地产基建': (['房地产', '地产', '基建', '城中村', '六张网', '工程建设'], '基建', '工程建设',
              [('600048', '保利发展'), ('601668', '中国建筑'), ('601390', '中国中铁')]),
 '网络安全': (['网络安全', '信创', '数据安全', 'AI攻防'], '网络安全', '软件开发',
              [('002439', '启明星辰'), ('300454', '深信服'), ('688561', '奇安信')]),
 '传媒短剧': (['短剧', '微短剧', '传媒', '游戏', '影视'], '短剧游戏', '文化传媒',
              [('300364', '中文在线'), ('603533', '掌阅科技'), ('300133', '华策影视')]),
 '电力': (['核电', '电网', '特高压', '电力', '绿电'], '电力', '电力',
          [('600900', '长江电力'), ('600406', '国电南瑞'), ('601985', '中国核电')]),
 '农业': (['种业', '生猪', '粮食', '转基因', '养殖'], '农业', '农牧饲渔',
          [('000998', '隆平高科'), ('002714', '牧原股份'), ('300498', '温氏股份')]),
 '煤炭油气': (['煤炭', '原油', '天然气', '油气', '油价'], '煤炭', '煤炭',
              [('601088', '中国神华'), ('600028', '中国石化'), ('601857', '中国石油')]),
}
OVERSEA_KEEP = {'AI算力', '半导体', '小金属', '黄金', '煤炭油气', '固态电池', '创新药'}
LOSS = re.compile(r'立案|处罚|罚款|警示函|监管函|问询函|冻结|查封|退市|减持|预亏|亏损|下滑|终止|失败|取消|违规|诉讼|仲裁|商誉减值|爆雷|违约|责令改正|下调评级|风险提示')
PRICE = re.compile(r'涨价|提价|价格上涨|报价上调|大涨\d|涨超|供不应求|缺货|短缺|去库存|库存下降|减产|停产|产能收缩|价格涨')
POLICY = re.compile(r'指引|规划|意见|通知|试点|补贴|降准|降息|专项债|国务院|发改委|工信部|财政部|央行|证监会|知识产权局|医保局|能源局')
COMPANY = re.compile(r'中标|订单|签署|收购|重组|并购|获批|投产|增持|回购|业绩|预告|合同|合作|授权|上市|定增')
MACRO = re.compile(r'美联储|CPI|PPI|非农|GDP|关税|汇率|国债|加息|日本央行|欧洲央行|PMI|社融')
POS = re.compile(r'增长|上涨|中标|获批|增持|回购|利好|突破|创新高|超预期|签约|上调|提速|加速')
LEVEL_CENTRAL = re.compile(r'国务院|发改委|工信部|财政部|央行|证监会|知识产权局|医保局|能源局|国家')
LEVEL_LOCAL = re.compile(r'省|市|自治区|地方政府|地方')
LEVEL_OVERSEA = re.compile(r'美国|美联储|日本|欧洲|欧盟|特朗普|马斯克|英伟达|OpenAI|伊朗|俄罗斯|韩国|德国|海外|沙特|以色列|新西兰|澳大利亚|英国|法国|加拿大|印度|越南|巴西|土耳其|阿根廷')
NEW_PROG = re.compile(r'进展|更新|再次|第二次|第三次|续|推进|后续')
NEW_END = re.compile(r'终止|取消|失败|中止')
QUOTE = re.compile(r'(沪指|深成指|创业板指|恒生|恒指|纳指|道指|标普|日经|韩国综指|期货|主力合约).{0,12}(涨|跌|报|收|开)')
SECONDARY = re.compile(r'研报|纪要|周策略|周报|晨会|盘中宝|机构调研|金牌纪要|风口研报|研选')


def classify_type(t):
    if LOSS.search(t): return '利空'
    if PRICE.search(t): return '价格'
    if POLICY.search(t): return '政策'
    if COMPANY.search(t): return '公司'
    if MACRO.search(t): return '宏观'
    return '其他'


def classify_level(t):
    if LEVEL_OVERSEA.search(t): return '海外'
    if LEVEL_CENTRAL.search(t): return '国家部委'
    if LEVEL_LOCAL.search(t): return '地方行业'
    return '公司'


def classify_new(t):
    if NEW_END.search(t): return '终止'
    if NEW_PROG.search(t): return '进展'
    return '首次'


def score(typ, lvl, new, verif, has_theme):
    s = {'价格': 30, '政策': 20, '公司': 20, '利空': 25, '宏观': 10, '其他': 5}.get(typ, 5)
    s += {'国家部委': 25, '地方行业': 15, '公司': 10, '海外': 5}.get(lvl, 5)
    s += {'首次': 20, '进展': 8, '终止': -10}.get(new, 5)
    s += 15 if verif == '硬' else 5
    s += 5 if has_theme else 0
    return max(0, min(100, s))


def theme_of(t):
    best, bs = None, (0, 0)
    for th, (kws, *_rest) in THEMES.items():
        hit = [k for k in kws if k in t]
        sc = (len(hit), max((len(k) for k in hit), default=0))
        if sc > bs:
            best, bs = th, sc
    return best if bs[0] > 0 else None


def fetch(date):
    items = []
    for src in ('cls-telegraph', 'jin10'):
        try:
            u = '%s/api/crawler/news/history?date=%s&source=%s&limit=2000&offset=0' % (BASE, date, src)
            r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'X-API-Key': KEY}), timeout=30).read().decode('utf-8'))
            items.extend(r.get('items') or [])
        except Exception as e:
            print('WARN fetch %s %s: %r' % (date, src, e)[:140], file=sys.stderr)
    return items


def main():
    if not KEY:
        print('缺少 QINGHONG_KEY 环境变量', file=sys.stderr)
        sys.exit(2)
    now = datetime.datetime.now(CST)
    today = now.date()
    if not os.environ.get('FORCE'):
        try:
            old = json.load(open(OUT, encoding='utf-8'))
            if old.get('date') == today.strftime('%Y-%m-%d') and str(old.get('generated_at', ''))[11:16] >= '08:30':
                print('今日已生成（%s），跳过' % old.get('generated_at'))
                return
        except Exception:
            pass
    yest = today - datetime.timedelta(days=1)
    sh = 0 if today.weekday() == 0 else 14  # 周一取周日 00:00（覆盖周末），其余取昨日 14:00
    start = datetime.datetime(yest.year, yest.month, yest.day, sh, 0, tzinfo=CST).timestamp() * 1000
    end = datetime.datetime(today.year, today.month, today.day, 8, 30, tzinfo=CST).timestamp() * 1000

    raw = fetch(yest.strftime('%Y-%m-%d')) + fetch(today.strftime('%Y-%m-%d'))
    seen, items = set(), []
    for it in raw:
        pid = it.get('id')
        if pid in seen:
            continue
        seen.add(pid)
        ts = int(it.get('pubDate') or 0)
        if start <= ts <= end:
            items.append({'id': pid, 'title': (it.get('title') or '').strip(), 'ts': ts})

    groups = {}
    for it in items:
        t = it['title']
        if QUOTE.search(t) or SECONDARY.search(t):
            continue
        th = theme_of(t)
        typ = classify_type(t)
        if th is None or typ in ('其他', '宏观'):
            continue
        lvl = classify_level(t)
        if lvl == '海外' and th not in OVERSEA_KEEP:
            continue
        if typ == '利空':
            continue
        new = classify_new(t)
        verif = '硬' if re.search(r'中标|订单|签约|合同|涨价|提价|获批|产能|投产|价格', t) else '软'
        s = score(typ, lvl, new, verif, True)
        g = groups.setdefault(th, {'n': 0, 'max': 0, 'best_type': typ, 'events': []})
        g['n'] += 1
        g['events'].append({'title': t, 'type': typ, 'level': lvl, 'strength': s,
                            'time': datetime.datetime.fromtimestamp(it['ts'] / 1000, CST).strftime('%m-%d %H:%M')})
        if s > g['max']:
            g['max'] = s
            g['best_type'] = typ

    ranked = []
    for th, g in groups.items():
        bonus = {'价格': 10, '政策': 5, '公司': 0}.get(g['best_type'], 0)
        ranked.append((g['max'] + 4 * min(g['n'], 5) + bonus, th, g))
    ranked.sort(reverse=True, key=lambda x: x[0])

    picks, used, picked = [], set(), set()
    for phase in (0, 1):
        limit = 3 if phase == 0 else 2
        for tscore, th, g in ranked:
            if len(picks) >= limit:
                break
            if th in picked:
                continue
            kws, con, ind, stocks = THEMES[th]
            if not stocks:
                continue
            target, indirect = None, False
            if g['best_type'] == '公司':
                titles = [e['title'] for e in g['events']]
                for t in titles:
                    for code, name in stocks:
                        if name in t:
                            target = (code, name)
                            break
                    if target:
                        break
                if not target:
                    if phase == 0:
                        continue  # 第一轮只做能精确映射的公司消息
                    target, indirect = stocks[0], True  # 不足2只时用主题龙头间接补位
            else:
                target = stocks[0]
            if not target or target[0] in used:
                continue
            code, name = target
            ev = sorted(g['events'], key=lambda x: -x['strength'])[:2]
            prefix = '主题龙头（间接）：' if indirect else ''
            reason = prefix + '%s类催化（%d条消息）：%s' % (g['best_type'], g['n'], ev[0]['title'][:60])
            picks.append({
                'code': code, 'name': name, 'theme': th, 'type': g['best_type'],
                'level': ev[0]['level'], 'strength': int(round(g['max'])),
                'score': round(tscore, 1), 'indirect': indirect,
                'reason': reason,
                'events': ['[%s] %s' % (e['time'], e['title'][:70]) for e in ev],
            })
            used.add(code)
            picked.add(th)
    picks = picks[:3]

    out = {
        'date': today.strftime('%Y-%m-%d'),
        'generated_at': now.strftime('%Y-%m-%d %H:%M'),
        'window': '%s %02d:00 ~ %s 08:30' % (yest.strftime('%m-%d'), sh, today.strftime('%m-%d')),
        'cutoff': '08:30',
        'picks': picks,
        'themes': [{'theme': th, 'score': round(ts, 1), 'n': g['n'], 'type': g['best_type']}
                   for ts, th, g in ranked[:8]],
        'disclaimer': '消息面仅作排序与避雷参考，不构成投资建议；历史回测无稳定alpha，据此交易风险自负。',
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('生成 %d 只 -> %s（窗口 %s，原始 %d 条）' % (len(picks), OUT, out['window'], len(items)))
    for p in picks:
        print('  %s %s [%s/%s] 强度%d 主题分%.1f' % (p['code'], p['name'], p['theme'], p['type'], p['strength'], p['score']))


if __name__ == '__main__':
    main()
