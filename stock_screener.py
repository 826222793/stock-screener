import streamlit as st
import akshare as ak
import pandas as pd
import requests
import json
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import warnings
warnings.filterwarnings("ignore")

st.set_page_config(page_title="尾盘选股", page_icon="📈", layout="wide",
                   initial_sidebar_state="expanded")

st.markdown(
    "<div style='display:flex;align-items:center;gap:14px;margin-bottom:4px;'>"
    "<div style='background:#c0392b;color:white;font-size:20px;font-weight:900;"
    "border-radius:8px;padding:6px 14px;letter-spacing:4px;white-space:nowrap;'>洪章</div>"
    "<span style='font-size:32px;font-weight:700;'>📈 尾盘选股系统</span>"
    "</div>",
    unsafe_allow_html=True,
)
st.caption("适用时间：每个交易日 14:30 - 15:00")

with st.sidebar:
    page = st.radio("📌 页面导航", ["🔍 尾盘选股", "🌙 隔夜美股", "⭐ 推荐工具"], label_visibility="collapsed")

US_INDEX_MAP = {
    ".DJI": "道琼斯",
    ".IXIC": "纳斯达克",
    ".INX": "标普500",
}

@st.cache_data(ttl=3600)
def get_us_data():
    """隔夜美股三大指数，缓存1小时，失败返回空"""
    rows = []
    try:
        for symbol, name in US_INDEX_MAP.items():
            try:
                df = ak.index_us_stock_sina(symbol=symbol)
                last = df.iloc[-1]
                prev = df.iloc[-2]
                pct = (float(last["close"]) / float(prev["close"]) - 1) * 100
                rows.append((name, float(last["close"]), pct))
            except Exception:
                continue
    except Exception:
        pass
    return rows

if page == "🌙 隔夜美股":
    st.markdown(
        "<div style='display:flex;align-items:center;gap:14px;margin-bottom:4px;'>"
        "<div style='background:#c0392b;color:white;font-size:20px;font-weight:900;"
        "border-radius:8px;padding:6px 14px;letter-spacing:4px;white-space:nowrap;'>洪章</div>"
        "<span style='font-size:32px;font-weight:700;'>🌙 隔夜美股</span>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.caption("美国三大股指最新收盘数据（北京时间凌晨收盘，白天数据固定不变）")

    us_rows_page = get_us_data()
    if us_rows_page:
        us_cols_page = st.columns(len(us_rows_page))
        for i, (name, close, pct) in enumerate(us_rows_page):
            with us_cols_page[i]:
                st.metric(name, f"{close:,.0f}", f"{pct:+.2f}%")
        trend_txt = "🟢 隔夜美股收涨，对次日A股情绪偏正面" if sum(r[2] for r in us_rows_page) > 0 else "🔴 隔夜美股收跌，注意次日A股低开风险"
        st.info(trend_txt)
    else:
        st.warning("美股数据暂时获取失败，稍后刷新重试")

    with st.expander("📖 说明"):
        st.markdown("""
- 数据来源：新浪财经（美股历史日线，取最近两个交易日计算涨跌幅）
- 缓存1小时，不会拖慢尾盘选股速度
- 美股收盘时间约为北京时间凌晨4点（夏令时）或5点（冬令时）
- 仅供参考，不构成投资建议
""")
    st.stop()

if page == "⭐ 推荐工具":
    st.markdown(
        "<div style='display:flex;align-items:center;gap:14px;margin-bottom:4px;'>"
        "<div style='background:#c0392b;color:white;font-size:20px;font-weight:900;"
        "border-radius:8px;padding:6px 14px;letter-spacing:4px;white-space:nowrap;'>洪章</div>"
        "<span style='font-size:32px;font-weight:700;'>⭐ 推荐工具</span>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.caption("GitHub 上口碑较好的免费开源股票分析项目")

    rec = st.container()
    with rec:
        st.markdown("""
### 1. daily_stock_analysis（最火，6万+ Star）

**地址**：[https://github.com/ZhuLinsen/daily_stock_analysis](https://github.com/ZhuLinsen/daily_stock_analysis)

- 每天收盘后自动分析自选股，生成 AI 决策报告（含评分、趋势、参考点位、风险预警），推送到微信/飞书/邮箱
- 数据源和本系统一样用 AKShare，免费跑在 GitHub Actions 上，不用租服务器
- 还配套了 AlphaSift（多因子选股）和 AlphaEvo（策略回测）两个项目，选股→分析→回测链条完整

### 2. abu 阿布量化（17k+ Star）

**地址**：[https://github.com/bbfamily/abu](https://github.com/bbfamily/abu)

- 华人量化圈的经典项目，支持股票/期货/加密货币，内置策略回测、机器学习模块
- 适合想验证"尾盘选股法"历史上到底赚不赚钱的人

### 3. czsc 缠论技术分析（5k+ Star）

**地址**：[https://github.com/waditu/czsc](https://github.com/waditu/czsc)

- 用缠论做技术分析，性能好，如果你信技术形态可以研究

### 4. OpenStock（开源版同花顺）

- 实时行情、提醒、技术指标，可视化好，不用写代码也能用

### 5. TradingAgents-Astock

- 7个AI分析师对同一只股票做多空辩论，然后给评级，比较有意思的思路

---
> 💡 **建议**：最值得看的是 daily_stock_analysis，它的选股筛选思路和本系统很像，但多了 AI 解读和自动推送。
>
> ⚠️ **提醒**：这些工具都只是数据整理和辅助参考，没有任何工具能预测涨跌，别指望照抄结论就赚钱。自己的尾盘系统 + 人工复核分时图，反而是更实用的组合。
""")

    st.stop()

with st.sidebar:
    st.header("⚙️ 筛选参数")

    st.subheader("📊 涨幅条件")
    min_pct = st.slider("最小涨幅 (%)", 0.0, 5.0, 2.0, 0.1)
    max_pct = st.slider("最大涨幅 (%)", 1.0, 10.0, 5.0, 0.1)

    st.subheader("💹 换手率条件")
    min_turnover = st.slider("换手率 ≥ (%)", 0.5, 10.0, 3.0, 0.5)
    max_turnover = st.slider("换手率 ≤ (%)", 3.0, 20.0, 10.0, 0.5)

    st.subheader("🏦 流通市值（亿元）")
    min_mv = st.number_input("流通市值 ≥ (亿)", value=50, step=10)
    max_mv = st.number_input("流通市值 ≤ (亿)", value=200, step=10)

    st.subheader("📉 振幅条件")
    max_amplitude = st.slider("最大振幅 (%)", 3.0, 15.0, 5.0, 0.5)

    st.subheader("🎯 精筛条件")
    filter_st = st.checkbox("排除ST/退市股", value=True)
    filter_vwap = st.checkbox("现价在当日均价之上", value=True)
    min_amount = st.number_input("成交额 ≥ (亿元)", value=2.0, step=0.5)
    filter_pe = st.checkbox("仅保留盈利公司（市盈率为正）", value=True)
    filter_limit = st.checkbox("20日内有涨停基因（较慢+约20秒）", value=False)

    run_btn = st.button("🔍 开始筛选", type="primary", use_container_width=True)

st.subheader("🌐 大盘趋势参考")

@st.cache_data(ttl=300)
def get_index_data():
    try:
        try:
            all_idx = ak.index_zh_spot_sina()
        except AttributeError:
            all_idx = ak.stock_zh_index_spot_sina()
        sh = all_idx[all_idx["代码"] == "sh000001"].iloc[0]
        sz = all_idx[all_idx["代码"] == "sz399001"].iloc[0]
        return sh, sz, None
    except Exception as e:
        return None, None, str(e)

with st.spinner("获取大盘数据..."):
    sh_row, sz_row, idx_err = get_index_data()

col1, col2, col3 = st.columns(3)
if idx_err:
    st.warning(f"大盘数据获取失败：{idx_err}")
else:
    try:
        sh_pct = float(sh_row["涨跌幅"])
        sz_pct = float(sz_row["涨跌幅"])
        sh_val = float(sh_row["最新价"])
        sz_val = float(sz_row["最新价"])
        trend_ok = sh_pct > 0 and sz_pct > 0
        trend_label = "✅ 上升趋势（适合尾盘选股）" if trend_ok else "⚠️ 大盘偏弱（尾盘选股需谨慎）"
        with col1:
            st.metric("上证指数", f"{sh_val:.2f}", f"{sh_pct:+.2f}%")
        with col2:
            st.metric("深证成指", f"{sz_val:.2f}", f"{sz_pct:+.2f}%")
        with col3:
            st.info(trend_label)
    except Exception as e:
        st.warning(f"大盘数据解析失败：{e}")

@st.cache_data(ttl=120)
def fetch_sina_market():
    df = ak.stock_zh_a_spot()
    df["振幅"] = (df["最高"] - df["最低"]) / df["昨收"].replace(0, float("nan")) * 100
    df["涨跌幅"] = pd.to_numeric(df["涨跌幅"], errors="coerce")
    return df

@st.cache_data(ttl=120)
def fetch_turnover_mv():
    all_data = []
    session = requests.Session()
    for page in range(1, 70):
        url = (
            f"http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php"
            f"/Market_Center.getHQNodeData?page={page}&num=100"
            f"&sort=changepercent&asc=0&node=hs_a&_s_r_a=page"
        )
        try:
            r = session.get(url, timeout=10)
            data = json.loads(r.text)
            if not data:
                break
            all_data.extend(data)
        except Exception:
            break
    if not all_data:
        return None, "换手率数据获取失败"
    df = pd.DataFrame(all_data)
    df["nmc"] = pd.to_numeric(df["nmc"], errors="coerce") / 10000
    df["turnoverratio"] = pd.to_numeric(df["turnoverratio"], errors="coerce")
    df["per"] = pd.to_numeric(df["per"], errors="coerce")
    df["code_clean"] = df["symbol"].str.replace(r"^(sh|sz|bj)", "", regex=True)
    return df[["code_clean", "turnoverratio", "nmc", "per"]], None

SERVERCHAN_KEY = "SCT488967Tdp3s1zJq0tdk8r4zFJjdV1XM"

def push_to_wechat(display_df: pd.DataFrame) -> tuple:
    """用Server酱把选股结果推送到微信（纯文本格式），返回 (是否成功, 消息)"""
    n = len(display_df)
    if n == 0:
        return False, "没有可推送的结果"

    lines = []
    for _, r in display_df.iterrows():
        try:
            pct = float(r["涨跌幅(%)"])
            turn = float(r["换手率(%)"])
            mv = float(r["流通市值(亿)"])
            price = float(r["最新价"])
            lines.append(
                f"{r['股票代码']} {r['股票名称']}" + chr(10) +
                f"　价{price:.2f} 涨{pct:+.2f}% 换手{turn:.2f}% 市值{mv:.0f}亿"
            )
        except Exception:
            continue

    title = f"尾盘选股{n}只 {datetime.now().strftime('%H:%M')}"
    desp = (chr(10) * 2).join(lines) + (chr(10) * 2) + "> 仅供参考，不构成投资建议"

    try:
        r = requests.post(
            f"https://sctapi.ftqq.com/{SERVERCHAN_KEY}.send",
            data={"title": title, "desp": desp},
            timeout=20,
        )
        j = r.json()
        if j.get("code") == 0:
            return True, "已推送到你的微信（方糖服务号），请查收"
        return False, f"推送失败：{j.get('message', r.text[:100])}"
    except Exception as e:
        return False, f"推送异常：{e}"

st.subheader("📋 选股结果")

def screen_stocks(base_df, extra_df, params):
    d = base_df.copy()
    d["代码_clean"] = d["代码"].str.replace(r"^(sh|sz|bj)", "", regex=True)
    d = d.merge(extra_df, left_on="代码_clean", right_on="code_clean", how="inner")
    d["振幅"] = pd.to_numeric(d["振幅"], errors="coerce")
    d["涨跌幅"] = pd.to_numeric(d["涨跌幅"], errors="coerce")
    d = d.dropna(subset=["涨跌幅", "turnoverratio", "nmc"])

    # 基础条件
    mask = (
        (d["涨跌幅"] >= params["min_pct"]) &
        (d["涨跌幅"] <= params["max_pct"]) &
        (d["turnoverratio"] >= params["min_turnover"]) &
        (d["turnoverratio"] <= params["max_turnover"]) &
        (d["nmc"] >= params["min_mv"]) &
        (d["nmc"] <= params["max_mv"]) &
        (d["振幅"] <= params["max_amplitude"])
    )

    # 精筛1：排除ST/退市
    if params["filter_st"]:
        mask = mask & (~d["名称"].str.contains("ST|退", na=False))

    # 精筛2：现价在当日均价（VWAP）之上
    d["成交额"] = pd.to_numeric(d["成交额"], errors="coerce")
    d["成交量"] = pd.to_numeric(d["成交量"], errors="coerce")
    d["均价"] = d["成交额"] / d["成交量"].replace(0, float("nan"))
    d["最新价"] = pd.to_numeric(d["最新价"], errors="coerce")
    if params["filter_vwap"]:
        mask = mask & (d["最新价"] > d["均价"])

    # 精筛3：成交额门槛
    mask = mask & (d["成交额"] >= params["min_amount"] * 1e8)

    # 精筛4：仅保留盈利公司（市盈率为正）
    if params.get("filter_pe"):
        mask = mask & (d["per"] > 0)

    result = d[mask].copy()

    cols = ["代码", "名称", "最新价", "涨跌幅", "turnoverratio", "nmc", "振幅", "均价", "per", "成交额"]
    labels = ["股票代码", "股票名称", "最新价", "涨跌幅(%)", "换手率(%)", "流通市值(亿)", "振幅(%)", "当日均价", "市盈率", "成交额(元)"]
    display = result[cols].copy()
    display.columns = labels
    display = display.sort_values("涨跌幅(%)", ascending=False).reset_index(drop=True)
    display.index += 1
    return display, len(d)

if run_btn:
    params = {
        "min_pct": min_pct, "max_pct": max_pct,
        "min_turnover": min_turnover, "max_turnover": max_turnover,
        "min_mv": min_mv, "max_mv": max_mv,
        "max_amplitude": max_amplitude,
        "filter_st": filter_st, "filter_vwap": filter_vwap,
        "min_amount": min_amount, "filter_limit": filter_limit,
        "filter_pe": filter_pe,
    }

    progress = st.progress(0, text="正在并行获取行情与换手率数据...")
    err = None
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            fut_base = pool.submit(fetch_sina_market)
            fut_extra = pool.submit(fetch_turnover_mv)
            base_df = fut_base.result()
            extra_df, err = fut_extra.result()
        progress.progress(90, text="正在筛选...")
    except Exception as e:
        err = str(e)

    progress.progress(100, text="完成")
    progress.empty()

    if err:
        st.error(f"数据获取失败：{err}")
    elif extra_df is None:
        st.error("换手率数据为空")
    else:
        result_df, total = screen_stocks(base_df, extra_df, params)
        # 存入会话状态，刷新页面后结果不消失
        st.session_state["result_df"] = result_df
        st.session_state["total"] = total

# 从会话状态读取并展示结果（点推送按钮刷新后依然显示）
if "result_df" in st.session_state:
    result_df = st.session_state["result_df"]
    total = st.session_state["total"]
    if result_df.empty:
        st.warning(f"当前条件下未找到符合要求的股票（共筛查 {total} 只），可尝试放宽条件。")
    else:
        st.success(f"✅ 共筛选出 **{len(result_df)}** 只股票（共筛查 {total} 只）")
        fmt = result_df.copy()
        for col in ["涨跌幅(%)", "换手率(%)", "振幅(%)"]:
            fmt[col] = fmt[col].map(lambda x: f"{x:.2f}")
        fmt["流通市值(亿)"] = fmt["流通市值(亿)"].map(lambda x: f"{x:.1f}")
        fmt["最新价"] = fmt["最新价"].map(lambda x: f"{x:.2f}")
        fmt["市盈率"] = fmt["市盈率"].map(lambda x: f"{x:.1f}" if pd.notna(x) else "-")
        fmt["成交额(元)"] = fmt["成交额(元)"].map(lambda x: f"{x/1e8:.2f}亿" if pd.notna(x) else "-")
        st.dataframe(fmt, use_container_width=True, height=600)
        csv = result_df.to_csv(index=True, encoding="utf-8-sig")
        now_str = datetime.now().strftime("%Y%m%d_%H%M")
        st.download_button("⬇️ 下载结果 CSV", csv, f"尾盘选股_{now_str}.csv", "text/csv")

        # 微信推送
        st.markdown("---")
        push_n = st.number_input("推送前 N 只到微信（0=全部）", min_value=0, value=30, step=5)
        if st.button("📲 推送到微信", type="secondary", use_container_width=True):
            with st.spinner("正在推送..."):
                ok, msg = push_to_wechat(result_df.head(push_n) if push_n > 0 else result_df)
            if ok:
                st.success(f"✅ {msg}（共 {min(push_n, len(result_df)) if push_n > 0 else len(result_df)} 只），请查看微信")
            else:
                st.error(msg)
elif not run_btn:
    st.info("设置左侧筛选参数后，点击「开始筛选」按钮获取结果。")

with st.expander("📖 尾盘八步法说明"):
    st.markdown("""
| 步骤 | 条件 | 本工具是否支持 |
|------|------|------|
| 1 | 涨幅 2%-5% | ✅ 可调节 |
| 2 | 量比 > 1 | ⚠️ 数据源暂不提供，可用换手率替代 |
| 3 | 换手率 5%-10% | ✅ 可调节 |
| 4 | 流通市值 50-200亿 | ✅ 可调节 |
| 5 | 量价齐升 | ⚠️ 需人工复核 K 线 |
| 6 | 均线多头排列 | ⚠️ 需人工复核均线 |
| 7 | 分时均价线之上 | ⚠️ 需人工复核分时图 |
| 8 | 资金持续流入 | ⚠️ 需人工复核资金流向 |

> ⚠️ **注意**：本工具仅作参考，不构成投资建议。入市有风险，操作需谨慎。
    """)
