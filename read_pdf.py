
from pypdf import PdfReader


def read_pdf_file(file_path):
    try:
        # 创建 PDF 读取对象
        reader = PdfReader(file_path)

        # 检查 PDF 是否加密
        if reader.is_encrypted:
            print("错误：PDF 已加密，暂时无法读取。")
            return None

        page_texts = []
        has_text = False

        # 逐页读取 PDF
        for page_number, page in enumerate(reader.pages, start=1):

            # 提取当前页面的文字
            page_text = page.extract_text() or ""

            if page_text.strip():
                has_text = True

            # 保留页码信息
            page_texts.append(
                f"===== 第 {page_number} 页 =====\n{page_text}"
            )

        # 检查是否提取到了文字
        if not has_text:
            print("错误：没有提取到文字，该 PDF 可能是扫描件。")
            return None

        # 合并所有页面的文字
        content = "\n\n".join(page_texts)

        return content

    except FileNotFoundError:
        print(f"错误：找不到 PDF 文件 {file_path}")

    except PermissionError:
        print(f"错误：没有权限读取文件 {file_path}")

    except Exception as e:
        print(f"PDF 读取失败：{e}")

    return None


# 独立测试 PDF 读取功能
if __name__ == "__main__":
    file_path = input("请输入 PDF 文件名：").strip()

    if not file_path:
        print("错误：文件名不能为空！")
    else:
        content = read_pdf_file(file_path)

        if content is not None:
            print("\n===== PDF 提取结果 =====")
            print(content)
