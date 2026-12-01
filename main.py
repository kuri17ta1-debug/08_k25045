from datetime import datetime

from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ

app = Flask(__name__)

# 占い：余り(0〜4)をインデックスにして結果(1〜5)を取り出す
URANAI_TABLE = [5, 1, 3, 2, 4]
URANAI_MESSAGES = {
    5: "最高の一日になります！何事もうまくいくでしょう。",
    4: "良いことがありそうです。積極的に行動しましょう。",
    3: "平穏な一日です。いつも通りのペースを大切に。",
    2: "少し注意が必要な日です。忘れ物に気をつけましょう。",
    1: "今日は無理をせず、ゆっくり休むのが吉です。",
}
INVALID_MESSAGE = "入力不備で占えませんでした"


def make_stars(rank):
    return "★" * rank + "☆" * (5 - rank)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"

    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # <input type="checkbox" id="is_settai" name="is_settai" value="on">
    # チェックありのときだけ "on" が届き、チェックなしのときはデータ自体が届かない（None）
    is_settai = bool(request.form.get("is_settai"))

    # 接待モード：手が未選択でもグーを出したことにする
    if is_settai and hand is None:
        hand = "rock"

    # リストの中からランダムに選ぶ
    cpu = random.choice(["rock", "scissor", "paper"])

    # 接待モード：プレイヤーの手に必ず負ける手をCPUに出させる
    if is_settai:
        lose_hand = {"rock": "scissor", "scissor": "paper", "paper": "rock"}
        cpu = lose_hand[hand]

    # じゃんけん処理
    is_win = False  # プレイヤーが勝ったかどうか
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
    return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win)


# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


# 5. 占いデータ送信先と占い結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    name = request.form.get("name", "").strip()
    birthday_str = request.form.get("birthday", "").strip()

    # 入力不備のチェック（名前が空 / 生年月日が空 / 日付に変換できない）
    try:
        if not name:
            raise ValueError("name is empty")
        birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
    except ValueError:
        return render_template('uranai_play.html',
                               name=name,
                               birthday=birthday_str,
                               rank=1,
                               stars=make_stars(1),
                               message=INVALID_MESSAGE,
                               is_error=True)

    today_int = int(datetime.now().strftime("%Y%m%d"))
    birth_int = int(birth_date.strftime("%Y%m%d"))
    diff = abs(today_int - birth_int)
    index = (diff * len(name)) % 5
    rank = URANAI_TABLE[index]

    return render_template('uranai_play.html',
                           name=name,
                           birthday=birthday_str,
                           rank=rank,
                           stars=make_stars(rank),
                           message=URANAI_MESSAGES[rank],
                           is_error=False)


if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8888, debug=True)
