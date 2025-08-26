import pandas as pd
import streamlit as st
from airequest import dataframe_agent

#创建图表类型转换函数
def create_chart(input_data, chart_type):
    df_data = pd.DataFrame(input_data["data"], columns=input_data["columns"])
    #设置第一列为索引，用来表示图表的横轴
    df_data.set_index(input_data["columns"][0], inplace=True)
    #绘制条形图
    if chart_type == "bar":
        st.bar_chart(df_data)
    #绘制折线图
    elif chart_type == "line":
        st.line_chart(df_data)
    #绘制散点图
    elif chart_type == "scatter":
        st.scatter_chart(df_data)

#添加标题
st.title("💡 CSV数据分析智能工具")

#添加侧边栏
with st.sidebar:
    openai_api_key = st.text_input("请输入OpenAI API密钥：", type="password")
    st.markdown("[获取OpenAI API key](https://platform.openai.com/account/api-keys)")

#添加文件上传器
data = st.file_uploader("上传你的数据文件（CSV格式）：", type="csv")
if data:
    #读取csv文件到df,并把df存入当前会话状态
    st.session_state["df"] = pd.read_csv(data)
    #添加折叠组件,放入df表格
    with st.expander("原始数据"):
        st.dataframe(st.session_state["df"])

#添加文本框，获得用户的问题
query = st.text_area("请输入你关于以上表格的问题，或数据提取请求，或可视化要求（支持散点图、折线图、条形图）：")

#添加按钮，确认生成回答
button = st.button("生成回答")

#检查用户输入是否完整
if button and not openai_api_key:
    st.info("请输入你的OpenAI API密钥")
if button and "df" not in st.session_state:
    st.info("请先上传数据文件")
if button and openai_api_key and "df" in st.session_state:
    #添加加载组件
    with st.spinner("AI正在思考中，请稍等..."):
        #获得AI的回复
        response_dict = dataframe_agent(openai_api_key, st.session_state["df"], query)
        #如果返回的是answer,即文本内容，直接展示在页面
        if "answer" in response_dict:
            st.write(response_dict["answer"])
        #如果返回的是table,即表格，进行表格类型转换
        if "table" in response_dict:
            st.table(pd.DataFrame(
                response_dict["table"]["data"],
                columns=response_dict["table"]["columns"]
            )
        )
        #如果返回的是bar,即条形图，进行条形图类型转换
        if "bar" in response_dict:
            create_chart(response_dict["bar"], "bar")
        #如果返回的是line,即折线图，进行条形图类型转换
        if "line" in response_dict:
            create_chart(response_dict["line"], "line")
        #如果返回的是scatter,即散点图，进行条形图类型转换
        if "scatter" in response_dict:
            create_chart(response_dict["scatter"], "scatter")