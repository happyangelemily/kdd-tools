#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建 24b(/iː/稀有) 和 27b(/juː/稀有)：修正词表分类 + 实验室卡片不换行 + curL。"""
import re, subprocess

BASE = "/mnt/e/儿童教育/英语/自然拼读/"
TPL = BASE + "29-ei-rare.html"

def wcard(c1, vw, c2, ipa, zh, word):
    inner = (f'<span class="cn-c">{c1}</span>' if c1 else '') + f'<span class="u-v">{vw}</span>' + (f'<span class="cn-c">{c2}</span>' if c2 else '')
    return (f'<div style="background:rgba(255,210,0,.06);border:1px solid rgba(255,210,0,.25);border-radius:10px;padding:10px 14px;text-align:center">'
            f'<div style="font-size:1.2em;font-weight:bold">{inner}</div>'
            f'<div style="color:#888;font-size:.7em;margin-top:2px">{ipa} {zh}</div>'
            f'<span class="speak-btn" onclick="spk(&#39;{word}&#39;)" style="display:inline-block;margin-top:4px">🔊</span></div>')

def split(word, vw):
    i = word.find(vw)
    return word[:i], word[i+len(vw):]

def block(h3, desc, words):
    cards = ''.join(wcard(split(w, vw)[0], vw, split(w, vw)[1], ipa, zh, w) for (w, vw, ipa, zh) in words)
    return (f'<h3>{h3}</h3>\n'
            f'<div class="story-speech"><p>{desc}</p></div>\n'
            f'<div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin:12px 0">{cards}</div>')

def build_story(intro, blocks, summary):
    return (f'<div class="section active" id="sec-story"><div class="glass">\n'
            f'<h2>📖 稀有收藏夹</h2>\n'
            f'<div class="story-speech"><p>{intro}</p></div>\n'
            + '\n'.join(blocks) + '\n'
            f'<div class="story-speech"><p>{summary}</p></div>\n'
            f'</div></div>')

def build(path, title, h1, subtitle, intro, blocks, summary,
          lab_sound, lab_sub, sort_title, sort_sub, bins, bin_divs, cap_map,
          lab_data, sort_words, quiz, book_title, book_sub, book_pages, easter, book_prefix, new_words):
    raw = open(TPL, encoding="utf-8").read()

    raw = raw.replace('/eɪ/ · 稀有写法 | 自然拼读', title, 1)
    raw = raw.replace('<h1>📦 /eɪ/ · 稀有写法收藏夹</h1><p class="subtitle">a_e 和 ai ay 之外，还有这些「少见」的 /eɪ/ 写法</p>',
                      f'<h1>📦 {h1}</h1><p class="subtitle">{subtitle}</p>', 1)

    # 故事
    s = raw.index('<!-- ===== STORY ===== -->'); e = raw.index('<!-- ===== LAB ===== -->')
    raw = raw[:s] + '<!-- ===== STORY ===== -->\n' + build_story(intro, blocks, summary) + '\n\n' + raw[e:]

    # 实验室标题
    raw = raw.replace('<h2>🧪 /eɪ/ 稀有写法实验室</h2><p style="color:#aaa;margin-bottom:8px">点击卡片听发音！ea / ey / eigh / ei 都能发 /eɪ/</p>',
                      f'<h2>🧪 {lab_sound} 稀有写法实验室</h2><p style="color:#aaa;margin-bottom:8px">{lab_sub}</p>', 1)
    # 分拣
    raw = raw.replace('<h2>🎯 分拣：/eɪ/ 用哪个稀有写法？</h2>', f'<h2>{sort_title}</h2>', 1)
    raw = raw.replace('<p class="sort-hint">读单词，听出 /eɪ/ 是哪个字母组合，拖到对应框</p>', f'<p class="sort-hint">{sort_sub}</p>', 1)
    sb_s = raw.index('<div class="sort-bins">'); sb_e = raw.index('<div class="sort-feedback"')
    raw = raw[:sb_s] + '<div class="sort-bins">\n' + bin_divs + '\n</div>\n' + raw[sb_e:]
    # 绘本标题
    raw = raw.replace('<h2>📚 A Sleigh Ride</h2><p style="color:#aaa;margin-bottom:8px;text-align:center">一本 /eɪ/ 稀有写法绘本 🥩</p>',
                      f'<h2>📚 {book_title}</h2><p style="color:#aaa;margin-bottom:8px;text-align:center">{book_sub}</p>', 1)
    # 彩蛋
    es = raw.index('<!-- ===== EASTER EGG ===== -->'); ee = raw.index('</div></div>', es) + len('</div></div>')
    raw = raw[:es] + '<!-- ===== EASTER EGG ===== -->\n' + easter + '\n' + raw[ee:]

    # CSS 修复：实验室卡片不换行
    raw = raw.replace('overflow-wrap:break-word;word-break:break-word', 'white-space:nowrap', 1)
    raw = raw.replace('.lab-card .word{font-size:1.2em!important}', '.lab-card .word{white-space:nowrap}', 1)

    def rb(ms, me, new):
        nonlocal raw
        i = raw.index(ms); j = raw.index(me)
        raw = raw[:i] + new + raw[j:]

    rb("var labData=", "var curL=", f"var labData={lab_data};\n")
    # curL：labData 首键
    first_key = re.match(r"\{'([a-z]+)':", lab_data).group(1)
    raw = raw.replace("var curL='ea';", f"var curL='{first_key}';", 1)
    rb("var sortWords=[", "var selectedWord", f"var sortWords=[\n{sort_words}\n];\n")
    rb("var quizPool=[", "var qS=", f"var quizPool=[{quiz}];\n")
    rb("var bp_cp=0,bp_pages=[", "var bp_reading", f"var bp_cp=0,bp_pages=[\n{book_pages}\n];;\n")

    raw = raw.replace("book/29-page", f"book/{book_prefix}-page", 1)
    raw = raw.replace("['binEA','binEY','binEIGH','binEI']", bins)
    raw = raw.replace("{'ea':'EA','ey':'EY','eigh':'EIGH','ei':'EI'}", cap_map)

    anchor = "'cuube':'words/cuube.mp3','cutte':'words/cutte.mp3',"
    wend = raw.index(anchor) + len(anchor)
    raw = raw[:wend] + ",".join(new_words) + "," + raw[wend:]

    open(BASE+path, "w", encoding="utf-8").write(raw)
    return raw

# ============ 24b /iː/ 稀有 ============
ei_w = [('ceiling','ei','/ˈsiːlɪŋ/','天花板'),('receive','ei','/rɪˈsiːv/','收到'),('deceive','ei','/dɪˈsiːv/','欺骗'),('seize','ei','/siːz/','抓住'),('receipt','ei','/rɪˈsiːt/','收据'),('perceive','ei','/pəˈsiːv/','察觉'),('conceive','ei','/kənˈsiːv/','构想'),('protein','ei','/ˈprəʊtiːn/','蛋白质'),('caffeine','ei','/ˈkæfiːn/','咖啡因'),('deceit','ei','/dɪˈsiːt/','欺骗'),('conceit','ei','/kənˈsiːt/','自负')]
ey_w = [('key','ey','/kiː/','钥匙'),('keyboard','ey','/ˈkiːbɔːd/','键盘')]
i_w  = [('machine','i','/məˈʃiːn/','机器'),('police','i','/pəˈliːs/','警察'),('pizza','i','/ˈpiːtsə/','披萨'),('ski','i','/skiː/','滑雪'),('litre','i','/ˈliːtə/','升'),('marine','i','/məˈriːn/','海洋的'),('magazine','i','/ˌmæɡəˈziːn/','杂志'),('sardine','i','/sɑːˈdiːn/','沙丁鱼'),('vaccine','i','/ˈvæksiːn/','疫苗'),('routine','i','/ruːˈtiːn/','日常')]
ae_w  = [('aesthetic','ae','/iːsˈθetɪk/','美学的'),('anaemia','ae','/əˈniːmiə/','贫血(英式)'),('paediatric','ae','/ˌpiːdiˈætrɪk/','儿科的(英式)')]

blocks_24b = [
 block('📦 ei → /iː/', '<b>ei</b> 发 /iː/ 的词不多，但很常用：', ei_w[:3]),
 block('📦 ey → /iː/', '<b>ey</b> 发 /iː/ 极少，就 <b>key</b> 一个词（ey 更多发 /i/ 如 monkey，或 /eɪ/ 如 they）：', ey_w[:1]),
 block('📦 i → /iː/', '单个 <b>i</b> 也发 /iː/——大多是外来词：', i_w[:3]),
 block('📦 ae → /iː/（🔒 后续学习）', '<b>ae</b> 发 /iː/ 只在英式拼写里（美式拼成 e）——都是学术词，🔒 先认识不考：', ae_w),
]

def lab(words):
    return '{' + ','.join(f"'{w}':{{label:'{w} {zh[:2]}',dg:'{vw}',words:[['{w}','{zh}']]}}" for (w,vw,ipa,zh) in words) + '}'

# labData 手工构造（label 用代表 emoji）
lab_24b = ("{'ei':{label:'ei 🏠',dg:'ei',words:"
           + str([[w,zh] for (w,vw,ipa,zh) in ei_w]) +
           "},'ey':{label:'ey 🔑',dg:'ey',words:"
           + str([[w,zh] for (w,vw,ipa,zh) in ey_w]) +
           "},'i':{label:'i 🍕',dg:'i',words:"
           + str([[w,zh] for (w,vw,ipa,zh) in i_w]) +
           "},'ae':{label:'ae 🔒',dg:'ae',words:"
           + str([[w,zh] for (w,vw,ipa,zh) in ae_w]) + "}}")

sort_24b = "  {w:'ceiling',t:'ei'},\n  {w:'receive',t:'ei'},\n  {w:'seize',t:'ei'},\n  {w:'key',t:'ey'},\n  {w:'keyboard',t:'ey'},\n  {w:'machine',t:'i'},\n  {w:'police',t:'i'},\n  {w:'pizza',t:'i'},\n  {w:'ski',t:'i'}"
bins_24b = "['binEI','binEY','binI']"
bin_divs_24b = ('<div class="sort-bin" id="binEI" onclick="clickToBin(&#39;ei&#39;)"><div class="sort-bin-label" style="color:#ffd200">ei</div><div id="binEIItems"></div></div>\n'
                '<div class="sort-bin" id="binEY" onclick="clickToBin(&#39;ey&#39;)"><div class="sort-bin-label" style="color:#ffd200">ey</div><div id="binEYItems"></div></div>\n'
                '<div class="sort-bin" id="binI" onclick="clickToBin(&#39;i&#39;)"><div class="sort-bin-label" style="color:#ffd200">i</div><div id="binIItems"></div></div>')
cap_24b = "{'ei':'EI','ey':'EY','i':'I'}"

quiz_24b = ("{t:'find',q:'receive 中的 ei 发什么音？',w:'receive',o:['/iː/ (see)','/eɪ/ (eight)','/e/ (bed)','/aɪ/'],a:0,x:'receive 的 ei 发 /iː/！但 vein 的 ei 发 /eɪ/——ei 有两种声音。'},"
"{t:'find',q:'key 中的 ey 发什么音？',w:'key',o:['/eɪ/ (they)','/iː/ (see)','/aɪ/ (fly)','/i/ (monkey)'],a:1,x:'key 的 ey 发 /iː/。注意：they 的 ey 发 /eɪ/，monkey 的 ey 发 /i/——ey 有三种声音！'},"
"{t:'find',q:'monkey 中的 ey 发什么音？',w:'monkey',o:['/iː/','/i/','/eɪ/','/aɪ/'],a:1,x:'monkey 的 ey 发 /i/（短音）！不是 /iː/。ey 发 /iː/ 的只有 key 等极少数。'},"
"{t:'find',q:'下面哪个词的 i 发 /iː/？',o:['sit','machine','pig','win'],a:1,x:'machine 的 i 发 /iː/！sit/pig/win 的 i 都发短音 /ɪ/。'},"
"{t:'find',q:'police 中 i 发什么音？',w:'police',o:['/ɪ/ (sit)','/aɪ/ (like)','/iː/ (see)','/e/'],a:2,x:'police 的 i 发 /iː/！'},"
"{t:'spell',q:'/kiː/（钥匙）的正确拼写是？',o:['kee','key','kei','kie'],a:1,x:'key 用 ey 拼写！ey 在这里发 /iː/。'},"
"{t:'spell',q:'/rɪˈsiːv/（收到）的正确拼写是？',o:['receve','receive','recieve','receave'],a:1,x:'receive 用 ei 拼写——注意是 ei 不是 ie！'},"
"{t:'find',q:'下面哪个词含 ei 发 /iː/？',o:['vein','ceiling','eight','grey'],a:1,x:'ceiling 的 ei 发 /iː/。vein 的 ei 发 /eɪ/，eight 是 eigh，grey 是 ey。'},"
"{t:'listen',q:'🔊 听发音：这个词的 i 发 /iː/ 还是 /ɪ/？',w:'pizza',o:['/iː/','/ɪ/','/aɪ/','/e/'],a:0,x:'pizza 读 /ˈpiːtsə/，i 发 /iː/！'},"
"{t:'choose',q:'下面哪个是 /iː/ 的稀有写法？',o:['ee','ea','ie','ey'],a:3,x:'ey 是稀有写法。ee/ea/ie 都是常见写法。'}")

book_24b = ("{s:'🔑😊',t:'A Key',x:'I <span class=\"dg-hl\">receive</span> a <span class=\"dg-hl\">key</span>.<br>It is a shiny <span class=\"dg-hl\">key</span>.<br>What can it open?'},\n"
"{s:'🤖😊',t:'A Machine',x:'I see a big <span class=\"dg-hl\">machine</span>.<br>It sits under the <span class=\"dg-hl\">ceiling</span>.<br>The <span class=\"dg-hl\">key</span> fits!'},\n"
"{s:'🍕😊',t:'Pizza!',x:'The <span class=\"dg-hl\">key</span> turns.<br>Out comes a hot <span class=\"dg-hl\">pizza</span>!<br>What a treat!'},\n"
"{s:'😊🔑',t:'So Glad',x:'I am so glad.<br>I share the <span class=\"dg-hl\">pizza</span>.<br>What a good day!'},\n"
"{s:'📖✨',t:'Words We Met',x:'<div class=\"glossary-grid\"><div class=\"gi\"><div class=\"gw\">key <span class=\"speak-btn\" onclick=\"spk(&#39;key&#39;);event.stopPropagation()\" style=\"width:18px;height:18px;font-size:.5em\">🔊</span></div><div class=\"gm\">ey /iː/</div><div class=\"gz\">钥匙 🔑</div></div><div class=\"gi\"><div class=\"gw\">receive <span class=\"speak-btn\" onclick=\"spk(&#39;receive&#39;);event.stopPropagation()\" style=\"width:18px;height:18px;font-size:.5em\">🔊</span></div><div class=\"gm\">ei /iː/</div><div class=\"gz\">收到 📬</div></div><div class=\"gi\"><div class=\"gw\">machine <span class=\"speak-btn\" onclick=\"spk(&#39;machine&#39;);event.stopPropagation()\" style=\"width:18px;height:18px;font-size:.5em\">🔊</span></div><div class=\"gm\">i /iː/</div><div class=\"gz\">机器 🤖</div></div><div class=\"gi\"><div class=\"gw\">ceiling <span class=\"speak-btn\" onclick=\"spk(&#39;ceiling&#39;);event.stopPropagation()\" style=\"width:18px;height:18px;font-size:.5em\">🔊</span></div><div class=\"gm\">ei /iː/</div><div class=\"gz\">天花板 🏠</div></div><div class=\"gi\"><div class=\"gw\">pizza <span class=\"speak-btn\" onclick=\"spk(&#39;pizza&#39;);event.stopPropagation()\" style=\"width:18px;height:18px;font-size:.5em\">🔊</span></div><div class=\"gm\">i /iː/</div><div class=\"gz\">披萨 🍕</div></div></div>'}")

easter_24b = ('<div class="section" id="sec-easter"><div class="glass"><h2>🥚 彩蛋：ey 的三张脸</h2>\n'
'<div class="story-speech"><p>同一个 <b style="color:#ffd200">ey</b>，能发三个音！看它「变脸」：</p></div>\n'
'<div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:14px 0">\n'
'<div style="background:rgba(255,210,0,.06);border:2px solid rgba(255,210,0,.3);border-radius:14px;padding:14px 18px;text-align:center"><div style="font-size:1.5em;font-weight:bold;color:#ffd200">key</div><div style="color:#ffd200;margin:4px 0">/iː/ 😊</div><span class="speak-btn" onclick="spk(&#39;key&#39;)">🔊</span></div>\n'
'<div style="background:rgba(105,240,174,.06);border:2px solid rgba(105,240,174,.3);border-radius:14px;padding:14px 18px;text-align:center"><div style="font-size:1.5em;font-weight:bold;color:#69f0ae">they</div><div style="color:#69f0ae;margin:4px 0">/eɪ/ 😎</div><span class="speak-btn" onclick="spk(&#39;they&#39;)">🔊</span></div>\n'
'<div style="background:rgba(79,195,247,.06);border:2px solid rgba(79,195,247,.3);border-radius:14px;padding:14px 18px;text-align:center"><div style="font-size:1.5em;font-weight:bold;color:#4fc3f7">monkey</div><div style="color:#4fc3f7;margin:4px 0">/i/ 😲</div><span class="speak-btn" onclick="spk(&#39;monkey&#39;)">🔊</span></div>\n'
'</div>\n'
'<div class="story-speech"><p>🧠 <b>口诀：</b>ey 多数发 /i/（monkey），有时发 /eɪ/（they），极少发 /iː/（key）。见一个认一个！</p></div>\n'
'</div></div>')

new_24b = ["'ceiling':'words/ceiling.mp3'","'receive':'words/receive.mp3'","'deceive':'words/deceive.mp3'","'seize':'words/seize.mp3'","'receipt':'words/receipt.mp3'","'perceive':'words/perceive.mp3'","'conceive':'words/conceive.mp3'","'protein':'words/protein.mp3'","'caffeine':'words/caffeine.mp3'","'key':'words/key.mp3'","'keyboard':'words/keyboard.mp3'","'machine':'words/machine.mp3'","'police':'words/police.mp3'","'pizza':'words/pizza.mp3'","'ski':'words/ski.mp3'","'litre':'words/litre.mp3'","'marine':'words/marine.mp3'","'magazine':'words/magazine.mp3'","'sardine':'words/sardine.mp3'","'vaccine':'words/vaccine.mp3'","'routine':'words/routine.mp3'","'monkey':'words/monkey.mp3'","'deceit':'words/deceit.mp3'","'conceit':'words/conceit.mp3'","'aesthetic':'words/aesthetic.mp3'","'anaemia':'words/anaemia.mp3'","'paediatric':'words/paediatric.mp3'"]

build("24b-ee-rare.html",
    title='/iː/ · 稀有写法 | 自然拼读', h1='/iː/ · 稀有写法收藏夹',
    subtitle='e_e 和 ee ea ie 之外，还有这些「少见」的 /iː/ 写法',
    intro='你已经学过 /iː/ 最常见的写法：e_e（these）和 ee ea ie（tree · read · field）。但英语里 /iː/ 还有一些「少见」的写法，就像藏在柜子里的<b style="color:#ffd200">稀有宝贝</b>。今天把它们全找出来！',
    blocks=blocks_24b,
    summary='🎯 <b>总结：</b>/iː/ 一共有 3 类常用稀有写法 + 1 类🔒（ae），每个词都不多，见一个记一个就好。看到它们时别慌——它们只是「少见」，不是「乱来」！',
    lab_sound='/iː/', lab_sub='点击卡片听发音！ei / ey / i / ae 都能发 /iː/（实验室收全所有词）',
    sort_title='🎯 分拣：/iː/ 用哪个稀有写法？', sort_sub='读单词，听出 /iː/ 是哪个字母组合，拖到对应框',
    bins=bins_24b, bin_divs=bin_divs_24b, cap_map=cap_24b, lab_data=lab_24b, sort_words=sort_24b,
    quiz=quiz_24b, book_title="A Shiny Key", book_sub='一本 /iː/ 稀有写法绘本 🔑',
    book_pages=book_24b, easter=easter_24b, book_prefix='24b', new_words=new_24b)
print("24b 重建完成")

# ============ 27b /juː/ 稀有 ============
eu_w  = [('museum','eu','/mjuːˈziːəm/','博物馆'),('feud','eu','/fjuːd/','世仇'),('neutral','eu','/ˈnjuːtrəl/','中立的'),('deuce','eu','/djuːs/','平分(英式)'),('eucalyptus','eu','/ˌjuːkəˈlɪptəs/','桉树')]
eau_w = [('beautiful','eau','/ˈbjuːtɪfl/','美丽的'),('beauty','eau','/ˈbjuːti/','美丽'),('beautician','eau','/bjuːˈtɪʃn/','美容师')]
ui_w  = [('nuisance','ui','/ˈnjuːsns/','讨厌的事'),('pursuit','ui','/pəˈsjuːt/','追求(英式)')]

blocks_27b = [
 block('📦 eu → /juː/', '<b>eu</b> 发 /juː/ 的词（注意 Europe 的 eu 发 /jʊə/，不是 /juː/）：', eu_w[:2]),
 block('📦 eau → /juː/', '<b>eau</b> 发 /juː/ 就这几个词（都来自 beau 好看）：', eau_w[:2]),
 block('📦 ui → /juː/（英式）', '<b>ui</b> 发 /juː/ 极少（英式；ui 更多发 /uː/ 见 fruit，suit 也读 /suːt/）：', ui_w[:1]),
]

lab_27b = ("{'eu':{label:'eu 🏛️',dg:'eu',words:"
           + str([[w,zh] for (w,vw,ipa,zh) in eu_w]) +
           "},'eau':{label:'eau 🌸',dg:'eau',words:"
           + str([[w,zh] for (w,vw,ipa,zh) in eau_w]) +
           "},'ui':{label:'ui 😖',dg:'ui',words:"
           + str([[w,zh] for (w,vw,ipa,zh) in ui_w]) + "}}")

sort_27b = "  {w:'museum',t:'eu'},\n  {w:'feud',t:'eu'},\n  {w:'neutral',t:'eu'},\n  {w:'beautiful',t:'eau'},\n  {w:'beauty',t:'eau'},\n  {w:'beautician',t:'eau'},\n  {w:'nuisance',t:'ui'},\n  {w:'pursuit',t:'ui'}"
bins_27b = "['binEU','binEAU','binUI']"
bin_divs_27b = ('<div class="sort-bin" id="binEU" onclick="clickToBin(&#39;eu&#39;)"><div class="sort-bin-label" style="color:#ffd200">eu</div><div id="binEUItems"></div></div>\n'
                '<div class="sort-bin" id="binEAU" onclick="clickToBin(&#39;eau&#39;)"><div class="sort-bin-label" style="color:#ffd200">eau</div><div id="binEAUItems"></div></div>\n'
                '<div class="sort-bin" id="binUI" onclick="clickToBin(&#39;ui&#39;)"><div class="sort-bin-label" style="color:#ffd200">ui</div><div id="binUIItems"></div></div>')
cap_27b = "{'eu':'EU','eau':'EAU','ui':'UI'}"

quiz_27b = ("{t:'find',q:'museum 中的 eu 发什么音？',w:'museum',o:['/juː/','/uː/','/əʊ/','/aʊ/'],a:0,x:'museum 的 eu 发 /juː/！'},"
"{t:'find',q:'feud 中的 eu 发什么音？',w:'feud',o:['/uː/','/juː/','/e/','/əʊ/'],a:1,x:'feud 的 eu 发 /juː/！'},"
"{t:'find',q:'beautiful 中的 eau 发什么音？',w:'beautiful',o:['/juː/','/əʊ/','/eɪ/','/aʊ/'],a:0,x:'beautiful 的 eau 发 /juː/（beau = /bjuː/）！'},"
"{t:'spell',q:'/ˈbjuːti/（美丽）的正确拼写是？',o:['beuty','beauty','buety','beauti'],a:1,x:'beauty 用 eau 拼写！eau 发 /juː/。'},"
"{t:'find',q:'Europe 中的 eu 发什么音？',w:'europe',o:['/juː/','/jʊə/','/əʊ/','/e/'],a:1,x:'Europe 的 eu 发 /jʊə/（不是 /juː/）！eu 发 /juː/ 要看 museum / feud。'},"
"{t:'choose',q:'/juː/ 一共有几种写法？',o:['2种','4种','6种以上','只有1种'],a:2,x:'/juː/ 有 u_e、u、ue、ew、eu、eau、ui……六种以上！'},"
"{t:'listen',q:'🔊 听发音：这个词的 eu 发 /juː/ 还是 /uː/？',w:'museum',o:['/juː/','/uː/','/əʊ/','/aʊ/'],a:0,x:'museum 读 /mjuːˈziːəm/，eu 发 /juː/！'},"
"{t:'find',q:'nuisance 中的 ui 发什么音？',w:'nuisance',o:['/juː/','/uː/','/ɪ/','/aɪ/'],a:0,x:'nuisance 的 ui 发 /juː/（英式）！'},"
"{t:'find',q:'suit 中的 ui 发什么音？',w:'suit',o:['/juː/','/uː/','/ɪ/','/aɪ/'],a:1,x:'suit 的 ui 发 /uː/（现代读音）！不是 /juː/。ui 发 /juː/ 的极少，就 nuisance 最稳。'},"
"{t:'find',q:'beauty 中 eau 发什么音？',w:'beauty',o:['/əʊ/ (plateau)','/juː/ (cute)','/eɪ/','/aʊ/'],a:1,x:'beauty 的 eau 发 /juː/。但 plateau 的 eau 发 /əʊ/——eau 有两种声音！'}")

book_27b = ("{s:'🏛️😊',t:'A Museum',x:'We visit a <span class=\"dg-hl\">museum</span>.<br>It is so big.<br>What a <span class=\"dg-hl\">beautiful</span> place!'},\n"
"{s:'🎨😊',t:'Beautiful Art',x:'We see <span class=\"dg-hl\">beautiful</span> art.<br>Every room is a <span class=\"dg-hl\">beauty</span>.<br>Wow! we say.'},\n"
"{s:'🐝😊',t:'A Nuisance',x:'A little bug is a <span class=\"dg-hl\">nuisance</span>.<br>It flies around us.<br>We shoo it away.'},\n"
"{s:'😊🏛️',t:'So Glad',x:'We are so glad.<br>The <span class=\"dg-hl\">museum</span> was <span class=\"dg-hl\">beautiful</span>.<br>What a good day!'},\n"
"{s:'📖✨',t:'Words We Met',x:'<div class=\"glossary-grid\"><div class=\"gi\"><div class=\"gw\">museum <span class=\"speak-btn\" onclick=\"spk(&#39;museum&#39;);event.stopPropagation()\" style=\"width:18px;height:18px;font-size:.5em\">🔊</span></div><div class=\"gm\">eu /juː/</div><div class=\"gz\">博物馆 🏛️</div></div><div class=\"gi\"><div class=\"gw\">beautiful <span class=\"speak-btn\" onclick=\"spk(&#39;beautiful&#39;);event.stopPropagation()\" style=\"width:18px;height:18px;font-size:.5em\">🔊</span></div><div class=\"gm\">eau /juː/</div><div class=\"gz\">美丽的 🌸</div></div><div class=\"gi\"><div class=\"gw\">beauty <span class=\"speak-btn\" onclick=\"spk(&#39;beauty&#39;);event.stopPropagation()\" style=\"width:18px;height:18px;font-size:.5em\">🔊</span></div><div class=\"gm\">eau /juː/</div><div class=\"gz\">美丽 💎</div></div><div class=\"gi\"><div class=\"gw\">nuisance <span class=\"speak-btn\" onclick=\"spk(&#39;nuisance&#39;);event.stopPropagation()\" style=\"width:18px;height:18px;font-size:.5em\">🔊</span></div><div class=\"gm\">ui /juː/</div><div class=\"gz\">讨厌的事 😖</div></div></div>'}")

easter_27b = ('<div class="section" id="sec-easter"><div class="glass"><h2>🥚 彩蛋：eau 的两张脸</h2>\n'
'<div class="story-speech"><p>同一个 <b style="color:#ffd200">eau</b>，能发两个音！看它「变脸」：</p></div>\n'
'<div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:14px 0">\n'
'<div style="background:rgba(255,210,0,.06);border:2px solid rgba(255,210,0,.3);border-radius:14px;padding:14px 18px;text-align:center"><div style="font-size:1.5em;font-weight:bold;color:#ffd200">beauty</div><div style="color:#ffd200;margin:4px 0">/juː/ 😊</div><span class="speak-btn" onclick="spk(&#39;beauty&#39;)">🔊</span></div>\n'
'<div style="background:rgba(79,195,247,.06);border:2px solid rgba(79,195,247,.3);border-radius:14px;padding:14px 18px;text-align:center"><div style="font-size:1.5em;font-weight:bold;color:#4fc3f7">plateau</div><div style="color:#4fc3f7;margin:4px 0">/əʊ/ 😲</div><span class="speak-btn" onclick="spk(&#39;plateau&#39;)">🔊</span></div>\n'
'</div>\n'
'<div class="story-speech"><p>🧠 <b>口诀：</b>eau 在 beauty 里发 /juː/，在 plateau 里发 /əʊ/。见一个记一个！</p></div>\n'
'</div></div>')

new_27b = ["'museum':'words/museum.mp3'","'feud':'words/feud.mp3'","'neutral':'words/neutral.mp3'","'beautiful':'words/beautiful.mp3'","'beauty':'words/beauty.mp3'","'beautician':'words/beautician.mp3'","'nuisance':'words/nuisance.mp3'","'pursuit':'words/pursuit.mp3'","'europe':'words/europe.mp3'","'suit':'words/suit.mp3'","'plateau':'words/plateau.mp3'","'deuce':'words/deuce.mp3'","'eucalyptus':'words/eucalyptus.mp3'"]

build("27b-eu-rare.html",
    title='/juː/ · 稀有写法 | 自然拼读', h1='/juː/ · 稀有写法收藏夹',
    subtitle='u_e 和 ue ew 之外，还有这些「少见」的 /juː/ 写法',
    intro='你已经学过 /juː/ 最常见的写法：u_e（cute）和 ue ew（due · few）。但英语里 /juː/ 还有一些「少见」的写法，就像藏在柜子里的<b style="color:#ffd200">稀有宝贝</b>。今天把它们全找出来！',
    blocks=blocks_27b,
    summary='🎯 <b>总结：</b>/juː/ 一共有 3 类稀有写法，每个词都不多，见一个记一个就好。看到它们时别慌——它们只是「少见」，不是「乱来」！',
    lab_sound='/juː/', lab_sub='点击卡片听发音！eu / eau / ui 都能发 /juː/（实验室收全所有词）',
    sort_title='🎯 分拣：/juː/ 用哪个稀有写法？', sort_sub='读单词，听出 /juː/ 是哪个字母组合，拖到对应框',
    bins=bins_27b, bin_divs=bin_divs_27b, cap_map=cap_27b, lab_data=lab_27b, sort_words=sort_27b,
    quiz=quiz_27b, book_title="A Museum Day", book_sub='一本 /juː/ 稀有写法绘本 🏛️',
    book_pages=book_27b, easter=easter_27b, book_prefix='27b', new_words=new_27b)
print("27b 重建完成")

# 校验
for fn in ["24b-ee-rare.html","27b-eu-rare.html"]:
    raw = open(BASE+fn, encoding="utf-8").read()
    blocks = re.findall(r'<script>(.*?)</script>', raw, re.DOTALL)
    main = max(blocks, key=len) if blocks else ""
    open("/tmp/chk.js","w",encoding="utf-8").write(main)
    r = subprocess.run(["node","--check","/tmp/chk.js"], capture_output=True, text=True)
    # curL 校验
    s = raw.index("var labData="); e = raw.index("var curL=")
    keys = re.findall(r"'([a-z]+)':\{label:", raw[s:e])
    curL = re.search(r"var curL='([a-z]+)';", raw).group(1)
    print(f"{fn}: 键={keys} curL={curL} {'✅' if curL in keys else '❌'} | node退出码 {r.returncode} | nowrap={('white-space:nowrap' in raw and '!important' not in raw.split('lab-card .word')[1][:40])}")
