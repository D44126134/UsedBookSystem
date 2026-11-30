writing = {
    "全新無任何畫記與筆記": 100,
    "少量鉛筆畫記（頁數小於10%）": 85,
    "局部螢光筆或原子筆筆記（10%～30%）": 65,
    "中度筆記畫記（30%～60%）": 45,
    "大量密集筆記與塗鴉（超過60%）": 10
}

pages = {
    "平整乾淨、無泛黃無摺痕": 100,
    "輕微翻閱痕跡、邊緣微泛黃": 85,
    "局部折角或輕微污漬": 75,
    "明顯水漬、污漬或內頁破損": 30
}

cover = {
    "近全新、四角尖挺無磨損": 100,
    "邊角輕微磨損、書背微壓痕": 85,
    "封面明顯摺痕、刮傷或輕微髒污": 50,
    "封面破損、書脊裂開或快掉頁": 10
}

accessories = {
    "無異味且配件齊全，或本書無配件": 100,
    "無異味，但配件遺失或序號已使用": 75,
    "有明顯霉味、煙味或潮濕異味": 20
}

defects = {
    "有缺頁或脫頁": 25,
    "大面積寫名字或塗改液": 10,
    "泡水變形嚴重": 40
}

def calculate_penalty(selected_defects):
    penalty = 0

    for item in selected_defects:
        penalty += defects[item]

    return penalty

def calculate_score(x1, x2, x3, x4, penalty):

    score = (
        0.40 * x1 +
        0.25 * x2 +
        0.25 * x3 +
        0.10 * x4 -
        penalty
    )

    return round(max(0, score), 2)

def get_grade(score):

    if score >= 95:
        return "S"

    elif score >= 85:
        return "A"

    elif score >= 70:
        return "B"

    elif score >= 55:
        return "C"

    else:
        return "D"

if __name__ == "__main__":

    x1 = 85
    x2 = 85
    x3 = 100
    x4 = 100

    selected_defects = []

    penalty = calculate_penalty(selected_defects)

    score = calculate_score(
        x1, x2, x3, x4, penalty
    )

    grade = get_grade(score)

    print("重大瑕疵扣分：", penalty)
    print("書況總分：", score)
    print("書況等級：", grade)