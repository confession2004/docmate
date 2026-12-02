
from pathlib import Path
from read_pdf import read_pdf_file


# 读取 TXT 文件
def read_text_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()
            return content

    except FileNotFoundError:
        print(f"错误：找不到文件 {file_path}")

    except PermissionError:
        print(f"错误：没有权限读取文件 {file_path}")

    except UnicodeDecodeError:
        print(f"错误：文件 {file_path} 的编码格式无法识别")

    return None


# 根据文件类型选择读取方式
def read_document(file_path):

    extension = Path(file_path).suffix.lower()

    if extension == ".txt":
        return read_text_file(file_path)

    elif extension == ".pdf":
        return read_pdf_file(file_path)

    else:
        print("错误：暂不支持这种文件类型，目前只支持 TXT 和 PDF。")
        return None


# 独立测试文档读取模块
if __name__ == "__main__":

    file_path = input("请输入要读取的文件名（TXT/PDF）：").strip()

    if not file_path:
        print("错误：文件名不能为空！")

    else:
        content = read_document(file_path)

        if content is not None:
            print("\n===== 文档读取成功 =====")
            print(f"提取字符数：{len(content)}")
            print("\n===== 文档内容预览（前500字符） =====")
            print(content[:500])
