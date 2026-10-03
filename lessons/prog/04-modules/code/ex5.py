"""把一批卡片标题渲染成一行文字，也支持直接运行这个文件看效果。"""


def render_titles(cards):
    """cards 是字符串列表；返回把它们用 ", " 连起来的那行文字（空列表返回空字符串）。"""
    result = ""
    for i, card in enumerate(cards):
        if card > "a" and card < "Z": 
            result += card
        if i + 1 < len(cards):
            result += ","
    return result

if __name__ == "__main__":
    test_cards = ["a", "b"]
    print(render_titles(test_cards))