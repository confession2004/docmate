
from document_reader import read_document
from long_document_summarizer import summarize_long_document
from document_qa import answer_question


def main():

    print("=" * 40)
    print("Welcome to DocMate!")
    print("AI Document Assistant")
    print("=" * 40)

    # 第一步：读取用户指定的文档
    file_path = input(
        "\n请输入文档文件名（TXT/PDF）："
    ).strip()

    if not file_path:
        print("错误：文件名不能为空！")
        return

    content = read_document(file_path)

    if content is None:
        print("文档读取失败，程序结束。")
        return

    if not content.strip():
        print("错误：文档内容为空！")
        return

    print("\n===== 文档读取成功 =====")
    print(f"文档字符数：{len(content)}")

    # 第二步：进入功能菜单
    while True:

        print("\n" + "=" * 40)
        print("请选择你需要的功能：")
        print("1. AI 文档摘要")
        print("2. AI 文档问答")
        print("0. 退出程序")
        print("=" * 40)

        choice = input("请输入选项：").strip()

        # 功能1：文档摘要
        if choice == "1":

            print("\n===== AI 文档摘要 =====")

            print(
                "当前测试模式：最多处理前3个 Chunk。"
            )

            result = summarize_long_document(
                content,
                max_chunks=3
            )

            if result is not None:
                print("\n===== 最终摘要 =====")
                print(result)

        # 功能2：文档问答
        elif choice == "2":

            question = input(
                "\n请输入你想询问的问题："
            ).strip()

            if not question:
                print("错误：问题不能为空！")
                continue

            answer_question(
                content,
                question,
                top_k=3
            )

        # 功能0：退出
        elif choice == "0":

            print("\n感谢使用 DocMate！")
            break

        else:

            print("无效选项，请重新输入！")


if __name__ == "__main__":
    main()
