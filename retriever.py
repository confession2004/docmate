
import re
from collections import Counter


# 暂时忽略一些没有太大检索价值的常见英文词
STOP_WORDS = {
    "the", "is", "a", "an", "and", "or",
    "of", "in", "on", "to", "for", "with",
    "what", "why", "how", "does", "do",
    "did", "are", "was", "were", "be",
    "this", "that", "it", "as", "by",
    "from", "use", "using", "which", "can"
}


# 提取英文关键词
def tokenize(text):

    words = re.findall(r"[a-zA-Z0-9]+", text.lower())

    keywords = [
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]

    return keywords


# 根据关键词检索相关文本块
def retrieve_relevant_chunks(chunks, question, top_k=3):

    if top_k <= 0:
        raise ValueError("top_k 必须大于 0")

    # 提取问题中的关键词
    query_words = sorted(set(tokenize(question)))

    if not query_words:
        return []

    ranked_chunks = []

    # 遍历所有文本块
    for chunk in chunks:

        # 统计当前文本块中各关键词出现的次数
        word_counts = Counter(tokenize(chunk["text"]))

        # 计算匹配分数
        score = sum(
            word_counts[word]
            for word in query_words
        )

        # 只保留有匹配结果的文本块
        if score > 0:

            result = chunk.copy()

            result["score"] = score

            result["matched_keywords"] = [
                word for word in query_words
                if word_counts[word] > 0
            ]

            ranked_chunks.append(result)

    # 按照匹配分数从高到低排序
    ranked_chunks.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return ranked_chunks[:top_k]


# 独立测试检索功能
if __name__ == "__main__":

    from document_reader import read_document
    from text_chunker import split_document_into_chunks

    file_path = input("请输入文档文件名：").strip()

    if not file_path:
        print("错误：文件名不能为空！")

    else:

        content = read_document(file_path)

        if content is not None:

            chunks = split_document_into_chunks(content)

            question = input("请输入检索问题：").strip()

            if not question:
                print("错误：问题不能为空！")

            else:

                results = retrieve_relevant_chunks(
                    chunks,
                    question,
                    top_k=3
                )

                print("\n===== 检索结果 =====")

                if not results:
                    print("没有找到匹配的内容。")

                for item in results:

                    page = item["page_number"]

                    if page is None:
                        source = "TXT 文件"
                    else:
                        source = f"PDF 第 {page} 页"

                    print(
                        f"\nChunk {item['chunk_id']} | "
                        f"{source} | "
                        f"匹配分数：{item['score']}"
                    )

                    print(
                        f"匹配关键词："
                        f"{', '.join(item['matched_keywords'])}"
                    )

                    print(item["text"][:300])
