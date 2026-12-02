
import re
from document_reader import read_document


# 识别 PDF 中的页码标记
PAGE_MARKER_PATTERN = re.compile(r"===== 第 (\d+) 页 =====")


def split_document_into_chunks(
    content,
    chunk_size=1200,
    overlap=150
):
    # 检查输入
    if not content or not content.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size 必须大于 0")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap 必须大于等于 0，且小于 chunk_size")

    # 查找 PDF 的页码标记
    matches = list(PAGE_MARKER_PATTERN.finditer(content))

    # 如果存在页码标记，就逐页处理
    if matches:
        pages = []

        for index, match in enumerate(matches):

            start = match.end()

            if index + 1 < len(matches):
                end = matches[index + 1].start()
            else:
                end = len(content)

            page_text = content[start:end].strip()
            page_number = int(match.group(1))

            if page_text:
                pages.append((page_number, page_text))

    else:
        # TXT 暂时作为一个整体处理
        pages = [(None, content.strip())]

    chunks = []

    # 逐页分块，保证每块都有对应页码
    for page_number, page_text in pages:

        start = 0

        while start < len(page_text):

            end = min(start + chunk_size, len(page_text))

            # 尽可能在换行处切分
            if end < len(page_text):
                boundary = page_text.rfind("\n", start, end)

                if boundary > start + chunk_size // 2:
                    end = boundary + 1

            chunk_text = page_text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "chunk_id": len(chunks) + 1,
                    "page_number": page_number,
                    "text": chunk_text,
                    "char_count": len(chunk_text)
                })

            if end >= len(page_text):
                break

            # 保留重叠部分
            start = end - overlap

    return chunks


# 独立测试
if __name__ == "__main__":

    file_path = input("请输入要分块的文件名：").strip()

    if not file_path:
        print("错误：文件名不能为空！")

    else:
        content = read_document(file_path)

        if content is not None:

            chunks = split_document_into_chunks(content)

            print("\n===== 分块结果 =====")
            print(f"原文字符数：{len(content)}")
            print(f"分块数量：{len(chunks)}")

            for chunk in chunks[:5]:

                page = chunk["page_number"]

                if page is None:
                    source = "TXT 文件"
                else:
                    source = f"PDF 第 {page} 页"

                print(
                    f"\nChunk {chunk['chunk_id']} | "
                    f"{source} | "
                    f"{chunk['char_count']} 字符"
                )

                print(chunk["text"][:200].replace("\n", " "))

            if len(chunks) > 5:
                print("\n其余分块已省略，只展示前5块。")
