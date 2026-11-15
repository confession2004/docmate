
def read_text_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()

    except FileNotFoundError:
        print(f"错误：找不到文件 {file_path}")

    except UnicodeDecodeError:
        print(f"错误：文件 {file_path} 的编码不正确")

    return None


def analyze_text(content):
    char_count = len(content)
    line_count = len(content.splitlines())
    unit_count = len(content.split())

    return char_count, line_count, unit_count


def main():
    print("Welcome to DocMate!")

    content = read_text_file("example.txt")

    # 检查文件是否成功读取
    if content is None:
        return

    # 检查文件是否为空
    if not content.strip():
        print("错误：文档为空！")
        return

    char_count, line_count, unit_count = analyze_text(content)

    print("===== Document Content =====")
    print(content)

    print("===== Document Statistics =====")
    print(f"Characters: {char_count}")
    print(f"Lines: {line_count}")
    print(f"Whitespace-separated units: {unit_count}")

    print("Analysis completed!")


if __name__ == "__main__":
    main()
