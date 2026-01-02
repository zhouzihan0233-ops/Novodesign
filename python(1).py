import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# -----------------------------------------------------------------------------
# 1. 页面基础配置
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Novodesign 决策支持系统", layout="wide")

# 加载自定义CSS样式（美化界面）
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    h1 { color: #2c3e50; }
    .stCard { background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    </style>
    """, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. 模拟数据加载 (Data Layer)
# -----------------------------------------------------------------------------
@st.cache_data
def get_data():
    # 场景1：生产数据
    prod_df = pd.DataFrame({
        '产品名称': ['北欧极简沙发', '工业风餐桌', '意式轻奢床架', '办公人体工学椅'],
        '历史月均销量': [1200, 850, 400, 2000],
        '当前库存量': [300, 120, 450, 500],
        '单位成本': [800, 1200, 2500, 600]
    })
    
    # 场景2：选址数据
    loc_df = pd.DataFrame({
        '城市': ['越南-河内', '墨西哥-蒙特雷', '波兰-格但斯克'],
        '劳动力成本得分': [9, 7, 5],   # 分数越高越好（成本越低）
        '物流便利性得分': [6, 8, 9],   # 分数越高越好
        '政策优惠得分': [8, 7, 7]     # 分数越高越好
    })
    return prod_df, loc_df

df_prod, df_loc = get_data()

# -----------------------------------------------------------------------------
# 3. 侧边栏导航 (Navigation)
# -----------------------------------------------------------------------------
st.sidebar.title("🪑 Novodesign DSS")
st.sidebar.info("管理决策支持系统 v1.0")
menu = ["首页概览", "场景1: 产量决策", "场景2: 选址分析", "场景3: 客户洞察"]
choice = st.sidebar.radio("请选择决策模块", menu)

# -----------------------------------------------------------------------------
# 4. 核心功能模块 (Logic Layer)
# -----------------------------------------------------------------------------

# --- 首页 ---
if choice == "首页概览":
    st.header("🏠 欢迎使用 Novodesign 管理系统")
    st.markdown("本系统通过数据模型辅助管理层解决以下核心问题：")
    
    c1, c2, c3 = st.columns(3)
    c1.metric("📦 生产与库存", "产销平衡模型", "防止积压/缺货")
    c2.metric("🌍 全球化布局", "多准则评分模型", "优化工厂选址")
    c3.metric("👥 客户关系", "RFM 分群模型", "精准营销投放")
    
    st.image("https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=1200&q=80")

# --- 场景1：产量决策 ---
elif choice == "场景1: 产量决策":
    st.header("📦 智能排产决策支持")
    st.caption("基于 EOQ 模型的变体，结合市场预期计算最优生产量。")

    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("🛠️ 决策参数设置")
        # 交互组件：输入
        growth_rate = st.slider("预期市场增长率 (%)", -20, 50, 10) / 100
        safety_stock_ratio = st.slider("安全库存系数", 0.5, 2.0, 1.2)
        st.write(f"当前策略：预留 {safety_stock_ratio} 倍的安全库存")

    with col2:
        # 核心逻辑：处理
        df_prod['预测下月销量'] = df_prod['历史月均销量'] * (1 + growth_rate)
        df_prod['建议生产量'] = (df_prod['预测下月销量'] * safety_stock_ratio - df_prod['当前库存量']).clip(lower=0).astype(int)
        
        # 结果展示：输出
        st.subheader("📊 排产建议报表")
        st.dataframe(df_prod.style.highlight_max(axis=0, subset=['建议生产量'], color='#d1e7dd'), use_container_width=True)
        
        # 可视化
        fig = px.bar(df_prod, x='产品名称', y=['当前库存量', '建议生产量'], barmode='group', title="库存 vs 建议产量")
        st.plotly_chart(fig, use_container_width=True)

# --- 场景2：选址分析 ---
elif choice == "场景2: 选址分析":
    st.header("🌍 海外工厂选址评估")
    st.caption("使用加权评分法 (Weighted Scoring Model) 量化决策。")

    st.subheader("⚖️ 设置权重 (总和需为 100)")
    c1, c2, c3 = st.columns(3)
    w1 = c1.number_input("劳动力权重 %", value=40, step=5)
    w2 = c2.number_input("物流权重 %", value=30, step=5)
    w3 = c3.number_input("政策权重 %", value=30, step=5)

    if w1 + w2 + w3 != 100:
        st.error(f"当前权重总和为 {w1+w2+w3}%，请调整至 100%。")
    else:
        # 核心逻辑：加权计算
        df_loc['综合得分'] = (df_loc['劳动力成本得分'] * w1/100 + 
                          df_loc['物流便利性得分'] * w2/100 + 
                          df_loc['政策优惠得分'] * w3/100)
        
        df_result = df_loc.sort_values(by='综合得分', ascending=False)
        best_city = df_result.iloc[0]['城市']

        # 结果展示
        st.success(f"🏆 根据当前权重，最优选址建议：**{best_city}**")
        
        col_l, col_r = st.columns(2)
        with col_l:
            st.table(df_result[['城市', '综合得分']])
        with col_r:
            st.plotly_chart(px.line_polar(df_loc, r='综合得分', theta='城市', line_close=True, title="各城市竞争力雷达图"))

# --- 场景3：客户洞察 ---
elif choice == "场景3: 客户洞察":
    st.header("👥 客户价值 RFM 分群")
    st.caption("通过消费频率(F)与消费金额(M)识别关键客户。")

    # 模拟生成 50 个客户数据
    np.random.seed(42) # 保证每次随机结果一致
    df_cust = pd.DataFrame({
        '客户ID': [f'C{i:03d}' for i in range(50)],
        '消费频率': np.random.randint(1, 25, 50),
        '消费金额': np.random.randint(2000, 80000, 50)
    })

    # 核心逻辑：客户分层
    def segment_customer(row):
        if row['消费金额'] > 50000 and row['消费频率'] > 10:
            return "💎 核心VIP"
        elif row['消费金额'] < 10000:
            return "🌱 潜力客户"
        else:
            return "👤 普通客户"

    df_cust['客户类型'] = df_cust.apply(segment_customer, axis=1)

    # 结果展示
    c1, c2 = st.columns([2, 1])
    with c1:
        fig = px.scatter(df_cust, x='消费频率', y='消费金额', color='客户类型', 
                         size='消费金额', hover_name='客户ID', title="客户价值分布图")
        st.plotly_chart(fig, use_container_width=True)
    
    with c2:
        st.subheader("📢 营销策略建议")
        selected_type = st.selectbox("选择客群查看策略", df_cust['客户类型'].unique())
        if selected_type == "💎 核心VIP":
            st.info("策略：提供一对一设计师服务，邀请参加年度新品发布会。")
        elif selected_type == "🌱 潜力客户":
            st.warning("策略：发送满减优惠券，利用社交媒体推送爆款单品。")
        else:
            st.success("策略：定期发送电子刊物，提供积分兑换活动。")
