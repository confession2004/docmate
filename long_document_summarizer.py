
from text_chunker import split_document_into_chunks
from document_reader import read_document
from deepseek_client import ask_deepseek


def summarize_chunk(chunk):

    # 获取来源页码
    page_number = chunk["page_number"]

    if page_number is None:
        source = "TXT 文档"
    else:
        source = f"PDF 第 {page_number} 页"

    # 构造局部摘要提示词
    prompt = f"""
你是一名专业的文档分析助手。

请阅读下面的文档片段，并生成一份局部摘要。

要求：
1. 提炼本片段最重要的观点。
2. 保留重要的专业术语、数据和结论。
3. 不要添加原文没有的信息。
4. 如果内容不完整，不要自行推测。
5. 不要把局部内容误认为整篇论文的结论。
6. 使用清晰、简洁的中文。

文档来源：{source}
文本块编号：{chunk["chunk_id"]}

原文内容：
{chunk["text"]}
"""

    print(f"正在总结 Chunk {chunk['chunk_id']}...")

    try:
        summary = ask_deepseek(prompt)

        if not summary or not summary.strip():
            print("错误：AI 没有返回有效摘要。")
            return None

        return {
            "chunk_id": chunk["chunk_id"],
            "page_number": page_number,
            "summary": summary
        }

    except Exception as e:
        print(f"Chunk {chunk['chunk_id']} 总结失败：{e}")
        return None


def combine_summaries(chunk_summaries, is_partial=False):

    # 将所有局部摘要整理成一段文本
    summary_text = ""

    for item in chunk_summaries:

        page_number = item["page_number"]

        if page_number is None:
            source = "TXT 文档"
        else:
            source = f"PDF 第 {page_number} 页"

        summary_text += (
            f"\n\n===== Chunk {item['chunk_id']} | "
            f"{source} =====\n"
        )

        summary_text += item["summary"]

    if is_partial:
        scope_note = (
            "注意：目前只处理了文档的一部分，"
            "不能将结果描述为整篇文档的完整摘要。"
        )
    else:
        scope_note = "目前已经处理了文档的全部文本块。"

    prompt = f"""
你是一名专业的文档分析助手。

下面提供的是同一篇文档的多个局部摘要。

请将它们整合成一份结构清晰、逻辑连贯的中文摘要。

要求：
1. 提炼整份材料的核心观点。
2. 合并重复的信息。
3. 保留重要的方法、数据和结论。
4. 尽量保留每个重要观点对应的原始页码。
5. 不要添加原文没有的信息。
6. 不要因为某个观点没有出现在局部摘要中，就断言原文完全没有涉及。
7. 对无法确定来源的内容，不要编造页码。

处理范围：
{scope_note}

请按照以下结构输出：

一、文档整体摘要

二、核心观点
列出3至5个重要观点，并尽量标注来源页码。

三、重要方法与结论

四、需要注意的局限或未确定信息

以下是各部分的局部摘要：

{summary_text}
"""

    print("\n正在整合所有局部摘要...")

    try:
        final_summary = ask_deepseek(prompt)

        if not final_summary or not final_summary.strip():
            print("错误：最终摘要生成失败。")
            return None

        return final_summary

    except Exception as e:
        print(f"最终摘要生成失败：{e}")
        return None


def summarize_long_document(content, max_chunks=3):

    # 第一步：将文档分块
    chunks = split_document_into_chunks(content)

    if not chunks:
        print("错误：文档没有可处理的内容。")
        return None

    print(f"\n文档总共包含 {len(chunks)} 个 Chunk。")

    # 第二步：限制本次处理数量
    if max_chunks is None:
        selected_chunks = chunks
    else:
        if max_chunks <= 0:
            raise ValueError("max_chunks 必须大于 0 或为 None")

        selected_chunks = chunks[:max_chunks]

    is_partial = len(selected_chunks) < len(chunks)

    print(f"本次准备处理 {len(selected_chunks)} 个 Chunk。")

    # 第三步：Map 阶段
    chunk_summaries = []

    for chunk in selected_chunks:

        summary = summarize_chunk(chunk)

        if summary is None:
            print("错误：局部摘要失败，停止后续处理。")
            return None

        chunk_summaries.append(summary)

    # 第四步：Reduce 阶段
    final_summary = combine_summaries(
        chunk_summaries,
        is_partial=is_partial
    )

    return final_summary


# 独立测试
if __name__ == "__main__":

    file_path = input("请输入需要总结的文件名：").strip()

    if not file_path:
        print("错误：文件名不能为空！")

    else:

        content = read_document(file_path)

        if content is not None:

            # 测试阶段只处理前3个 Chunk
            result = summarize_long_document(
                content,
                max_chunks=3
            )

            if result is not None:

                print("\n===== DocMate AI 文档摘要 =====")
                print(result)
                print("\nAnalysis completed!")
