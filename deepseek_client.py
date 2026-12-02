
import os
from dotenv import load_dotenv
from openai import OpenAI, APIConnectionError, APIStatusError

# 读取 .env 文件
load_dotenv()

# 获取 API Key
api_key = os.getenv("DEEPSEEK_API_KEY")

if not api_key:
    raise RuntimeError("没有找到 DeepSeek API Key")

# 创建 DeepSeek 客户端
client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)



def ask_deepseek(prompt):
    try:
        response = client.chat.completions.create(
            model="deepseek-flash",
            messages=[
                {"role": "system", "content": "你是一个友好的AI助手。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            extra_body={"thinking": {"type": "disabled"}}
        )

        return response.choices[0].message.content

    except APIConnectionError:
        print("错误：无法连接到 DeepSeek，请检查网络。")

    except APIStatusError as e:
        if e.status_code == 401:
            print("错误：API Key 无效，请检查密钥。")

        elif e.status_code == 402:
            print("错误：API 账户余额不足，请检查余额。")

        elif e.status_code == 429:
            print("错误：API 请求过于频繁，请稍后重试。")

        else:
            print(f"错误：DeepSeek API 请求失败，状态码：{e.status_code}")

    return None

if __name__ == "__main__":
    answer = ask_deepseek("你好，请用一句话介绍你自己。")
    print("DeepSeek 的回答：")
    print(answer)
