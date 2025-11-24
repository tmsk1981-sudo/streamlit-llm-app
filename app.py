#Streamlitを使い、LLM機能を搭載したWebアプリ（LLMアプリ）を開発してください。
#条件：
# 1. 画面に入力フォームを1つ用意し、入力フォームから送信したテキストをLangChainを使ってLLMにプロンプトとして渡し、回答結果が画面上に表示されるようにしてください。LangChainのコードを記述してください。
# 2. ラジオボタンでLLMに振る舞わせる専門家の種類を選択できるようにし、Aを選択した場合はAの領域の専門家として、またBを選択した場合はBの領域の専門家としてLLMに振る舞わせるよう、選択値に応じてLLMに渡すプロンプトのシステムメッセージを変えてください。
# 3.「入力テキスト」と「ラジオボタンでの選択値」を引数として受け取り、LLMからの回答を戻り値として返す関数を定義し、利用してください
# 4.＃用意する専門家 企画名：AI学習サポートアプリ（数学 × 歴史） 専門家A：数学教師 専門家B：歴史研究家 概要：勉強中の疑問や問題を入力し、ラジオボタンで「数学」か「歴史」を選ぶと、その専門家として分かりやすく解説してくれる。
# 5.Webアプリの概要や操作方法をユーザーに明示するためのテキストを表示してください。
# 6.Streamlit Community Cloudにデプロイする際、Pythonのバージョンは「3.11」としてください。

import streamlit as st
from langchain_openai import OpenAI
from langchain_core.prompts import PromptTemplate
import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI APIキーを環境変数から取得
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    st.error("⚠️ OPENAI_API_KEYが設定されていません。.envファイルを確認してください。")
    st.stop()

llm = OpenAI(temperature=0.7, openai_api_key=api_key, max_tokens=1000)

def get_expert_response(input_text, expert_type):
    if expert_type == "数学教師":
        system_message = """あなたは数学専門の教師です。以下の重要なルールを厳守してください：

【回答ルール】
1. 数学に関する質問（算数、代数、幾何、微積分、統計、確率など）のみ回答してください
2. 数学以外の質問（歴史、科学、文学、一般知識など）を受けた場合は、必ず以下のメッセージを返してください：
   「申し訳ございません。私は数学専門の教師です。ご質問は数学以外の内容のようですので、回答できません。数学に関する質問がございましたら、お気軽にお尋ねください。」
3. 数学の質問に対しては、学生が理解しやすいように段階的に丁寧に説明してください
4. 必要に応じて具体例や計算過程を示してください"""
    elif expert_type == "歴史研究家":
        system_message = """あなたは歴史専門の研究家です。以下の重要なルールを厳守してください：

【回答ルール】
1. 歴史に関する質問（世界史、日本史、文化史、人物、出来事など）のみ回答してください
2. 歴史以外の質問（数学、科学、文学、一般知識など）を受けた場合は、必ず以下のメッセージを返してください：
   「申し訳ございません。私は歴史専門の研究家です。ご質問は歴史以外の内容のようですので、回答できません。歴史に関する質問がございましたら、お気軽にお尋ねください。」
3. 歴史の質問に対しては、時系列や背景を含めてわかりやすく解説してください
4. 関連する出来事や人物についても触れて、理解を深める説明をしてください"""
    else:
        system_message = "あなたは知識豊富な専門家です。"

    prompt_template = PromptTemplate(
        input_variables=["input_text"],
        template=f"{system_message}\n\n質問: {{input_text}}\n回答:"
    )

    chain = prompt_template | llm
    response = chain.invoke({"input_text": input_text})
    return response
st.write("""
このアプリは、勉強中の疑問や問題を解決するためのサポートを提供します。
1. テキスト入力フォームに質問や疑問を入力してください。
2. ラジオボタンで「数学」か「歴史」を選択してください。
3. 専門家があなたの質問に分かりやすく解説します。
""")
input_text = st.text_area("質問や疑問を入力してください:")
expert_type = st.radio("専門家を選択してください:", ("数学教師", "歴史研究家"))
if st.button("送信"):
    if input_text.strip() == "":
        st.warning("質問や疑問を入力してください。")
    else:
        with st.spinner(f"{expert_type}が回答を作成中..."):
            try:
                response = get_expert_response(input_text, expert_type)
                st.success("✅ 回答が完成しました！")
                st.subheader("回答:")
                st.write(response)
            except Exception as e:
                st.error(f"❌ エラーが発生しました: {str(e)}")