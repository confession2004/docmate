
import re

from document_reader import read_document
from text_chunker import split_document_into_chunks
from retriever import retrieve_relevant_chunks
from deepseek_client import ask_deepseek


def answer_question(content, question, top_k=3):

    # 第一步：检查问题
    if not question or not question.strip():
        print("错误：问题不能为空！")
        return None

    # 第二步：将文档分块
    chunks = split_document_into_chunks(content)

    if not chunks:
        print("错误：文档没有可处理的内容。")
        return None

    # 第三步：检索相关文本块
    relevant_chunks = retrieve_relevant_chunks(
        chunks,
        question,
        top_k=top_k
    )

    if not relevant_chunks:
        print("没有找到与问题相关的文档内容。")
        return None

    # 第四步：建立来源编号与原始页码的映射
    source_map = {}
    context_parts = []

    for index, item in enumerate(relevant_chunks, start=1):

        source_id = f"S{index}"

        page_number = item["page_number"]

        source_map[source_id] = {
            "page_number": page_number,
            "chunk_id": item["chunk_id"]
        }

        if page_number is None:
            source_label = "TXT 文档"
        else:
            source_label = f"PDF 第 {page_number} 页"

        # 将来源编号、页码和原文一起交给 AI
        context_parts.append(
            f"""
[{source_id}]
来源：{source_label}
Chunk 编号：{item["chunk_id"]}

原文内容：
{item["text"]}
"""
        )

    context = "\n\n".join(context_parts)

    # 第五步：构造 Prompt
    prompt = f"""
你是一名专业的 AI 文档问答助手。

请严格根据下面提供的文档原文回答用户的问题。

引用规则：
1. 每个重要事实或结论都应标注对应的来源编号。
2. 引用必须使用 [S1]、[S2] 这样的格式。
3. 只能引用实际提供给你的来源编号。
4. 不允许编造来源编号或页码。
5. 如果多个来源共同支持一个观点，可以同时引用。
6. 如果原文不足以回答问题，必须明确说明。
7. 不要将自己的推测描述为原文事实。

回答要求：
1. 使用中文。
2. 回答清晰、准确。
3. 尽量解释关键概念。
4. 优先使用原文证据。
5. 不要添加原文没有的信息。

用户的问题：
{question}

以下是检索到的原文及其来源编号：

{context}

请开始回答。
"""

    # 第六步：调用 DeepSeek
    print("\n正在请求 DeepSeek 回答问题...")

    try:
        answer = ask_deepseek(prompt)

    except Exception as e:
        print(f"AI 请求失败：{e}")
        return None

    if not answer or not answer.strip():
        print("错误：AI 没有返回有效答案。")
        return None

    # 第七步：展示 AI 回答
    print("\n===== DocMate AI 回答 =====")
    print(answer)

    # 第八步：提取 AI 使用的来源编号
    cited_ids = re.findall(r"\[(S\d+)\]", answer)

    # 去除重复引用，保留原来的顺序
    cited_ids = list(dict.fromkeys(cited_ids))

    # 检查是否引用了不存在的来源
    valid_ids = [
        source_id
        for source_id in cited_ids
        if source_id in source_map
    ]

    invalid_ids = [
        source_id
        for source_id in cited_ids
        if source_id not in source_map
    ]

    # 第九步：展示引用来源
    print("\n===== 引用来源 =====")

    if valid_ids:

        for source_id in valid_ids:

            source = source_map[source_id]

            page_number = source["page_number"]
            chunk_id = source["chunk_id"]

            if page_number is None:
                location = "TXT 文档"
            else:
                location = f"PDF 第 {page_number} 页"

            print(
                f"[{source_id}] {location} "
                f"| Chunk {chunk_id}"
            )

    else:

        print("AI 没有提供可识别的有效引用标记。")
        print("以下仅为本次检索到的参考来源：")

        for source_id, source in source_map.items():

            page_number = source["page_number"]

            if page_number is None:
                location = "TXT 文档"
            else:
                location = f"PDF 第 {page_number} 页"

            print(
                f"[{source_id}] {location} "
                f"| Chunk {source['chunk_id']}"
            )

    if invalid_ids:
        print("\n警告：AI 使用了不存在的来源编号：")
        print(", ".join(invalid_ids))

    return answer


# 独立测试
if __name__ == "__main__":

    file_path = input("请输入文档文件名：").strip()

    if not file_path:
        print("错误：文件名不能为空！")

    else:

        content = read_document(file_path)

        if content is not None:

            question = input("请输入你想询问的问题：").strip()

            if question:

                answer_question(
                    content,
                    question,
                    top_k=3
                )

            else:
                print("错误：问题不能为空！")
