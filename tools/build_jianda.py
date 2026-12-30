# -*- coding: utf-8 -*-
"""以法答网 v1.4.10 单文件工程为基准，重建「检答网精选荟萃」。"""
import re, json, os, datetime

ART = "/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dab-245a994b6000"
SRC = os.path.join(ART, "fada_src/apk/www/index.html")
DATA_JS = os.path.join(ART, "JD_DATA.js")
OUT = "/workspace/检答网APP"
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

s = open(SRC, encoding="utf-8").read()
data_src = open(DATA_JS, encoding="utf-8").read()
m = re.search(r"window\.JD_DATA\s*=\s*(\[[\s\S]*\])\s*;", data_src)
arr = json.loads(m.group(1))
assert len(arr) == 150, len(arr)
assert all(x.get("url") for x in arr)

log = []
def rep(old, new, label="", required=True):
    global s
    n = s.count(old)
    if required and n == 0:
        raise RuntimeError("未找到待替换片段: " + (label or old[:80]))
    s = s.replace(old, new)
    log.append((label or old[:50], n))

# 1. 替换内联数据块（含 186 条法答网数据 → 150 条最高检官方数据）
i0 = s.index('<script id="__fada_data">')
i1 = s.index("</script>", i0) + len("</script>")
new_data_block = (
    '<script id="__jd_data">\n'
    '// 检答网精选荟萃 — 官方数据源：最高人民检察院官网「检答网集萃」公开目录\n'
    '// 采集时间：%s　共 %d 条　全部条目附官方原文链接，可逐条回溯\n' % (NOW, len(arr))
    + data_src.strip() + "\n</script>"
)
s = s[:i0] + new_data_block + s[i1:]
log.append(("内联数据块 186→150", 1))

# 2. 品牌与标识（精确替换，避免触碰法律条文里的“最高人民法院”）
rep("<title>法答网精选答问</title>", "<title>检答网精选荟萃 · 非官方学习汇编</title>")
rep('content="#F4F8FC"', 'content="#0B2F63"')
rep("<!-- 数据动态加载：window.FADA_DATA 由同源 data.js 提供（最后同步时间：2026-12-24 09:14:20　共 186 条） -->",
    "<!-- 官方数据源：最高人民检察院官网「检答网集萃」· 共 150 条 · 非官方学习汇编 -->")
rep("window.FADA_DATA", "window.JD_DATA")
rep("__fadaFontB64", "__jdFontB64")
rep("_FADA_FONT_KEYS", "_JD_FONT_KEYS")
rep("FADAVersion", "JDVersion")
rep("fada_sync", "jd_sync")
rep("fada_lastcheck", "jd_lastcheck")
rep("fada_ver_prompted", "jd_ver_prompted")
rep("fada_cloud_data_v1", "jd_cloud_data_v1")
rep("fada_sel", "jd_sel")
rep("fada_files", "jd_files")
rep("fada_dl", "jd_dl")
rep("fada_push", "jd_push")
rep("fada_vercheck", "jd_vercheck")
rep("fada_fs", "jd_fs")
rep("fada_theme", "jd_theme")
rep("fada_export_pref", "jd_export_pref")
rep("fada_msgs", "jd_msgs")
rep("fada_notified", "jd_notified")
rep("FADA_FEEDBACK_EMAIL", "JD_FEEDBACK_EMAIL")
rep("FADA_VERSION_CODE", "JD_VERSION_CODE")
rep("fada:updated", "jd:updated", required=False)
rep("'法答网精选答问'", "'检答网精选荟萃'", required=False)
rep("法答网精选答问", "检答网精选荟萃")
rep("<b>法答网有最新答复</b>", "<b>检答网有最新答疑</b>")
rep("法答网 · 最新答复推送", "检答网精选荟萃 · 最新答疑推送")
rep("法答网最新答复推送 · 点击一条查看该批答复", "检答网官方答疑推送 · 点击一条查看原文")
rep("最高人民法院 · 检答网精选荟萃 · 共 ", "最高人民检察院官网 · 检答网精选荟萃 · 共 ")
rep("检答网精选荟萃 · 内容源自最高人民法院官网", "检答网精选荟萃 · 内容源自最高人民检察院官网「检答网集萃」")
rep("网页演示版 Demo", "非官方学习汇编 · 仅供学习研究参考")
rep("【法答网显示问题】", "【检答网精选荟萃显示问题】")
rep("法答网作为便捷高效的业务交流和学习平台", "检答网作为便捷高效的业务交流和学习平台", required=False)
rep("法答网", "检答网")
rep("连接最高人民法院官网…", "连接最高人民检察院官网…")
rep("连接 court.gov.cn…", "连接 spp.gov.cn…")
rep("数据来源：最高人民法院官网 court.gov.cn", "数据来源：最高人民检察院官网 spp.gov.cn / jcrb.com")
rep("本地 '+DATA.length+' 条问答与官网保持同步", "本地 '+DATA.length+' 条官方答疑与最高检官网保持同步")
rep("来源：最高人民法院官网 检答网精选荟萃 · 共 ", "来源：最高人民检察院官网「检答网集萃」· 共 ")
rep("来源：'+esc(q.source||'最高人民法院官网')", "来源：'+esc(q.source||'最高人民检察院官网')")
rep("最高人民法院 · 加载中…", "最高人民检察院官网 · 加载中…")
rep("最高人民法院 · 检答网精选荟萃", "最高人民检察院官网 · 检答网精选荟萃", required=False)

# 3. 检察藏蓝主题变量
rep("--blue-50:#F2F8FE; --blue-100:#E6F1FC; --blue-200:#D3E7FA; --blue-300:#AED4F5;",
    "--blue-50:#EEF3FA; --blue-100:#DCE7F4; --blue-200:#BED2EA; --blue-300:#93B4DC;")
rep("--blue-400:#7FB8EE; --blue-500:#4E9BE4; --blue-600:#2E7FD0; --blue-700:#1F63A8;",
    "--blue-400:#5B8CC7; --blue-500:#2C63A8; --blue-600:#164A8A; --blue-700:#0B2F63;")
rep("--ink:#1C2E40; --ink-2:#587087; --ink-3:#93A8BB;",
    "--ink:#10243E; --ink-2:#4B6480; --ink-3:#879CB2;")
rep("--bg:#F4F8FC; --card:#FFFFFF; --line:#E7F0F8; --line-2:#D8E7F3;",
    "--bg:#F2F5FA; --card:#FFFFFF; --line:#E2EAF4; --line-2:#CFDCEB;")
rep("rgba(31,99,168,", "rgba(11,47,99,")
rep("#1F63A8", "#0B2F63", required=False)
rep("#2E7FD0", "#164A8A", required=False)

# 4. 原始链接贯通：normalizeQA / buildMD / exportPDF / 阅读页 / 下载页
rep("consultant:x.consultant||'', expert:x.expert||''\n    };",
    "consultant:x.consultant||'', expert:x.expert||'',\n      url:x.url||'', source:x.source||''\n    };",
    "normalizeQA 增加 url/source")
rep("var s='# '+title+'\\n\\n> 来源：最高人民检察院官网「检答网集萃」· 共 '+list.length+' 条\\n\\n---\\n\\n';\n  list.forEach(function(q,i){s+='## '+(i+1)+'. '+q.question+'\\n\\n- 批次：第'+q.batch+'批 '+(q.batchTitle||'')+'\\n- 分类：'+(q.topic||'')+'\\n'+(q.date?'- 日期：'+q.date+'\\n':'')+'\\n'+q.answer+'\\n\\n';if(q.expert)s+='> 答疑专家：'+q.expert+'\\n\\n';s+='---\\n\\n'});",
    "var s='# '+title+'\\n\\n> 来源：最高人民检察院官网「检答网集萃」· 共 '+list.length+' 条\\n> 非官方学习汇编 · 仅供学习研究参考\\n\\n---\\n\\n';\n  list.forEach(function(q,i){s+='## '+(i+1)+'. '+q.question+'\\n\\n- 分类：'+(q.topic||'')+'\\n'+(q.date?'- 原发日期：'+q.date+'\\n':'')+(q.consultant?'- 咨询人：'+q.consultant+'\\n':'')+(q.expert?'- 答疑人：'+q.expert+'\\n':'')+'\\n'+q.answer+'\\n\\n';if(q.url)s+='- 官方原文链接：'+q.url+'\\n\\n';s+='---\\n\\n'});",
    "buildMD 增加原始链接")

# PDF 标题区副标题：按年份/分类而非批次
rep("""    var batches=[],subTxt=[];
    list.forEach(function(q){if(q.batch&&batches.indexOf(q.batch)<0)batches.push(q.batch)});
    if(batches.length===1)subTxt.push('第'+batches[0]+'批'+(list.length===1&&list[0].id?'　第'+list[0].id+'问':''));
    else if(batches.length>1)subTxt.push('第'+batches[0]+'—'+batches[batches.length-1]+'批');
    subTxt.push('共 '+list.length+' 条');""",
    """    var years=[],subTxt=[];
    list.forEach(function(q){if(q.batch&&years.indexOf(q.batch)<0)years.push(q.batch)});
    if(years.length===1)subTxt.push(years[0]+'年');
    else if(years.length>1)subTxt.push(years[years.length-1]+'—'+years[0]+'年');
    subTxt.push('共 '+list.length+' 条');""",
    "PDF 副标题按年份")

# PDF 每条末尾追加官方原文链接（小字号折行，确保可提取）
rep("""      tail.forEach(function(t){
        ensure();style(14,C.muted);
        doc.text(t,RIGHT,y,{align:'right',charSpace:0});
        y+=lh;row++;
      });
    });""",
    """      tail.forEach(function(t){
        ensure();style(14,C.muted);
        doc.text(t,RIGHT,y,{align:'right',charSpace:0});
        y+=lh;row++;
      });
      if(q.url){
        var ul='官方原文链接：'+q.url;
        var uls=wrap(ul,10,CW,CW);
        uls.forEach(function(line){
          ensure();style(10,C.muted);
          doc.text(line,ML,y,{charSpace:0});
          y+=lh*0.7;row++;
        });
      }
    });""",
    "PDF 每条追加官方原文链接")

# 阅读页：来源区显示链接并加跳转按钮
rep("""'<div style="margin-top:26px;padding-top:16px;border-top:1px solid var(--line);font-size:11.5px;color:var(--ink-3);line-height:1.8">来源：'+esc(q.source||'最高人民检察院官网')+'<br>答疑专家：'+esc(q.expert||'—')+'　咨询人：'+esc(q.consultant||'—')+'</div>'+
    '<div style="display:flex;gap:8px;margin-top:18px"><button class="sbtn pdf" style="flex:1" data-dl-one="pdf">下载本条 PDF</button><button class="sbtn md" style="flex:1" data-dl-one="md">下载本条 MD</button></div></div>';""",
    """'<div style="margin-top:26px;padding-top:16px;border-top:1px solid var(--line);font-size:11.5px;color:var(--ink-3);line-height:1.8">来源：'+esc(q.source||'最高人民检察院官网「检答网集萃」')+'<br>答疑人：'+esc(q.expert||'—')+'　咨询人：'+esc(q.consultant||'—')+(q.url?'<br>官方原文：'+esc(q.url):'')+'</div>'+
    '<div style="display:flex;gap:8px;margin-top:18px;flex-wrap:wrap">'+(q.url?'<a class="sbtn pdf" style="flex:1 1 100%;text-align:center;text-decoration:none" href="'+esc(q.url)+'" target="_blank" rel="noopener">查看官方原文 ↗</a>':'')+'<button class="sbtn pdf" style="flex:1" data-dl-one="pdf">下载本条 PDF</button><button class="sbtn md" style="flex:1" data-dl-one="md">下载本条 MD</button></div></div>';""",
    "阅读页显示原始链接并可跳转")
rep("答疑专家：", "答疑人：")

# 导出文件名与下载页来源
rep("var title=list.length===1?('第'+list[0].batch+'批_'+list[0].id):('检答网精选荟萃_'+list.length+'条');",
    "var title=list.length===1?(String(list[0].question||'检答网答疑').replace(/[\\\\/:*?\"<>|]/g,'').slice(0,30)):('检答网精选荟萃_'+list.length+'条');",
    "单条导出文件名")

rep("'<div class=\"s\">最高人民检察院官网 · 检答网精选荟萃 · 共 '+list.length+' 条</div>'",
    "'<div class=\"s\">最高人民检察院官网 · 检答网精选荟萃 · 共 '+list.length+' 条 · 每条附官方原文链接</div>'",
    "下载页来源说明", required=False)

# 下载页 vdoc 每条也带原文链接
rep(
    """    h+='<div class="vdoc-meta">第'+(x.b||x.batch)+'批'+(x.t||x.topic?' · '+esc(x.t||x.topic):'')+(x.d||x.date?' · '+esc(x.d||x.date):'')+'</div>';\n    h+='<div class="vdoc-q">'+(i+1)+'. '+esc(q)+'</div>';\n    h+='<div class="vdoc-a">'+esc(ans)+'</div>';\n    if(sign)h+='<div class="vdoc-sign">'+sign+'</div>';\n    h+='</div>';""",
    """    h+='<div class="vdoc-meta">'+((x.batch||x.b)?(x.batch||x.b)+'年':'')+(x.t||x.topic?' · '+esc(x.t||x.topic):'')+(x.d||x.date?' · '+esc(x.d||x.date):'')+'</div>';\n    h+='<div class="vdoc-q">'+(i+1)+'. '+esc(q)+'</div>';\n    h+='<div class="vdoc-a">'+esc(ans)+'</div>';\n    if(sign)h+='<div class="vdoc-sign">'+sign+'</div>';\n    if(x.url)h+='<div class="vdoc-sign"><a href="'+esc(x.url)+'" target="_blank" rel="noopener" style="color:var(--blue-600);word-break:break-all">官方原文链接：'+esc(x.url)+' ↗</a></div>';\n    h+='</div>';""",
    "vdoc 条目附原文链接"
)

# 版本更新候选地址：改为检答网发布通道（同源优先 + Gitee 备用）
rep("""  var APP_VERSION = '1.4.10';

  // 候选线上基址（按优先级）。用户名已设为 pingan-sudong。
  var CANDIDATES = [
    'https://gitee.com/sudong22/fada-knowledge/raw/master/',                // Gitee（国内主通道）
    'https://pingan-sudong.github.io/fada-knowledge/',                      // GitHub Pages（海外/备用）
    'https://a2180a04e7ff343b6.app.workbuddy.host/?sharecode=DL3U4NK3IF'  // workbuddy（兜底）
  ];""",
    """  var APP_VERSION = '2.0.2';

  // 检答网精选荟萃版本更新通道（同源优先，线上备用）
  var CANDIDATES = [
    './',                                                          // 同源 version.json（网页端/部署后主通道）
    'https://gitee.com/sudong22/jianda-knowledge/raw/master/'      // 线上备用通道
  ];""",
    "版本更新通道")

# 末尾「云端数据自同步」替换为检答网官网直连自动采集解析（无手工源）
i0 = s.index("/* 云端数据自同步 · 拉取线上最新 data.js")
i1 = s.index("</script>", i0)
sync_block = r"""/* 检答网精选荟萃 · 官方直连自动采集解析（无手工源，手机直连 spp.gov.cn / jcrb.com）
   每天 08:00、20:00 附近随机触发一次，随机秒级延迟；按 URL 去重增量合并，保留官方原文链接。 */
(function(){
  var LS='jd_cloud_data_v1', CACHE='jd_data_v1', META='jd_meta_v1';
  var OFFICIAL='https://www.spp.gov.cn/zhuanlan/jdwjc/';
  function nativeHttp(){
    var C=window.Capacitor;
    function pick(o){return o&&typeof o.get==='function'?o:null;}
    if(C&&C.Plugins){var h=pick(C.Plugins.CapacitorHttp)||pick(C.Plugins.Http);if(h)return h;}
    return pick(window.CapacitorHttp);
  }
  function get(url){
    var H=nativeHttp();
    if(H){return Promise.resolve(H.get({url:url,headers:{'User-Agent':'Mozilla/5.0'},timeout:15000})).then(function(r){
      return typeof r.data==='string'?r.data:JSON.stringify(r.data||{});});}
    return fetch(url,{cache:'no-store'}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.text();});
  }
  function strip(h){
    h=h.replace(/<script[\s\S]*?<\/script>/gi,'').replace(/<style[\s\S]*?<\/style>/gi,'');
    h=h.replace(/<br\s*\/?>/gi,'\n').replace(/<\/p>/gi,'\n').replace(/<\/div>/gi,'\n').replace(/<[^>]+>/g,'');
    h=h.replace(/&nbsp;/g,' ').replace(/&ldquo;/g,'“').replace(/&rdquo;/g,'”').replace(/&amp;/g,'&')
       .replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"');
    return h.split('\n').map(function(x){return x.replace(/^[ \t　]+|[ \t　]+$/g,'')}).filter(Boolean).join('\n');
  }
  function parseBody(body,url,date,title){
    var cat='',ask=[],ans=[],asker='',ansr='',unit='',phase='head';
    var lines=body.split('\n');
    function head(line){
      var m=line.match(/^\s*(?:[\u4e00-\u9fa5·、（）()\s]{0,36}?(?:答疑意见|答复意见|解答意见))[:：]\s*(.*)$/);
      if(m){var pre=line.slice(0,m.index[0]);return ['',(pre.indexOf('检察')>=0||pre.indexOf('专家组')>=0)?pre.replace(/[:：\s]+$/,'') :'',m[1]];}
      m=line.match(/^\s*(?:答疑人|解答专家|答复专家|答疑专家)[:：]?\s*([\u4e00-\u9fa5·]{2,6})\s*[（(]([^）)]+)[）)]\s*[:：]?\s*(.*)$/);
      if(m)return [m[1],m[2],m[3]];
      m=line.match(/^\s*(?:答疑人|解答专家|答复专家|答疑专家)[:：]?\s*([\u4e00-\u9fa5·]{2,6})\s*[:：]\s*(.*)$/);
      if(m)return [m[1],'',m[2]];
      m=line.match(/^\s*解答专家([\u4e00-\u9fa5·]{2,6})[:：]\s*(.*)$/);
      if(m)return [m[1],'',m[2]];
      return null;
    }
    lines.forEach(function(line){
      if(phase==='head'){
        var m=line.match(/^咨询类[别型][:：]?\s*(.+)$/);if(m){cat=m[1].trim();return;}
        m=line.match(/^咨询内[容题][:：]?\s*(.*)$/);if(m){phase='ask';if(m[1].trim())ask.push(m[1].trim());return;}
        var h=head(line);if(h){phase='ans';ansr=h[0];unit=h[1];if(h[2])ans.push(h[2]);return;}
        phase='ask';
      }
      if(phase==='ask'){
        var cm=line.match(/^咨询类[别型][:：]?\s*(.+)$/);if(cm){cat=cm[1].trim();return;}
        var am=line.match(/[（(]\s*咨询人[:：]\s*(.+?)\s*[）)]/);
        if(am){asker=am[1].trim();line=line.replace(am[0],'').trim();}
        var h2=head(line);
        if(h2&&!ans.length){phase='ans';ansr=h2[0];unit=h2[1];if(h2[2])ans.push(h2[2]);return;}
        if(line)ask.push(line);
      }else ans.push(line);
    });
    var q=ask.join('\n').trim().replace(/^[>\s]*咨询内[容题][:：]\s*/,'');
    var a=ans.join('\n').trim();
    if(!q||!a)return null;
    var year=(date||'').match(/^20\d\d/), y=year?Number(year[0]):0;
    var expert=ansr?((unit?unit+' ':'')+ansr):unit;
    var uid=(url.match(/t(\d{8})_(\d+)/)||[]);
    return {
      id:uid?(uid[1]+'_'+uid[2]):('jd_'+encodeURIComponent(url).slice(-32)),
      batch:y, batchTitle:y?(y+'年'):'', topic:cat||'综合', category:cat||'',
      question:title||q.slice(0,60), askContent:q, consultant:asker,
      answerer:ansr, answerUnit:unit, expert:expert, answer:a,
      url:url, source:'最高人民检察院官网 · 检答网集萃', date:date||''
    };
  }
  function discover(){
    return get(OFFICIAL+'index.shtml').then(function(h){
      var m=h.match(/createPageHTML\('page_div',(\d+),/), total=m?Math.min(Number(m[1]),8):1;
      var pages=[Promise.resolve(h)];
      for(var i=2;i<=total;i++)pages.push(get(OFFICIAL+'index_'+i+'.shtml').catch(function(){return ''}));
      return Promise.all(pages);
    }).then(function(list){
      var out=[],seen={};
      list.forEach(function(h){
        var re=/<li>\s*<a href="([^"]+)"[^>]*>([^<]+)<\/a>\s*<span>(20\d\d-\d\d-\d\d)<\/span>\s*<\/li>/g,m;
        while((m=re.exec(h))){
          if(!/\/spp\/zhuanlan\/20\d{4}\/t20\d{6}_\d+\.shtml$/.test(m[1]))continue;
          var u=m[1].indexOf('http')===0?m[1]:('https://www.spp.gov.cn'+(m[1].indexOf('/')===0?'':'/')+m[1]);
          if(!seen[u]){seen[u]=1;out.push({url:u,title:m[2].trim(),date:m[3]})}
        }
      });
      return out;
    });
  }
  function fetchOne(rec){
    return get(rec.url).then(function(h){
      var m=h.match(/id="fontzoom"[^>]*>([\s\S]*?)<\/div>\s*/)||h.match(/class="font6"([\s\S]*?)id="ozoom"/);
      if(!m)return null;
      return parseBody(strip(m[1]).split('\n').filter(function(x){return x.trim()!=='>'&&x.trim()!=='<div'}).join('\n'),
        rec.url,rec.date,rec.title);
    }).catch(function(){return null});
  }
  function localNow(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)+' '+('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2)}
  // 归一化比对：链接协议/域名/尾斜杠与标题标点差异都视为同一条，防止把已收录条目误报为新答疑
  function normKey(u){return String(u||'').replace(/^https?:\/\//,'').replace(/^www\./,'').replace(/\/+$/,'')}
  function normTitle(t){return String(t||'').replace(/[\s　"'“”‘’·《》<>（）()：:，,。.、\-—]/g,'')}
  function run(){
    var cached=[];
    try{cached=JSON.parse(localStorage.getItem(CACHE)||'[]')}catch(e){}
    var base=(window.JD_DATA||[]).concat(cached);
    var known={},knownTitle={};
    base.forEach(function(x){if(x.url)known[normKey(x.url)]=1;if(x.question)knownTitle[normTitle(x.question)]=1});
    discover().then(function(tasks){
      var need=tasks.filter(function(t){return !known[normKey(t.url)]&&!knownTitle[normTitle(t.title)]});
      if(!need.length){
        localStorage.setItem('jd_sync',localNow());
        try{localStorage.setItem(META,JSON.stringify({lastSync:localNow(),count:base.length}))}catch(e){}
        return;
      }
      return Promise.all(need.slice(0,40).map(fetchOne)).then(function(got){
        var fresh=got.filter(Boolean).filter(function(x){return !known[normKey(x.url)]&&!knownTitle[normTitle(x.question)]});
        if(fresh.length){
          var merged=base.concat(fresh);
          try{localStorage.setItem(CACHE,JSON.stringify(fresh));localStorage.setItem(META,JSON.stringify({lastSync:localNow(),count:merged.length}))}catch(e){}
          window.dispatchEvent(new CustomEvent('jd:updated',{detail:fresh}));
        }
        localStorage.setItem('jd_sync',localNow());
      });
    }).catch(function(){});
  }
  function due(){
    var last=localStorage.getItem('jd_sync');
    if(!last)return true;
    var d=new Date(last.replace(' ','T')+':00');
    return (Date.now()-d.getTime())>12*3600*1000;
  }
  function schedule(){
    var d=new Date(),h=d.getHours();
    var target=new Date(d);
    if(h<8)target.setHours(8,Math.floor(Math.random()*50)+5,Math.floor(Math.random()*60),0);
    else if(h<20)target.setHours(20,Math.floor(Math.random()*50)+5,Math.floor(Math.random()*60),0);
    else{target.setDate(target.getDate()+1);target.setHours(8,Math.floor(Math.random()*50)+5,Math.floor(Math.random()*60),0)}
    setTimeout(function(){run();schedule()},Math.max(60000,target.getTime()-Date.now()));
  }
  setTimeout(function(){if(due())run();schedule()},1500);
})();
"""
s = s[:i0] + sync_block + s[i1:]
log.append(("官网直连自动采集解析", 1))


# 批次文案 → 年度文案（检答网按原发年份组织）
rep("var full='最高人民法院 · '+DATA.length+' 条 · '+Object.keys(batches()).length+' 批 · 已同步 '+LS.get('jd_sync','2026-12-19 08:06');",
    "var yrs=Object.keys(batches()).sort();var yrTxt=yrs.length?(yrs[0]+'—'+yrs[yrs.length-1]+'年'):'';var full='最高人民检察院官网 · '+DATA.length+' 条 · '+yrTxt+' · 已同步 '+LS.get('jd_sync','2026-12-30 12:00');",
    "顶部副标题")
rep("var short='最高人民法院 · '+DATA.length+' 条 · '+Object.keys(batches()).length+' 批';",
    "var short='最高人民检察院官网 · '+DATA.length+' 条';", "顶部短标题")
rep("\">第'+b+'批<span class=\"n\">'+c+'</span></div>'", "\">'+b+'年<span class=\"n\">'+c+'</span></div>'", "筛选条年度")
rep("('第'+S.batch+'批')", "(S.batch+'年')", "面包屑年度")
rep("<span class=\"badge\">第'+q.batch+'批</span>", "<span class=\"badge\">'+q.batch+'年</span>", "列表卡片年度")
rep("<span class=\"badge\">第'+q.batch+'批 '+esc(q.batchTitle||'')+'</span>",
    "<span class=\"badge\">'+q.batch+'年 '+esc(q.batchTitle&&q.batchTitle!==q.batch+'年'?q.batchTitle:'')+'</span>", "阅读页年度")
rep("<span class=\"pr-t\">第'+q.batch+'批 · ", "<span class=\"pr-t\">'+q.batch+'年 · ", "下载预览年度")
rep("if(q.batch)meta.push('第'+q.batch+'批'+(q.batchTitle?'（'+q.batchTitle+'）':''));",
    "if(q.batch)meta.push(q.batch+'年'+(q.batchTitle&&q.batchTitle!==q.batch+'年'?'（'+q.batchTitle+'）':''));", "PDF meta 年度")
rep("'第'+latest.batch+'批：'+latest.title", "latest.batch+'年：'+latest.title", "推送提示年度")
rep("<span class=\"badge\">第'+m.batch+'批</span>", "<span class=\"badge\">'+m.batch+'年</span>", "消息页年度")
rep(">第'+m.batch+'批</span>", ">'+m.batch+'年</span>", "消息详情年度", required=False)

# 版本号统一：与 APK versionName 2.0.2 / versionCode 22 完全一致
rep("'1.4.5'", "'2.0.2'", "旧版默认版本号兜底")
rep("""  window.JDVersion = {
    check: check, current: APP_VERSION, candidates: CANDIDATES,
    showBanner: showBanner, showUpdateDialog: showUpdateDialog
  };""",
"""  window.JD_VERSION_CODE = 22;
  window.JDVersion = {
    check: check, current: APP_VERSION, versionCode: 22, candidates: CANDIDATES,
    showBanner: showBanner, showUpdateDialog: showUpdateDialog
  };""", "暴露版本号与版本码")

# 更新页：清除法答网残留文案，网页端与 App 端均显示当前版本号
rep("内容更新 · 直连最高人民法院官网", "内容更新 · 直连最高人民检察院官网", "更新页品牌口径")
rep("(inNativeApp()? '<div class=\"card-sec\"><div class=\"sec-h\">版本更新</div>'+",
    "'<div class=\"card-sec\"><div class=\"sec-h\">版本更新</div>'+", "版本区块全端可见")
rep("</div></div>'+ '' : '')+", "</div></div>'+", "版本区块拼接收尾")
rep("LS.get('jd_sync','2026-12-19 08:06')", "LS.get('jd_sync','2026-12-30 12:00')", "默认同步时间")

# 消息中心整改：不预置假消息，仅在真正新增官方答疑时生成通知，点击直达正文
rep("""// 推送消息：按批次生成，read 状态持久化；点击一条消一条，全部读完红点消失
var MSG_SEED=[
  {id:'m41',batch:41,title:'依据海商法第一百零三条确定的应当适用的法律能否被当事人协议排除适用？',time:'2026-12-19 08:06'},
  {id:'m40',batch:40,title:'专利授权确权行政案件中，如何核实不同权利要求的优先权？',time:'2026-12-18 16:32'},
  {id:'m39',batch:39,title:'关于民事诉讼中电子数据审查认定的若干答复',time:'2026-12-17 10:15'}
];
""",
"""// 推送消息：仅在官网同步或版本更新带来新增官方答疑时生成，不预置任何假消息
""", "移除假消息种子")
rep("msgs:LS.get('jd_msgs',null)||MSG_SEED.map(function(m){return {id:m.id,batch:m.batch,title:m.title,time:m.time,read:false}})",
    "msgs:LS.get('jd_msgs_v3',[])", "消息初始化")
rep("function saveMsgs(){LS.set('jd_msgs',S.msgs)}",
r"""function saveMsgs(){LS.set('jd_msgs_v3',S.msgs)}
function msgYear(m){return m.batch||((m.date||m.time||'').match(/^20\d\d/)||[null,''])[1]||'官方'}
function notifyNewAnswers(fresh){
  if(!fresh||!fresh.length)return 0;
  var have={};S.msgs.forEach(function(m){if(m.qid)have[m.qid]=1});
  var added=0;
  fresh.forEach(function(q){
    if(!q||!q.id||have[q.id])return;
    have[q.id]=1;
    S.msgs.unshift({id:'n_'+q.id,qid:q.id,
      batch:q.batch||((q.date||'').match(/^20\d\d/)||[null,''])[1],
      date:q.date||'',title:q.question||'',time:nowStr(),url:q.url||'',read:false});
    added++;
  });
  if(added){S.msgs.sort(function(a,b){return String(b.time||'').localeCompare(String(a.time||''))});saveMsgs();updateBadge()}
  return added;
}
function baselineNewAnswers(){
  // 内置数据只作为基线写入，绝不生成通知；只有官网实时同步新增才走 notifyNewAnswers
  LS.set('jd_known_ids_v3',DATA.map(function(q){return q.id}));
}
try{localStorage.removeItem('jd_msgs');localStorage.removeItem('jd_msgs_v2');localStorage.removeItem('jd_notified');localStorage.removeItem('jd_known_ids_v2')}catch(e){}""",
"新增通知生成与基线")
rep("$('#toastText').textContent=latest.batch+'年：'+latest.title;",
    "$('#toastText').textContent=msgYear(latest)+'年：'+latest.title;", "弹窗年份")
rep("$('#tipDesc').textContent='检测到 '+u.length+' 条新答复，点击查看';",
    "$('#tipDesc').textContent='检测到 '+u.length+' 条新答疑，点击查看';", "顶部提示文案")
rep("检答网官方答疑推送 · 点击一条查看原文", "仅推送新增官方答疑 · 点击一条查看正文", "消息页副标题")
rep("'<div style=\"display:flex;align-items:center;gap:8px\"><span class=\"badge\">'+m.batch+'年</span>",
    "'<div style=\"display:flex;align-items:center;gap:8px\"><span class=\"badge\">'+msgYear(m)+'年</span>", "未读年份")
rep("点击查看该批答复 ›", "点击查看答疑原文 ›", "未读提示")
rep("<p>消息已全部读完</p><p>暂无新答复推送</p>",
    "<p>暂无新答疑通知</p><p>版本更新或官网新增答疑时自动提醒</p>", "空状态文案")
rep("color:var(--blue-700)\">'+m.batch+'年</span>",
    "color:var(--blue-700)\">'+msgYear(m)+'年</span>", "已读年份")
rep("已读 · '+read.length+'</div>", "历史通知 · '+read.length+'</div>", "已读分组")
rep("""function openMessage(id){
  var m=S.msgs.filter(function(x){return x.id===id})[0];if(!m)return;
  m.read=true;saveMsgs();hideToast();updateBadge();
  // 跳到该批次的答复列表
  S.tab='all';S.batch=String(m.batch);S.topic='all';S.query='';$('#searchInput').value='';$('#searchClear').classList.remove('show');
  S.view='list';S.page=1;renderAll();window.scrollTo(0,0);
}""",
"""function openMessage(id){
  var m=S.msgs.filter(function(x){return x.id===id})[0];if(!m)return;
  m.read=true;saveMsgs();hideToast();updateBadge();
  if(m.qid&&DATA.some(function(q){return q.id===m.qid})){openReader(m.qid);window.scrollTo(0,0);return}
  if(m.url){window.open(m.url,'_blank','noopener');return}
  S.view='message';renderAll();
}""", "点击直达正文")
rep(".toast{position:fixed;top:calc(14px + env(safe-area-inset-top,0px));",
    ".toast{position:fixed;bottom:calc(78px + env(safe-area-inset-bottom,0px));top:auto;pointer-events:none;",
    "通知条改为手机底部居中，不遮挡顶部标题/搜索栏")
rep("transform:translate(-50%,-140%);width:calc(100% - 28px);max-width:492px;",
    "transform:translate(-50%,140%);width:calc(100% - 28px);max-width:492px;",
    "通知条从下方滑入")
rep(".toast.show{transform:translate(-50%,0)}",
    ".toast.show{transform:translate(-50%,0);pointer-events:auto}", "通知条仅显示时接收点击")
rep('<div class="ta">法</div>', '<div class="ta">检</div>', "通知条图标去法答网残留")
rep("if(S.autoPush && toNotify().length)setTimeout(function(){showNewTip();showToast()},2200);",
    "/* 启动时绝不弹通知：只有官网实时同步到新答疑（jd:updated）才提示 */",
    "移除启动假通知弹窗")
rep("""  $('#toast').classList.add('show');
  markNotified(u.map(function(m){return m.id})); // 弹出即标记，刷新/重开不再重复弹""",
"""  $('#toast').classList.add('show');
  clearTimeout(showToast._t);showToast._t=setTimeout(hideToast,6000);
  markNotified(u.map(function(m){return m.id})); // 弹出即标记，刷新/重开不再重复弹""",
"通知条自动收起")
rep("updateBadge();renderAll();",
"""function normKey(u){return String(u||'').replace(/^https?:\\/\\//,'').replace(/^www\\./,'').replace(/\\/+$/,'')}
function normTitle(t){return String(t||'').replace(/[\\s　"'“”‘’·《》<>（）()：:，,。.、\\-—]/g,'')}
window.addEventListener('jd:updated',function(e){
  var fresh=(e&&e.detail)||[];
  if(!fresh.length)return;
  var known={},knownTitle={};
  DATA.forEach(function(q){
    if(q.url)known[normKey(q.url)]=1;
    if(q.question)knownTitle[normTitle(q.question)]=1;
  });
  var add=fresh.filter(function(q){return q&&q.url&&!known[normKey(q.url)]&&!knownTitle[normTitle(q.question)]});
  if(!add.length)return;
  DATA=add.concat(DATA);
  DATA.sort(function(a,b){return b.batch-a.batch||String(b.date||'').localeCompare(String(a.date||''))||String(a.id).localeCompare(String(b.id))});
  var n=notifyNewAnswers(add);
  var ids=LS.get('jd_known_ids_v3',[]);add.forEach(function(q){if(ids.indexOf(q.id)<0)ids.push(q.id)});LS.set('jd_known_ids_v3',ids);
  if(S.view==='list')renderAll();
  if(n)updateBadge(); // 只在铃铛内呈现，绝不弹横幅/顶部提示条
});
baselineNewAnswers();
updateBadge();renderAll();""", "挂载同步新增通知（严格去重、仅铃铛提醒）")

# PDF 标题字体：GB/T 9704 要求标题用 2 号小标宋（songti），正文用所选字体（默认仿宋）
rep("""    function style(size,col){
      doc.setFont(fn,'normal');doc.setFontSize(size);doc.setTextColor(col[0],col[1],col[2]);
    }""",
"""    function style(size,col,fontName){
      doc.setFont(fontName||fn,'normal');doc.setFontSize(size);doc.setTextColor(col[0],col[1],col[2]);
    }""", "PDF style 支持指定字体")
rep("""    function wrap(seg,size,firstW,restW){
      style(size,C.ink);""",
"""    function wrap(seg,size,firstW,restW,fontName){
      style(size,C.ink,fontName);""", "PDF wrap 支持指定字体")
rep("""    var mainTitle='检答网精选荟萃';""",
"""    var tfn='songti',tb64=(window.__jdFontB64||{})[tfn];
    if(!tb64){var te=document.getElementById('__lib_font_'+tfn);if(te)tb64=te.textContent.trim()}
    if(tb64){doc.addFileToVFS(tfn+'.ttf',tb64);doc.addFont(tfn+'.ttf',tfn,'normal')}else{tfn=fn}
    var mainTitle='检答网精选荟萃';""", "PDF 标题加载小标宋")
rep("""    style(22,C.ink);
    var TLH=22*1.4/72*25.4;
    var tLines=wrap(mainTitle,22,CW,CW);""",
"""    style(22,C.ink,tfn);
    var TLH=22*1.4/72*25.4;
    var tLines=wrap(mainTitle,22,CW,CW,tfn);""", "PDF 标题用小标宋渲染")

# ===== 通知收口：所有新增答疑提醒只在铃铛（消息中心）内呈现，彻底删除横幅与顶部提示条 =====
rep("""function updateBadge(){
  var b=$('#msgBadge'),n=unreadCount();
  if(n>0){b.textContent=n;b.classList.remove('hidden')}else{b.classList.add('hidden');b.textContent=''}
  var cb=$('#contentBadge');if(n>0)cb.classList.remove('hidden');else cb.classList.add('hidden');
}""",
"""function updateBadge(){
  var b=$('#msgBadge'),n=unreadCount();
  if(n>0){b.textContent=n;b.classList.remove('hidden')}else{b.classList.add('hidden');b.textContent=''}
  var cb=$('#contentBadge');if(cb)cb.classList.add('hidden');
}""", "角标仅保留在小铃铛")

rep("""function showToast(){
  var u=toNotify();if(!u.length)return;
  if(document.getElementById('mask').classList.contains('show'))return;  // 弹窗打开时不叠加通知，避免遮挡           // 只取未读且未提示过的
  var latest=u[0];
  $('#toastText').textContent=msgYear(latest)+'年：'+latest.title;
  $('#toast').classList.add('show');
  clearTimeout(showToast._t);showToast._t=setTimeout(hideToast,6000);
  markNotified(u.map(function(m){return m.id})); // 弹出即标记，刷新/重开不再重复弹
}
function hideToast(){$('#toast').classList.remove('show')}
function showNewTip(){
  var u=toNotify();if(!u.length)return;           // 无新推送则不再显示顶部提示条
  if(S.view==='list')$('#updateTip').classList.remove('hidden');
  $('#tipDesc').textContent='检测到 '+u.length+' 条新答疑，点击查看';
  updateBadge();
}""",
"""function showToast(){updateBadge()}
function hideToast(){}
function showNewTip(){updateBadge()}""", "废除底部推送横幅与顶部提示条")

rep("""      showToastText('诊断信息已复制，请粘贴到邮件、群聊或工单中。');""",
"""      showModal('<div class="m-ic ok">✓</div><h3>诊断信息已复制</h3><p class="sub">请粘贴到邮件、群聊或工单中</p><div class="m-actions"><button class="go" id="fbCopiedOk">知道了</button></div>');
      var cOk=$('#fbCopiedOk');if(cOk)cOk.onclick=closeModal;""", "复制反馈改为主动弹窗")
rep("""function showToastText(text){
  var td=$('#toastText');if(td)td.textContent=text;
  $('#toast').classList.add('show');
  setTimeout(hideToast,2600);
}""", "function showToastText(text){}", "移除 showToastText 横幅")

rep("""function openMessagePage(){hideToast();$('#updateTip').classList.add('hidden');S.view='message';renderAll();window.scrollTo(0,0)}""",
"""function openMessagePage(){S.view='message';renderAll();window.scrollTo(0,0)}""", "消息页入口")
rep("""  // 消息页不属于底部四栏，隐藏顶部筛选/工具/面包屑
  if(S.view!=='list')$('#updateTip').classList.add('hidden');
""", "  // 消息页不属于底部四栏，隐藏顶部筛选/工具/面包屑\n", "移除 renderAll 顶部提示条引用")
rep("""$('#toast').onclick=function(){var u=unreadMsgs();if(u.length)openMessage(u[0].id)};
$('#toastX').onclick=function(e){e.stopPropagation();hideToast()};
$('#tipX').onclick=function(){$('#updateTip').classList.add('hidden')};
$('#tipGo').onclick=function(){openMessagePage()};
""", "", "移除横幅与顶部提示条事件绑定")

rep("""  <div id="updateTip" class="update-tip hidden">
    <span class="spark">✨</span>
    <div class="u-main"><b>检答网有最新答疑</b><span id="tipDesc">检测到 3 条新答复，点击查看</span></div>
    <button id="tipGo">查看</button><button class="u-x" id="tipX">×</button>
  </div>

""", "", "删除顶部提示条 HTML")
rep("""<div class="toast" id="toast">
  <div class="ta">检</div>
  <div class="tb"><div class="tt">检答网精选荟萃 · 最新答疑推送</div><div class="td" id="toastText"></div></div>
  <button class="tx" id="toastX">×</button>
</div>
""", "", "删除底部推送横幅 HTML")
s = re.sub(r"/\* 推送通知 \*/\s*", "", s)
s = re.sub(r"\.toast[^{]*\{[^}]*\}\s*", "", s)
s = re.sub(r"\.update-tip[^{]*\{[^}]*\}\s*", "", s)
s = s.replace(".h-top,.searchbar,.update-tip,.filter-strip,.crumb,.toolrow,.read-toolbar",
              ".h-top,.searchbar,.filter-strip,.crumb,.toolrow,.read-toolbar")
log.append(("清理 toast/update-tip CSS", 1))

# ===== 手机不同屏幕比例 + 平板（竖屏/横屏）适配加固 =====
rep(".app{max-width:100%;border-radius:0;margin:0;min-height:100vh;overflow:hidden}",
    ".app{max-width:100%;border-radius:0;margin:0;min-height:100vh;overflow-x:hidden}", "宽屏不阻断 sticky 头部")
adapter_css = """
/* ===== 手机多比例 / 折叠屏 / 平板竖屏与横屏适配 ===== */
@media (max-width:767px){
  html,body{width:100%;max-width:100%;overflow-x:hidden}
  #app,header,.tabbar,.selbar,#content{max-width:100%}
  .filter-strip{max-width:100%;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}
  .app{padding-bottom:calc(76px + var(--safe-bottom))}
}
@media (min-width:600px) and (max-width:767px){
  .app{max-width:100%}
  .h-top,.searchbar,.filter-strip,.crumb,.toolrow,.read-toolbar,#content,.reader{max-width:600px;margin-left:auto;margin-right:auto}
  header{padding-left:max(16px,calc((100% - 600px)/2));padding-right:max(16px,calc((100% - 600px)/2))}
  .tabbar,.selbar{max-width:600px}
}
@media (min-width:768px) and (max-width:1023px){
  .app{--wide:min(calc(100% - 32px),880px);padding-bottom:calc(96px + var(--safe-bottom))}
  header{padding-top:calc(14px + var(--safe-top));padding-bottom:12px}
  .brand h1{font-size:21px}.brand p{font-size:12.5px}
  .icon-btn{width:44px;height:44px}.icon-btn svg{width:21px;height:21px}
  .searchbar{height:48px}
  .filter-strip{padding:14px 16px 8px}.chip{font-size:13.5px;padding:9px 18px}
  .toolrow{font-size:13px;padding:8px 16px 4px}
  .crumb{padding:2px 16px 0}
  .list{padding:10px 16px 18px;gap:0 14px}.qa{margin-bottom:14px}
  .qa-body{padding:16px 10px 16px 18px}.qa-q{font-size:15.5px}.qa-a{font-size:13.5px}
  .tabbar,.selbar{bottom:20px}.tab{font-size:11.5px;gap:4px}.tab svg{width:24px;height:24px}
}
@media (min-width:1024px){
  .app{--wide:1080px;padding-bottom:calc(104px + var(--safe-bottom))}
  header{padding-top:calc(16px + var(--safe-top));padding-bottom:14px}
  .brand h1{font-size:22px}.brand p{font-size:13px}
  .icon-btn{width:46px;height:46px}.icon-btn svg{width:22px;height:22px}
  .searchbar{height:50px}
  .filter-strip{padding:16px 20px 8px}.chip{font-size:14px;padding:9px 20px}
  .toolrow{font-size:13.5px;padding:8px 20px 4px}
  .crumb{padding:2px 20px 0}
  .list{padding:12px 20px 20px;gap:0 18px}.qa{margin-bottom:16px}
  .qa-body{padding:18px 12px 18px 20px}.qa-q{font-size:16px}.qa-a{font-size:14px}
  .reader .r-body{font-size:var(--rfs,17px)}
  .tabbar,.selbar{bottom:24px}.tab{font-size:12px}.tab svg{width:25px;height:25px}
}
@media (min-width:768px) and (max-height:600px){
  .app{padding-bottom:calc(82px + var(--safe-bottom))}
  .tabbar,.selbar{bottom:0;border-radius:0}
}
@media (min-width:768px){
  /* 宽屏悬浮底栏加实底与投影，避免半透明透出正文 */
  .tabbar,.selbar{background:#fff;box-shadow:0 -8px 28px rgba(11,47,99,.12)}
}
/* 阅读页下载/原文按钮：夜间与护眼主题下的独立配色，保证对比度 */
.reader .sbtn.pdf,.reader .sbtn.md{background:var(--rd-btn-bg);color:var(--rd-btn-fg);border-color:var(--rd-line2)}
.reader.night .sbtn.pdf{background:#33222A;color:#F2B4AC;border-color:#4E3239}
.reader.night .sbtn.md{background:#2A2438;color:#C9B2F0;border-color:#3E3556}
.reader.eye .sbtn.pdf{background:#FBF4F3;color:#A8433A;border-color:#EBD6D3}
.reader.eye .sbtn.md{background:#F1EBF8;color:#6B4E96;border-color:#DED2EE}
/* 夜间主题：页头、搜索框、底部导航与阅读页同步转深色 */
body.nightmode{background:#0D1319}
body.nightmode .app{background:#12181F;box-shadow:none}
body.nightmode header{background:rgba(18,24,31,.94);border-bottom-color:#27323C}
body.nightmode .brand h1{color:#E6EDF3}
body.nightmode .brand p{color:#8494A2}
body.nightmode .searchbar{background:#1A222B;border-color:#33404C;box-shadow:none}
body.nightmode .searchbar input{color:#C9D4DE}
body.nightmode .searchbar input::placeholder{color:#6B7B89}
body.nightmode .searchbar svg{color:#7E8E9C}
body.nightmode .searchbar .clr{background:#243040;color:#A3B3C1}
body.nightmode .icon-btn{background:#1A222B;border-color:#33404C;color:#8CC0EE}
body.nightmode .icon-btn .badge{border-color:#1A222B}
body.nightmode .tabbar{background:rgba(26,34,43,.97);border-top-color:#27323C}
body.nightmode .tab{color:#8494A2}
body.nightmode .tab.active{color:#8CC0EE}
body.nightmode .crumb,body.nightmode .toolrow{color:#8494A2}
body.nightmode .crumb .c.cur{color:#8CC0EE}
body.nightmode .toolrow .lnk{color:#8CC0EE}
body.nightmode .toolrow .count b{color:#8CC0EE}
/* ===== 字号设置真正生效：覆盖各断点写死的字号，统一由 --rfs / --rfsT 驱动 ===== */
.reader .r-body{font-size:var(--rfs,16px) !important;line-height:var(--rlh,1.95)}
.reader .r-title{font-size:var(--rfsT,19px) !important}
.read-toolbar .fs-ind{align-self:center;font-size:11.5px;color:var(--rd-ink3);background:var(--rd-btn-bg);border:1px solid var(--rd-line2);border-radius:9px;padding:5px 9px;font-variant-numeric:tabular-nums;min-width:46px;text-align:center;white-space:nowrap}
.read-toolbar button[data-rs="minus"],.read-toolbar button[data-rs="plus"]{font-weight:700;min-width:42px}
.read-toolbar button.on{background:var(--rd-btn-fg);color:var(--rd-card);border-color:var(--rd-btn-fg);font-weight:600}
</style>"""
_pos = s.rfind("</style>")
assert _pos > 0 and "多手机屏幕规格细粒度适配" in s[_pos-8000:_pos]
s = s[:_pos] + adapter_css + s[_pos:]
log.append(("多屏与平板适配样式", 1))
rep("检答网精选荟萃 · 最新答疑推送", "检答网精选荟萃 · 消息中心", required=False)

# ===== 阅读页主题：浅色 / 护眼 / 夜间，改为主题变量驱动，保证夜间正文与控件对比度 =====
rep(".reader .r-title{font-size:19px;line-height:1.5;font-weight:700;margin:0;color:var(--ink)}",
    ".reader .r-title{font-size:19px;line-height:1.5;font-weight:700;margin:0;color:var(--rd-ink)}", "标题颜色随主题")
rep(".reader .r-meta{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;font-size:11.5px;color:var(--ink-2);align-items:center}",
    ".reader .r-meta{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;font-size:11.5px;color:var(--rd-ink2);align-items:center}", "元信息颜色随主题")
rep(".reader .r-body{font-size:var(--rfs,16px);line-height:var(--rlh,1.95);color:var(--ink);white-space:pre-wrap;text-align:justify;word-break:break-word}",
    ".reader .r-body{font-size:var(--rfs,16px);line-height:var(--rlh,1.95);color:var(--rd-ink);white-space:pre-wrap;text-align:justify;word-break:break-word}", "正文颜色随主题")
rep(".reader.night{background:#12181F;color:#C9D4DE;min-height:100vh}",
    ".reader.night{background:#12181F;color:var(--rd-ink);min-height:100vh}", "夜间容器")
rep(".reader.night .r-title{color:#E6EDF3}.reader.night .r-meta{color:#8A9AA8}",
    ".reader.night .r-title{color:#E6EDF3}.reader.night .r-meta{color:#9FB0BF}", "夜间标题与元信息")
rep(".reader.eye{background:#F5F6E9;color:#3A3F33}",
    ".reader.eye{background:#F5F6E9;color:var(--rd-ink)}", "护眼容器")
rep(".read-toolbar button{border:1px solid var(--line-2);background:var(--card);color:var(--blue-600);border-radius:9px;padding:6px 11px;font-size:12px;cursor:pointer}",
    ".read-toolbar button{border:1px solid var(--line-2);background:var(--rd-btn-bg);color:var(--rd-btn-fg);border-radius:9px;padding:6px 11px;font-size:12px;cursor:pointer}", "阅读工具条按钮随主题")
rep(".reader{padding:14px 16px calc(86px + var(--safe-bottom))}",
    """.reader{padding:14px 16px calc(86px + var(--safe-bottom));
  --rd-ink:var(--ink);--rd-ink2:var(--ink-2);--rd-ink3:var(--ink-3);
  --rd-line:var(--line);--rd-line2:var(--line-2);--rd-card:var(--card);
  --rd-btn-bg:var(--card);--rd-btn-fg:var(--blue-600);--rd-badge-bg:var(--blue-100);--rd-badge-fg:var(--blue-700);
  background:var(--bg)}
.reader.eye{--rd-ink:#333A2E;--rd-ink2:#57604E;--rd-ink3:#7A8371;--rd-line:#DBDFC4;--rd-line2:#C9CEAC;--rd-card:#FBFCEF;--rd-btn-bg:#FBFCEF;--rd-btn-fg:#4A6B2A;--rd-badge-bg:#E7EBCB;--rd-badge-fg:#4A5A18}
.reader.night{--rd-ink:#C9D4DE;--rd-ink2:#A3B3C1;--rd-ink3:#8494A2;--rd-line:#27323C;--rd-line2:#33404C;--rd-card:#1A222B;--rd-btn-bg:#1E2831;--rd-btn-fg:#8CC0EE;--rd-badge-bg:#1F3A56;--rd-badge-fg:#BBD9F5;background:#12181F}
.reader .r-head{border-bottom-color:var(--rd-line)}
.reader .badge{background:var(--rd-badge-bg);color:var(--rd-badge-fg)}
.reader .r-body a,.reader .r-body a:visited{color:#8CC0EE}
.reader.eye .r-body a,.reader.eye .r-body a:visited{color:#3F6B22}
.reader .r-body mark{background:#F2DE7A;color:#1C2E40}
.reader.night .r-body mark{background:#4A5A2A;color:#F0F4F8}""", "阅读页主题变量")
rep("""'<div style="margin-top:26px;padding-top:16px;border-top:1px solid var(--line);font-size:11.5px;color:var(--ink-3);line-height:1.8">来源：'""",
    """'<div style="margin-top:26px;padding-top:16px;border-top:1px solid var(--rd-line);font-size:11.5px;color:var(--rd-ink3);line-height:1.8">来源：'""", "阅读页来源区块随主题")
rep("""function renderAll(){
  // 消息页不属于底部四栏，隐藏顶部筛选/工具/面包屑""",
"""function renderAll(){
  // 夜间主题：阅读页开启时，页头与底部导航同步转深色，避免明暗割裂
  try{document.body.classList.toggle('nightmode',S.view==='reader'&&S.theme==='night')}catch(e){}
  // 消息页不属于底部四栏，隐藏顶部筛选/工具/面包屑""", "夜间主题整页联动")
rep("""function renderReader(){
  var q=S.reading,cls='reader'""",
"""function renderReader(){
  try{document.body.classList.toggle('nightmode',S.theme==='night')}catch(e){}
  var q=S.reading,cls='reader'""", "阅读页切换夜间时联动整页")

# ===== 字号设置真正生效 =====
# 1) 状态：0 表示未手动设置，按屏幕宽度自适应；>0 为用户设定值
rep("fontSize:LS.get('jd_fs',16), theme:LS.get('jd_theme','light')",
    "fontSize:LS.get('jd_fs',0), theme:LS.get('jd_theme','light')", "字号状态改为自适应默认")
# 2) 插入字号计算函数（并监听旋转/缩放，实时更新未手动设定时的自适应字号）
rep("function renderReader(){\n  try{document.body.classList.toggle('nightmode',S.theme==='night')}catch(e){}",
"""function readerFs(){if(S.fontSize)return S.fontSize;var w=window.innerWidth||360;if(w>=1024)return 17;if(w>=400)return 16.5;return 16}
function readerFsT(fs){return Math.round((19+(fs-16)*0.6)*10)/10}
function renderReader(){
  try{document.body.classList.toggle('nightmode',S.theme==='night')}catch(e){}""", "插入字号自适应函数")
# 3) 渲染时把字号写入 CSS 变量
rep("  content.innerHTML='<div class=\"'+cls+'\" style=\"--rfs:'+S.fontSize+'px\">'+",
    "  content.innerHTML='<div class=\"'+cls+'\" style=\"--rfs:'+fs+'px;--rfsT:'+tf+'px\">'+", "阅读页写入字号变量")
rep("  var q=S.reading,cls='reader'+(S.theme==='night'?' night':'')+(S.theme==='eye'?' eye':'');",
    "  var fs=readerFs(),tf=readerFsT(fs);\n  var q=S.reading,cls='reader'+(S.theme==='night'?' night':'')+(S.theme==='eye'?' eye':'');",
    "阅读页计算当前字号")
# 4) 工具条显示当前字号，让设置有明确反馈
rep("'<div class=\"read-toolbar\"><button data-rs=\"minus\">A−</button><button data-rs=\"plus\">A＋</button><button data-rs=\"light\">☀ 浅色</button><button data-rs=\"eye\">🌿 护眼</button><button data-rs=\"night\">☾ 夜间</button></div>'+",
    "'<div class=\"read-toolbar\"><button data-rs=\"minus\" title=\"缩小字号\">A−</button><button data-rs=\"plus\" title=\"放大字号\">A＋</button><span class=\"fs-ind\" id=\"fsInd\">字号 '+fs+'</span><button data-rs=\"light\" class=\"'+(S.theme==='light'?'on':'')+'\">浅色</button><button data-rs=\"eye\" class=\"'+(S.theme==='eye'?'on':'')+'\">护眼</button><button data-rs=\"night\" class=\"'+(S.theme==='night'?'on':'')+'\">夜间</button></div>'+",
    "工具条显示当前字号与当前主题")
# 5) A− / A＋ 以当前实际字号为基准增减（含小数），并持久化
rep("if(a==='minus')S.fontSize=Math.max(13,S.fontSize-1);if(a==='plus')S.fontSize=Math.min(24,S.fontSize+1);",
    "if(a==='minus')S.fontSize=Math.max(13,Math.round((readerFs()-1)*10)/10);if(a==='plus')S.fontSize=Math.min(24,Math.round((readerFs()+1)*10)/10);",
    "字号增减按实际字号计算")
# 6) 旋转屏幕/改变窗口大小时，未手动设定字号则实时刷新自适应值（不打断阅读位置）
rep("function readerFs(){if(S.fontSize)return S.fontSize;var w=window.innerWidth||360;if(w>=1024)return 17;if(w>=400)return 16.5;return 16}",
"""function readerFs(){if(S.fontSize)return S.fontSize;var w=window.innerWidth||360;if(w>=1024)return 17;if(w>=400)return 16.5;return 16}
var jdFsT=null;
function jdFsRefresh(){if(S.view!=='reader'||S.fontSize)return;var el=document.querySelector('#content .reader');if(!el)return;var fs=readerFs();el.style.setProperty('--rfs',fs+'px');el.style.setProperty('--rfsT',readerFsT(fs)+'px');var ind=document.getElementById('fsInd');if(ind)ind.textContent='字号 '+fs}
window.addEventListener('resize',function(){clearTimeout(jdFsT);jdFsT=setTimeout(jdFsRefresh,200)});
window.addEventListener('orientationchange',function(){clearTimeout(jdFsT);jdFsT=setTimeout(jdFsRefresh,320)})""", "字号随屏幕变化实时刷新")

# 写出 APK 单文件页（内联 150 条数据 + 4 套字体 + jsPDF）
# 写出 APK 单文件页（内联 150 条数据 + 4 套字体 + jsPDF）
apk_html = os.path.join(OUT, "apk_src/www/index.html")
web_html = os.path.join(OUT, "web/index.html")
for p in (apk_html, web_html):
    open(p, "w", encoding="utf-8").write(s)

# 网页端同源 data.js / version.json
open(os.path.join(OUT, "web/data.js"), "w", encoding="utf-8").write(data_src)
ver = {
    "version": "2.0.2", "versionCode": 22,
    "notes": "150 条最高检官网官方答疑；PDF/MD 导出含官方原文链接；仅新增答疑时推送通知；纯色两行文字图标",
    "apkUrl": "https://gitee.com/sudong22/jianda-private/releases/download/v2.0.2/检答网精选荟萃-v2.0.2.apk"
}
open(os.path.join(OUT, "web/version.json"), "w", encoding="utf-8").write(json.dumps(ver, ensure_ascii=False, indent=2))

# 补齐四套字库缺失的「荟萃」二字（同风格衬线/黑体，避免 PDF 标题漏字或混用字体）
import patch_fonts
patch_fonts.main()

print("生成完成：", len(s), "字节")
for k, v in log:
    print("  %-40s %d" % (k, v))
